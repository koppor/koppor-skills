# Academic register: words to avoid in a paper, and what to write instead

Collected from feedback on seminar papers in software engineering (2026). Each row says how it is found:

- **terminology** — the `terms` list of `textlint-rule-terminology` in `assets/textlintrc.json`.
  In LaTeX it matches single words only (the latex2e parser yields one node per word), so
  multi-word entries such as "a lot of" or "and colleagues" fire in Markdown and plain text, not in
  `.tex`; check those by hand
- **write-good** — already flagged by the `write-good` rule (weasel words, passive voice, wordiness)
- **manual** — depends on context; no tool can decide it

## Person and tone

| Avoid | Write instead | Why | Found by |
|---|---|---|---|
| I, my, me | This paper ..., this work ... | A paper does not report the author's personal view. | manual (a pattern for "I" would also hit Section I and Table I) |
| I think, I believe | This paper argues ..., the results suggest ... | Same; and the claim needs evidence, not belief. | terminology |
| don't, can't, it's, ... | do not, cannot, it is | Contractions are informal. | terminology |
| struggle, suffer, pain, fight with | report problems with, find X difficult, need effort for | Emotional; not the tone of a paper. | manual |
| a lot of, lots of | many, much, or the number | Informal and vague. | terminology |
| way more, way better | much more, considerably better | Informal. | terminology |
| nowadays | today, currently, as of 2026 | Informal; a year is more precise. | terminology |
| newbies, new comers | novices, newcomers | Informal or misspelt. | terminology |
| and colleagues | et al. | Convention for citing a work with three or more authors. | terminology |

## Vague words

| Avoid | Write instead | Why | Found by |
|---|---|---|---|
| various, several, many, few, some | the number, or the names | The reader cannot check "several". | write-good (except "some") |
| very, extremely, quite, fairly, relatively | drop it, or give the number | Intensifiers without content. | write-good |
| significantly, substantially | the effect size; "significantly" only for a statistical test, with the test named | "Significant" has a statistical meaning. | write-good |
| huge, tiny, vast | the number | Same. | write-good |
| clearly, obviously | drop it, or give the evidence | If it is clear, the sentence does not need the word. | write-good |
| dozens, hundreds, tons of, a bunch of, countless | the number, with the source that gives it | Informal; and often the cited source does not say it. | manual |
| comparable | comparable with respect to ... (name the criteria) | Comparable in what? | manual |
| evidence | evidence of what, from which study | Unclear scope. | manual |
| gains | which measure, how measured | A gain needs a metric. | manual |

## Terms of the field

| Avoid | Write instead | Why | Found by |
|---|---|---|---|
| workflow (for a development process) | process | "Process" is the established term in software engineering; "workflow" is fine for a concrete CI workflow or BPMN. | manual |
| a term from the title that never appears again | define it, cite it, use it | Every term in the title has to be introduced in the text. | manual |
| two words for one thing (binary / executable / machine code; author / developer / reader) | one term, defined once | The reader assumes two words mean two things. | manual |
| "X is also a problem", "another issue is" | name all points first, then one paragraph per point | Points added one by one show that the structure is missing. | manual |
| X et al. found / report / show (as sentence subject, sentence after sentence) | the finding, with the reference at the end: "... in two of three studies [3], [7]." | The paper should be organized by content, not by authors. | manual |
| on the other hand (without "on the one hand") | however, in contrast | Half of a pair. | manual |

## Phrases and word lists

- **Academic Phrasebank** (University of Manchester): phrases by function, e.g. describing methods,
  being critical, comparing and contrasting. <https://www.phrasebank.manchester.ac.uk/>
- **Academic Word List** (Coxhead 2000): 570 word families that are frequent in academic texts across
  disciplines. Victoria University of Wellington:
  <https://www.wgtn.ac.nz/lals/resources/academicwordlist>
- **Academic Vocabulary List** (Gardner and Davies 2014): a newer list built from the academic part
  of the Corpus of Contemporary American English. <https://www.academicvocabulary.info/>

These lists say what to use. The tables above say what to avoid.
