#!/usr/bin/env python3
"""Ponavljajoče se napake med epizodami (»slovar«).

Podagent je pri popravkih (prepisi_popravki.py) popravil samo svojo epizodo.
Iste napačne oblike (npr. »za ston« → »zastonj«) pa so ostale v drugih
epizodah. Ta skripta:

  --pripravi   zbere preslikave staro → novo, ki se pojavijo v vsaj 2
               epizodah, poišče vse preostale pojavitve stare oblike v
               končnih prepisih (prepisi/*.json, cela beseda, ne glede na
               velike črke) in jih razdeli na kose za podagente:
               prepisi-preizkus/slovar/vhod-NN.json
  (podagenti)  po skripte/slovar_navodila.md zapišejo
               prepisi-preizkus/slovar/odgovor-NN.json
  --uporabi    potrjene zamenjave doda na konec delo/<oznaka>/popravki.json
               (z »vir«: »slovar«), tako da jih izvoz uporabi kot ostale.
               Prej dodane slovarske popravke najprej odstrani (ponovljivo).
               Niz »staro« se razširi s sosednjimi besedami, dokler ni v
               odstavku enoličen (izvoz zamenja prvo pojavitev podniza).

  --krog 2     (26. 12.) isto po drugem branju: preslikave so samo iz
               prepisi-preizkus/branje/odgovor/, mapa slovar2/, vir "slovar2"
               (uporabi se zadnji, za "branje"). Prave besede, ki jih je drugo
               branje popravilo redko (manj kot 10 % pojavitev), izpusti.

Nato prepisi.py --izvozi in prepisi_popravki.py --preveri (glej CLAUDE.md).
"""

import argparse
import glob
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prepisi as P  # noqa: E402

MAPA = os.path.join(P.PREIZKUS, "slovar")
VIR = "slovar"
KOS = 180


def preslikave():
    """{(staro malo, novo): {epizode}} za preslikave v vsaj 2 epizodah."""
    par = defaultdict(set)
    for f in glob.glob(os.path.join(P.DELO, "*", "popravki.json")):
        o = f.split(os.sep)[-2]
        for p in P.beri_json(f):
            if p.get("vir") == "slovar":
                continue
            s, n = p["staro"].strip(), p["novo"].strip()
            if 1 <= len(s.split()) <= 3 and s.lower() != n.lower() and len(s) >= 3:
                par[(s.lower(), n)].add(o)
    return {k: v for k, v in par.items() if len(v) >= 2}


def preslikave_branja():
    """{staro malo: [(novo, [epizode])]} iz drugega branja, v vsaj 2 epizodah."""
    par = defaultdict(set)
    for f in glob.glob(os.path.join(P.PREIZKUS, "branje", "odgovor", "*.json")):
        o = os.path.basename(f)[:-5]
        for p in P.beri_json(f):
            s, n = (p[k].strip(" ,.?!…:;") for k in ("staro", "novo"))
            if 1 <= len(re.findall(r"\w+", s)) <= 3 and len(s) >= 4 and s.lower() != n.lower() and n:
                par[(s.lower(), n[0].lower() + n[1:] if s[0].isupper() and n[1:2].islower() else n)].add(o)
    po = defaultdict(list)
    for (s, n), eps in par.items():
        if len(eps) >= 2:
            po[s].append((n, sorted(eps)))
    return po


def pojavitve(po_staro):
    """Vse pojavitve starih oblik v prepisih: (oznaka, odstavek, začetek, konec, oblika)."""
    for f in sorted(glob.glob(os.path.join(P.KOREN, "prepisi", "*.json"))):
        o = os.path.basename(f)[:-5]
        if o.startswith("cryptoparty"):
            continue
        for od in P.beri_json(f)["odstavki"]:
            t = od["t"]
            w = [m.span() for m in re.finditer(r"\w+", t)]
            i = 0
            while i < len(w):
                for k in (3, 2, 1):  # najdaljša oblika ima prednost, brez prekrivanj
                    if i + k <= len(w):
                        a, b = w[i][0], w[i + k - 1][1]
                        if t[a:b].lower() in po_staro and not any(t[a:b] == n for n, _ in po_staro[t[a:b].lower()]):
                            yield o, od, a, b, t[a:b].lower()
                            i += k - 1
                            break
                i += 1


def pripravi2():
    from collections import Counter
    from prepisi_neznane import neznane_hunspell
    po_staro = preslikave_branja()
    vse = list(pojavitve(po_staro))
    st = Counter(x[4] for x in vse)
    slabe = neznane_hunspell({b for s in st for b in re.findall(r"\w+", s)})
    slabe = {b.lower() for b in slabe}
    izpusti = set()
    for s, n in st.items():
        popravljenih = sum(len(e) for _, e in po_staro[s])
        if not any(b in slabe for b in re.findall(r"\w+", s)) and popravljenih < 0.1 * (popravljenih + n):
            izpusti.add(s)
    print("izpuščene prave besede:", len(izpusti), sum(st[s] for s in izpusti),
          [(s, st[s]) for s in sorted(izpusti, key=lambda x: -st[x])[:15]])
    datumi, mesta = {}, []
    for o, od, a0, b0, s in vse:
        if s in izpusti:
            continue
        t = od["t"]
        datumi.setdefault(o, P.podatki_epizode(o)["datum_iso"])
        a, b = max(0, a0 - 160), min(len(t), b0 + 160)
        mesta.append({"id": len(mesta), "oznaka": o, "datum": datumi[o], "z": od["z"],
                      "najdeno": t[a0:b0], "zacetek": a0,
                      "predlogi": [{"novo": n, "v_epizodah": eps[:4]} for n, eps in po_staro[s]],
                      "sobesedilo": ("…" if a else "") + t[a:a0] + "⟦" + t[a0:b0] + "⟧" + t[b0:b]
                                    + ("…" if b < len(t) else "")})
    mesta.sort(key=lambda x: (x["najdeno"].lower(), x["oznaka"], x["z"]))
    os.makedirs(MAPA, exist_ok=True)
    if glob.glob(os.path.join(MAPA, "odgovor-*.json")):
        sys.exit(f"{MAPA} že ima odgovore; vhoda ne prepišem")
    kosi = [mesta[i:i + KOS] for i in range(0, len(mesta), KOS)]
    for i, k in enumerate(kosi, 1):
        P.pisi_json(os.path.join(MAPA, f"vhod-{i:02d}.json"), k)
    print(f"{len(set(st) - izpusti)} oblik, {len(mesta)} pojavitev, {len(kosi)} kosov v {MAPA}")


def pripravi():
    pre = preslikave()
    # Ista stara oblika ima lahko več predlogov (npr. različen sklon): zberi jih.
    po_staro = defaultdict(list)
    for (s, n), eps in pre.items():
        po_staro[s].append((n, sorted(eps)))
    mesta = []
    for f in sorted(glob.glob(os.path.join(P.KOREN, "prepisi", "*.json"))):
        o = os.path.basename(f)[:-5]
        if o.startswith("cryptoparty"):
            continue
        e = P.podatki_epizode(o)
        for od in P.beri_json(f)["odstavki"]:
            t = od["t"]
            for s, predlogi in po_staro.items():
                for m in re.finditer(r"(?<!\w)" + re.escape(s) + r"(?!\w)", t, re.I):
                    if any(m.group(0) == n for n, _ in predlogi):
                        continue
                    a, b = max(0, m.start() - 160), min(len(t), m.end() + 160)
                    mesta.append({
                        "id": len(mesta), "oznaka": o, "datum": e["datum_iso"], "z": od["z"],
                        "najdeno": m.group(0), "zacetek": m.start(),
                        "predlogi": [{"novo": n, "v_epizodah": eps[:6]} for n, eps in predlogi],
                        "sobesedilo": ("…" if a else "") + t[a:m.start()] + "⟦" + m.group(0) + "⟧"
                                      + t[m.end():b] + ("…" if b < len(t) else ""),
                    })
    # Kosi po stari obliki, da podagent vidi vse pojavitve iste napake skupaj.
    mesta.sort(key=lambda x: (x["najdeno"].lower(), x["oznaka"], x["z"]))
    os.makedirs(MAPA, exist_ok=True)
    for f in glob.glob(os.path.join(MAPA, "vhod-*.json")):
        os.remove(f)
    kosi = [mesta[i:i + KOS] for i in range(0, len(mesta), KOS)]
    for i, k in enumerate(kosi, 1):
        P.pisi_json(os.path.join(MAPA, f"vhod-{i:02d}.json"), k)
    print(f"{len(pre)} preslikav, {len(mesta)} pojavitev, {len(kosi)} kosov v {MAPA}")


def razsiri(t, zacetek, najdeno, novo):
    """Razširi (najdeno → novo) s sosednjimi besedami, dokler je podniz v t enoličen."""
    a, b = zacetek, zacetek + len(najdeno)
    while t.count(t[a:b]) > 1:
        levo = re.search(r"\S+\s*$", t[:a])
        desno = re.match(r"\s*\S+", t[b:])
        if desno:
            b += desno.end()
        elif levo:
            a = levo.start()
        else:
            return None
    return t[a:b], t[a:zacetek] + novo + t[zacetek + len(najdeno):b]


def uporabi():
    odgovori = {}
    for f in sorted(glob.glob(os.path.join(MAPA, "odgovor-*.json"))):
        for k, v in P.beri_json(f).items():
            odgovori[int(k)] = v
    mesta = [m for f in sorted(glob.glob(os.path.join(MAPA, "vhod-*.json"))) for m in P.beri_json(f)]
    manjka = [m["id"] for m in mesta if m["id"] not in odgovori]
    if manjka:
        print(f"Brez odgovora: {len(manjka)} mest (npr. {manjka[:5]})")
    potrjena = defaultdict(list)
    for m in mesta:
        r = odgovori.get(m["id"])
        if r and r.get("ok") and r.get("novo") and r["novo"] != m["najdeno"]:
            potrjena[m["oznaka"]].append((m, r))
    dodanih = zavrnjenih = 0
    for o in sorted({m["oznaka"] for m in mesta}):
        pot = os.path.join(P.DELO, o, "popravki.json")
        popravki = [p for p in (P.beri_json(pot) if os.path.exists(pot) else []) if p.get("vir") != VIR]
        besedila = {od["z"]: od["t"] for od in P.beri_json(os.path.join(P.KOREN, "prepisi", f"{o}.json"))["odstavki"]}
        # Od zadaj naprej znotraj odstavka, da se odmiki prejšnjih ne premaknejo …
        nova = []
        for z in sorted({m["z"] for m, _ in potrjena[o]}):
            t = besedila[z]
            v_odstavku = sorted((x for x in potrjena[o] if x[0]["z"] == z), key=lambda x: x[0]["zacetek"])
            # … a izvoz jih uporabi po vrsti, zato simuliramo po vrsti od spredaj.
            zamik = 0
            for m, r in v_odstavku:
                zac = m["zacetek"] + zamik
                if t[zac:zac + len(m["najdeno"])] != m["najdeno"]:
                    zavrnjenih += 1
                    continue
                rz = razsiri(t, zac, m["najdeno"], r["novo"])
                if not rz:
                    zavrnjenih += 1
                    continue
                staro, novo = rz
                t = t.replace(staro, novo, 1)
                zamik += len(r["novo"]) - len(m["najdeno"])
                nova.append({"z": z, "staro": staro, "novo": novo, "razlog": r.get("razlog", "ponavljajoča se napaka"),
                             "gotovost": r.get("gotovost", "visoka"), "vir": VIR})
        P.pisi_json(pot, popravki + nova)
        dodanih += len(nova)
    print(f"dodanih {dodanih} slovarskih popravkov, preskočenih {zavrnjenih}")


def main():
    global MAPA, VIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--pripravi", action="store_true")
    ap.add_argument("--uporabi", action="store_true")
    ap.add_argument("--krog", type=int, choices=(1, 2), default=1)
    a = ap.parse_args()
    if a.krog == 2:
        MAPA, VIR = os.path.join(P.PREIZKUS, "slovar2"), "slovar2"
    if a.pripravi:
        (pripravi2 if a.krog == 2 else pripravi)()
    if a.uporabi:
        uporabi()


if __name__ == "__main__":
    main()
