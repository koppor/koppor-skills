# Checklist for a paper before it leaves the authors

Go through every item in order. An item passes only with evidence: the output of a command, or the
page and line you looked at. "Looks fine" is not evidence. Mark each item `pass`, `fail`, or
`n.a.` with a reason.

Stage tells from when on the item must pass:

- **every**: every build that someone else reads (co-author, supervisor).
- **submit**: the version that goes to the venue.
- **final**: the final-final version (camera-ready, or the submission if no revision follows).

## A Build and references

| # | Stage | Item | How to check |
| --- | --- | --- | --- |
| A1 | every | The document builds without errors | build log; skill `read-tex-log` |
| A2 | every | No `??` in the PDF (undefined reference or citation) | `paper_check.py`, section "Unresolved references" |
| A3 | every | No `[?]` and no "Error! Reference source not found" | `paper_check.py` |
| A4 | every | No undefined references or citations, no multiply defined labels in the log | `paper_check.py --log` |
| A5 | every | The build was run until the log no longer says "Label(s) may have changed" | `paper_check.py --log` |
| A6 | submit | Every figure, table, and listing is referenced in the text, and referenced before or on the page where it appears | search each `\label` of a float for a `\ref`; look at the PDF |
| A7 | submit | Every bibliography entry is cited, every citation has an entry | BibTeX or Biber log (`.blg`) |

## B Abbreviations

Run `paper_check.py` first. Its list is a list of candidates; decide each one by reading the
place. Then read for what the script cannot see (B4 to B7).

| # | Stage | Item | How to check |
| --- | --- | --- | --- |
| B1 | every | Every abbreviation is introduced at its first use in the body as `long form (ABBR)` | script, "Never expanded" and "Used before the introduction" |
| B2 | every | An abbreviation that is only stated, never expanded, is either a name that needs no expansion in this venue (product, standard, organization) or gets its long form | script, "Never expanded"; decide each entry and write down the decision |
| B3 | every | The abstract stands alone: an abbreviation used there is introduced there, and again in the body | read the abstract; "Introduced more than once" is correct for exactly this case |
| B4 | every | The long form does not appear before the introduction without the abbreviation, and no abbreviation appears whose long form is used earlier but never connected to it | for each abbreviation search the long form in the text before its first use |
| B5 | submit | After the introduction the abbreviation is used, not the long form again (exceptions: headings, captions that must stand alone, start of a new major part if the venue wants it) | search the long form after the introduction |
| B6 | submit | An abbreviation introduced but used fewer than three times is removed in favour of the long form | script, "Introduced but never used again"; count the uses |
| B7 | submit | No abbreviation is introduced in a heading or a caption only | read headings and captions |
| B8 | submit | Plural and case are consistent (`APIs`, not `API's`; `IaC`, not `IAC`) | script lists spellings separately; search variants |

Two failures that a quick read misses, both from a real draft:

- "the CIM → PIM → PSM chain": three abbreviations in one phrase, none introduced, although the
  long form of one of them was used earlier in the text.
- "languages such as ATL [10]": the abbreviation is stated with a citation and never expanded.
  A citation does not replace the long form.

## C Text

| # | Stage | Item | How to check |
| --- | --- | --- | --- |
| C1 | every | Spelling, grammar, and style are checked | skill `prose-check-tex` or `prose-check-markdown` |
| C2 | submit | One term per concept; no synonym for a defined term | list the defined terms, search their variants |
| C3 | submit | Numbers in abstract, introduction, evaluation, and conclusion agree | collect every number with its place, compare |
| C4 | submit | The contributions listed in the introduction are the ones the conclusion reports | compare both lists |
| C5 | submit | Every claim that needs a source has one | read; skill `find-reference` for the gaps |
| C6 | submit | Evaluation and replicability reporting is complete (threats to validity, data availability, GenAI statement, replication package) | a replicability check, if such a skill is installed |
| C7 | every | No heading is directly followed by a lower-level heading: a section that has subsections starts with at least one sentence that outlines them | search the source for a sectioning command directly after another; read the table of contents against the text |

## D Figures, tables, listings

| # | Stage | Item | How to check |
| --- | --- | --- | --- |
| D1 | submit | Every figure is readable at print size; the smallest text is not smaller than the caption font | render the pages, look at them |
| D1a | submit | All text in all figures has one printed size and regular weight. Its relation to the caption font follows the template: never larger than the caption (a figure with larger text looks too heavy), and as close to it as the widest figure allows | render the pages and compare figure text with the captions; compare fonts across figures |
| D2 | submit | Diagrams follow their notation (UML, BPMN, ...) | compare with the specification, element by element |
| D3 | submit | Nothing runs into the margin (overfull boxes, wide tables, long URLs, listings) | log (`Overfull \hbox`), rendered pages |
| D4 | submit | Captions say what is shown and stand alone | read the captions without the text |

## E Venue

| # | Stage | Item | How to check |
| --- | --- | --- | --- |
| E1 | submit | Template and page limit of the venue are met | call for papers; page count of the PDF |
| E2 | submit | Double-blind: no author names, affiliations, acknowledgments, funding numbers, identifying self-citations, repository links, or PDF metadata | search the PDF text; PDF properties |
| E3 | submit | Required statements are present (data availability, GenAI use, conflicts of interest, funding) | call for papers; search the PDF |
| E4 | submit | Bibliography entries are complete and uniform (authors, venue, year, DOI); no entry twice | read the reference list; skill `jabkit` to check the library |

## F Final-final version

| # | Stage | Item | How to check |
| --- | --- | --- | --- |
| F1 | final | No `TODO`, `FIXME`, `TBD`, or rendered author note in the PDF | `paper_check.py --final` |
| F2 | final | No `\todo`, `\comment`, `\note`, `\placeholder` left in the sources | `paper_check.py --final --tex <files>` |
| F3 | final | Draft aids are off: line numbers, margin notes, `draft` option, watermarks (unless the venue asks for line numbers) | rendered pages; preamble |
| F4 | final | Camera-ready: authors, affiliations, ORCID, acknowledgments, and funding are back in; anonymized links are replaced by the real ones | compare with the submitted version |
| F5 | final | Every link in the paper resolves; artifacts have a persistent identifier | request each URL and DOI |
| F6 | final | Fonts are embedded and the PDF passes the venue's checker | `pdffonts`, the venue's tool |
| F7 | final | Copyright or license notice of the venue is in place | first page |
