#!/usr/bin/env python3
"""Pripravi javno kopijo prepisov: prepisi/ (surovi izvoz) → viri/prepisi/.

prepisi/ je lokalni izvoz (`prepisi.py --izvozi`) in ne gre v git. Javna
kopija v viri/prepisi/ gre v git in iz nje se gradi stran. Razlika:
  - epizod iz `izpusti_na_strani` ni,
  - izgovorjeni e-naslovi in naslovi Slacka so zamenjani z »(e-naslov)« in
    »(Slack)«,
  - vsak odstavek je v svoji vrstici, da git ob popravkih shrani malo.

Uporaba:  python3 skripte/prepisi_objavi.py [mapa z izvozom]
Izpiše vsako zamenjavo in sumljiva mesta, ki jih je treba pogledati ročno.
"""

import json
import os
import re
import sys

from skupno import KOREN, epizode

JAVNI = os.path.join(KOREN, "viri", "prepisi")

_KONCNICA = r"(?:si|com|net|org|eu|io|me|fm|co|info)"
_PIKA = r"(?:\s*\.\s*|\s+(?:pika|dot)\s+)"
_DEL = r"[\w-]+"
E_NASLOV = re.compile(
    rf"\b{_DEL}(?:(?:\.|\s+(?:pika|dot)\s+){_DEL})*"
    rf"(?:\s*@\s*|\s+(?:afna|na\s+afni)\s+|\s+at\s+(?=[\w-]+(?:\.|\s+pika\s+|\s+dot\s+){_KONCNICA}\b))"
    rf"{_DEL}(?:{_PIKA}{_DEL})*?{_PIKA}{_KONCNICA}\b", re.I)
SLACK = re.compile(
    rf"\b(?:https?://)?(?:{_DEL}{_PIKA}slack{_PIKA}com|slack{_PIKA}bitni\s*pogovori{_PIKA}si|"
    rf"bitni\s*pogovori{_PIKA}si\s*(?:/|poševnica)\s*slack)\b(?:/\S*\w)?", re.I)
SUMLJIVO = re.compile(r"@|\bafn[aeio]\b|slack\W{0,3}(?:com|pika|dot)\b|gmail|(?:pika|\.)\s*slack\b", re.I)


def zakrij(besedilo):
    """Besedilo brez e-naslovov in naslovov Slacka (ponovna uporaba nič ne spremeni)."""
    return SLACK.sub("(Slack)", E_NASLOV.sub("(e-naslov)", besedilo))


def main():
    vir = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(KOREN, "prepisi")
    with open(os.path.join(KOREN, "nastavitve.json"), encoding="utf-8") as f:
        izpusti = json.load(f).get("izpusti_na_strani", [])
    oznake = [e["oznaka"] for e in epizode() if e["oznaka"] not in izpusti]
    manjka = [o for o in oznake if not os.path.exists(os.path.join(vir, f"{o}.json"))]
    if manjka:
        raise SystemExit(f"V {vir} manjka {len(manjka)} prepisov: {' '.join(manjka)}")
    os.makedirs(JAVNI, exist_ok=True)
    zamenjav = 0
    for o in oznake:
        with open(os.path.join(vir, f"{o}.json"), encoding="utf-8") as f:
            p = json.load(f)
        for od in p["odstavki"]:
            for vzorec in (E_NASLOV, SLACK):
                for m in vzorec.finditer(od["t"]):
                    print(f"zakrito  {o} {od['z']}: {m.group(0)}")
                    zamenjav += 1
            od["t"] = zakrij(od["t"])
            for m in SUMLJIVO.finditer(od["t"]):
                print(f"POGLEJ   {o} {od['z']}: …{od['t'][max(0, m.start() - 60):m.end() + 40]}…")
        glava = {k: v for k, v in p.items() if k != "odstavki"}
        vrstice = ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in p["odstavki"])
        with open(os.path.join(JAVNI, f"{o}.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(glava, ensure_ascii=False)[:-1] + ', "odstavki": [\n' + vrstice + "\n]}\n")
    print(f"{JAVNI}: {len(oznake)} epizod, {zamenjav} zamenjav")


if __name__ == "__main__":
    main()
