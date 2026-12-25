#!/usr/bin/env python3
"""Drugo branje celih epizod: podagent prebere že popravljen prepis in išče
napake, ki jih koraki po posameznih besedah ne vidijo (prava beseda na
napačnem mestu, popačen izraz, ki ga razjasni pogovor).

  --pripravi            vhodi za vse epizode (prepisi-preizkus/branje/vhod/).
                        Podagenti po skripte/branje_navodila.md zapišejo
                        branje/odgovor/<oznaka>.json.
  --izbor N             naslednjih N epizod brez odgovora, enakomerno po arhivu.
  --preveri [oznake]    preveri odgovore (brez oznak: vse; koda 1 ob napaki).
  --stran [--vzorec N]  stran za lastnikov pregled (/branje; odločitve v
                        branje/lastnik.json). Zaženi z venv Pythonom.
  --uporabi             predloge doda na konec delo/<oznaka>/popravki.json
                        (»vir«: »branje«), z upoštevanjem lastnik.json. Teče po
                        izvozu brez teh popravkov; vse v pravem vrstnem redu
                        naredi skripte/neznane_uporabi.sh.

Predlogi veljajo za prepise, iz katerih so nastali vhodi (branje/osnova/).
"""
import argparse
import glob
import json
import os
import sys
from collections import Counter

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPA = os.path.join(KOREN, "prepisi-preizkus", "branje")


def beri(pot):
    with open(pot, encoding="utf-8") as f:
        return json.load(f)


def oznake_vse():
    o = [os.path.basename(f)[:-4] for f in glob.glob(os.path.join(MAPA, "vhod", "*.txt"))]
    return sorted(o, key=lambda x: (len(x), x))


def pripravi():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import shutil
    import prepisi_popravki as PP
    if glob.glob(os.path.join(MAPA, "odgovor", "*.json")):
        sys.exit("Odgovori že obstajajo; vhodov ne prepisujem.")
    for m in ("vhod", "osnova", "odgovor"):
        os.makedirs(os.path.join(MAPA, m), exist_ok=True)
    PP.VHOD = os.path.join(MAPA, "vhod")
    for f in glob.glob(os.path.join(KOREN, "prepisi", "*.json")):
        o = os.path.basename(f)[:-5]
        if o.startswith("cryptoparty"):
            continue
        PP.pripravi(o)
        shutil.move(os.path.join(MAPA, "vhod", f"{o}.json"), os.path.join(MAPA, "osnova", f"{o}.json"))


def izbor(n):
    ost = [o for o in oznake_vse() if not os.path.exists(os.path.join(MAPA, "odgovor", f"{o}.json"))]
    n = min(n, len(ost))
    print(" ".join(ost[i * len(ost) // n] for i in range(n)))


def napake(o):
    pot = os.path.join(MAPA, "odgovor", f"{o}.json")
    if not os.path.exists(pot):
        return ["ni odgovora"], []
    try:
        s = beri(pot)
        assert isinstance(s, list)
    except Exception as e:
        return [f"ni veljaven seznam JSON: {e}"], []
    ods = {float(x["z"]): x["t"] for x in beri(os.path.join(MAPA, "osnova", f"{o}.json"))["odstavki"]}
    nap, zasedeno = [], {}
    for p in s:
        opis = json.dumps(p, ensure_ascii=False)[:160]
        try:
            z, st, no = float(p["z"]), p["staro"], p["novo"]
        except Exception:
            nap.append(f"manjka polje: {opis}")
            continue
        t = ods.get(z)
        if t is None:
            nap.append(f"ni odstavka s tem z: {opis}")
            continue
        n = t.count(st) if st else 0
        if n != 1:
            nap.append(f"staro se v odstavku pojavi {n}-krat: {opis}")
            continue
        a, b = t.index(st), t.index(st) + len(st)
        if (a and t[a - 1].isalnum() and st[0].isalnum()) or (b < len(t) and t[b].isalnum() and st[-1].isalnum()):
            nap.append(f"staro se ne začne/konča na meji besede: {opis}")
        if not no or no == st:
            nap.append(f"novo je prazno ali enako: {opis}")
        if p.get("gotovost") not in ("visoka", "srednja"):
            nap.append(f"gotovost mora biti visoka ali srednja: {opis}")
        if any(a < d and c < b for c, d in zasedeno.get(z, [])):
            nap.append(f"prekriva se z drugim popravkom: {opis}")
        zasedeno.setdefault(z, []).append((a, b))
    return nap, s


def preveri(oznake):
    slabih, st = 0, Counter()
    for o in oznake or [x for x in oznake_vse() if os.path.exists(os.path.join(MAPA, "odgovor", f"{x}.json"))]:
        nap, s = napake(o)
        slabih += len(nap)
        st["epizod"] += 1
        st.update(p.get("gotovost") for p in s)
        for n in nap:
            print(f"{o}: {n}")
    print("napak:", slabih, dict(st))
    return 1 if slabih else 0


def uporabi():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import prepisi as P
    from prepisi_slovar import razsiri
    pot_l = os.path.join(MAPA, "lastnik.json")
    lastnik = beri(pot_l) if os.path.exists(pot_l) else {}
    st, epizod, dodanih = Counter(), 0, 0
    for o in oznake_vse():
        nap, s = napake(o)
        if nap:
            if nap != ["ni odgovora"]:
                print(o, "ima napake, izpuščeno:", nap[0])
            continue
        epizod += 1
        pot = os.path.join(P.DELO, o, "popravki.json")
        popravki = beri(pot)
        if any(p.get("vir") == "branje" for p in popravki):
            sys.exit(f"{o}: popravki »branje« so že dodani; uporabi skripte/neznane_uporabi.sh")
        osnova = {float(x["z"]): x["t"] for x in beri(os.path.join(MAPA, "osnova", f"{o}.json"))["odstavki"]}
        zdaj = {float(x["z"]): x for x in beri(os.path.join(KOREN, "prepisi", f"{o}.json"))["odstavki"]}
        po_z, nova = {}, []
        for p in s:
            po_z.setdefault(float(p["z"]), []).append((osnova[float(p["z"])].index(p["staro"]), p))
        for z, sez in po_z.items():
            if z not in zdaj:
                st["ni odstavka"] += len(sez)
                continue
            t, zamik = zdaj[z]["t"], 0
            for zac, p in sorted(sez, key=lambda x: x[0]):
                staro, novo, got, raz = p["staro"], p["novo"], p["gotovost"], p.get("razlog", "")
                odl = lastnik.get(f"{o}@{zdaj[z]['z']}@{zac}", {})
                if odl.get("ne"):
                    st["zavrnil lastnik"] += 1
                    continue
                if odl.get("novo"):
                    novo, got, raz = odl["novo"], "visoka", "lastnik"
                a = zac + zamik
                if t[a:a + len(staro)] != staro:
                    # Prejšnji popravki so se vmes spremenili: najbližja enaka pojavitev.
                    blizu = [i for i in range(max(0, a - 60), min(len(t), a + 60)) if t.startswith(staro, i)]
                    if not blizu:
                        st["neujemanje"] += 1
                        continue
                    a = min(blizu, key=lambda i: abs(i - zac - zamik))
                rz = razsiri(t, a, staro, novo)
                if not rz:
                    st["ni enolično"] += 1
                    continue
                t = t.replace(rz[0], rz[1], 1)
                zamik += len(novo) - len(staro)
                nova.append({"z": zdaj[z]["z"], "staro": rz[0], "novo": rz[1], "razlog": raz,
                             "gotovost": got, "vir": "branje"})
        P.pisi_json(pot, popravki + nova)
        dodanih += len(nova)
    print(f"dodanih {dodanih} popravkov v {epizod} epizodah (vir branje); izpuščenih {dict(st)}")


def stran(vzorec):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import prepisi_neznane as N
    pred = []
    for o in oznake_vse():
        nap, s = napake(o)
        if nap:
            if nap != ["ni odgovora"]:
                print(o, "ima napake, izpuščeno")
            continue
        datoteka = beri(os.path.join(MAPA, "osnova", f"{o}.json"))
        ods = {float(x["z"]): x for x in datoteka["odstavki"]}
        for p in s:
            x = ods[float(p["z"])]
            t, a = x["t"], x["t"].index(p["staro"])
            b = a + len(p["staro"])
            m = {"id": f"{o}@{x['z']}@{a}", "najdeno": p["staro"],
                 "sobesedilo": ("…" if a > 130 else "") + t[max(0, a - 130):a] + "⟦" + p["staro"] + "⟧" + t[b:b + 130]
                               + ("…" if b + 130 < len(t) else "")}
            pred.append((p["staro"], {}, m, p["novo"], p["gotovost"], p.get("razlog", "")))
    N.predlogi = lambda predpona: pred
    N.s_veliko = lambda najdeno, novo: novo
    N.STRAN = (N.STRAN.replace("Neznane besede", "Drugo branje epizod").replace("/odgovori/_neznane", "/odgovori/_branje")
               .replace("prepisi-preizkus/neznane/", "prepisi-preizkus/branje/")
               .replace("({besed} besed) besed, ki jih ni v slovarju.\nPogovorne besede so pustili.",
                        "iz drugega branja celih epizod."))
    splet = os.path.join(KOREN, "prepisi-preizkus", "splet")
    stara = os.path.join(splet, "neznane.html")
    prej = open(stara, encoding="utf-8").read() if os.path.exists(stara) else None
    N.stran("", vzorec)
    os.replace(stara, os.path.join(splet, "branje.html"))
    if prej is not None:
        with open(stara, "w", encoding="utf-8") as f:
            f.write(prej)
    print(f"skupaj predlogov {len(pred)} → /branje")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("oznake", nargs="*")
    ap.add_argument("--pripravi", action="store_true")
    ap.add_argument("--izbor", type=int)
    ap.add_argument("--preveri", action="store_true")
    ap.add_argument("--uporabi", action="store_true")
    ap.add_argument("--stran", action="store_true")
    ap.add_argument("--vzorec", type=int, default=0)
    a = ap.parse_args()
    if a.pripravi:
        pripravi()
    if a.izbor:
        izbor(a.izbor)
    if a.uporabi:
        uporabi()
    if a.stran:
        stran(a.vzorec)
    if a.preveri:
        sys.exit(preveri(a.oznake))


if __name__ == "__main__":
    main()
