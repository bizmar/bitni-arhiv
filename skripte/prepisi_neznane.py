#!/usr/bin/env python3
"""Neznane besede v prepisih (kandidati za napake prepoznave).

Besede, ki jih ni v nobenem slovarju (slovenski, angleški US in GB, hunspell),
niso pravilni zapisi iz dosedanjih popravkov in jih ni v opombah epizod, so
kandidati za napake (npr. »vzdelkom«). Večina pa je pogovornih besed
(»ful«, »tle«, »zihar«); te so pogoste in v veliko epizodah.

  --seznam   prešteje neznane besede po vseh končnih prepisih (prepisi/*.json,
             brez cryptoparty) in zapiše prepisi-preizkus/neznane/seznam.json
             (beseda, oblike, pojavitve, število epizod), urejeno po številu
             epizod.
  --pripravi besede v --od–--do epizodah (privzeto 2–19) z vsemi
             pojavitvami razdeli na kose za podagente
             (prepisi-preizkus/neznane/vhod-NN.json; z --vzorec N preizkusni
             vhod-00-NN.json). Podagenti po skripte/neznane_navodila.md
             zapišejo odgovor-<isto ime>.json.

Slovarji (niso v gitu): ~/.cache/bitni-prepisi/slovarji/ (sl_SI iz
~/Library/Spelling oz. LibreOffice, en_US in en_GB iz LibreOffice
dictionaries). Potreben je `brew install hunspell`.
"""

import argparse
import glob
import html
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prepisi as P  # noqa: E402

MAPA = os.path.join(P.PREIZKUS, "neznane")
SLOVARJI = os.path.join(P.PREDPOMNILNIK, "slovarji")
BESEDA = re.compile(r"[^\W\d_]{2,}")


def besede(t):
    return BESEDA.findall(t)


def neznane_hunspell(vse):
    """Podmnožica besed, ki jih hunspell ne pozna v nobenem slovarju."""
    d = ",".join(os.path.join(SLOVARJI, s) for s in ("sl_SI", "en_US", "en_GB"))
    r = subprocess.run(["hunspell", "-i", "utf-8", "-d", d, "-l"], input="\n".join(sorted(vse)),
                       capture_output=True, text=True, check=True)
    return set(r.stdout.split())


def znane_iz_arhiva():
    """Pravilni zapisi iz popravkov in opomb epizod (male črke)."""
    import zgradi_stran
    znane = set()
    for f in glob.glob(os.path.join(P.DELO, "*", "popravki*.json")):
        if f.endswith("negotovo.json"):
            continue
        for p in P.beri_json(f):
            if isinstance(p, dict) and p.get("novo"):
                znane.update(b.lower() for b in besede(p["novo"]))
    for e in zgradi_stran.preberi_epizode():
        besedilo = " ".join(str(e.get(k) or "") for k in ("naslov", "podnaslov", "opombe", "osebe"))
        znane.update(b.lower() for b in besede(html.unescape(re.sub(r"<[^>]+>", " ", besedilo))))
    return znane


def seznam():
    po_epizodah = {}
    for f in sorted(glob.glob(os.path.join(P.KOREN, "prepisi", "*.json"))):
        o = os.path.basename(f)[:-5]
        if o.startswith("cryptoparty"):
            continue
        po_epizodah[o] = Counter(b for od in P.beri_json(f)["odstavki"] for b in besede(od["t"]))
    vse = set().union(*po_epizodah.values())
    neznane = neznane_hunspell(vse)
    znane = znane_iz_arhiva()
    zbirka = defaultdict(lambda: {"oblike": Counter(), "epizode": set()})
    for o, c in po_epizodah.items():
        for b, n in c.items():
            if b in neznane and b.lower() not in znane:
                z = zbirka[b.lower()]
                z["oblike"][b] += n
                z["epizode"].add(o)
    izhod = sorted(({"beseda": k, "pojavitev": sum(v["oblike"].values()), "epizod": len(v["epizode"]),
                     "oblike": dict(v["oblike"].most_common()), "epizode": sorted(v["epizode"])[:10]}
                    for k, v in zbirka.items()), key=lambda x: (-x["epizod"], -x["pojavitev"], x["beseda"]))
    os.makedirs(MAPA, exist_ok=True)
    P.pisi_json(os.path.join(MAPA, "seznam.json"), izhod)
    vseh_pojavitev = sum(sum(c.values()) for c in po_epizodah.values())
    print(f"{len(po_epizodah)} epizod, {vseh_pojavitev} besed, {len(vse)} različnih oblik")
    print(f"neznanih (po izločitvi znanih iz arhiva): {len(izhod)} besed, "
          f"{sum(x['pojavitev'] for x in izhod)} pojavitev")
    for od, do in ((1, 1), (2, 4), (5, 19), (20, 10**6)):
        izb = [x for x in izhod if od <= x["epizod"] <= do]
        print(f"  v {od}–{do if do < 10**6 else '…'} epizodah: {len(izb)} besed, "
              f"{sum(x['pojavitev'] for x in izb)} pojavitev")


def pripravi(od, do, vzorec, kos):
    """Vhod za podagente: besede iz seznama v od–do epizodah z vsemi pojavitvami.

    Z --vzorec N naključnih N besed (vhod-00-*.json, preizkus); sicer vse,
    razen besed, ki že imajo odgovor."""
    import random
    seznam_ = [x for x in P.beri_json(os.path.join(MAPA, "seznam.json")) if od <= x["epizod"] <= do]
    ze = set()
    for f in glob.glob(os.path.join(MAPA, "odgovor-*.json")):
        ze.update(P.beri_json(f).keys())
    if vzorec:
        random.seed(7)
        izbor = random.sample(seznam_, vzorec)
        predpona = "vhod-00-"
    else:
        izbor = [x for x in seznam_ if x["beseda"] not in ze]
        predpona = "vhod-"
    oblike = {o: x["beseda"] for x in izbor for o in x["oblike"]}
    vzorec_re = re.compile(r"(?<!\w)(" + "|".join(re.escape(o) for o in sorted(oblike, key=len, reverse=True)) + r")(?!\w)")
    mesta = defaultdict(list)
    for f in sorted(glob.glob(os.path.join(P.KOREN, "prepisi", "*.json"))):
        o = os.path.basename(f)[:-5]
        if o.startswith("cryptoparty"):
            continue
        datum = None
        for od_ in P.beri_json(f)["odstavki"]:
            t = od_["t"]
            for m in vzorec_re.finditer(t):
                if datum is None:
                    datum = P.podatki_epizode(o)["datum_iso"]
                a, b = max(0, m.start() - 110), min(len(t), m.end() + 110)
                mesta[oblike[m.group(0)]].append({
                    "id": f"{o}@{od_['z']}@{m.start()}", "datum": datum, "najdeno": m.group(0),
                    "sobesedilo": ("…" if a else "") + t[a:m.start()] + "⟦" + m.group(0) + "⟧"
                                  + t[m.end():b] + ("…" if b < len(t) else "")})
    vhod = [{"beseda": x["beseda"], "epizod": x["epizod"], "mesta": mesta[x["beseda"]]}
            for x in sorted(izbor, key=lambda x: x["beseda"])]
    for f in glob.glob(os.path.join(MAPA, predpona + "*.json")):
        os.remove(f)
    kosi = [vhod[i:i + kos] for i in range(0, len(vhod), kos)]
    for i, k in enumerate(kosi, 1):
        P.pisi_json(os.path.join(MAPA, f"{predpona}{i:02d}.json"), k)
    print(f"{len(vhod)} besed, {sum(len(x['mesta']) for x in vhod)} mest, {len(kosi)} kosov ({predpona}NN.json)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seznam", action="store_true")
    ap.add_argument("--pripravi", action="store_true")
    ap.add_argument("--od", type=int, default=2)
    ap.add_argument("--do", type=int, default=19)
    ap.add_argument("--vzorec", type=int, default=0)
    ap.add_argument("--kos", type=int, default=100)
    a = ap.parse_args()
    if a.seznam:
        seznam()
    if a.pripravi:
        pripravi(a.od, a.do, a.vzorec, a.kos)


if __name__ == "__main__":
    main()
