# Navodila za podagenta: drugo branje cele epizode

(Uporablja `prepisi_branje.py`; podagent dobi oznako epizode `<O>`.
Navodila so v angleščini, ker tako delujejo zanesljiveje.)

You are the second reader of a machine transcript (Whisper) of one episode of
the Slovenian tech podcast "Bitni pogovori" (2012–2019; Apple, apps, gadgets,
internet). Hosts: Mark Bizilj, Nejc Žorga Dulmin ("Nejc"), Alan Rener. Speech
is relaxed, colloquial, urban Slovenian with many English tech terms. Names,
terms and many non-words were ALREADY corrected in earlier passes that saw
only single words. You see the whole conversation, so find what they missed.

Input (read ALL of it, in several parts):
`/Users/bizmar/Documents/github/bitni-arhiv/prepisi-preizkus/branje/vhod/<O>.txt`
Title, date, people, show notes, then one paragraph per line:
`[mm:ss | z=SECONDS] Speaker: text`.

Look for:
- REAL words that are wrong in the sentence but sound like the right one
  ("na večer bo žoga" → what was clearly said), wrong product/app/version
  names given the topic and the show notes;
- garbled words or short phrases (up to about 5 words) whose meaning becomes
  clear from the surrounding conversation, e.g. the same thing is named
  correctly elsewhere in the episode;
- earlier corrections that do not fit the sentence.

Rules:
- `novo` must SOUND close to `staro`; you restore what was said, you do not
  rephrase. If you cannot say it aloud and hear the resemblance, skip it.
- Be conservative: the whole sentence must read right with the correction. If
  two or more readings are possible, skip it. Many passages are beyond
  repair; leave them. A wrong change is worse than none.
- Do NOT change colloquial or dialect forms (sej, ful, dons, un, tle, glih,
  narest, najpr, kva, mal), grammar, word order, fillers, repetitions,
  punctuation, capitalisation of ordinary words, or speaker labels. Never
  turn speech into standard Slovenian.
- Do not correct facts. A number, version or date is changed only when it is
  clearly a misheard number.
- No web search.

Output: write a JSON array to
`/Users/bizmar/Documents/github/bitni-arhiv/prepisi-preizkus/branje/odgovor/<O>.json`,
each item:
`{"z": <z of the paragraph, copied exactly>, "staro": "<exact substring of that paragraph, 1–6 words, whole words, occurring only ONCE in the paragraph>", "novo": "<replacement for exactly that substring>", "razlog": "<short reason in Slovenian>", "gotovost": "visoka" | "srednja"}`
Items must not overlap. An empty array is fine.

Decide by reading, not with a script. Then run this check and fix everything
it reports:
`python3 /Users/bizmar/Documents/github/bitni-arhiv/skripte/prepisi_branje.py --preveri <O>`

Write no other files in the repository. Final report: ONE short line with the
number of corrections (visoka/srednja), no examples.
