---
name: find-reference
description: Find a citable source for one claim or sentence of a scientific text by asking scienceOS (app.scienceos.ai) through the Claude in Chrome browser extension, then verify every returned DOI and year at doi.org and report the candidates with what each one actually supports. Use when the author asks "do we have a reference for this?", "what can I cite for X?", a claim in a draft has no citation, or a related-work paragraph needs sources, without the author having to name scienceOS or the browser.
license: MIT
---

# Find a reference for a claim

One claim in, a short list of verified candidates out. The search runs in scienceOS in the author's
own Chrome, where the author is logged in. No API key is needed.

For a whole related-work section or a systematic search, this skill is the lookup step, not the
method: run it once per claim, or use a literature-review skill and call this for the gaps.

## Requirements

- The Claude in Chrome extension is connected (tools `mcp__claude-in-chrome__*`).
- The author is logged in at <https://app.scienceos.ai>. If the page shows a login form, stop and
  ask the author to log in. Never type credentials.

## Workflow

1. **Look at home first.** Search the `.bib` files of the paper for an entry that already supports
   the claim (keywords, then title words). An entry the authors already cite beats a new one.
2. **State the claim.** Take the sentence as written. Note its strength: "the established
   technique" needs a source that says so, or several foundational ones; "a technique" needs less.
3. **Check for confidential content.** The question leaves the machine and is stored in the
   author's scienceOS chat history. Send only the claim, generalized. Send nothing from an
   unpublished result, a thesis with a non-disclosure notice, or a review under confidentiality.
4. **Ask scienceOS** (see "Driving scienceOS").
5. **Verify every candidate** (see "Verify"). scienceOS output is a lead, not a citation.
6. **Report** in the output format. Do not edit the draft or the `.bib` file unless asked.

## Driving scienceOS

1. Open a new tab, go to `https://app.scienceos.ai`. It redirects to `/chat` with the box
   "Ask anything" at the bottom.
2. Click the box, type the question, press Enter. The default mode ("Go deep", model "Best") is
   fine. Do not start the question inside a project unless the author names one.
3. Wait. An answer takes one to two minutes. While it runs, the page shows "Thinking" and a
   stop button. Read the page text (`get_page_text`) every 30 to 60 seconds until the lines
   "sources" and "Citation network" appear below the answer; then it is complete.
4. Read the answer with `get_page_text`, not from a screenshot.
5. Close the tab. The chat stays in the author's history under "Chats"; say so in the report.

Question template:

```text
Which seminal or highly cited papers or textbooks support the claim that <claim>?
List the primary sources with year and DOI.
```

Ask for primary sources. Without that, the answer lists recent papers that merely repeat the claim
in their introduction.

If the answer is thin, ask one follow-up in the same chat, for example for exact quotations and
page numbers of the strongest source. Stop after two follow-ups and report what is there.

## Verify

For each candidate with a DOI, fetch the registered metadata:

sh:

```sh
curl -sL -H "Accept: text/x-bibliography; style=apa" "https://doi.org/10.1145/361598.361623"
```

PowerShell:

```powershell
(Invoke-WebRequest -Headers @{Accept = "text/x-bibliography; style=apa"} `
  -Uri "https://doi.org/10.1145/361598.361623").Content
```

Compare authors, title, venue, and year with what scienceOS said. Differences seen in practice:

- The year is the year of the talk or preprint, not of the publication (Dijkstra's THE paper:
  answered 1967, published 1968).
- The DOI belongs to a repository copy or technical report, not to the published version. The
  registered year is then the upload year. Look for the published version and cite that.
- Books come without DOI. Verify them through the publisher or a library catalogue and record the
  ISBN.

Then check the support itself:

- Read the abstract, and the passage if the text is accessible. Does the source state the claim,
  or only something near it (information hiding instead of abstraction)? Record which.
- A source that only repeats the claim in its introduction is weak. Prefer the source it cites.
- Never put a quotation or page number into the report that you have not read in the source.

For the BibTeX entry use JabRef's `jabkit` skill (DOI to BibTeX) when it is installed, otherwise
`curl -sL -H "Accept: application/x-bibtex" https://doi.org/<doi>`.

## Output

```markdown
Claim: "<sentence>"

| # | Source (verified at doi.org) | DOI | Supports the claim | Checked |
| --- | --- | --- | --- | --- |
| 1 | <authors, year, title, venue> | <doi> | directly / related: <what it says> | abstract / passage read / metadata only |

Recommendation: <which one or two to cite, and whether the sentence should be weakened to fit them>
Already in the .bib: <keys, or none>
Dropped: <candidates that failed verification, with reason>
scienceOS chat: "<chat title>" in the author's history, asked on <date>
```

If no candidate states the claim as strongly as the sentence does, say so and propose a wording
that the sources carry. Do not stretch a source.

## Without the browser extension

Say that Chrome is not connected and fall back to a web search for the same question. Mark the
result as not from scienceOS. The verification steps stay the same.
