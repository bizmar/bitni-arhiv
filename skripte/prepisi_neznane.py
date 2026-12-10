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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seznam", action="store_true")
    a = ap.parse_args()
    if a.seznam:
        seznam()


if __name__ == "__main__":
    main()
