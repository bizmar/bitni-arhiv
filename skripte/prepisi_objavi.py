#!/usr/bin/env python3
"""Pripravi javno kopijo prepisov: prepisi/ (surovi izvoz) → viri/prepisi/.

prepisi/ je lokalni izvoz (`prepisi.py --izvozi`) in ne gre v git. Javna
kopija v viri/prepisi/ gre v git in iz nje se gradi stran. Razlika:
  - epizod iz `izpusti_na_strani` ni,
  - izgovorjeni osebni e-naslovi in naslovi Slacka so zamenjani z
    »(e-naslov)« in »(Slack)«; naslov podcasta ostane (lastnik, 26. 12. 2026),
  - odstavki, popravljeni ročno po posnetku (viri/prepisi-rocno.json),
  - vsaka datoteka nosi izjavo o pravicah (ni za učenje modelov),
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
ROCNO = os.path.join(KOREN, "viri", "prepisi-rocno.json")

PRAVICE = ("CC BY-NC-SA 4.0. Uporaba posnetkov in prepisov za učenje modelov umetne inteligence, "
           "sinteze govora ali posnemanje glasov ni dovoljena brez pisnega soglasja govorcev. "
           "Pravice do besedilnega in podatkovnega rudarjenja so pridržane. / "
           "Not for AI training; text and data mining rights reserved.")

_KONCNICA = r"(?:si|com|net|org|eu|io|me|fm|co|info)"
_PIKA = r"(?:\s*\.\s*|\s+(?:pika|dot)\s+)"
_DEL = r"[\w-]+"
E_NASLOV = re.compile(
    rf"\b{_DEL}(?:(?:\.|\s+(?:pika|dot)\s+){_DEL})*"
    rf"(?:\s*@\s*|\s+(?:afna|na\s+afni)\s+|\s+at\s+(?=[\w-]+(?:\.|\s+pika\s+|\s+dot\s+){_KONCNICA}\b))"
    rf"{_DEL}(?:{_PIKA}{_DEL})*?{_PIKA}{_KONCNICA}\b", re.I)
# Oblike, ki jih zapiše Whisper: »ime afna Gmail«, »imeafna.gmail.com«, »info.afna.domena.si«.
E_NASLOV_2 = re.compile(
    r"[\w.]+[\s,.]*(?:@|\bafna\b)[\s,.]*gmail(?:\.com)?\b|[\w.]+\.gmail\.com|[\w.]+\.afna\.\w+\.\w{2,3}\b", re.I)
SLACK = re.compile(
    rf"\b(?:https?://)?(?:{_DEL}{_PIKA}slack{_PIKA}com|slack{_PIKA}bitni\s*pogovori{_PIKA}si|"
    rf"bitni\s*pogovori{_PIKA}si\s*(?:/|poševnica)\s*slack)\b(?:/\S*\w)?", re.I)
SUMLJIVO = re.compile(r"@|\bafn[aeio]\b|slack\W{0,3}(?:com|pika|dot)\b|gmail|(?:pika|\.)\s*slack\b", re.I)


def zakrij(besedilo):
    """Besedilo brez osebnih e-naslovov in naslovov Slacka (ponovna uporaba nič ne spremeni)."""
    for vzorec in (E_NASLOV, E_NASLOV_2):
        # Naslov podcasta sme ostati.
        besedilo = vzorec.sub(lambda m: m.group(0) if "pogovori" in m.group(0).lower() else "(e-naslov)", besedilo)
    return SLACK.sub("(Slack)", besedilo)


def rocno_popravljeni(oznaka, odstavki, popravki):
    """Odstavke s časi iz »zamenja« nadomesti z ročno popravljenimi."""
    for blok in popravki:
        manjka = set(blok["zamenja"]) - {o["z"] for o in odstavki}
        if manjka:
            raise SystemExit(f"{ROCNO}: v epizodi {oznaka} ni odstavkov {sorted(manjka)}; izvoz se je spremenil")
        odstavki = [o for o in odstavki if o["z"] not in blok["zamenja"]]
        for nov in blok["odstavki"]:
            # Brez razvrščanja celote: ponekod se odstavka prekrivata in je vrstni red namenoma drugačen.
            mesto = next((i for i, o in enumerate(odstavki) if o["z"] > nov["z"]), len(odstavki))
            odstavki.insert(mesto, dict(nov))
    return odstavki


def main():
    vir = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(KOREN, "prepisi")
    with open(os.path.join(KOREN, "nastavitve.json"), encoding="utf-8") as f:
        izpusti = json.load(f).get("izpusti_na_strani", [])
    oznake = [e["oznaka"] for e in epizode() if e["oznaka"] not in izpusti]
    manjka = [o for o in oznake if not os.path.exists(os.path.join(vir, f"{o}.json"))]
    if manjka:
        raise SystemExit(f"V {vir} manjka {len(manjka)} prepisov: {' '.join(manjka)}")
    os.makedirs(JAVNI, exist_ok=True)
    with open(ROCNO, encoding="utf-8") as f:
        rocno = json.load(f)
    zamenjav = 0
    for o in oznake:
        with open(os.path.join(vir, f"{o}.json"), encoding="utf-8") as f:
            p = json.load(f)
        p["odstavki"] = rocno_popravljeni(o, p["odstavki"], rocno.get(o, []))
        for od in p["odstavki"]:
            od.pop("izb", None)
            zakrito = zakrij(od["t"])
            if zakrito != od["t"]:
                i = zakrito.find("(e-naslov)" if "(e-naslov)" in zakrito else "(Slack)")
                print(f"zakrito  {o} {od['z']}: …{zakrito[max(0, i - 50):i + 30]}…")
                zamenjav += 1
            od["t"] = zakrito
            for m in SUMLJIVO.finditer(od["t"]):
                print(f"POGLEJ   {o} {od['z']}: …{od['t'][max(0, m.start() - 60):m.end() + 40]}…")
        glava = {"oznaka": o, "pravice": PRAVICE, "opomba": "Strojni prepis, lahko vsebuje napake.",
                 **{k: v for k, v in p.items() if k not in ("odstavki", "oznaka")}}
        vrstice = ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in p["odstavki"])
        with open(os.path.join(JAVNI, f"{o}.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(glava, ensure_ascii=False)[:-1] + ', "odstavki": [\n' + vrstice + "\n]}\n")
    print(f"{JAVNI}: {len(oznake)} epizod, zakritih odstavkov {zamenjav}")


if __name__ == "__main__":
    main()
