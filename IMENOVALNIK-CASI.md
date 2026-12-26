# Navodilo za sejo, ki dela prepise: časi imen za imenovalnik

Na začetku epizod 38–142 je Mark pozdravil naključno izžrebano ime. V prepisu
na strani bo to ime zasijalo v trenutku, ko je izgovorjeno. Za to potrebujemo
**čase izgovorjave**. Prepisov (`viri/prepisi/`) pri tem ne spreminjaj.

## Naloga

V `viri/imenovalnik.json` vsakemu vnosu brez `casi` dodaj:

- `casi`: sekunde (ena decimalka) začetka vsake izgovorjave imena v uvodu, po
  vrsti. Primer: `{"ime": "Larisa", …, "casi": [38.9, 47.8, 58.7]}`.
- `oblike`: samo če je ime v prepisu zapisano drugače kot v `ime` (npr.
  `["Viktoria", "Viktorija"]`, sklonjeno »Lukatu«). Natanko tako, kot piše v
  `viri/prepisi/<epizoda>.json`; velike in male črke so pomembne.

Vnosi 83, 97 in 100 čase že imajo; z njimi preveri svoj postopek (odstopanje
do okoli 0,3 s je v redu).

## Kako

1. Čase vzemi iz časov besed (Whisper, poravnava) na zvoku iz `zvok/`. Zvok beri
   od začetka datoteke, ne s skokom: 46 epizod ima netočno preskakanje.
2. Polje `s` je približen začetek pozdrava. Štejejo omembe tega imena v pozdravu
   in v odgovoru nanj (običajno do okoli 30 s za `s`). Iste besede drugje (npr.
   »Moje ime je Nejc« v 57, voditelj Alan v 76) ne štejejo.
3. Čas mora pasti v odstavek, v katerem je omemba (`z`–`k`, dovoljeno ±1,5 s).
4. Če imena v prepisu ni ali ni jasno, `casi` izpusti in zapiši v poročilo.
   Pri teh prisluhni oziroma preveri, ali je ime pravo (sklepano je iz prepisa in
   seznama imen): 45 Julija, 48 Alojzij, 49 Sanja in Robi, 56 Dušana, 61 Ajda,
   67 Nino, 73 Rene, 76 Alen, 118 Jožka (morda pravi poslušalec), 131 Ferdinand in
   Jasna. V 42 ime v prepisu manjka: če ga slišiš, dodaj vnos. Imen ne popravljaj
   sam, predlagaj jih lastniku.

Ena epizoda ima lahko en sam vnos s `casi` (pri 49 in 131 izberi prvo ime).

## Preverjanje in oddaja

V `nastavitve.json` začasno nastavi `"imenovalnik": true` in poženi
`python3 skripte/zgradi_stran.py --izhod <začasna mapa>`. Gradnja se ustavi, če
kateri čas nima svoje omembe. Nato stikalo vrni na prejšnjo vrednost.

Commit in push samo `viri/imenovalnik.json`. `splet/` ne gradi in ne pushaj:
imenovalnik na strani še ni objavljen, objavi ga seja, ki dela stran.
