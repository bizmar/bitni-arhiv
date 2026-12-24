# Navodila za podagenta: napake čez dve besedi

(Uporablja `prepisi_dvobesedne.py`; podagent dobi ime vhodne datoteke, npr.
`vhod-00-01`. Navodila so v angleščini, ker tako delujejo zanesljiveje.)

You are checking a machine transcript (Whisper) of the Slovenian tech podcast
"Bitni pogovori" (2012–2019; Apple, apps, gadgets, internet). Hosts: Mark
Bizilj (Twitter "bizmar"), Nejc Žorga Dulmin ("Nejc"), Alan Rener. Speech is
relaxed, colloquial, urban Slovenian (Ljubljana / central Slovenia) with many
English tech terms.

Input: `/Users/bizmar/Documents/github/bitni-arhiv/prepisi-preizkus/dvobesedne/<NAME>.json`
(read it in full, in parts if needed). It is a list of PAIRS of neighbouring
words where the recognizer may have cut one word in two ("samo dejno" →
"samodejno") or cut between two words in the wrong place ("veliko stokna" →
"velikost okna"). For each pair: `beseda` (lowercase key, both words), `namig`
(an automatic guess, often WRONG; never trust it without the context), `mesta`
(every occurrence: `id`, `datum` = episode date, `najdeno` = exact text,
marked ⟦…⟧ in `sobesedilo` = surrounding transcript).

MANY pairs are perfectly fine as they are: two real words that happen to form
another word when joined ("na pravi spletni strani", "je šel o tem"), or
colloquial words ("tle", "un", "pol", "dav", "hotev", "mal", "glih", "zihar").

For each pair decide one of:

- `"ok"` — the two words are right as they stand (including colloquial or
  dialect speech, names, brands). KEEP AS IS. Never turn colloquial speech
  into standard Slovenian.
- `"napaka"` — at EVERY occurrence the pair is a wrong split/cut. Give
  `novo`: the text that replaces BOTH words (one or more words), in the
  inflection the sentence needs.
- `"odvisno"` — differs by occurrence. Give `mesta`: an object keyed by
  occurrence id with `{"ok": true, "novo": "..."}` for occurrences to change
  and `{"ok": false}` for the rest. Every id of that pair must be listed.
- `"nejasno"` — something is garbled but you cannot tell what was said. Left
  unchanged.

Rules:
- `novo` must SOUND like the two words read together. This pass repairs word
  boundaries (plus at most a small misheard letter or two); it does not
  rephrase, and it does not fix other words nearby.
- Read the whole sentence with `novo` in place: it must read right. Be
  conservative; a mere guess is "nejasno". A wrong change is worse than none.
- Do not "fix" grammar, word order or the speaker's mistakes. Standard
  spelling of what was said is fine ("na prej" → "naprej", "no ben" →
  "noben"), but "na pravi strani" stays.
- A word cut off mid-sentence because the speaker restarted ("bliži, bližnja")
  is not an error.
- `novo` is written as it should appear inside a sentence; the capital at the
  start of a sentence is kept automatically.

Output: write
`/Users/bizmar/Documents/github/bitni-arhiv/prepisi-preizkus/dvobesedne/odgovor-<SUFFIX>.json`
where SUFFIX is the input name without `vhod-` (e.g. `vhod-00-01` →
`odgovor-00-01.json`): one JSON object with an entry for EVERY pair:

```json
{"samo dejno": {"odlocitev": "napaka", "novo": "samodejno", "gotovost": "visoka", "razlog": "split word"},
 "un jim": {"odlocitev": "ok"},
 "na pravi": {"odlocitev": "odvisno", "mesta": {"100@12.3@40": {"ok": true, "novo": "napravi", "gotovost": "srednja", "razlog": "..."}, "57@8.1@5": {"ok": false}}},
 "spotni sem": {"odlocitev": "nejasno", "razlog": "context unclear"}}
```

`gotovost`: "visoka" or "srednja". `razlog`: a few words (not needed for ok).

Decide by reading, not with a script. Helper scripts or temporary files: put
them in a folder named after your input (e.g. `/tmp/dvobesedne-<NAME>/`);
other agents run in parallel.

Check before finishing with a short Python script: the output parses as JSON,
has one entry per input pair, and every `odvisno` lists all ids of that pair.
Final report: ONE short line with the counts per decision only, no examples.
