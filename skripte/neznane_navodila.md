# Navodila za podagenta: neznane besede

(Uporablja `prepisi_neznane.py`; podagent dobi ime vhodne datoteke, npr.
`vhod-00-01`. Navodila so v angleščini, ker tako delujejo zanesljiveje.)

You are checking a machine transcript (Whisper) of the Slovenian tech podcast
"Bitni pogovori" (2012–2019; Apple, apps, gadgets, internet). Hosts: Mark
Bizilj (Twitter "bizmar"), Nejc Žorga Dulmin ("Nejc"), Alan Rener. Speech is
relaxed, colloquial, urban Slovenian (Ljubljana / central Slovenia) with many
English tech terms.

Input: `/Users/bizmar/Documents/github/bitni-arhiv/prepisi-preizkus/neznane/<NAME>.json`
(read it in full, in parts if needed). It is a list of WORDS that are in no
Slovenian or English dictionary and appear in several episodes. For each word:
`beseda` (lowercase key), `epizod` (number of episodes), `mesta` (every
occurrence: `id`, `datum` = episode date, `najdeno` = exact form, marked ⟦…⟧
in `sobesedilo` = surrounding transcript).

Most such words are FINE: the hosts' own colloquial speech, which the
transcript keeps as spoken. Your job is to find the words that are
misrecognitions by the speech recognizer.

For each word decide one of:

- `"domaca"` — colloquial / dialect / slang Slovenian as actually spoken
  (e.g. glih, zihar, ziher, tazga, mogo, neč, okol, kompu, naštimal, ful,
  fajn, skor, tle, tist, zmeram, kao, valjda, čaki, adio). KEEP AS IS. Do NOT
  turn colloquial pronunciation into standard Slovenian. Croatian/Serbian
  words used jokingly or as slang (kao, valjda, znači, dobar) are also kept.
- `"ok"` — a correct word the dictionary does not know: name, brand, app,
  English term, Slovenianised English (spoilat, updatat, šerat, appi),
  correct inflection of a foreign word, valid rare Slovenian word.
- `"napaka"` — at EVERY occurrence a misrecognition (a non-word in any
  variety of Slovenian, a garbled word, wrong spelling of a brand/English
  term like "iphoneu" → "iPhoneu", words wrongly joined or split like
  "vglavnem" → "v glavnem"). Give `novo`: the right form, same inflection
  as the sentence needs. It replaces the exact found text; capitalisation is
  adapted automatically at sentence start, so give the normal case.
- `"odvisno"` — differs by occurrence. Give `mesta`: an object keyed by
  occurrence id with `{"ok": true, "novo": "..."}` for occurrences to change
  and `{"ok": false}` for the rest. Every id of that word must be listed.

Rules:
- Correct only when you are confident from the context what was actually
  said. A garbled word whose intended meaning you cannot tell is
  `{"odlocitev": "nejasno"}` (left unchanged), not `"domaca"`. When in doubt, do not change:
  a wrong change is worse than no change.
- Do not "fix" grammar, word order or the speaker's mistakes; only what the
  recognizer got wrong.
- Era-dependent names: "OS X" / "Mac OS X" before mid-2016, "macOS" after;
  iPhone "X"/"XS" only from 2017. Use `datum`.
- `novo` may be several words, but changes only the marked word (no
  neighbouring words).

Output: write
`/Users/bizmar/Documents/github/bitni-arhiv/prepisi-preizkus/neznane/odgovor-<SUFFIX>.json`
where SUFFIX is the input name without `vhod-` (e.g. `vhod-00-01` →
`odgovor-00-01.json`): one JSON object with an entry for EVERY word:

```json
{"glih": {"odlocitev": "domaca"},
 "iphoneu": {"odlocitev": "napaka", "novo": "iPhoneu", "gotovost": "visoka", "razlog": "brand spelling"},
 "ajfoni": {"odlocitev": "odvisno", "mesta": {"100@12.3@40": {"ok": true, "novo": "iPhoni", "gotovost": "srednja", "razlog": "..."}, "57@8.1@5": {"ok": false}}},
 "zemljeviti": {"odlocitev": "nejasno", "razlog": "zemljevid? context unclear"}}
```

`gotovost`: "visoka" or "srednja". `razlog`: a few words (for napaka,
odvisno, nejasno).

Helper scripts or temporary files: put them in a folder named after your
input (e.g. `/tmp/<NAME>/`); other agents run in parallel.

Check before finishing with a short Python script: the output parses as JSON,
has one entry per input word, and every `odvisno` lists all ids of that word.
Reply in Slovenian with counts per decision and the 10 most notable
corrections.
