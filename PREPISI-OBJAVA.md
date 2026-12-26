# Navodila: prepisi na gostovano stran

Za sejo, ki dela stran. Napisano 26. 12. 2026 v seji, ki dela prepise.
Najprej preberi `CLAUDE.md` (pravila dela, podpisani commiti, odgovori v
slovenščini, vprašanja eno po eno).

## Cilj

Prepisi, ki so zdaj samo v lokalnem predogledu, so na gostovani strani
(`https://bitni-arhiv.bizmar.workers.dev`): razdelek na strani vsake epizode,
iskanje po vseh prepisih na `/epizode`, datoteke VTT.

## Pozor: push na `main` je objava

Cloudflare po vsakem pushu na `main` sam objavi mapo `splet/`, repozitorij pa
je javen. Zato:

1. Vse pripravi in preveri lokalno, brez pusha prepisov ali nove `splet/`.
2. Pokaži lastniku predogled in ga vprašaj za **izrecen da za objavo**.
   Vprašaj tudi, ali se s tem strinja Nejc (v `CLAUDE.md`, »Odprta vprašanja«,
   je to še odprto; gostov po lastnikovem mnenju verjetno ne bodo obveščali).
3. Šele nato push. Prepisi v zgodovini gita ostanejo za vedno.

## Kaj je pripravljeno

- `prepisi/<oznaka>.json`: 215 končnih prepisov (14 MB), zdaj v `.gitignore`.
  Polja odstavka: `z` in `k` (začetek, konec v sekundah), `ime`, `t`
  (besedilo), `p` (zanesljivost), `j` (jezik, če ni slovenščina).
- `skripte/prepisi_stran.py`: razdelek, VTT, JSON in iskalno kazalo;
  `viri/prepis.js`, `viri/prepis.css`. Videz je lastnik že potrdil, ne
  spreminjaj ga.
- `zgradi_stran.py --prepisi --izhod <mapa>` zgradi celo stran s prepisi.
  Preizkušeno 26. 12.: 213 epizod, 1422 datotek, 55 MB, največja stran 208 KB
  (55 KB stisnjena), največji kos kazala 290 KB.

## Koraki

1. **Stikalo namesto zapore.** `zgradi_stran.py --prepisi` brez `--izhod` se
   zdaj namenoma ustavi. Dodaj v `nastavitve.json` npr. `"prepisi_na_strani":
   true` in naj ga gradnja upošteva sama. Če bi prepisi ostali odvisni od
   možnosti v ukazni vrstici, bi jih prva navadna gradnja tiho pobrisala s
   strani. Gradnja naj se tudi ustavi, če je stikalo vklopljeno, a kateri od
   213 epizod prepis manjka (npr. v oblačni seji brez mape `prepisi/`).
2. **Prepisi v git.** Iz `.gitignore` odstrani `prepisi/`, da jih ima vsaka
   seja. Izpusti `cryptoparty001.json` in `cryptoparty002.json`: nista na
   strani, pri 002 se posnetek ne ujema s feedom. `prepisi-preizkus/` ostane
   v `.gitignore`.
3. **Preizkusna gradnja** v svojo mapo, npr. `--izhod
   prepisi-preizkus/splet-objava`. Ne gradi v `prepisi-preizkus/splet`: tam so
   strani za lastnikov pregled popravkov, gradnja jih pobriše.
4. **Preveri** (spodaj), pokaži lastniku, počakaj na da.
5. **Gradnja v `splet/`, commit, push**, nato preverjanje na gostovani strani.
6. **Besedila:** `README.md` (stanje prepisov, »Ideje za naprej«, tabela map),
   komentar v glavi `prepisi_stran.py` in `.gitignore`, `CLAUDE.md`.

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

1. **Da za objavo** in soglasje Nejca.
2. **E-naslov in Slack v govoru.** Voditelji v najmanj 68 epizodah na koncu
   povedo e-naslov podcasta, v treh tudi naslov Slacka. Dogovor je, da
   e-naslova v novem feedu ni in povezave na Slack ni nikjer na strani.
   Predlog: ob gradnji strani e-naslov zamenjaj z »(e-naslov)« in naslov
   Slacka z »(Slack)«, tako da `prepisi/` ostane nespremenjen; ker gre mapa
   v javni repozitorij, je treba enako odločiti tudi zanjo.
3. **`podcast:transcript` v feedu** ni del te naloge. Novi feed naj bo do
   preklopa enak staremu.

## Kasnejši popravki prepisov

Samodejno izboljševanje je zaključeno (26. 12. 2026), mogoči so le še
lastnikovi popravki (seja, ki dela prepise, popravi
`prepisi-preizkus/delo/` in požene `prepisi.py --izvozi`). `prepisi/*.json`
ne popravljaj ročno, naslednji izvoz bi spremembe povozil. Po novem izvozu je
treba samo znova zgraditi stran in objaviti. Vsaka taka objava poveča
repozitorij za nekaj MB do okoli 15 MB, zato popravke objavljaj združeno.

## Kakovost, ki jo stran lahko obljubi

Strojni prepis (Whisper large-v3) s 77.431 samodejnimi popravki, po sluhu
nepreverjen. Opozorilo »Lahko vsebuje napake, za točen citat poslušaj.« mora
ostati.
