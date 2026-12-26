# Navodila: prepisi na gostovano stran

Za sejo, ki dela stran (oblačna: vse, kar potrebuješ, je v repozitoriju).
Napisano 26. 12. 2026 v seji, ki dela prepise. Najprej `git pull` in preberi
`CLAUDE.md` (pravila dela, podpisani commiti, odgovori v slovenščini, vprašanja
eno po eno).

## Cilj

Prepisi so že javni v repozitoriju (`viri/prepisi/`, odobril lastnik 26. 12.).
Zdaj naj pridejo na gostovano stran (`https://bitni-arhiv.bizmar.workers.dev`):
razdelek na strani vsake epizode, iskanje po vseh prepisih na `/epizode`,
datoteke VTT.

## Pozor: push `splet/` na `main` je objava

Cloudflare po vsakem pushu na `main` sam objavi mapo `splet/`. Novo `splet/` s
prepisi zato pushni šele, ko lastniku pokažeš rezultat (npr. posnetke zaslona)
in dobiš njegov da. Kodo brez nove `splet/` lahko pushaš prej.

## Kaj je pripravljeno

- `viri/prepisi/<oznaka>.json`: 213 prepisov (13 MB), oblika je opisana v
  `viri/prepisi/README.md`. Osebni e-naslovi in naslov Slacka so že zakriti;
  naslov podcasta ostane (odločil lastnik). Datotek ne popravljaj ročno.
- `skripte/prepisi_stran.py`: razdelek, VTT, JSON in iskalno kazalo;
  `viri/prepis.js`, `viri/prepis.css`. Videz je lastnik že potrdil, ne
  spreminjaj ga.
- S stikalom na `true` in `--izhod <mapa>` se zgradi cela stran s prepisi.
  Preizkušeno 26. 12.: 213 epizod, okoli 1420 datotek, 55 MB, največja stran
  208 KB (55 KB stisnjena), največji kos kazala 290 KB. Možnost `--prepisi`
  vzame surovi izvoz, ki je samo na lastnikovem Macu; v oblaku je ne rabiš.

## Koraki

1. **Stikalo je narejeno** (oblačna seja, 26. 12.): `prepisi_na_strani` v
   `nastavitve.json`. Prepisi so že v `viri/prepisi/`. Na `true` ga za stalno
   prestavi šele ob objavi; do takrat gradi s `true` samo v začasno mapo.
2. **Izjava v nogi.** Zdaj govori samo o posnetkih in glasovih. Dopolni jo, da
   zajame tudi prepise in učenje modelov umetne inteligence (besedilo v
   `viri/prepisi/README.md`), enako komentar v `robots.txt`. Končno besedilo
   naj potrdi lastnik.
3. **Preizkusna gradnja** v začasno mapo zunaj repozitorija (`--izhod
   <mapa>`), nikoli v `prepisi-preizkus/splet`: tam so na lastnikovem Macu
   strani za pregled popravkov, gradnja jih pobriše.
4. **Preveri** (spodaj), pokaži lastniku, počakaj na da.
5. **Gradnja v `splet/`, commit, push**, nato preverjanje na gostovani strani.
6. **Besedila:** `README.md` (stanje prepisov, »Ideje za naprej«, tabela map),
   komentar v glavi `prepisi_stran.py`, `CLAUDE.md`.

## Preverjanje

- `diff` med novo gradnjo in sedanjo `splet/`: razlike samo zaradi prepisov.
  `rss*` morajo ostati bajt za bajtom enaki.
- V izhodu ni strani `govorci-*`, `popravki`, `neznane*`, `dvobesedne`,
  `branje` (delovne strani z orodji) in ničesar iz `prepisi-preizkus/delo/`.
- V brskalniku, računalnik in telefon: 1, 54 (angleška),
  100 (najdaljša, netočno preskakanje), 210, `68a`, `resnicno-preprosta`.
  Klik na čas, sledenje predvajanju, iskanje v prepisu, povezava `?t=`.
- Iskanje na `/epizode`: beseda s šumniki, redka beseda, beseda brez zadetka.
- VTT se odpre in je veljaven; konzola brez napak.
- Po objavi isto na gostovanem naslovu, tudi da glava `noindex` še velja.

## Odločitve za lastnika (vprašaj eno po eno)

1. **Besedilo izjave v nogi** (korak 2).
2. **Da za objavo** na strani, ko vidi rezultat. Ob tem ga spomni na Nejca:
   v `CLAUDE.md` ni zapisano, da bi se o objavi že dogovorila.

`podcast:transcript` v feedu ni del te naloge. Novi feed naj bo do preklopa
enak staremu.

## Kasnejši popravki prepisov

Samodejno izboljševanje je zaključeno (26. 12. 2026), mogoči so le še
lastnikovi popravki (seja, ki dela prepise, popravi
jih na lastnikovem Macu, požene `prepisi.py --izvozi` in
`prepisi_objavi.py` ter pushne `viri/prepisi/`). Po tem je
treba samo znova zgraditi stran in objaviti. Vsaka taka objava poveča
repozitorij za nekaj MB do okoli 15 MB, zato popravke objavljaj združeno.

## Kakovost, ki jo stran lahko obljubi

Strojni prepis (Whisper large-v3) s 77.431 samodejnimi popravki, po sluhu
nepreverjen. Opozorilo »Lahko vsebuje napake, za točen citat poslušaj.« mora
ostati.
