# Navodila za podagenta: ponavljajoče se napake (slovar)

(Uporablja `prepisi_slovar.py`; podagent dobi številko kosa `<NN>`.
Navodila so v angleščini, ker tako delujejo zanesljiveje.)

You are checking a machine transcript (Whisper) of the Slovenian tech podcast
"Bitni pogovori" (2012–2019; Apple, apps, gadgets, internet). Hosts: Mark
Bizilj (Twitter "bizmar"), Nejc Žorga Dulmin ("Nejc", Twitter "NejcD"),
Alan Rener. Speech is colloquial Slovenian with English tech terms.

In other episodes, careful reviewers corrected certain misrecognized forms
(e.g. "za ston" → "zastonj", "vvdc" → "WWDC"). The same wrong forms remain in
other episodes. For EACH place listed, decide whether the suggested
correction is right IN THIS CONTEXT.

Input: `/Users/bizmar/Documents/github/bitni-arhiv/prepisi-preizkus/slovar/vhod-<NN>.json`
(read it in full, in parts if needed). A list of places:
- `id`, `oznaka` (episode), `datum` (episode date — matters for era-dependent
  names, see below), `najdeno` (the exact text found, marked ⟦…⟧ in
  `sobesedilo`), `predlogi` (suggested replacements and the episodes where
  reviewers made them), `sobesedilo` (surrounding transcript).

Output: write `/Users/bizmar/Documents/github/bitni-arhiv/prepisi-preizkus/slovar/odgovor-<NN>.json`,
one JSON object with an entry for EVERY id in the input:

```json
{"994": {"ok": false, "razlog": "English speech: 'all 10s' = all iPhone X style"},
 "995": {"ok": true, "novo": "zastonj", "gotovost": "visoka", "razlog": "free"}}
```

- `ok: true` only if you are confident the marked text is a misrecognition
  and `novo` is what was said. `novo` replaces exactly the marked text
  `najdeno`: keep its case role (sentence start → capital letter), adapt
  inflection to the sentence if needed (e.g. "Slacku", "Gruberja"); it may
  differ from the suggestions when the context clearly needs another form.
- `gotovost`: "visoka" or "srednja". Use "srednja" when it is a judgement
  call. When in doubt, `ok: false` — a wrong change is worse than no change.
- `razlog`: a few words.

Watch out:
- Real words and names: "koda" (code), "serija/serijo" (series — but in
  context of the assistant it is Siri), "kino" (cinema — or "keynote"),
  "Marko" (a real name — or Marco Arment of ATP/Overcast/Instapaper),
  "nec"/"najc" (Nejc), "Alen" (Alan Rener or someone else). Decide from
  context only; if the context does not show it, `ok: false`.
- Era: Apple's desktop OS was "Mac OS X" / "OS X" until 2016 and "macOS"
  from mid-2016; "OS 10" may be "OS X" (Mac) or "iOS 10" (2016–2017) —
  use `datum` and context. iPhone "10S"/"10" is "XS"/"X" only for 2017+.
- English-language passages (e.g. guests speaking English): the English text
  may already be right ("all 10s", "itek" is never English).
- Do not change anything else; only decide these places.

Check before finishing: the output parses as JSON and has one entry per input
id (use a short Python script). Reply in Slovenian with counts (ok / not ok)
and the most notable rejections.

## Round 2 (`slovar2`)

If your prompt says "round 2", everything above applies with these changes:

- Paths: input `prepisi-preizkus/slovar2/vhod-<NN>.json`, output
  `prepisi-preizkus/slovar2/odgovor-<NN>.json`.
- The suggestions come from a second careful reading. Many are ordinary or
  colloquial Slovenian words that Whisper garbled ("spohaj" → "sploh",
  "predvsej" → "precej", "nijam" → "nimam", "jano" → "ja no").
- Keep colloquial speech as spoken: never turn a correct colloquial form into
  standard Slovenian (lih, lihkar, tko, sej, zihar, drgač, ful, tazga, pol).
  Only garbled forms are corrected, into the colloquial form that was said.
- Many marked words are also real words that may be right here ("možeš",
  "vredno", "upisal", "razno", "v hiši", "z iPhone", "zahar"). For these decide
  strictly from the sentence: `ok: true` only if the text as it stands makes no
  sense or is ungrammatical AND the replacement clearly fits.
- The replacement must fit the whole sentence: check the words right before and
  after the marked text, so nothing is doubled ("v v ozadju") or lost.
- Do not decide with a word list or a script: read each place.
- Reply with one line only: counts (ok / not ok).
