#!/bin/sh
# Uporabi odgovore podagentov o neznanih besedah (prepisi_neznane.py) in napakah
# čez dve besedi (prepisi_dvobesedne.py) ter predloge drugega branja
# (prepisi_branje.py) v prepisih: preveri odgovore, odstrani
# stare popravke z virom "neznane", "dvobesedne", "branje" in "slovar2", izvozi, doda neznane, izvozi,
# doda dvobesedne, izvozi, doda branje, izvozi, doda slovar2 (ponavljajoče se napake), znova izvozi, zgradi predogled, vrne strani govorcev, zgradi strani za pregled
# in preveri, da so uporabljeni vsi popravki. Ustavi se ob prvi napaki.
#   sh skripte/neznane_uporabi.sh
set -e
cd "$(dirname "$0")/.."
PY="$HOME/.cache/bitni-prepisi/.venv/bin/python"
S=prepisi-preizkus/splet

$PY - <<'E'
import glob, json, os
D = "prepisi-preizkus/neznane/"
slabi = [f for f in sorted(glob.glob(D + "odgovor-*.json"))
         if {x["beseda"] for x in json.load(open(f.replace("odgovor", "vhod")))} != set(json.load(open(f)))]
assert not slabi, f"nepopolni odgovori: {slabi}"
n = 0
for p in glob.glob("prepisi-preizkus/delo/*/popravki.json"):
    s = json.load(open(p))
    t = [x for x in s if x.get("vir") not in ("neznane", "dvobesedne", "branje", "slovar2")]
    n += len(s) - len(t)
    with open(p + ".tmp", "w") as f:
        json.dump(t, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)
print("odgovori popolni; odstranjenih", n)
E
$PY skripte/prepisi.py --izvozi 2>&1 | tail -1
$PY skripte/prepisi_neznane.py --uporabi | tail -2
$PY skripte/prepisi.py --izvozi 2>&1 | tail -1
$PY skripte/prepisi_dvobesedne.py --uporabi
$PY skripte/prepisi.py --izvozi 2>&1 | tail -1
$PY skripte/prepisi_branje.py --uporabi
$PY skripte/prepisi.py --izvozi 2>&1 | tail -1
$PY skripte/prepisi_slovar.py --krog 2 --uporabi
$PY skripte/prepisi.py --izvozi 2>&1 | tail -1
$PY skripte/prepisi_objavi.py | tail -1
mkdir -p prepisi-preizkus/govorci-strani
cp $S/govorci*.html prepisi-preizkus/govorci-strani/
$PY skripte/zgradi_stran.py --prepisi --izhod $S 2>&1 | tail -1
cp -n prepisi-preizkus/govorci-strani/*.html $S/ || true

(ls prepisi-preizkus/delo/*/popravki.json | xargs -n1 dirname | xargs -n1 basename \
  | xargs $PY skripte/prepisi_popravki.py --preveri >/dev/null 2>&1) &
$PY skripte/prepisi_neznane.py --zavrnjene | tail -1 &
$PY skripte/prepisi_neznane.py --stran 1- --vzorec 150 | tail -1
mv $S/neznane.html $S/neznane-enkratne.html
$PY skripte/prepisi_neznane.py --stran '' --vzorec 200 | tail -1
$PY skripte/prepisi_dvobesedne.py --stran --predpona '' --vzorec 200 | tail -1
$PY skripte/prepisi_branje.py --stran --vzorec 200 | tail -1
wait
echo "epizod z neuporabljenih 0: $(grep -o 'neuporabljenih 0' prepisi-preizkus/popravki-porocilo.md | wc -l) (mora biti 213)"
grep -o "Uporabljenih popravkov skupaj: [0-9]*" prepisi-preizkus/popravki-porocilo.md
