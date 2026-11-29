---
name: paper-final-check
description: Go through a checklist for a scientific paper before it leaves the authors, with a script for the mechanical part, that is abbreviations introduced before use and never left unexpanded, no "??" and no undefined references or citations, no leftover TODOs and author notes in the final version, figures referenced, numbers consistent, venue rules, anonymization, and camera-ready items, and report each item as pass, fail, or not applicable with evidence. Use when a paper draft (PDF with LaTeX or Markdown sources) should get its final check before it goes to co-authors, is submitted, or becomes camera-ready, or when someone asks whether all abbreviations are introduced.
license: MIT
---

# Final check of a paper

The checklist is [`references/CHECKLIST.md`](references/CHECKLIST.md). The script
[`scripts/paper_check.py`](scripts/paper_check.py) does the mechanical part on the built PDF.
This skill reports. It changes the paper only when asked.

## Workflow

1. **Ask for the stage** if it is not clear: `every` (a build someone else reads), `submit`, or
   `final` (final-final version). Items of later stages are reported as "not yet required", not
   skipped silently.
2. **Build the paper** or make sure the PDF is newer than the sources. Check the PDF that will be
   sent, not an older one.
3. **Run the script** (below) and keep its output.
4. **Go through the checklist item by item, in order.** For every item write the result and the
   evidence. Do not summarize a section as "fine".
5. **Decide every abbreviation candidate** of the script by reading the place in the PDF. The
   script cannot tell a name from an abbreviation.
6. **Report** in the output format.

## Run the script

Needs Python with PyMuPDF (`pip install pymupdf`) or `pdftotext` on the path.

sh:

```sh
python -X utf8 scripts/paper_check.py paper.pdf --log paper.log --tex paper.tex sections/*.tex
```

PowerShell:

```powershell
python -X utf8 scripts\paper_check.py paper.pdf --log paper.log --tex paper.tex (Get-ChildItem sections\*.tex)
```

- `--final`: leftover markers (`TODO`, `FIXME`, `TBD`, rendered notes) and `\todo`-like macros in
  the sources count as blocking. Without it they are listed only.
- `--known API,REST`: abbreviations that need no introduction in this venue.
- Exit code 1 means at least one blocking finding.

What the abbreviation part reports, and what to do with it:

| Section of the output | Meaning | Decision |
| --- | --- | --- |
| Never expanded | no `long form (ABBR)` and no `ABBR (long form)` anywhere | introduce it at the first use, or record why it is a name that needs none |
| Used before the introduction | first use is on an earlier page or line than the introduction | move the introduction; the abstract is the exception (item B3) |
| Introduced but never used again | long form with abbreviation, then no use | drop the abbreviation |
| Introduced more than once | several `long form (ABBR)` | keep one in the abstract and one in the body |
| Introduction to verify | the words before `(ABBR)` do not contain its letters | read the place |

Noise to expect: affiliations on the first page, constants in listings, text inside figures, and
printed line numbers. Dismiss these with a word, do not leave them out of the report.

## Rules

- Evidence for every item. A check that was not run is reported as "not checked", with the reason.
- Read the PDF for the abbreviation items, not only the sources: macros, included files, and
  figures hide uses.
- A citation next to an abbreviation is not an introduction.
- Do not add a long form you are not sure of. Look it up in the cited source or ask.
- Do not remove TODOs to make the check pass. A TODO is resolved by its author or reported.

## Output

```markdown
# Final check: <paper>, stage <every|submit|final>, <date>

PDF: <file>, built <time>. Script exit code: <0|1>.

## Failed

| Item | Where | Finding | Proposed fix |
| --- | --- | --- | --- |
| B2 | p. 3 | "ATL" is stated with a citation, never expanded | "the Atlas Transformation Language (ATL) [10]" |

## Abbreviations decided

| Abbreviation | Decision | Reason |
| --- | --- | --- |
| AWS | no introduction | product name |

## Passed

- A2: script, no "??" on 45 pages.

## Not checked or not yet required

- F4: stage is `submit`.
```

Failed items first, ordered by the checklist. Give page and, for LaTeX, file and line.
