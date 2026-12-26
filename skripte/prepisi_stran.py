"""Prepisi na strani: razdelek na strani epizode, datoteke za podcast
aplikacije (VTT) in statično iskalno kazalo po vseh prepisih.

Stran se gradi iz javne kopije viri/prepisi/<oznaka>.json (naredi jo
`prepisi_objavi.py`), če je v nastavitve.json `prepisi_na_strani: true`.
`zgradi_stran.py --prepisi --izhod <mapa>` namesto tega vzame surovi
lokalni izvoz prepisi/ (`prepisi.py --izvozi`), samo za predogled.

Kazalo: prepisi/kazalo/<prvi dve črki>.json, v vsaki datoteki
{beseda: "epizoda:odstavek,odstavek;epizoda:…"}; besede so brez strešic
in z malimi črkami. Brskalnik naloži samo kose za iskane besede.
"""

import json
import os
import re
import shutil
import unicodedata
from html import escape

from prepisi_objavi import zakrij
from skupno import KOREN

PREPISI = os.path.join(KOREN, "prepisi")


def brez_stresic(niz):
    return "".join(z for z in unicodedata.normalize("NFD", niz) if unicodedata.category(z) != "Mn")


def besede(niz):
    return re.findall(r"[a-z0-9]{2,}", brez_stresic(niz).lower())


def cas(s):
    s = int(s)
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def vtt_cas(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def nalozi(oznaka):
    pot = os.path.join(PREPISI, f"{oznaka}.json")
    if not os.path.exists(pot):
        return None
    with open(pot, encoding="utf-8") as f:
        return json.load(f)


def preveri(oznake):
    """Ustavi gradnjo, če prepis manjka ali vsebuje e-naslov oziroma naslov Slacka."""
    manjka = [o for o in oznake if not nalozi(o)]
    if manjka:
        raise SystemExit(f"V {PREPISI} manjka {len(manjka)} prepisov: {' '.join(manjka)}")
    for o in oznake:
        for od in nalozi(o)["odstavki"]:
            if zakrij(od["t"]) != od["t"]:
                raise SystemExit(f"Prepis {o} pri {od['z']} s vsebuje e-naslov ali Slack: poženi prepisi_objavi.py")


def vtt(prepis):
    """WebVTT z oznakami govorcev; podcast aplikacije ga prikažejo ob predvajanju."""
    vrstice = ["WEBVTT", ""] + (["NOTE " + prepis["pravice"], ""] if prepis.get("pravice") else [])
    prej = 0  # po standardu se začetki ne smejo vračati nazaj
    for o in prepis["odstavki"]:
        # Dolge odstavke razdeli na stavke s približnimi časi (sorazmerno z dolžino).
        stavki = [s for s in re.split(r"(?<=[.!?…])\s+", o["t"]) if s]
        skupaj = sum(len(s) for s in stavki) or 1
        t = o["z"]
        for s in stavki:
            konec = t + (o["k"] - o["z"]) * len(s) / skupaj
            prej = max(t, prej)
            vrstice += [f"{vtt_cas(prej)} --> {vtt_cas(max(konec, prej + 0.5))}", f"<v {o['ime']}>{escape(s, quote=False)}", ""]
            t = konec
    return "\n".join(vrstice)


def imenovalnik():
    """Imena iz uvodov epizod (viri/imenovalnik.json). `casi` so sekunde, ko je
    ime izgovorjeno, po vrsti za vsako omembo; brez njih poudarka v prepisu ni."""
    with open(os.path.join(KOREN, "viri", "imenovalnik.json"), encoding="utf-8") as f:
        return json.load(f)


def imenovalnik_js():
    """imenovalnik.js z vpisanimi izrečenimi in neizrečenimi imeni."""
    viri = os.path.join(KOREN, "viri")
    with open(os.path.join(viri, "imenovalnik.js"), encoding="utf-8") as f:
        js = f.read()
    with open(os.path.join(viri, "imena.json"), encoding="utf-8") as f:
        neizrecena = json.load(f)
    izrecena = [[x["ime"], x["spol"], x["epizoda"], x["s"]] for x in imenovalnik()]
    for znak, seznam in (("/*IMENA*/[]", izrecena), ("/*NEIZRECENA*/[]", neizrecena)):
        js = js.replace(znak, json.dumps(seznam, ensure_ascii=False, separators=(",", ":")), 1)
    return js


def z_imenom(odstavki, vnos):
    """HTML besedila odstavkov (po zaporedju), z oznako okoli omemb imena v uvodu.

    Čas pripade prvi še neoznačeni omembi v odstavku, ki ga pokriva (±1,5 s),
    zato omembe iste besede drugje (»Moje ime je Nejc«) ne motijo."""
    casi = list(vnos["casi"]) if vnos else []
    vzorec = re.compile(rf"\b(?:{'|'.join(map(re.escape, vnos.get('oblike', [vnos['ime']])))})\b") if vnos else None
    for o in odstavki:
        def oznaci(m):
            if casi and o["z"] - 1.5 <= casi[0] <= o["k"] + 1.5:
                return f'<span class="ime-dneva" data-t="{casi.pop(0)}">{m.group(0)}</span>'
            return m.group(0)
        t = escape(o["t"])
        yield vzorec.sub(oznaci, t) if casi else t
    if casi:
        raise SystemExit(f"Imenovalnik: {vnos['ime']} v epizodi {vnos['epizoda']}: časa {casi[0]} ni pri nobeni omembi.")


def razdelek(oznaka, netocno=False, poudari_ime=False):
    """HTML razdelek s prepisom za stran epizode (prazen niz, če prepisa ni)."""
    p = nalozi(oznaka)
    if not p:
        return ""
    vrstice, govorci = [], {}
    vnos = next((x for x in imenovalnik() if poudari_ime and x["epizoda"] == oznaka and x.get("casi")), None)
    for o, besedilo in zip(p["odstavki"], z_imenom(p["odstavki"], vnos)):
        # Vsak govorec dobi svojo barvo imena, po vrstnem redu, kot se oglasi.
        g = govorci.setdefault(o["ime"], len(govorci) % 4)
        jezik = ' lang="en"' if o.get("j") == "en" else ""
        dvom = ' dvom" title="Strojni prepis tega dela je manj zanesljiv.' if o.get("p", 1) < 0.6 else ""
        vrstice.append(
            f'<p data-z="{o["z"]}"{jezik} class="g{g}{dvom}">'
            f'<a class="cas" href="?t={int(o["z"])}" data-cas="{int(o["z"])}">{cas(o["z"])}</a>'
            f'<span><b>{escape(o["ime"])}</b> <span class="t">{besedilo}</span></span></p>')
    return f"""<link rel="stylesheet" href="/prepis.css">
<details class="razdelek prepis-ovoj" open>
<summary><span class="gumb oranzen prepis-gumb">Strojni prepis<span class="prepis-puscica" aria-hidden="true"></span></span>
<span class="prepis-opozorilo">Lahko vsebuje napake, za točen citat poslušaj.</span></summary>
<p class="tiho">Klik na čas začne predvajanje na tem mestu. Prepis kot <a href="/prepisi/{escape(oznaka)}.vtt">WebVTT</a>.{(chr(10) + "Pri tej epizodi skoki niso točni: zvok lahko zgreši do 20 sekund, večinoma začne prej.") if netocno else ""}</p>
<div data-prepis>
<div class="prepis-orodja" hidden>
<input type="search" class="prepis-iskanje" placeholder="Išči po prepisu …" aria-label="Išči po prepisu">
<label class="tiho"><input type="checkbox" data-sledi checked> sledi predvajanju</label>
<span class="prepis-stevec tiho"></span>
</div>
<div class="prepis">
{chr(10).join(vrstice)}
</div>
</div>
</details>
<script src="/prepis.js" defer></script>"""


def zgradi(splet, epizode):
    """Kopira prepise (JSON, VTT), zgradi iskalno kazalo in doda iskanje na seznam epizod."""
    cilj = os.path.join(splet, "prepisi")
    os.makedirs(os.path.join(cilj, "kazalo"), exist_ok=True)
    viri = os.path.join(KOREN, "viri")
    shutil.copy(os.path.join(viri, "prepis.js"), splet)
    shutil.copy(os.path.join(viri, "prepis.css"), splet)

    seznam, kazalo = [], {}
    for e in epizode:
        p = nalozi(e["oznaka"])
        if not p:
            continue
        st = len(seznam)
        naslov = (e["stevilka"] + ": " if e["stevilka"] else "") + e["naslov"]
        seznam.append([e["oznaka"], naslov])
        with open(os.path.join(cilj, f"{e['oznaka']}.json"), "w", encoding="utf-8") as f:
            json.dump({"odstavki": [{"z": o["z"], "ime": o["ime"], "t": o["t"]} for o in p["odstavki"]]},
                      f, ensure_ascii=False, separators=(",", ":"))
        with open(os.path.join(cilj, f"{e['oznaka']}.vtt"), "w", encoding="utf-8") as f:
            f.write(vtt(p))
        for i, o in enumerate(p["odstavki"]):
            for b in sorted(set(besede(o["t"]))):  # sorted: ista vsebina da isto datoteko
                kazalo.setdefault(b, {}).setdefault(st, []).append(i)

    kosi = {}
    for b, poj in kazalo.items():
        kosi.setdefault(b[:2], {})[b] = ";".join(f"{e}:{','.join(map(str, o))}" for e, o in poj.items())
    for kljuc, vsebina in kosi.items():
        with open(os.path.join(cilj, "kazalo", f"{kljuc}.json"), "w", encoding="utf-8") as f:
            json.dump(vsebina, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(cilj, "kazalo", "epizode.json"), "w", encoding="utf-8") as f:
        json.dump(seznam, f, ensure_ascii=False, separators=(",", ":"))

    # Seznam epizod: dodaj skripto in slog za iskanje po prepisih.
    pot = os.path.join(splet, "epizode.html")
    with open(pot, encoding="utf-8") as f:
        html = f.read()
    html = html.replace("</head>", '<link rel="stylesheet" href="/prepis.css">\n</head>', 1)
    html = html.replace("</body>", '<script src="/prepis.js" defer></script>\n</body>', 1)
    with open(pot, "w", encoding="utf-8") as f:
        f.write(html)
    return len(seznam), len(kazalo), len(kosi)
