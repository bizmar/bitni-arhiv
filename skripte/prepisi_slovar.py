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
        popravki = [p for p in (P.beri_json(pot) if os.path.exists(pot) else []) if p.get("vir") != "slovar"]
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
                             "gotovost": r.get("gotovost", "visoka"), "vir": "slovar"})
        P.pisi_json(pot, popravki + nova)
        dodanih += len(nova)
    print(f"dodanih {dodanih} slovarskih popravkov, preskočenih {zavrnjenih}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pripravi", action="store_true")
    ap.add_argument("--uporabi", action="store_true")
    a = ap.parse_args()
    if a.pripravi:
        pripravi()
    if a.uporabi:
        uporabi()


if __name__ == "__main__":
    main()
