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
  --stran    stran za lastnikov pregled predlogov (/neznane v predogledu,
             prepisi-preizkus/splet/neznane.html; odločitve shrani
             predogled.py v prepisi-preizkus/neznane/lastnik.json).
  --uporabi  potrjene zamenjave doda na konec delo/<oznaka>/popravki.json
             (»vir«: »neznane«; prej dodane najprej odstrani). Upošteva
             lastnik.json (po mestih) in rocno.json (po besedah:
             {"beseda": {"novo": "…"}} ali {"beseda": {"ne": true}};
             fraze čez več besed: "_fraze": [["z medboljših", "izmed najboljših"]]).
             Srednje gotove zamenjave, ki besedo le odrežejo (»fulni« →
             »ful«), izpusti. Ker se išče po končnih prepisih, mora teči
             po prepisi_slovar.py --uporabi (ob ponovnem slovarju znova).
             Mesta so odmiki v prepisih BREZ teh popravkov: za ponovni zagon
             (npr. po lastnikovem pregledu) najprej odstrani »vir«: »neznane«
             iz popravki.json, izvozi, nato --uporabi in znova izvozi.
  --zavrnjene stran /neznane-zavrnjene: moje zavrnitve predlogov (rocno.json)
             z gumbom »podagent ima prav« (lastnik-zavrnjene.json).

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


def pripravi(od, do, vzorec, kos, ime="00"):
    """Vhod za podagente: besede iz seznama v od–do epizodah z vsemi pojavitvami.

    Z --vzorec N naključnih N besed (vhod-<ime>-*.json, preizkus; --ime,
    privzeto 00); sicer vse (z --ime v vhod-<ime>-NNN.json),
    razen besed, ki že imajo odgovor."""
    import random
    seznam_ = [x for x in P.beri_json(os.path.join(MAPA, "seznam.json")) if od <= x["epizod"] <= do]
    ze = set()
    for f in glob.glob(os.path.join(MAPA, "odgovor-*.json")):
        ze.update(P.beri_json(f).keys())
    if vzorec:
        random.seed(7)
        izbor = random.sample(seznam_, vzorec)
        predpona = f"vhod-{ime}-"
    else:
        izbor = [x for x in seznam_ if x["beseda"] not in ze]
        predpona = "vhod-" if ime == "00" else f"vhod-{ime}-"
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
        if predpona != "vhod-" or re.fullmatch(r"vhod-\d+\.json", os.path.basename(f)):
            os.remove(f)
    kosi = [vhod[i:i + kos] for i in range(0, len(vhod), kos)]
    for i, k in enumerate(kosi, 1):
        P.pisi_json(os.path.join(MAPA, f"{predpona}{i:03d}.json" if len(kosi) > 99 else f"{predpona}{i:02d}.json"), k)
    print(f"{len(vhod)} besed, {sum(len(x['mesta']) for x in vhod)} mest, {len(kosi)} kosov ({predpona}NN.json)")


# Od kosa vhod-1-072 naprej (nov, pogumnejši model podagentov, 23. 12.) se
# srednje gotovi popravki ne uporabijo, dokler lastnik ne pregleda vzorca
# (stran --zadrzani). Ko jih potrdi, nastavi na 999.
SREDNJE_DO_KOSA = 71


def zadrzane_besede():
    """Besede iz kosov enkratnih besed nad mejo SREDNJE_DO_KOSA."""
    b = set()
    for f in glob.glob(os.path.join(MAPA, "odgovor-1-*.json")):
        if int(re.search(r"(\d+)\.json$", f).group(1)) > SREDNJE_DO_KOSA:
            b.update(P.beri_json(f))
    return b


def predlogi(predpona):
    """Predlagane zamenjave iz odgovorov: [(beseda, odgovor, mesto, novo, gotovost, razlog)]."""
    vhod = {x["beseda"]: x for f in sorted(glob.glob(os.path.join(MAPA, f"vhod-{predpona}*.json")))
            for x in P.beri_json(f)}
    izhod = []
    for f in sorted(glob.glob(os.path.join(MAPA, f"odgovor-{predpona}*.json"))):
        for b, r in P.beri_json(f).items():
            mesta = {m["id"]: m for m in vhod[b]["mesta"]}
            if r.get("odlocitev") == "napaka" and r.get("novo"):
                for m in mesta.values():
                    izhod.append((b, r, m, r["novo"], r.get("gotovost", "srednja"), r.get("razlog", "")))
            elif r.get("odlocitev") == "odvisno":
                for i, x in (r.get("mesta") or {}).items():
                    if x.get("ok") and x.get("novo") and i in mesta:
                        izhod.append((b, r, mesta[i], x["novo"], x.get("gotovost", r.get("gotovost", "srednja")),
                                      x.get("razlog") or r.get("razlog", "")))
    return izhod


def s_veliko(najdeno, novo):
    """Velika začetnica kot v najdenem."""
    return novo[:1].upper() + novo[1:] if najdeno[:1].isupper() and novo[:1].islower() else novo


def stran(predpona, vzorec=0, zadrzani=False):
    """Stran za lastnikov pregled predlogov: prepisi-preizkus/splet/neznane.html
    (z vzorec > 0 naključni vzorec toliko mest)."""
    import random
    esc = html.escape
    pred = predlogi(predpona)
    if zadrzani:
        zadrz = zadrzane_besede()
        pred = [x for x in pred if x[0] in zadrz and x[4] != "visoka"]
    if vzorec and len(pred) > vzorec:
        random.seed(11)
        pred = random.sample(pred, vzorec)
    odstavki = {}
    for o in {m["id"].split("@")[0] for _, _, m, *_ in pred}:
        odstavki[o] = {str(od_["z"]): od_ for od_ in P.beri_json(os.path.join(P.KOREN, "prepisi", f"{o}.json"))["odstavki"]}
    skupine = defaultdict(list)
    for b, r, m, novo, got, raz in pred:
        skupine[b].append((m, novo, got, raz))
    vrstice = {"srednja": [], "visoka": []}
    for b in sorted(skupine, key=lambda b: (not any(g != "visoka" for _, _, g, _ in skupine[b]), b)):
        sk = skupine[b]
        kam = "srednja" if any(g != "visoka" for _, _, g, _ in sk) else "visoka"
        vr = [f'<tr class=beseda><th colspan=3>{esc(b)} <span class=raz>{esc(sk[0][3])}</span>'
              f' <button type=button class=vse title="Zavrni vse pri tej besedi">✗ vse</button></th></tr>']
        for m, novo, got, raz in sk:
            o, z, zac = m["id"].split("@")
            od_ = odstavki[o][z]
            cas_ = float(z) + (float(od_["k"]) - float(z)) * int(zac) / max(1, len(od_["t"]))
            pred_, _, po = m["sobesedilo"].partition("⟦" + m["najdeno"] + "⟧")
            vr.append(f'<tr class="{"srednja" if got != "visoka" else ""}" data-k="{esc(m["id"])}" data-zvok="/audio/{esc(o)}.mp3">'
                      f'<td><button type=button class=igraj data-t="{cas_:.1f}" title="Poslušaj">▶</button> {esc(o)}</td>'
                      f'<td>{esc(pred_)}<del>{esc(m["najdeno"])}</del> → <ins>{esc(s_veliko(m["najdeno"], novo))}</ins>{esc(po)}</td>'
                      f'<td class=odl><button type=button class=ne title="Napačen popravek, pusti izvirnik">✗</button>'
                      f' <input class=drugo placeholder="pravilno je …"></td></tr>')
        vrstice[kam] += vr
    vsebina = "".join(f'<h2>{naslov} ({sum(1 for v in vrstice[k] if "data-k" in v)} mest)</h2><table>{"".join(vrstice[k])}</table>'
                      for k, naslov in (("srednja", "Srednje gotovi"), ("visoka", "Visoko gotovi")) if vrstice[k])
    pot = os.path.join(P.PREIZKUS, "splet", "neznane.html")
    with open(pot, "w", encoding="utf-8") as f:
        f.write(STRAN.replace("{vsebina}", vsebina).replace("{st}", str(len(pred))).replace("{besed}", str(len(skupine))))
    print(f"{len(pred)} predlogov ({len(skupine)} besed) → {pot}")


def uporabi():
    from prepisi_slovar import razsiri
    lastnik = {}
    for ime in ("lastnik.json", "lastnik-zavrnjene.json"):
        if os.path.exists(os.path.join(MAPA, ime)):
            lastnik.update(P.beri_json(os.path.join(MAPA, ime)))
    rocno = P.beri_json(os.path.join(MAPA, "rocno.json")) if os.path.exists(os.path.join(MAPA, "rocno.json")) else {}
    fraze = rocno.pop("_fraze", [])
    # Glavni kosi (vhod-NN), preizkus 00, enkratne besede (1-NNN) in njihov preizkus e1.
    glavni = lambda f: re.fullmatch(r"(vhod|odgovor)-((00|1|e1)-)?\d+\.json", os.path.basename(f))
    vhod = {x["beseda"]: x for f in sorted(filter(glavni, glob.glob(os.path.join(MAPA, "vhod-*.json")))) for x in P.beri_json(f)}
    odgovori = {}
    for f in sorted(filter(glavni, glob.glob(os.path.join(MAPA, "odgovor-*.json")))):
        odgovori.update(P.beri_json(f))
    print(f"besed z odgovorom {len(odgovori)} od {len(vhod)}")
    zadrz = zadrzane_besede()
    # (oznaka, z, začetek, najdeno, novo, gotovost, razlog)
    zamenjave, izpuscenih = [], Counter()
    for b, x in vhod.items():
        r = odgovori.get(b, {})
        for m in x["mesta"]:
            novo = got = None
            raz = r.get("razlog", "")
            if r.get("odlocitev") == "napaka" and r.get("novo"):
                novo, got = r["novo"], r.get("gotovost", "srednja")
            elif r.get("odlocitev") == "odvisno":
                y = (r.get("mesta") or {}).get(m["id"], {})
                if y.get("ok") and y.get("novo"):
                    novo, got, raz = y["novo"], y.get("gotovost", r.get("gotovost", "srednja")), y.get("razlog") or raz
            if b in rocno:
                novo, got, raz = (None, None, raz) if rocno[b].get("ne") else (rocno[b]["novo"], "visoka", "lastnik")
            if m["id"] in lastnik:
                novo, got, raz = (None, None, raz) if lastnik[m["id"]].get("ne") else (lastnik[m["id"]]["novo"], "visoka", "lastnik")
            if not novo:
                continue
            novo = s_veliko(m["najdeno"], novo)
            if novo == m["najdeno"]:
                continue
            if got != "visoka" and raz != "lastnik" and b in zadrz:
                izpuscenih["zadržano (srednje gotovo)"] += 1
                continue
            if got != "visoka" and raz != "lastnik" and len(novo) < len(m["najdeno"]) \
                    and m["najdeno"].lower().startswith(novo.lower()) and " " not in novo:
                izpuscenih["odrezano"] += 1
                continue
            o, z, zac = m["id"].split("@")
            zamenjave.append((o, z, int(zac), m["najdeno"], novo, got, raz or "neznana beseda"))
    po_epizodah = defaultdict(list)
    for zm in zamenjave:
        po_epizodah[zm[0]].append(zm)
    dodanih = 0
    for o in sorted({os.path.basename(f)[:-5] for f in glob.glob(os.path.join(P.KOREN, "prepisi", "*.json"))}):
        pot = os.path.join(P.DELO, o, "popravki.json")
        if not os.path.exists(pot) and o not in po_epizodah:
            continue
        popravki = [p for p in (P.beri_json(pot) if os.path.exists(pot) else []) if p.get("vir") != "neznane"]
        odstavki = {str(od_["z"]): od_ for od_ in P.beri_json(os.path.join(P.KOREN, "prepisi", f"{o}.json"))["odstavki"]}
        nova = []
        po_odstavkih = defaultdict(list)
        for zm in po_epizodah.get(o, []):
            po_odstavkih[zm[1]].append(zm)
        for z, sez in po_odstavkih.items():
            t, zamik = odstavki[z]["t"], 0
            for _, _, zac, najdeno, novo, got, raz in sorted(sez, key=lambda x: x[2]):
                a = zac + zamik
                if t[a:a + len(najdeno)] != najdeno:
                    izpuscenih["neujemanje"] += 1
                    continue
                rz = razsiri(t, a, najdeno, novo)
                if not rz:
                    izpuscenih["ni enolično"] += 1
                    continue
                staro, novo_ = rz
                t = t.replace(staro, novo_, 1)
                zamik += len(novo) - len(najdeno)
                nova.append({"z": odstavki[z]["z"], "staro": staro, "novo": novo_, "razlog": raz,
                             "gotovost": got, "vir": "neznane"})
        # Lastnikove fraze čez več besed (rocno.json, ključ "_fraze": [[staro, novo], …]).
        for z, od_ in odstavki.items():
            t = od_["t"]
            for staro_f, novo_f in fraze:
                for z_ in [x for x in nova if str(x["z"]) == z]:
                    t = t.replace(z_["staro"], z_["novo"], 1)
                while staro_f in t:
                    a = t.index(staro_f)
                    rz = razsiri(t, a, staro_f, novo_f)
                    if not rz:
                        izpuscenih["fraza ni enolična"] += 1
                        break
                    t = t.replace(rz[0], rz[1], 1)
                    nova.append({"z": od_["z"], "staro": rz[0], "novo": rz[1], "razlog": "lastnik (fraza)",
                                 "gotovost": "visoka", "vir": "neznane"})
                t = od_["t"]
        if nova or os.path.exists(pot):
            P.pisi_json(pot, popravki + nova)
        dodanih += len(nova)
    print(f"dodanih {dodanih} popravkov (vir neznane); izpuščenih {dict(izpuscenih)}")


def predlog_podagenta(r, m):
    """(novo, gotovost, razlog) iz odgovora podagenta za mesto m ali None."""
    if r.get("odlocitev") == "napaka" and r.get("novo"):
        return r["novo"], r.get("gotovost", "srednja"), r.get("razlog", "")
    if r.get("odlocitev") == "odvisno":
        y = (r.get("mesta") or {}).get(m["id"], {})
        if y.get("ok") and y.get("novo"):
            return y["novo"], y.get("gotovost", "srednja"), y.get("razlog") or r.get("razlog", "")
    return None


def stran_zavrnjene():
    """Stran /neznane-zavrnjene: mesta, kjer sem predlog podagenta zavrnil ali
    spremenil (rocno.json; »narjen« namesto »narejen« v odgovor-36). Lastnik z
    gumbom potrdi predlog podagenta (lastnik-zavrnjene.json)."""
    esc = html.escape
    rocno = P.beri_json(os.path.join(MAPA, "rocno.json"))
    vhod = {x["beseda"]: x for f in sorted(glob.glob(os.path.join(MAPA, "vhod-*.json"))) for x in P.beri_json(f)}
    odgovori = {}
    for f in sorted(glob.glob(os.path.join(MAPA, "odgovor-*.json"))):
        odgovori.update(P.beri_json(f))
    besede = sorted(set(rocno) | {b for b in vhod if b.startswith(("nalijen", "naljen"))})
    odstavki, vrstice, st = {}, [], 0
    for b in besede:
        if b not in vhod:
            continue
        r = odgovori.get(b, {})
        mesta = []
        for m in vhod[b]["mesta"]:
            pp = predlog_podagenta(r, m)
            if b in rocno:
                moje = "ostane" if rocno[b].get("ne") else rocno[b]["novo"]
                if not pp and rocno[b].get("ne"):
                    continue
            elif pp:
                moje, pp = pp[0], (re.sub(r"^([Nn])arjen", r"\1arejen", pp[0]), pp[1], pp[2])
            else:
                continue
            mesta.append((m, pp, moje))
        if not mesta:
            continue
        vrstice.append(f'<tr class=beseda><th colspan=3>{esc(b)} <span class=raz>moja odločitev: '
                       f'{esc(mesta[0][2])}</span></th></tr>')
        for m, pp, moje in mesta:
            o, z, zac = m["id"].split("@")
            if o not in odstavki:
                odstavki[o] = {str(x["z"]): x for x in P.beri_json(os.path.join(P.KOREN, "prepisi", f"{o}.json"))["odstavki"]}
            od_ = odstavki[o][z]
            cas_ = float(z) + (float(od_["k"]) - float(z)) * int(zac) / max(1, len(od_["t"]))
            pred_, _, po = m["sobesedilo"].partition("⟦" + m["najdeno"] + "⟧")
            novo_p = s_veliko(m["najdeno"], pp[0]) if pp else ""
            gumb = (f'<button type=button class=da data-novo="{esc(novo_p)}" title="Uporabi predlog podagenta">'
                    f'✓ podagent ima prav: {esc(novo_p)}</button>') if pp else "(podagent ni predlagal)"
            vrstice.append(f'<tr data-k="{esc(m["id"])}" data-zvok="/audio/{esc(o)}.mp3">'
                           f'<td><button type=button class=igraj data-t="{cas_:.1f}">▶</button> {esc(o)}</td>'
                           f'<td>{esc(pred_)}<b>{esc(m["najdeno"])}</b>{esc(po)}'
                           f'<div class=raz>{esc(pp[2]) if pp else ""}</div></td><td class=odl>{gumb}</td></tr>')
            st += 1
    stran_ = (STRAN.replace("Neznane besede: preizkus", "Neznane besede: moje zavrnitve")
              .replace("/odgovori/_neznane", "/odgovori/_neznane_zavrnjene"))
    a = stran_.index("<p>", stran_.index("</h1>")); b_ = stran_.index("<div id=predvajalnik>")
    uvod = ("<p>Tu so mesta, kjer sem predlog podagenta zavrnil ali spremenil (" + str(st) + " mest). "
            "Zdaj ostanejo po moji odločitvi. Če ima podagent prav, klikni ✓; shrani se samo "
            "(<code>prepisi-preizkus/neznane/lastnik-zavrnjene.json</code>). <span id=stanje></span></p>"
            "<ul><li><b>▶</b> predvaja okoli 3 s pred mestom (čas je ocenjen).</li></ul>")
    stran_ = stran_[:a] + uvod + stran_[b_:]
    stran_ = stran_.replace("{vsebina}", f"<table>{''.join(vrstice)}</table>")
    stran_ = stran_.replace("tr.zavrnjen ins", "tr.potrjen td{background:#e6f6e6} tr.zavrnjen ins")
    js_staro = stran_[stran_.index("  function zberi()"):stran_.index("})();\n</script>")]
    js_novo = """  function zberi() {
    var s = {};
    document.querySelectorAll("tr.potrjen").forEach(function (tr) { s[tr.dataset.k] = {novo: tr.querySelector("button.da").dataset.novo}; });
    return s;
  }
  function shrani() {
    stanje.textContent = "…";
    fetch("/odgovori/_neznane_zavrnjene", {method: "POST", body: JSON.stringify(zberi())})
      .then(function (r) { stanje.textContent = r.ok ? "shranjeno" : "napaka pri shranjevanju"; })
      .catch(function () { stanje.textContent = "napaka: strežnik predogleda ne teče"; });
  }
  document.querySelectorAll("button.da").forEach(function (b) { b.onclick = function () { b.closest("tr").classList.toggle("potrjen"); shrani(); }; });
  fetch("/odgovori/_neznane_zavrnjene").then(function (r) { return r.json(); }).then(function (s) {
    document.querySelectorAll("tr[data-k]").forEach(function (tr) { if (s[tr.dataset.k]) tr.classList.add("potrjen"); });
  }).catch(function () {});
"""
    stran_ = stran_.replace(js_staro, js_novo)
    pot = os.path.join(P.PREIZKUS, "splet", "neznane-zavrnjene.html")
    with open(pot, "w", encoding="utf-8") as f:
        f.write(stran_)
    print(f"{st} mest ({len(besede)} besed) → {pot}")


STRAN = """<!doctype html><html lang=sl><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Neznane besede: pregled</title>
<style>
body{font:16px/1.5 -apple-system,system-ui,sans-serif;max-width:68rem;margin:2rem auto;padding:0 1rem;color:#222;background:#fff}
h1{color:#0e8ef0} h2{border-top:1px solid #ddd;padding-top:1rem}
table{border-collapse:collapse;width:100%;font-size:.9rem} td,th{padding:.3rem .4rem;border-bottom:1px solid #eee;vertical-align:top;text-align:left}
td:first-child{white-space:nowrap} del{color:#b33} ins{color:#171;text-decoration:none;font-weight:600}
tr.beseda th{padding-top:1rem;font-size:1rem} .raz{color:#777;font-size:.8rem;font-weight:normal} td.odl{white-space:nowrap;width:14rem}
tr.srednja{background:#fff6d6} tr.zavrnjen ins,tr.drugace ins{text-decoration:line-through;color:#999}
tr.zavrnjen button.ne{background:#c33;color:#fff;border-color:#c33}
button{font:inherit;border:1px solid #bbb;background:#f4f4f4;border-radius:4px;padding:0 .5rem;cursor:pointer}
button.vse{font-size:.75rem} input{font:inherit;font-size:.85rem;padding:.1rem .3rem;border:1px solid #ccc;border-radius:3px;width:10rem}
#stanje{font-size:.85rem;color:#171}
button.igraj{padding:0 .35rem;font-size:.75rem;color:#0e8ef0} button.igraj.zdaj{background:#0e8ef0;color:#fff;border-color:#0e8ef0}
#predvajalnik{position:sticky;top:0;z-index:5;display:flex;gap:.5rem;align-items:center;flex-wrap:wrap;
  background:#f4f9ff;border:1px solid #cfe3fb;border-radius:6px;padding:.4rem .6rem;margin:1rem 0;font-size:.85rem}
#predvajalnik audio{flex:1;min-width:14rem;height:2rem}
@media (prefers-color-scheme:dark){body{background:#14171c;color:#ddd} td,th{border-color:#2a2f37}
tr.srednja{background:#3a3418} del{color:#f88} ins{color:#7d7} #stanje{color:#7d7}
button{background:#252a31;color:#ddd;border-color:#444} input{background:#1c2026;color:#ddd;border-color:#444}
#predvajalnik{background:#18222e;border-color:#2b4460} button.igraj{color:#6bb6ff}}
</style>
<h1>Neznane besede: preizkus</h1>
<p>Naključni vzorec {st} popravkov ({besed} besed) besed, ki jih ni v slovarju.
Pogovorne besede so pustili. Prepisi se še niso spremenili. <span id=stanje></span></p>
<ul>
<li>Nič ne naredi, če je prav. <b>✗</b> = napačen, ostane izvirnik (<b>✗ vse</b> za celo besedo).
Če je pravilno nekaj tretjega, vpiši v polje »pravilno je …«.</li>
<li><b>▶</b> predvaja okoli 3 s pred mestom (čas je ocenjen, lahko je nekaj sekund zamika). Esc ustavi, ⟲ ponovi.</li>
<li>Rumeno = srednje gotovo. Vse se shrani samo od sebe (<code>prepisi-preizkus/neznane/lastnik.json</code>).</li>
</ul>
<div id=predvajalnik><span class=kje>Klikni ▶ ob mestu.</span>
<button type=button id=znova title="Še enkrat od istega mesta">⟲</button>
<button type=button id=nazaj title="5 s nazaj">−5 s</button>
<audio id=zvok controls preload=none></audio></div>
{vsebina}
<script>
(function () {
  var zvok = document.getElementById("zvok"), kje = document.querySelector("#predvajalnik .kje"), zadnji = null, gumb = null;
  var stanje = document.getElementById("stanje"), cakam = null;
  function skoci(t) {
    var naprej = function () { zvok.currentTime = t; zvok.play(); };
    if (zvok.readyState >= 1) naprej(); else zvok.addEventListener("loadedmetadata", naprej, {once: true});
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("button.igraj");
    if (!b) return;
    var tr = b.closest("tr"), src = tr.dataset.zvok, t = Math.max(0, parseFloat(b.dataset.t) - 3);
    if (gumb) gumb.classList.remove("zdaj");
    gumb = b; b.classList.add("zdaj"); zadnji = t;
    kje.textContent = tr.querySelector("td").textContent.replace("▶", "").trim();
    if (zvok.getAttribute("src") !== src) { zvok.setAttribute("src", src); zvok.load(); }
    skoci(t);
  });
  document.getElementById("znova").onclick = function () { if (zadnji !== null) skoci(zadnji); };
  document.getElementById("nazaj").onclick = function () { zvok.currentTime = Math.max(0, zvok.currentTime - 5); };
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") zvok.pause(); });
  // Odločitve za mesta, ki niso na tej strani (drug vzorec), ostanejo.
  var ostali = {};
  function zberi() {
    var s = Object.assign({}, ostali);
    document.querySelectorAll("tr[data-k]").forEach(function (tr) {
      var ne = tr.classList.contains("zavrnjen"), dr = tr.querySelector(".drugo").value.trim();
      tr.classList.toggle("drugace", !!dr && !ne);
      if (ne) s[tr.dataset.k] = {ne: true}; else if (dr) s[tr.dataset.k] = {novo: dr};
    });
    return s;
  }
  function shrani() {
    clearTimeout(cakam); stanje.textContent = "…";
    cakam = setTimeout(function () {
      fetch("/odgovori/_neznane", {method: "POST", body: JSON.stringify(zberi())})
        .then(function (r) { stanje.textContent = r.ok ? "shranjeno" : "napaka pri shranjevanju"; })
        .catch(function () { stanje.textContent = "napaka: strežnik predogleda ne teče"; });
    }, 500);
  }
  document.querySelectorAll("button.ne").forEach(function (b) { b.onclick = function () { b.closest("tr").classList.toggle("zavrnjen"); shrani(); }; });
  document.querySelectorAll("button.vse").forEach(function (b) {
    b.onclick = function () {
      var tr = b.closest("tr").nextElementSibling, vrste = [];
      while (tr && tr.dataset.k) { vrste.push(tr); tr = tr.nextElementSibling; }
      var vse = vrste.every(function (t) { return t.classList.contains("zavrnjen"); });
      vrste.forEach(function (t) { t.classList.toggle("zavrnjen", !vse); });
      shrani();
    };
  });
  document.addEventListener("input", shrani);
  fetch("/odgovori/_neznane").then(function (r) { return r.json(); }).then(function (s) {
    ostali = Object.assign({}, s);
    document.querySelectorAll("tr[data-k]").forEach(function (tr) {
      delete ostali[tr.dataset.k];
      var x = s[tr.dataset.k];
      if (!x) return;
      if (x.ne) tr.classList.add("zavrnjen");
      if (x.novo) { tr.querySelector(".drugo").value = x.novo; tr.classList.add("drugace"); }
    });
  }).catch(function () {});
})();
</script>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seznam", action="store_true")
    ap.add_argument("--pripravi", action="store_true")
    ap.add_argument("--od", type=int, default=2)
    ap.add_argument("--do", type=int, default=19)
    ap.add_argument("--vzorec", type=int, default=0)
    ap.add_argument("--kos", type=int, default=100)
    ap.add_argument("--ime", default="00", help="ime preizkusa z --vzorec (vhod-<ime>-NN)")
    ap.add_argument("--stran", nargs="?", const="00-", metavar="PREDPONA",
                    help="stran za pregled predlogov (privzeto preizkus 00-, za vse: '')")
    ap.add_argument("--zadrzani", action="store_true",
                    help="s --stran: samo zadržani srednje gotovi (SREDNJE_DO_KOSA)")
    ap.add_argument("--uporabi", action="store_true")
    ap.add_argument("--zavrnjene", action="store_true", help="stran /neznane-zavrnjene")
    a = ap.parse_args()
    if a.uporabi:
        uporabi()
    if a.zavrnjene:
        stran_zavrnjene()
    if a.stran is not None:
        stran(a.stran, a.vzorec, a.zadrzani)
    if a.seznam:
        seznam()
    if a.pripravi:
        pripravi(a.od, a.do, a.vzorec, a.kos, a.ime)


if __name__ == "__main__":
    main()
