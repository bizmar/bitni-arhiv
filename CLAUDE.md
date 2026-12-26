# Zapiski za nadaljevanje dela

Ta datoteka je za Claude in za vsakogar, ki delo nadaljuje. Repozitorij je
javen: sem ne sodijo gesla, ključi, e-naslovi, povezave do zasebnih dokumentov
ali njihova vsebina. Pregled za ljudi je v `README.md`.

## Kaj je projekt

Selitev arhiva podcasta Bitni pogovori (215 epizod, 2012–2019, 217 ur, 8,6 GB
MP3) s Fireside na brezplačno statično gostovanje. Cilji po pomembnosti:

1. Obstoječe naročnine delujejo naprej (isti `guid`, preusmeritev feeda).
2. Obstojnost 10 do 20 let z minimalnim vzdrževanjem. Edini stalni strošek je
   domena `bitnipogovori.si`.
3. Zvok na treh neodvisnih mestih: Cloudflare R2, Internet Archive, GitHub
   Releases. Dodatno torrent in lokalni kopiji.
4. Stran: navaden HTML in CSS, videz spleta okoli 2017, zgled lmnt.me.

## Kako delamo

- Odgovori v slovenščini, kratko in pregledno, brez tehničnega žargona, kjer
  ni potreben.
- Načrt gre korak za korakom; vsak korak lastnik odobri, preden se začne.
- Fireside beri nežno in počasi (premori med zahtevki, en zahtevek naenkrat).
- Po vsaki spremembi commit in push na `main`.
- Nič se ne objavi na splet in nič se ne spremeni na Fireside ali domeni brez
  izrecne odobritve.
- Lastnik repozitorija je sodelavec na Fireside, ne lastnik računa. Lastnik
  računa Fireside (in verjetno domene) je sovoditelj Nejc.

## Stanje po korakih (19. 11. 2026)

1. **Varnostna kopija:** narejeno. Feed, slike, poglavja, nekaj strani v
   `izvor/`; vseh 215 MP3 je na lastnikovem Macu v `zvok/` (ni v gitu).
   Neobvezna statistika poslušanja odložena (potrebuje Nejčev API ključ).
2. **Oblikovanje:** narejeno in potrjeno.
3. **Gradnja:** narejeno (`skripte/zgradi_stran.py` → `splet/`).
4. **Nalaganje zvoka:** narejeno. GitHub Releases, Internet Archive
   (`bitni-pogovori`) in Cloudflare R2: vsak 215/215, vsebina preverjena s
   SHA-256 (`SHA256SUMS`). Torrent naredi Internet Archive sam.
5. **Objava na začasnem naslovu:** narejeno. Cloudflare Workers na
   `https://bitni-arhiv.bizmar.workers.dev`, vsak push na `main` se objavi
   sam (`wrangler.jsonc`, glava `noindex`). Zvok predvaja prek `/audio/` → R2.
6. **Preizkus:** strani in zvok narejeno. Odprto: feed v validatorju in v
   aplikacijah. Feed na začasnem naslovu kaže na domeno (še pri Fireside),
   zato ga ne dodajati v aplikacije; pripraviti ločen preizkusni feed.
7.–9. Preklop domene, preusmeritev feeda (Fireside, Apple, Spotify),
   odpoved Fireside po 3 mesecih: čaka na Nejca (december 2026).

**Prepisi (dodatno, začeto 14. 11. 2026).** Lokalno na lastnikovem Macu
(M2 Pro), brezplačno. Zvok vseh 215 epizod je v `zvok/` (ni v gitu).
- Metoda: Whisper large-v3 (MLX) v oknih do 28 s s časi besed; govorci z
  glasovnimi odtisi ECAPA (speechbrain) in gručenjem, število gruč = število
  oseb v feedu, zelo podobne gruče se združijo; angleščina se zazna po oknih
  (najprej vzorec 12 oken). Imena: glasovni vzorci voditeljev (ročno potrjeni
  v `imena.json`), gostje po izločanju (`--gostje`). Vzorci so biometrični
  podatki in so samo v `~/.cache/bitni-prepisi/glasovi/`, nikoli v gitu.
- Preizkušeno tudi: slovenski model RSDO/PROTOVERB (CLARIN.SI) + model za
  ločila. Hitrejši, a tehnične izraze in angleščino popači (»Gookle Rier«),
  zato je izbran Whisper.
- Okolje: `~/.cache/bitni-prepisi/.venv` (Python 3.11), modeli v
  `~/.cache/bitni-prepisi/modeli/`. Navodila v glavi `skripte/prepisi.py`.
- Zagon (glavni prepis, ob sesutju se znova zažene, narejeno preskoči):
  `sh skripte/prepisi_noc.sh <meja °C> [prednostne oznake]`. Ponoči meja
  70 (lastnik ne želi hrupa), podnevi 100 (brez omejitve). Pri 70 °C okoli
  2–8× hitreje od realnega časa, brez omejitve okoli 6×. Dnevnik
  `prepisi-preizkus/nocno.log`.
- Procese zaganjaj ločeno od aplikacije Claude, sicer se ob njenem zaprtju
  ustavijo (zgodilo se je 16. 11.):
  `python3 -c 'import os,sys; os.setsid(); os.execvp(sys.argv[1], sys.argv[1:])' sh skripte/prepisi_noc.sh 100 </dev/null >/dev/null 2>&1 &`
  Enako za `prepisi_pregled.py`, `predogled.py 8001 prepisi-preizkus/splet`
  in za čakalni »zaključek« (čaka na PID ovoja, nato zaporedoma
  `prepisi.py --gostje`, `prepisi_izboljsave.py --imena`,
  `prepisi_izboljsave.py --dvomljivi --meja 100`, `prepisi.py --izvozi`,
  `zgradi_stran.py --prepisi --izhod prepisi-preizkus/splet`,
  `prepisi.py --primerjava`; na koncu vrstica ZAKLJUCEK v
  `prepisi-preizkus/zakljucek.log`).
- Po `brew upgrade` (nov Python) ločeni procesi izgubijo dostop do mape
  Documents (»Operation not permitted«, 19. 11.): ustavi ovoj in ga znova
  zaženi iz seje Claude; narejeno preskoči.
- Vmesni rezultati so v `prepisi-preizkus/delo/` (v .gitignore), končni v
  `prepisi/` (`--izvozi`, tudi v .gitignore, dokler objava ni odobrena).
- Izboljšave (`skripte/prepisi_izboljsave.py`): `--imena` doda manjkajoča
  imena z glasovanjem (samopredstavitev, predstavitev v uvodu, nagovor, glas;
  najde tudi goste, ki jih feed ne navaja), `--dvomljivi` dvomljive in
  sumljivo kratke odstavke prepiše na 5 načinov in izbere različico z
  najmanjšim pričakovanim odstopanjem (MBR). Teče samodejno po glavnem
  prepisu (`prepisi-preizkus/zakljucek.log`).
- Namig modelu je brez imen: s seznamom imen je Whisper na nejasnih mestih
  ponovil imena namesto govora (okoli 4 % zvoka v prvih 54 epizodah; to
  popravi `--dvomljivi`).
- Na strani: `zgradi_stran.py --prepisi --izhod prepisi-preizkus/splet`
  zgradi predogled (razdelek Prepis, sledenje predvajanju, iskanje po vseh
  prepisih, VTT). Brez `--izhod` gradnja s prepisi zavrne delo, da prepisi
  ne pridejo v `splet/` (ta se ob pushu sam objavi).
- **Stanje 16. 11. 2026 dopoldne:** 184 od 215 epizod prepisanih, ostanek
  teče (okoli 5 ur), nato samodejni zaključek. Rezultati prvih 184:
  povprečno 1,7 % besedila dvomljivega; angleščina samo v 54 (Carrot,
  pravilno); gostje prepoznani z doslednostjo glasu 0,85–0,97. Preizkus
  `--dvomljivi` na epizodi 17 je vrnil cele izgubljene stavke.
- **16. 11. popoldne:** glavni prepis končan (213 + cryptoparty001/002, ki sta
  padli zaradi napake pri epizodah brez oseb in tečeta znova). Lastnik je
  opazil zanke (Whisper isto besedo ali stavek ponovi do 50-krat, okoli 500
  mest) in zamik. Zanke: izvoz jih skrajša na dve ponovitvi, `--dvomljivi`
  jih prepiše znova (zdaj dopolnjuje, že narejeno ostane). Zamik na vzorcu:
  začetki odstavkov se ujemajo z zvokom; odstopa tam, kjer je model izmislil
  imena (prve epizode) ali se zaciklal, kar popravijo izboljšave. MP3 so CBR
  in enaki kot na Fireside.
- **17. 11.:** zaključek končan (dvomljivo 0,4 %, zank 0, začasni WAV
  pobrisani). Govorci brez imena v 7 epizodah poimenovani ročno
  (`delo/<oznaka>/imena.json`); pregled za lastnika na
  `localhost:8001/govorci` (ni v gitu); lastnik je vsa imena potrdil.
- **Po zaključku:** preveriti `zakljucek.log` in pregled; pobrisati
  `prepisi-preizkus/delo/*/zvok.wav` (okoli 115 MB na uro, nastanejo znova
  iz MP3); pregledati epizode z govorcem brez imena (»Govorec N«) in jih
  po potrebi potrditi ročno (`prepisi.py --imena <oznaka> G1="Ime" …`);
  lastniku pokazati predogled in odpreti vprašanje objave.
- **Dogovorjeno za vikende (16. 11.):** popravek napačno zapisanih izrazov in
  imen (npr. angleški izrazi, ki jih Whisper »poslovenči«) s podagenti Sonnet
  (high) v seji Claude Code, ne prek API-ja. Vsak dobi eno epizodo in njene
  opombe, vrne samo seznam popravkov (čas, staro, novo, razlog) v
  `delo/<oznaka>/popravki.json`, izvoz jih uporabi. Najprej preizkus na 3–4
  epizodah, lastnik pregleda, nato serije po 10–20. Obdelava zvoka (čiščenje
  šuma) po oceni ne bi pomagala; lahko se preizkusi le pri slabih posnetkih.
- **18. 11.: preizkus popravkov s podagenti** na epizodah 17, 54, 100, 150,
  205: 232 popravkov (izrazi, izdelki, imena), vsi uporabljeni. Postopek:
  `prepisi_popravki.py --pripravi <oznake>` (vhod v `popravki-vhod/`),
  podagent Sonnet high zapiše `delo/<o>/popravki.json` in negotova mesta
  (`popravki-negotovo.json`), `--preveri` naredi poročilo
  (`localhost:8001/popravki`), `prepisi.py --izvozi` jih uporabi
  (`uporabi_popravke`). Po vsaki gradnji predogleda `--preveri` znova, ker
  gradnja stran pobriše. Lastnik na strani `/popravki` zavrne (✗) ali
  drugače popravi popravke in doda svoje; strežnik `predogled.py` jih shrani v
  `delo/<o>/popravki-lastnik.json`, izvoz jih upošteva. Lastnik: večina
  popravkov je pravilnih. Datum v uvodu se lahko razlikuje od datuma v
  feedu (posneto prej kot objavljeno); to ni napaka, podagentom ne javljati.
  Nato serije po 10–20.
- **19. 11.: prva serija 10 epizod** (5 30 45 70 90 120 135 165 185 210),
  po koncu govorcev za vse epizode. Podagent zdaj sam zapiše tudi
  `popravki-negotovo.json`. 420 popravkov, vsi uporabljeni. Popravke
  številk, ki popravljajo dejstvo namesto slišanega (npr. 15,3 → 12,5),
  premakni med negotove. Poraba: okoli 100–135 tisoč žetonov na epizodo
  (Sonnet high, povprečno 111 tisoč, po poročilu Claude Code), 1–2,5 min
  na epizodo, 10 vzporedno v okoli 2,5 min.
- **19. 11.: druga serija 20 epizod** (1 12 24 35 46 58 69 81 92 103 114
  125 136 147 158 170 180 191 202 resnicno-preprosta). Navodila za
  podagenta so zdaj v `skripte/popravki_navodila.md` (podagent dobi le
  oznako). Povprečno 110 tisoč žetonov na epizodo (83–147 tisoč), skupaj
  2,2 milijona. Po 2. seriji 35 epizod, 1518 popravkov, vsi uporabljeni.
  Izbira naslednjih: enakomerno po še nenarejenih (brez cryptoparty).
- **19. 11.: tretja serija 20 epizod** (2 13 25 36 47 59 71 80 93 104 113
  124 137 146 157 169 179 190 201 204-1). Povprečno 106 tisoč žetonov
  (69–124 tisoč), skupaj 2,1 milijona, 20 vzporedno v okoli 2,5 min.
  Skupaj 55 epizod, 2191 popravkov, vsi uporabljeni. Še 158 epizod.
- **20.–22. 11.: četrta serija 20 epizod** (3 14 26 37 48 57 72 82 91 102
  115 126 134 145 159 168 178 189 200 68b). Povprečno 111 tisoč žetonov
  (92–137 tisoč), skupaj 2,2 milijona. Popravki številk so bili vsi prave
  napake prepoznave (npr. »2.11« → »2011«), nobeden ni premaknjen.
  Skupaj 75 epizod, 3087 popravkov, vsi uporabljeni.
- **22. 11.: peta serija 20 epizod** (4 15 23 38 49 60 67 79 94 105 112
  123 138 148 156 167 177 192 199 68a). Povprečno 117 tisoč žetonov
  (97–156 tisoč), skupaj 2,3 milijona. Med negotove premaknjena: 67
  »Google One« → »Android One« (6×, morda je govorec res rekel tako) in
  177 »940« → »240«. »Marko« → »Marco« (povsod) pri 68a je pravilno
  (vedno Marco Arment). **Skupaj 95 epizod, 4079 popravkov, vsi
  uporabljeni. Ostane 118 epizod** (okoli 6 serij po 20, okoli 13
  milijonov žetonov).
- **24. 11.: šesta serija 20 epizod** (8 19 29 40 51 62 74 84 95 106
  111 122 132 143 154 164 175 186 196 207). Povprečno 115 tisoč žetonov
  (100–126 tisoč), skupaj 2,3 milijona, 20 vzporedno v okoli 3 min. Med
  negotove premaknjena: 40 »preenacija 3 GHz« → »pri 1,3 GHz« (dejstvo)
  in 122 »SP3« → »Shopi« (ugibanje). **Skupaj 115 epizod, 5032 popravkov,
  vsi uporabljeni. Ostane 98 epizod** (okoli 5 serij).
- **28. 11.: sedma serija 20 epizod** (9 20 31 41 52 61 73 83 89 101
  116 127 133 144 155 163 174 184 195 206). Povprečno 114 tisoč žetonov
  (93–141 tisoč), skupaj 2,3 milijona. Popravki številk so bili vsi prave
  napake prepoznave (npr. »2.13« → »2013«, »2000. 25« → CR2025), nobeden
  ni premaknjen. **Skupaj 135 epizod, 5901 popravek, vsi uporabljeni.
  Ostane 78 epizod** (4 serije). Lastnik nadaljuje s »naslednjih 20«.
- **28. 11.: osma serija 20 epizod** (7 18 28 39 50 63 75 85 96 107
  110 121 131 142 153 166 176 187 197 208). Sredi serije je poteklo
  5-urno okno; podagenti so po ponastavitvi nadaljevali (SendMessage).
  Povprečno 119 tisoč žetonov (97–140 tisoč), skupaj 2,4 milijona. Med
  negotove premaknjen: 7 »iBook Strip iKnič« → »iBooks 3.0« (ugibanje).
  **Skupaj 155 epizod, 6774 popravkov, vsi uporabljeni. Ostane 58
  epizod** (3 serije). Pri `--preveri` oznake podaj kot ločene argumente
  (`xargs`); v zsh se `$O` ne razbije in poročilo pokaže 0.
- **28. 11.: deveta serija 20 epizod** (10 21 32 42 53 56 66 78 88 99
  117 128 139 149 160 162 173 183 194 204). Povprečno 120 tisoč žetonov
  (105–136 tisoč), skupaj 2,4 milijona. Med negotove premaknjen: 88
  »PTSD« → »5S« (ugibanje). **Skupaj 175 epizod, 7830 popravkov, vsi
  uporabljeni. Ostane 38 epizod** (2 seriji).
- **29. 11.: deseta serija 20 epizod** (6 16 27 34 44 64 76 86 97 108
  109 119 130 141 152 171 181 188 198 209). Povprečno 116 tisoč žetonov
  (94–160 tisoč), skupaj 2,3 milijona. Med negotove premaknjen: 76
  »118 giga« → »128 giga« (dejstvo). **Skupaj 195 epizod, 8650
  popravkov, vsi uporabljeni. Ostane 18 epizod** (zadnja serija).
  Ena 5-urna omejitev zadošča za okoli dve seriji po 20.
- **29. 11.: enajsta, zadnja serija 18 epizod** (11 22 33 43 55 65 77
  87 98 118 129 140 151 161 172 182 193 203). Povprečno 113 tisoč
  žetonov (97–121 tisoč), skupaj 2,0 milijona. Med negotove
  premaknjeni: 129 »iPhone 6/7«, »4S« → »SE« (5×, dejstvo po opombah)
  in 77 »ASO« → »iOS 8« (ugibanje). **Popravki s podagenti so končani
  za vseh 213 epizod (brez cryptoparty): 9300 popravkov, vsi
  uporabljeni.** Ostane lastnikov pregled na `localhost:8001/popravki`
  in negotova mesta po sluhu (`popravki-negotovo.json`).
- **10. 12.: preizkus samodejnega »ušesa« ni uspel.** Ideja: Whisper na
  zvoku presodi, ali je popravek bolj verjeten od izvirnika (prisiljeno
  dekodiranje, tudi z namigom obeh različic) ali ga ob namigu sam zapiše.
  Na 5 epizodah (205 popravkov) ne loči pravih popravkov od napačnih:
  Whisper vztraja pri svojem zapisu (»Feedly«, »Reader«, »iOS 7« ocenjeni
  kot slabši), časi stavkov so ponekod zamaknjeni za stavek. Vabe
  (namerno napačni popravki) je sicer zavrnil vse. Skripta je
  odstranjena; ne ponavljati. Lastnik v 3 pregledanih epizodah (205
  popravkov) ni zavrnil nobenega, zato je natančnost popravkov visoka.
- **10. 12.: ponavljajoče se napake med epizodami.** 317 preslikav
  (staro → novo) se pojavi v vsaj 2 epizodah; stari zapisi so v končnih
  prepisih ostali še 2119-krat (159 preslikav), ker je podagent popravil
  le svojo epizodo (npr. »za ston« 120×, »nec« 96×, »mac os« 51×,
  »vzdelkom« 48×). Nekatere so odvisne od obdobja (»mac os« → »macOS«
  šele od 2016, »OS 10« je lahko iOS 10), zato vsako pojavitev potrdi
  podagent v sobesedilu. **Narejeno:** `skripte/prepisi_slovar.py`
  (`--pripravi` → 2069 mest v 12 kosih, `prepisi-preizkus/slovar/`;
  podagenti Sonnet high po `skripte/slovar_navodila.md`, okoli 107 tisoč
  žetonov na kos; `--uporabi` doda potrjene na konec `popravki.json` z
  `"vir": "slovar"`, ponovni zagon jih najprej odstrani). Potrjenih 1575,
  zavrnjenih 494 (npr. »kino« je večinoma pravi kino, »koda« beseda,
  »serija« TV-serija, »Marko« voditelj, »Mac OS« pred 2016), uporabljenih
  1563 (12 prekrivajočih se mest preskočenih) + 2 ročna (`"vir":
  "pregled"`). Skupaj 10865 popravkov, vsi uporabljeni.
- **10. 12.: preizkus Parakeet (NVIDIA parakeet-tdt-0.6b-v3, parakeet-mlx,
  okolje `~/.cache/bitni-prepisi/.venv-parakeet`) ni uporaben.** Jezik
  ugiba sam in je na epizodi 7 slovenski govor večinoma spremenil v
  izmišljeno angleščino, velike dele izpustil (267 stavkov za celo
  epizodo). Avtor slovenske dodelave navaja za osnovni model 50 % WER v
  slovenščini (Common Voice). Dodelava `yuriyvnv/parakeet-tdt-0.6b-slovenian`
  (11,6 % WER na branem govoru) je bila pretvorjena v MLX in preizkušena
  na epizodah 7 in 100 (okoli 45× hitreje od realnega časa): piše
  slovensko, a je večinoma bolj popačena od Whisperja in izpusti več
  govora (epizoda 100: 13,7 tisoč besed proti 16,6 tisoč); le redko
  ujame izraz bolje (»Air« namesto »R«). Kot drugo mnenje ni vredna
  truda. Modeli, okolje in testni prepisi so pobrisani. Cohere
  Transcribe slovenščine ne podpira (14 jezikov).
- **10. 12.: čiščenje.** Pobrisani arhivi modelov RSDO (`pc`,
  `protoverb`; po potrebi so na CLARIN.SI), začasni `zvok.wav`,
  predpomnilnik pip, vse od Parakeeta. Ostanejo Whisper large-v3, ECAPA
  in glasovni vzorci.
- **10.–12. 12.: neznane besede** (`skripte/prepisi_neznane.py`, navodila
  `skripte/neznane_navodila.md`). Besede, ki jih ni v nobenem slovarju
  (hunspell: sl_SI, en_US, en_GB v `~/.cache/bitni-prepisi/slovarji/`, ni v
  gitu) in niso pravilni zapisi iz popravkov ali opomb: 51.630 besed. Obdelane
  besede, ki se pojavijo v 2–19 epizodah (10.752 besed, 47 tisoč mest);
  podagent Sonnet high odloči po besedi (domača / pravilna / napaka → X /
  odvisno od mesta / nejasno), 108 kosov po 100 besed, okoli 140 tisoč
  žetonov na kos (skupaj okoli 15 milijonov, 5 oken, okoli 30 % tedenske
  porabe na Pro). Preizkus na 300 besedah: lastnik ni zavrnil nobenega od 225
  predlogov (3 drugače). Pogovorne besede (glih, zihar, tazga, narjen …)
  ostanejo, kot so izgovorjene. **Uporabljenih 8064 popravkov** (`"vir":
  "neznane"`); srednje gotove zamenjave, ki besedo le odrežejo, izpuščene
  (137). Moje zavrnitve in prepisi predlogov so v
  `prepisi-preizkus/neznane/rocno.json` (npr. »rečimo«, »čimprej« sta prava
  besede; »stavitve« → »nastavitve« bi dal »na nastavitve«; Alanov vzdevek je
  »areneran«). Za lastnika: `localhost:8001/neznane` (naključni vzorec 200
  popravkov, ✗ zavrne) in `localhost:8001/neznane-zavrnjene` (143 mest mojih
  zavrnitev, ✓ »podagent ima prav«). Po pregledu: odstrani `"vir": "neznane"`,
  izvozi, `--uporabi`, izvozi (mesta so odmiki v prepisih brez teh popravkov).
  **12. 12. lastnik pregledal `/neznane-zavrnjene`:** potrdil predloge
  podagentov (`lastnik-zavrnjene.json`), razen dveh, kjer sta narobe oba:
  »ena z medboljših« → »ena izmed najboljših« in »po ševnica <številka epizode>« →
  »poševnica <številka epizode>« (vse pojavitve; popravek čez dve besedi, opombe v
  `prepisi-preizkus/neznane/lastnik-opombe.md`). **14. 12. uporabljeno:**
  fraze čez več besed so v `rocno.json` pod `"_fraze"` (9 mest); neznanih
  zdaj 8111 popravkov. Skupaj 18.976 popravkov, vsi uporabljeni. Ostane: enkratne neznane
  besede (40 tisoč, večinoma popačene) in napake čez dve besedi
  (»samo dejno« → samodejno), ki jih ta postopek ne zna.
  **14. 12. preizkus enkratnih besed** (`--pripravi --od 1 --do 1 --vzorec
  300 --ime e1`, 3 podagenti, okoli 98 tisoč žetonov na kos): 49 napak
  (16 %), okoli 60 % nejasnih (preveč popačene), ostalo domače ali pravilne.
  Ni uporabljeno (`--uporabi` bere samo glavne kose in `00`); za lastnika
  `localhost:8001/neznane-enkratne` (51 mest). Lastnik je pregledal: 1
  zavrnjen, 2 drugače (okoli 94 % pravilnih), in rekel »nadaljuj«.
  **14. 12. enkratne besede, vse:** `--pripravi --od 1 --do 1 --ime 1 --kos
  150` → `vhod-1-001` … `vhod-1-268` (40.144 besed, 42.587 mest; mesta so
  odmiki v prepisih brez »neznane«, enako kot glavni kosi). Narejeni kosi
  001–011 (okoli 110 tisoč žetonov na kos, okoli 0,5 % tedenske in 3 %
  5-urne porabe na Pro); preizkus e1 je zdaj uporabljen. Neznanih skupaj
  8513 popravkov, vseh 19.378, vsi uporabljeni.
  **21. 12.: kosi 012–035** (24 vzporedno v okoli 3 min, povprečno 112
  tisoč žetonov; skupaj okoli 9 % tedenske in 68 % 5-urne porabe, torej
  okoli 0,4 % in 3 % na kos): 630 napak, 52 % nejasnih. Neznanih skupaj
  9169, vseh 20.034 popravkov, vsi uporabljeni.
  **21. 12. zvečer: kosi 036–071** (celo 5-urno okno: 36 kosov, 93 %
  okna in 13 % tedna). Neznanih skupaj 10.226, vseh 21.091 popravkov, vsi
  uporabljeni.
  **23. 12.: kosi 072–135** (64 kosov; do 3. 1. dvojno 5-urno okno: okoli
  1,2 % okna in 0,16 % tedna na kos). Novi model podagentov predlaga
  dvakrat več popravkov (okoli 40 na 100 besed, prej 19): visoko gotovi so v
  vzorcu dobri; srednje gotovi so bili do lastnikovega pregleda zadržani.
  Lastnik (23. 12. popoldne) vzorec 150 potrdil brez zavrnitve (»predlogi
  ok«), zato so uporabljeni vsi (`SREDNJE_DO_KOSA = 999`).
  **23. 12. popoldne: kosi 136–189** (54 kosov, 79 % dvojnega okna, 11 %
  tedna). Neznanih skupaj 17.698, vseh **28.563 popravkov, vsi
  uporabljeni**. Popravljeno: `uporabi_popravke` (prepisi.py) za vir
  »neznane« išče do 400 s naprej, ker je »z« začetek združenega odstavka.
  **24. 12.: kosi 190–268** (79 kosov, okoli 113 tisoč žetonov na kos; 86 %
  dvojnega okna, 11 % tedna): 4329 napak, 44 % nejasnih. **Enkratne besede so
  končane (268/268).** Neznanih skupaj 22.262 (340 srednje gotovih, ki besedo
  le odrežejo, izpuščenih), vseh **33.127 popravkov, vsi uporabljeni** (213
  epizod z »neuporabljenih 0«). Novi kosi (190–268) so pregledani le na
  vzorcu besed, ne po sluhu. Ponovna uporaba po lastnikovih odločitvah:
  `sh skripte/neznane_uporabi.sh`. Poziv podagentom je v
  `prepisi-preizkus/neznane/poziv-enkratne.md`.
  Strani za pregled: `/neznane-enkratne` (vzorec 150 enkratnih), `/neznane`
  (vzorec 200 vseh), `/neznane-zavrnjene`; lastnikove odločitve v
  `lastnik.json` upošteva `--uporabi`. Ostanejo nejasne besede
  (okoli polovica enkratnih).
- **24. 12.: napake čez dve besedi, preizkus** (`skripte/prepisi_dvobesedne.py`,
  navodila `skripte/dvobesedne_navodila.md`, podatki v
  `prepisi-preizkus/dvobesedne/`, ni v gitu). Kandidati so pari sosednjih
  besed, ki skupaj ali s premaknjeno mejo dajo znano besedo (»za slona« →
  »zaslona«): 1739 parov, 3099 mest, 18 kosov po 100 parov; `vhod-00-01/02`
  je naključni preizkus. Podagenti: Sonnet high, poziv »NAME = vhod-NN. Read
  and follow exactly <repo>/skripte/dvobesedne_navodila.md«. `--stanje`
  preveri odgovore, `--stran` naredi `/dvobesedne`, `--uporabi` doda popravke.
  **25. 12. ponoči: vseh 18 kosov narejenih** (okoli 125 tisoč žetonov na kos,
  30 % dvojnega okna, 4 % tedna): 664 parov napaka, 92 odvisno, 558 ok, 425
  nejasno → 1433 predlaganih popravkov (980 visoko, 453 srednje gotovih), brez
  prekrivanj. **Lastnik (25. 12. zjutraj): »uporabi vse«**; »ko benem« → »ob
  enem« (v `prepisi-preizkus/dvobesedne/lastnik.json`), »prez da« in »ti ste«
  po predlogih. Uporabljenih vseh 1433 (vir »dvobesedne«; preverjeno, da se je
  spremenilo točno teh 1433 mest), skupaj **34.560 popravkov, vsi uporabljeni**.
  Ponovna uporaba vsega: `sh skripte/neznane_uporabi.sh` (okoli 90 s; pravi
  vrstni red neznane → dvobesedne). Ostanejo nejasne besede (okoli polovica
  enkratnih) in 425 nejasnih parov; ti brez poslušanja niso rešljivi.
- **25. 12. dopoldne: drugo branje celih epizod** (`skripte/prepisi_branje.py`,
  navodila `skripte/branje_navodila.md`, podatki `prepisi-preizkus/branje/`, ni
  v gitu). Podagent (Sonnet high, poziv »<O> = N. Read and follow exactly
  <repo>/skripte/branje_navodila.md«) prebere cel že popravljen prepis in najde
  prave besede na napačnem mestu in popačene izraze, ki jih razjasni pogovor
  (»naredil dobro račun« → »naredil Adobe račun«). Narejenih 65 od 213 epizod
  (vsaka tretja; 90–210 tisoč žetonov, okoli 1,4 % dvojnega okna na epizodo),
  okoli 11 tisoč predlogov (57 % visoko gotovih). Pregled za
  lastnika: `localhost:8001/branje` (vzorec 200, po gradnji predogleda znova
  `--stran --vzorec 200`). Predlogi
  veljajo za `branje/osnova/`; `--uporabi` jih doda z virom »branje«, za
  »dvobesedne«.
  **25. 12.: drugi del, 66 epizod narejenih** (zagnal jih je en podagent
  koordinator, da glavna seja porabi manj; okno se je izteklo tik pred koncem,
  samo 134 je bila narejena zvečer posebej). Lastnik je o vzorcu
  rekel, da je v redu, zato so predlogi uporabljeni: **131 epizod, 23.560
  popravkov (vir »branje«), skupaj 58.120, vsi uporabljeni.** Preverjeno:
  vseh 48.719 odstavkov je natanko enakih »prej + predlogi«. Izločenih 29
  neveljavnih predlogov (`branje/izloceno/`) in 10 takih, ki popravljajo
  dejstvo ali ugibajo (cene, »PTSD« → »5S« …, `branje/negotovo.json`).
  **25.–26. 12. ponoči: tretji del, 60 epizod** (44 v enem oknu, 16
  prekinjenih nadaljevanih po ponastavitvi). Uporabljeno in enako preverjeno:
  **191 epizod, 35.270 popravkov (vir »branje«), skupaj 69.830, vsi
  uporabljeni.** Poraba je bila višja kot prej: okoli 2 % dvojnega okna na
  epizodo, pri nadaljevanih prekinjenih okoli 2,6 %; v eno okno gre okoli 40.
  **26. 12. dopoldne: zadnjih 22 epizod.** **Drugo branje je končano za vseh
  213 epizod (brez cryptoparty): 39.382 popravkov (vir »branje«), skupaj
  73.942, vsi uporabljeni.** Primerjava pred/po: vseh 48.719 odstavkov je
  natanko »prej + predlogi«. V `branje/negotovo.json` je 16 predlogov, ki
  popravljajo dejstvo ali ugibajo (niso uporabljeni). Po sluhu ni preverjeno
  nič; 41 % predlogov je srednje gotovih. Po lastnikovih odločitvah na
  `/branje` (`branje/lastnik.json`): `sh skripte/neznane_uporabi.sh` (okoli
  2 min). `prepisi_popravki.py --preveri` od 25. 12. meri na isti podlagi kot
  izvoz (prej na starem vhodu, kar je pri 100 in 150 lažno javilo
  neuporabljene).
- **26. 12.: objava na gostovano stran.** Lastnik jo želi; naredi jo druga
  seja po navodilih v `PREPISI-OBJAVA.md` (po objavi odstranjena) (pred pushem lastnikov izrecen da
  in Nejc).
- **26. 12.: ponavljajoče se napake, 2. krog** (`prepisi_slovar.py --krog 2`,
  razdelek »Round 2« v `slovar_navodila.md`, podatki
  `prepisi-preizkus/slovar2/`, vir »slovar2«, uporabi se zadnji). Zapisi, ki
  jih je drugo branje popravilo v vsaj 2 epizodah, a so ostali v drugih: 588
  oblik, 4688 mest, 27 kosov (okoli 128 tisoč žetonov na kos, 35 % dvojnega
  okna). Uporabljenih 3489; zavrnjenih 1127, dodatno 72 »možeš« → »moreš«
  (domača oblika ostane). 23 pravih besed (»dokaj«, »razne« …) je bilo
  izpuščenih, ker jih je drugo branje skoraj vedno pustilo. Preverjeno:
  spremenilo se je točno teh 3489 mest. **Skupaj 77.431 popravkov, vsi
  uporabljeni. Samodejno izboljševanje prepisov je s tem zaključeno**
  (lastnik, 26. 12.); naprej samo še lastnikovi popravki in objava.
- **26. 12.: prepisi javni na GitHubu** (lastnik: »prepisi bodo javni, lahko
  tudi na githubu«, z izjavo, da niso za učenje modelov). `prepisi/` ostane
  delovni izvoz (ni v gitu; odmiki popravkov veljajo zanj), javna kopija je
  `viri/prepisi/` (`skripte/prepisi_objavi.py`, zažene jo tudi
  `neznane_uporabi.sh`); iz nje se gradi stran. Zakriti so osebni e-naslovi in
  naslov Slacka; izgovorjeni naslov podcasta ostane (izrecna odločitev
  lastnika, izjema od pravila o e-naslovih). Cryptoparty ni vključen. Na strani
  so od istega dne (oblačna seja).
- **Postopek serije (za nadaljevanje):** izbira 20 enakomerno po še
  nenarejenih (oznake brez `popravki.json`, urejeno po (dolžina, oznaka),
  brez cryptoparty); `prepisi_popravki.py --pripravi <oznake>`; za vsako
  oznako podagent Sonnet high s pozivom »Read and follow exactly the
  instructions in skripte/popravki_navodila.md for episode <O> = X«, v
  ozadju, vseh 20 hkrati; porabo (subagent_tokens iz obvestila) beleži v
  scratchpad. Po koncu: izpiši popravke, ki spremenijo števke ali dodajo
  »AI«; tiste, ki popravljajo dejstvo, premakni v `popravki-negotovo.json`;
  shrani `splet/govorci-*.html` v `prepisi-preizkus/govorci-strani/`,
  `prepisi.py --izvozi`, `zgradi_stran.py --prepisi --izhod
  prepisi-preizkus/splet`, vrni manjkajoče strani govorcev,
  `prepisi_popravki.py --preveri <vse z popravki.json>`; v poročilu mora
  biti »neuporabljenih 0« povsod.
- **18. 11.: govorci po stavkih** (`skripte/govorci_stavki.py <oznaka>`):
  obstoječe besedilo se poravna z zvokom (Whisper forced alignment), stavke,
  ki jih je stara delitev presekala, združi, vsak stavek ≥1,2 s in ≥3
  besede dobi govorca po glasu (ECAPA, jasna razlika). Kratki »ja« ostanejo
  pri okoliškem govorcu (lastnik: ni treba vsakega). Zapiše
  `delo/<o>/stavki.json`, izvoz ga uporabi, če se odstavki niso spremenili.
  Preizkus na 100: 59 od 1667 stavkov drug govorec, odstavkov, ki se začnejo
  sredi stavka, 247 → 5. Lastnik: »izgleda dobro«.
- **18. 11. zvečer: govorci po stavkih za vse epizode** zagnano ločeno:
  `sh skripte/govorci_noc.sh 70` (meja °C; ob sesutju znova, narejeno
  preskoči). Dnevnik `prepisi-preizkus/govorci.log` (vrstice NAREJENO).
  Okoli 5 min na epizodo + hlajenje, krajše epizode najprej; skupaj okoli
  1–2 dni. Na koncu sam požene izvoz, gradnjo predogleda in `--preveri`;
  zadnja vrstica ZAKLJUCEK.
- **18. 11.: netočno preskakanje v zvoku.** 46 epizod (večinoma 55–140)
  ni pravi CBR (tišine z nižjo hitrostjo, Xing TOC), zato brskalnik pri
  skoku na čas zgreši tudi za 10–25 s; po ogledu več mest postane točno.
  Prepis in predvajalnik nista kriva. Lastnik je odločil: pusti tako
  (datoteke ostanejo enake kot na Fireside, brez prepakiranja v CBR).
  **Narejeno 19. 11. (seja, ki dela stran):** seznam je v `nastavitve.json`
  (`netocno_preskakanje`), opozorilo je v vrstici pod gumbom prepisa.
  Prvotna naloga: na strani teh epizod dodati kratko opozorilo
  (npr. ob prepisu: pri skoku na čas se lahko prepis in zvok za nekaj
  sekund ne ujemata, ker je posnetek tak; od začetka teče usklajeno).
  Epizode: 55 57 59 63 64 66 68a 68b 70 72 74 76 78 79 81 83 85 87 88 90 93 95 97 99 100 102 104 107 109 110 112 114 115 117 119 121 123 125 127 129 131 133 135 137 139 140 (oznake datotek;
  zaznano s preverjanjem okvirjev MP3, 18. 11.).
- **26. 12.: preskakanje izmerjeno v Chromiumu** (57 85 100 119 140,
  primerjava 210; posnet zvok po skoku proti pravemu mestu). Zgreši za do okoli
  19 s (100: −19 s pri 21:45, +4 s pri 1:37:53), na 210 ne. Napaka je na istem
  mestu vedno enaka in **se ne popravi, ko je datoteka v celoti naložena**,
  niti po ogledu več mest (za ta brskalnik ovrže zgornjo opombo). Opozorilo
  »dokler se ne naloži« bi bilo zato v Chromu napačno. Lastnik je
  preveril Safari: tudi po naložitvi zgreši za nekaj sekund (prej). Opozorilo
  ob prepisu zato pove, da skoki niso točni, brez omembe nalaganja.
- Arhiva modelov RSDO (prej `~/.cache/bitni-prepisi/modeli/*.tar.zst`)
  sta bila 10. 12. pobrisana; po potrebi sta na CLARIN.SI.

## Sprejete odločitve

- Vir zvoka se preklaplja **ročno**: ena vrstica v `splet/_redirects`
  (`/audio/:datoteka` na trenutno kopijo). Brez funkcij in rednega preverjanja.
- Glavni feed ostane na `https://www.bitnipogovori.si/rss`. Fireside po
  preklopu ostane vklopljen še 3 mesece zaradi preusmeritve.
- Namesto strani voditeljev in gostov je iskanje s filtrom po osebah.
- Seznam epizod je ena lista, razdeljena po letih. Logotipi obdobij niso
  kategorije, ampak majhna ikona ob vsaki epizodi (logotip, ki je veljal ob
  izidu).
- Povezave na Slack ni nikjer na strani.
- V nogi (stolpec »O strani«) piše, da sta stran in arhiv zgrajena z umetno
  inteligenco Claude. Trditve »ročno napisan« ni.
- Glava vstopne strani: modri preliv s subtilno mrežo ikon tem v krogcih
  (iz pasice za Twitter 2014).
- Pisava naslovov: Futura (sistemska na Applovih napravah), rezerva Jost
  (priložena, licenca OFL). Logotip je po oblikah črk najverjetneje Futura;
  imena pisave v datoteki AI ni, ker je besedilo v krivuljah.
- Modra je uradna `#0e8ef0`. Oranžna ostane `#FF8A24`, ker se ujema s
  prelivom v logotipu (uradna `#ff5b24` iz starih zapiskov je bolj rdeča).
- Licenca arhiva: CC BY-NC-SA 4.0 (potrdila oba voditelja; izpisana v nogi strani).
  Licenca ne ureja kloniranja glasov, zato je dodana izjava o glasovih: v
  nogi strani, v opisu na Internet Archive, v `robots.txt` (zavrne pajke za
  učenje) in z glavo `tdm-reservation: 1`.
- E-naslova v novem feedu ni.
- Repozitorij je javen kot del arhiva. Pravila, kaj sme vanj, so v `README.md`.

## Odprta vprašanja

- **Objava prepisov:** soglasje gostov, pregled kakovosti, ali tudi v feed
  (`podcast:transcript`). Na GitHubu so javni od
  26. 12. (`viri/prepisi/`), na strani po lastnikovem da.
  Lastnik (18. 11.): gostov verjetno ne bodo obveščali, vpraša še Nejca.
  Pojasnjeno: obvestilo ni nujno, je vljudnost (iskalniki najdejo besedilo,
  strojne napake lahko gostu pripišejo napačne besede).

- **cryptoparty002:** posnetek se ne ujema s feedom. Feed: »Gorazd Božič:
  Zaščitite svojo elektronsko pošto s PGP«; v posnetku je predavanje Mateja
  Kovačiča o mobilni telefoniji (ugotovljeno iz prepisa 17. 11.). Lastnik
  (17. 11.): obe cryptoparty sta predavanji, ne del podcasta; iz arhiva ju
  odstrani seja, ki dela stran. Pri prepisih se z njima ne ukvarjamo
  (izpustiti pri popravkih s podagenti).

- **Obdobja logotipov** so določena po datumih izvornih datotek (potrdil
  lastnik): 1.0 do junija 2013 (epizode 1–30), tanke črke iOS 7 od junija
  2013 (31–43), oblaček 1.5 od novembra 2013 (44–161), 1.6 od marca 2017
  (162–210; »notch« pri 177, 1.5p od 178). Ni potrjeno, ali je bil logotip
  iOS 7 res naslovnica v feedu. Obdobja so v `nastavitve.json` po datumu.
- Računi: po selitvi je za gostovanje odgovoren lastnik repozitorija (do
  zdaj Nejc). Računa Cloudflare in Internet Archive ima. Dostop do
  registrarja domene, Apple Podcasts Connect in Spotify for Creators ima
  Nejc (deli prijavo ali zamenja sam). Nejc ima čas šele decembra 2026:
  koraki 7 do 9 čakajo do takrat, vmes se vse pripravi in spolira. Odprto:
  rezervni dostop za drugega voditelja.
- Ali preusmeritev na Fireside lahko ostane po odpovedi ali na cenejšem paketu
  (vprašati njihovo podporo).
- Povabilo v Slack ostane v zgodovini gita (prva dva commita); lastnik je
  odločil, da se zgodovina ne prepisuje.

## Stanje 17. 11. 2026 (seja, ki dela stran)

- Zvok: GitHub Releases naložen in preverjen s SHA-256 (`SHA256SUMS` v korenu
  repozitorija, odtisi kot jih poroča GitHub; lokalna kopija se ujema).
  Internet Archive naložen (`archive.org/details/bitni-pogovori`, 215
  datotek, vsebina preverjena s SHA-256). R2 naložen 18. 11., vsebina
  preverjena s SHA-256 (215/215). `zvok_nalozen` je `true`: stran predvaja
  prek `/audio/` (preusmeritev na R2) in kaže povezave do vseh treh kopij.
- Predavanji `cryptoparty001` in `cryptoparty002` nista na strani
  (`izpusti_na_strani` v `nastavitve.json`, povezavi preusmerita na seznam):
  213 strani epizod. V feedu ostaneta (215), ker je prioriteta gladka
  predaja: novi feed naj bo enak staremu. Po končani selitvi se lahko
  dodata v `izpusti_v_feedu`. Zvok ostane na kopijah (odločil lastnik).
- Alan Rener: sovoditelj do epizode 147, pozneje posebni gost
  (`sovoditelji` v `nastavitve.json`); feed ostane nespremenjen.
- Stran epizode: predvajalnik je lepljiv (`.kartica.plava`), prepis teče v
  strani brez notranjega drsnika, na vrhu prepisa je jasno opozorilo, da ni
  natančen. Prepisi še niso objavljeni (čaka odobritev).

## Omejitve oblačne seje

- Nalaganje v GitHub Releases in push oznak (tag) sta iz oblačne seje
  blokirana (HTTP 403). `git push` na veje deluje.
- Seja je začasna, zato 8,6 GB zvoka tu ni kam shraniti. Prenos teče na
  lastnikovem računalniku ali neposredno v Internet Archive, ko bodo ključi.
- Prenos pisav z GitHuba je blokiran; Jost je vzet iz paketa npm
  `@fontsource-variable/jost`.

## Commiti z lastnikovega Maca

- Od 19. 11. 2026 so podpisani s ključem SSH (samo za podpise, geslo v
  Keychainu, na GitHubu dodan kot »Signing key«). Avtor je lastnik z
  GitHubovim naslovom noreply; nastavljeno v lokalni nastavitvi gita tega
  repozitorija. Claude je naveden kot soavtor (`Co-Authored-By`).
- Če podpis odpove (po ponovnem zagonu ključ ni naložen):
  `ssh-add --apple-load-keychain`. Ne commitati brez podpisa.
- Starejši commiti s Maca ostanejo nepodpisani (zgodovine ne prepisujemo).
  Commiti iz oblačnih sej jih podpiše GitHub.
- Na `main` velja pravilo GitHuba (ruleset »main: samo podpisani commiti«,
  od 19. 11. 2026, brez izjem): push z nepodpisanim commitom GitHub zavrne.
  Takrat commit podpiši (`git commit --amend -S --no-edit` oz. pri več
  commitih `git rebase --exec 'git commit --amend -S --no-edit' origin/main`
  za še ne pushane commite) in pushaj znova.

## Tehnične posebnosti

- Šest epizod ima namesto številke posebno oznako: `resnicno-preprosta`,
  `68a`, `68b`, `cryptoparty001`, `cryptoparty002`, `204-1`. Oznaka je zadnji
  del naslova epizode in ime datoteke zvoka (`151.mp3`).
- Fireside v feedu piše imenski prostor Atom s poševnico na koncu
  (`http://www.w3.org/2005/Atom/`). Skripta to upošteva.
- Strani epizod so datoteke `splet/<oznaka>.html`; Cloudflare Pages in GitHub
  Pages jih postrežeta na `/<oznaka>`. Za lokalni predogled je
  `skripte/predogled.py`, ker navaden strežnik tega ne zna.
- Dokler v `nastavitve.json` ni `zvok_nalozen: true` (in dokler ima katera
  kopija začasni naslov z »SE-NI-DOLOCEN«), stran predvaja zvok z izvirnega
  naslova Fireside in ne izpiše povezav do kopij.
- R2: vedro `bitni-pogovori-zvok`, javni naslov `r2.dev` je v
  `nastavitve.json`. Vedro je naloženo in preverjeno (18. 11. 2026).
- `zgradi_feede.py` se ustavi, če se pri kateri epizodi spremeni `guid`,
  naslov, datum, povezava ali velikost.
- `splet/` se ne ureja ročno; vedno jo zgradi skripta in se commita.

## Zasebni viri (samo kazalo, vsebina se ne objavlja)

Lastnik ima zasebne priprave na epizode. Morda bodo pozneje dodane k opisom
epizod, a šele po izrecni odobritvi. Do takrat se njihova vsebina ne bere v
repozitorij in se ne objavlja.

- **Google Docs** (iskanje po naslovu »ep NN« ali »Bitni«): priprave za
  epizode 69 do 111 (brez 107) in 179; predloga priprav; dokumenti za kviz;
  prvi skupni dokument iz leta 2012.
- **Dropbox, mapa preseljenih dokumentov Paper »Bitni Pogovori«:** priprave
  za epizode 110 (predloga), 114 in 160 do 166.
- **Dropbox, mapa z grafičnimi materiali:** izvorne datoteke logotipov (PSD,
  AI, EPS), barvne različice, pasice, favicon, majice. Štiri naslovnice so že
  v `logotipi/`.
- **Dropbox, mapa podcasta:** zvočni učinki, uvodna glasba, nastavitve
  snemanja. Epizod tam ni.

## Ideje za naprej

Opisane so v `README.md`: bogatejši opisi epizod, strojni prepisi, poglavja,
opozorilo ob odpovedi kopije (lastnik je vprašal, kako bo čez leta izvedel,
da R2 ne deluje; še ni odločeno, katera možnost), vse tri kopije vidne na
strani, GitHub Pages kot rezerva. Lastnik: najprej MP3, to je za pozneje.
Pri prepisih so odprti kakovost slovenščine, pregled pred objavo in soglasje
gostov.

Easter egg »imenovalnik«: lastnik je na začetku vsake epizode izbral eno ime
in pozdravil tega poslušalca. Seznam okoli 400 imen ima v Dropboxu (mapa
nastavitev Alfreda, `imena.txt`). Zamisel: pozdrav z naključnim imenom na
vstopni strani (klik izbere novo) in pravo ime iz prepisa na strani epizode.
Točen stavek pozdrava se določi, ko bodo prepisi. Lastnik prepise dela
lokalno na Macu v ločeni seji.

YouTube (lastnik želi v načrtu, 15. 11. 2026): vseh 215 epizod kot podcast
na YouTubu s preneseno vsebino opisov, poglavij (časi v opisu) in prepisov
(podnapisi) ter urejenim SEO. Načrt in odprta vprašanja so v `README.md`.
Dejstva o uvozu iz RSS in omejitvah API-ja pred izvedbo preveriti v
YouTubovi dokumentaciji; niso bila preverjena.

## Seja, ki dela stran: stanje 10. 12. 2026

- Prepis na strani: oranžen gumb »Strojni prepis« (vsi vogali kot gumb
  Prenesi), opozorilo »Lahko vsebuje napake, za točen citat poslušaj.« izhaja
  iz gumba, vrstica »Klik na čas …« pod njim, privzeto odprt. Odstavek, ki
  se predvaja: samo svetlejše ozadje (lastnik izbral predlog A; brez proge na
  levi, ki deluje »AI-generirano«; nikjer ne uporabljati levih prog).
- Seznami: številka epizode je povezava; epizode brez številke imajo tri
  črtice po meri števk (`.st.brez`).
- Varnostni pregled 10. 12.: ključev in zasebnih e-naslovov ni v drevesu ne
  v zgodovini. Popravljeno: `predogled.py` zapis sprejme samo z Origin
  localhost (CSRF). Priporočeno lastniku: deaktivirati povabilo v Slack (v
  zgodovini gita), preveriti, da je tabela Google »WWDC 2017« samo za ogled;
  ob preklopu domene zvok streči prek domene, vklopiti opozorilo o stroških.
- Stop hook oblačnega okolja (`~/.claude/stop-hook-git-check.sh`, ustvari se
  ob vsakem zagonu) javlja lažne alarme: lastnikove podpisane commite s Maca
  označi kot »Unverified«, ker naslov ni Claudov. Ne prepisovati zgodovine;
  preveriti `gh api repos/bizmar/bitni-arhiv/commits/<sha>` (verification)
  in odgovoriti z eno vrstico. Tudi »unpushed commit« je pogosto zastarel:
  primerjaj `git rev-parse HEAD` z `git ls-remote origin main`. Lastnik je
  dobil besedilo za /feedback.

## Naslednji koraki (stanje 19. 11. 2026)

1. Preizkusni feed za aplikacije (korak 6): feed, ki ga lastnik lahko
   varno doda v aplikacijo, z zvokom prek R2 in brez `itunes:new-feed-url`
   na domeno; preveriti tudi v validatorju.
2. Objava prepisov na stran: čaka na lastnika in Nejca (obveščanje gostov
   verjetno ne). Stanje 10. 12.: popravki s podagenti končani za vseh 213
   epizod (10865 popravkov, vsi uporabljeni, vključno s slovarjem
   ponavljajočih se napak); 12. 12. še 8064 popravkov neznanih besed
   (24. 12. z vsemi enkratnimi 22.262; 25. 12. še 1433 čez dve besedi, 26. 12. še 39.382 iz drugega branja vseh epizod in 3489 ponavljajočih se, skupaj 77.431), pregled na `/neznane` in `/neznane-zavrnjene`. Ročni pregled vseh je za lastnika preobsežen;
   samodejno uho (Whisper) in Parakeet sta preizkušena in zavrnjena.
   Stran `/popravki` ima predvajanje ▶ ob vsakem mestu (strežnik
   `predogled.py 8001 prepisi-preizkus/splet` zaženi ločeno, glej zgoraj).
   Ko bo objava odobrena: odstraniti zaporo v `zgradi_stran.py`
   (`--prepisi` brez `--izhod`), prepise dodati v git.
3. December z Nejcem: koraki 7–9 (navodila v načrtu selitve). Pred
   preklopom domene vprašati Fireside podporo o preusmeritvi po odpovedi.
4. Po selitvi: predavanji CryptoParty lahko v `izpusti_v_feedu`; nova
   podpisana oznaka ob mejniku (prva: `pred-selitvijo-2026-11`, 19. 11.,
   podpisal lastnik na Macu; iz oblačne seje push oznak ni dovoljen, 403).
5. Za pozneje (README »Ideje za naprej«): opozorilo ob odpovedi kopije,
   GitHub Pages kot rezerva, YouTube, imenovalnik, rezervni dostop za Nejca.
6. Lastnik želi vprašanja eno po eno. Oblikovanje: majhni, natančni koraki;
   ob »preveč« vrniti na prejšnjo različico in spremeniti samo omenjeno.

## Objava prepisov: priprava (seja, ki dela stran, 26. 12. 2026)

- `prepisi/` (surovi izvoz na Macu) ostane za vedno v `.gitignore`. Javna
  kopija je v `viri/prepisi/`; naredi jo `python3 skripte/prepisi_objavi.py
  [mapa]` (brez cryptoparty, osebni e-naslovi → »(e-naslov)«, naslovi Slacka →
  »(Slack)«, naslov podcasta ostane, vsaka datoteka nosi izjavo o pravicah).
- **Pravi prepisi so od 26. 12. v `viri/prepisi/`** (pushala seja na Macu, z
  lastnikovim dovoljenjem za GitHub; zip ni več potreben).
- Stikalo `prepisi_na_strani` v `nastavitve.json` je `true`; takrat
  se gradnja ustavi, če kateri od 213 prepisov manjka ali vsebuje osebni
  e-naslov.
- `--prepisi --izhod <mapa>` ostane predogled s surovim izvozom (samo Mac).
- **26. 12. preizkušeno s pravimi prepisi** (računalnik, telefon; 1, 54, 100,
  210, 68a, resnicno-preprosta): klik na čas, sledenje, `?t=`, iskanje, VTT.
  Popravljeno: zadetki v prepisih so pod iskalnim poljem (prej nad celo
  vsebino, brez robov); začetki v VTT se ne vračajo nazaj (govorca se ponekod
  prekrivata). Izjava v nogi in `robots.txt` omenja tudi prepise in učenje
  umetne inteligence.
- **26. 12. objavljeno** na začasnem naslovu, lastnik potrdil objavo in
  izjavo v nogi. Izjava je tudi v angleščini; za stroje v `robots.txt`
  (seznam pajkov, `Content-Signal`, `License`), `/.well-known/tdmrep.json`,
  `<meta name="tdm-reservation">` in `/license.xml` (RSL 1.0). IETF AIPREF
  (`Content-Usage`) je še osnutek, zato izpuščen. AI-iskalniki
  (ChatGPT, Perplexity) so dovoljeni, učenje ne (lastnik, 26. 12.). Po novih popravkih prepisov: `git pull`,
  `python3 skripte/zgradi_stran.py`, commit, push. Feed je nespremenjen.

## Dokumenta zunaj repozitorija

Načrt selitve in osnutek oblikovanja sta zasebna artefakta na claude.ai v
lastnikovem računu (»Bitni pogovori: načrt selitve arhiva« in »Bitni pogovori:
osnutek strani«). Odpreta se s seznama artefaktov.
