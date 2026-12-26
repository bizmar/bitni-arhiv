# Prepisi epizod

Strojni prepisi 213 epizod podcasta Bitni pogovori (2012–2019).

> **Ni za učenje umetne inteligence.** Uporaba posnetkov in prepisov za
> učenje modelov umetne inteligence, sinteze govora ali posnemanje glasov ni
> dovoljena brez pisnega soglasja govorcev. Pravice do besedilnega in
> podatkovnega rudarjenja so pridržane.
>
> **Not for AI training.** These transcripts and the recordings may not be used
> to train AI models, for speech synthesis or voice cloning without the written
> consent of the speakers. Text and data mining rights are reserved.

Sicer velja licenca [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.sl):
deljenje in predelava z navedbo avtorjev, nekomercialno, pod enakimi pogoji.

**Prepisi lahko vsebujejo napake.** Naredil jih je Whisper large-v3, popravljeni
so samodejno in po posnetku niso preverjeni. Za točen citat poslušaj epizodo.
Tudi govorec je lahko kje napačno določen.

## Oblika

`<oznaka>.json`, en odstavek na vrstico:

| Polje | Pomen |
| --- | --- |
| `z`, `k` | začetek in konec v sekundah |
| `ime` | govorec |
| `t` | besedilo |
| `p` | zanesljivost prepoznave (0–1) |
| `j` | jezik, če ni slovenščina |

Osebni e-naslovi in naslov Slacka, izgovorjeni v epizodah, so zakriti.
Datotek ne popravljaj ročno, naredi jih `skripte/prepisi_objavi.py`.
