#!/usr/bin/env python3
"""Napake čez dve besedi v prepisih (»samo dejno« → samodejno,
»z medboljših« → »izmed boljših«). Dopolnjuje prepisi_neznane.py, ki
gleda le posamezne besede. Kandidati so pari sosednjih besed, kjer:

  združi  skupaj sta znana beseda, vsaj ena posebej pa ni znana;
  oboje   sta znani obe, a je združena beseda v arhivu vsaj 5-krat
          pogostejša od para (»no ben«); veliko jih je pravilnih;
  meja    vsaj ena ni znana, s premikom meje med njima pa sta obe pogosti.

  --pripravi  vhodi za podagente v prepisi-preizkus/dvobesedne/:
              vhod-00-NN.json (naključni preizkus, 2 kosa) in vhod-NN.json
              (ostalo). Podagenti po skripte/dvobesedne_navodila.md
              zapišejo odgovor-<isto ime>.json.
  --stanje    kateri vhodi so brez (popolnega) odgovora in število odločitev.
  --stran     stran za lastnikov pregled preizkusa (/dvobesedne;
              odločitve v prepisi-preizkus/dvobesedne/lastnik.json).
              S --predpona '' --vzorec N vzorec iz vseh kosov.

  --uporabi   predloge doda na konec delo/<oznaka>/popravki.json (»vir«:
              »dvobesedne«; prej dodane najprej odstrani). Upošteva
              lastnik.json.

Mesta so odmiki v prepisih Z VSEMI drugimi popravki (tudi »neznane«), a brez
teh. Zato --uporabi teče šele po izvozu brez vira »dvobesedne«; vse v pravem
vrstnem redu naredi skripte/neznane_uporabi.sh.
Zagon: ~/.cache/bitni-prepisi/.venv/bin/python skripte/prepisi_dvobesedne.py …
"""
import argparse
import glob
import os
import random
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prepisi as P  # noqa: E402
import prepisi_neznane as N  # noqa: E402

MAPA = os.path.join(P.PREIZKUS, "dvobesedne")
BESEDA = re.compile(r"[^\W\d_]+")
KRATKE = set("ahikosuvz")


def pari():
    """{(a, b): {"vrsta", "mesta": [...]}} kandidatov (ključ z malimi črkami)."""
    stevec, zapisi, mesta = Counter(), defaultdict(set), defaultdict(list)
    for f in sorted(glob.glob(os.path.join(P.KOREN, "prepisi", "*.json"))):
        o = os.path.basename(f)[:-5]
        if o.startswith("cryptoparty"):
            continue
        datum = P.podatki_epizode(o)["datum_iso"]
        for od in P.beri_json(f)["odstavki"]:
            t = od["t"]
            ms = list(BESEDA.finditer(t))
            for m in ms:
                stevec[m[0].lower()] += 1
                zapisi[m[0].lower()].add(m[0])
            if od.get("j", "sl") != "sl":
                continue
            for x, y in zip(ms, ms[1:]):
                if t[x.end():y.start()] != " ":
                    continue
                a, b = max(0, x.start() - 130), min(len(t), y.end() + 130)
                mesta[x[0].lower(), y[0].lower()].append({
                    "id": f"{o}@{od['z']}@{x.start()}", "datum": datum, "najdeno": t[x.start():y.end()],
                    "sobesedilo": ("…" if a else "") + t[a:x.start()] + "⟦" + t[x.start():y.end()] + "⟧"
                                  + t[y.end():b] + ("…" if b < len(t) else "")})

    def delitve(a, b):
        s = a + b
        return [(s[:i], s[i:]) for i in range(max(1, len(a) - 3), min(len(s) - 1, len(a) + 3) + 1) if i != len(a)]

    vse = set().union(*zapisi.values()) | set(stevec) | {a + b for a, b in mesta}
    for a, b in mesta:
        vse.update(d for x in delitve(a, b) for d in x)
    neznane = N.neznane_hunspell({w for w in vse if len(w) > 1})
    arhiv = N.znane_iz_arhiva()

    def znana(w):
        if len(w) == 1:
            return w in KRATKE
        # Lastna imena (iMac, Steve) so znana le z veliko začetnico.
        return w not in neznane or w in arhiv or any(z not in neznane for z in zapisi.get(w, ()))

    izbor = {}
    for (a, b), m in mesta.items():
        s, obe = a + b, znana(a) and znana(b)
        if len(s) < 5:
            continue
        if znana(s) and not obe:
            vrsta, predlog = "združi", s
        elif znana(s) and stevec[s] >= 5 * len(m):
            vrsta, predlog = "oboje", s
        elif not obe:
            d = [x for x in delitve(a, b) if all(znana(w) and stevec[w] >= 20 for w in x)]
            if not d:
                continue
            vrsta, predlog = "meja", " ".join(max(d, key=lambda x: min(stevec[w] for w in x)))
        else:
            continue
        izbor[a, b] = {"beseda": f"{a} {b}", "vrsta": vrsta, "namig": predlog, "mesta": m}
    return izbor


def pripravi(kos, preizkus):
    izbor = sorted(pari().values(), key=lambda x: x["beseda"])
    os.makedirs(MAPA, exist_ok=True)
    if glob.glob(os.path.join(MAPA, "odgovor-*.json")):
        sys.exit("Odgovori že obstajajo; mesta bi se zamaknila. Najprej jih umakni.")
    for f in glob.glob(os.path.join(MAPA, "vhod-*.json")):
        os.remove(f)
    for v in ("združi", "oboje", "meja"):
        i = [x for x in izbor if x["vrsta"] == v]
        print(f"{v}: {len(i)} parov, {sum(len(x['mesta']) for x in i)} mest")
    random.seed(7)
    vz = {x["beseda"] for x in random.sample(izbor, min(preizkus * kos, len(izbor)))}
    for ime, sez in (("00-", [x for x in izbor if x["beseda"] in vz]), ("", [x for x in izbor if x["beseda"] not in vz])):
        kosi = [sez[i:i + kos] for i in range(0, len(sez), kos)]
        for i, k in enumerate(kosi, 1):
            P.pisi_json(os.path.join(MAPA, f"vhod-{ime}{i:02d}.json"), k)
        print(f"vhod-{ime}NN: {len(kosi)} kosov, {len(sez)} parov, {sum(len(x['mesta']) for x in sez)} mest")


def stanje():
    st, manjka = Counter(), []
    for f in sorted(glob.glob(os.path.join(MAPA, "vhod-*.json"))):
        g, vhod = f.replace("vhod-", "odgovor-"), {x["beseda"]: x for x in P.beri_json(f)}
        odg = P.beri_json(g) if os.path.exists(g) else {}
        if set(odg) != set(vhod):
            manjka.append(os.path.basename(f)[:-5])
            continue
        for b, r in odg.items():
            st[r["odlocitev"]] += 1
            if r["odlocitev"] == "odvisno" and set(r.get("mesta") or {}) != {m["id"] for m in vhod[b]["mesta"]}:
                manjka.append(f"{os.path.basename(f)[:-5]}:{b}")
    print("brez popolnega odgovora:", " ".join(manjka) or "nič")
    print("odločitve (pari):", dict(st))
    N.MAPA = MAPA
    pred = N.predlogi("")
    print(f"predlaganih popravkov (mest): {len(pred)}", dict(Counter(x[4] for x in pred)))


def uporabi():
    from prepisi_slovar import razsiri
    N.MAPA = MAPA
    pot_l = os.path.join(MAPA, "lastnik.json")
    lastnik = P.beri_json(pot_l) if os.path.exists(pot_l) else {}
    po_epizodah, izpusceni = defaultdict(lambda: defaultdict(list)), Counter()
    for b, _, m, novo, got, raz in N.predlogi(""):
        odl = lastnik.get(m["id"], {})
        if odl.get("ne"):
            izpusceni["zavrnil lastnik"] += 1
            continue
        if odl.get("novo"):
            novo, got, raz = odl["novo"], "visoka", "lastnik"
        novo = N.s_veliko(m["najdeno"], novo)
        if novo == m["najdeno"]:
            izpusceni["enako"] += 1
            continue
        o, z, zac = m["id"].split("@")
        po_epizodah[o][z].append((int(zac), m["najdeno"], novo, got, raz or "napačna meja besed"))
    dodanih = 0
    for pot in sorted(glob.glob(os.path.join(P.DELO, "*", "popravki.json"))):
        o = os.path.basename(os.path.dirname(pot))
        popravki = P.beri_json(pot)
        if any(p.get("vir") == "dvobesedne" for p in popravki):
            sys.exit(f"{o}: popravki »dvobesedne« so že dodani; uporabi skripte/neznane_uporabi.sh")
        if o not in po_epizodah:
            continue
        odstavki = {str(x["z"]): x for x in P.beri_json(os.path.join(P.KOREN, "prepisi", f"{o}.json"))["odstavki"]}
        nova = []
        for z, sez in po_epizodah.pop(o).items():
            if z not in odstavki:
                izpusceni["ni odstavka"] += len(sez)
                continue
            t, zamik = odstavki[z]["t"], 0
            for zac, najdeno, novo, got, raz in sorted(sez):
                a = zac + zamik
                if t[a:a + len(najdeno)] != najdeno:
                    # Drugi popravki so se vmes spremenili: najbližja enaka pojavitev.
                    blizu = [m.start() for m in re.finditer(r"(?<!\w)" + re.escape(najdeno) + r"(?!\w)", t)
                             if abs(m.start() - a) <= 60]
                    if not blizu:
                        izpusceni["neujemanje"] += 1
                        continue
                    a = min(blizu, key=lambda i: abs(i - zac - zamik))
                rz = razsiri(t, a, najdeno, novo)
                if not rz:
                    izpusceni["ni enolično"] += 1
                    continue
                t = t.replace(rz[0], rz[1], 1)
                zamik += len(novo) - len(najdeno)
                nova.append({"z": odstavki[z]["z"], "staro": rz[0], "novo": rz[1], "razlog": raz,
                             "gotovost": got, "vir": "dvobesedne"})
        P.pisi_json(pot, popravki + nova)
        dodanih += len(nova)
    if po_epizodah:
        izpusceni["epizoda brez popravki.json"] = sum(len(s) for e in po_epizodah.values() for s in e.values())
    print(f"dodanih {dodanih} popravkov (vir dvobesedne); izpuščenih {dict(izpusceni)}")


def stran(predpona, vzorec):
    N.MAPA = MAPA
    N.STRAN = (N.STRAN.replace("Neznane besede", "Napake čez dve besedi").replace("/odgovori/_neznane", "/odgovori/_dvobesedne")
               .replace("prepisi-preizkus/neznane/", "prepisi-preizkus/dvobesedne/")
               .replace("({besed} besed) besed, ki jih ni v slovarju.\nPogovorne besede so pustili.",
                        "({besed} parov), kjer je prepis besedo razdelil ali napačno razrezal."))
    splet = os.path.join(P.PREIZKUS, "splet")
    stara = os.path.join(splet, "neznane.html")
    prej = open(stara, encoding="utf-8").read() if os.path.exists(stara) else None
    N.stran(predpona, vzorec)
    os.replace(stara, os.path.join(splet, "dvobesedne.html"))
    if prej is not None:
        with open(stara, "w", encoding="utf-8") as f:
            f.write(prej)
    print("→ /dvobesedne")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pripravi", action="store_true")
    ap.add_argument("--stanje", action="store_true")
    ap.add_argument("--stran", action="store_true")
    ap.add_argument("--uporabi", action="store_true")
    ap.add_argument("--kos", type=int, default=100)
    ap.add_argument("--preizkus", type=int, default=2, help="število preizkusnih kosov")
    ap.add_argument("--predpona", default="00-")
    ap.add_argument("--vzorec", type=int, default=0)
    a = ap.parse_args()
    if a.pripravi:
        pripravi(a.kos, a.preizkus)
    if a.stanje:
        stanje()
    if a.uporabi:
        uporabi()
    if a.stran:
        stran(a.predpona, a.vzorec)


if __name__ == "__main__":
    main()
