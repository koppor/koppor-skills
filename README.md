# koppor-skills

A curated collection of [Claude Code](https://claude.com/claude-code) **skills** for
document, TeX, notation, JabRef, and research workflows. Skills are grouped into categories under
`skills/<category>/<skill>/` and each is a self-contained `SKILL.md` (plus optional
scripts, assets, and references). The primary audience is the author, but every skill is
written to be agent-agnostic and reusable by anyone.

## Categories

| Category | Skill | What it does |
| --- | --- | --- |
| `documents` | [`prose-check-markdown`](skills/documents/prose-check-markdown/SKILL.md) | Check Markdown prose with **Vale**, **textlint**, **LanguageTool**, **typos**, **aspell**, and **markdownlint**, then report the findings or apply them as targeted edits. |
| `documents` | [`prose-check-tex`](skills/documents/prose-check-tex/SKILL.md) | Check LaTeX prose with **TeXtidote**, **textlint** (latex2e), **typos**, and **aspell**, then report the findings or apply them as targeted edits. |
| `documents` | [`prose-checks-ci`](skills/documents/prose-checks-ci/SKILL.md) | Set up spell checking and prose linting of LaTeX and Markdown in **GitHub Actions** with **aspell**, **TeXtidote**, **textlint**, **Vale**, **typos**, and **markdownlint**. |
| `tex` | [`compile-tex`](skills/tex/compile-tex/SKILL.md) | Compile LaTeX / plain TeX / ConTeXt to PDF via the `texlive/texlive` Docker image, with `danteev/texlive` as the fallback for PlantUML, Mermaid, Inkscape, and other non-TeX-Live tools. |
| `tex` | [`choose-latex-package`](skills/tex/choose-latex-package/SKILL.md) | Pick the LaTeX package for a problem (cross-references, TODOs, quotes, listings, tables, …) from the latextemplates **GADR** records and **latex-snippets** pages. |
| `tex` | [`read-tex-log`](skills/tex/read-tex-log/SKILL.md) | Summarize LaTeX `.log` files (errors, boxes, undefined refs/cites) with **texlogsieve**. |
| `tools` | [`run-with-gg`](skills/tools/run-with-gg/SKILL.md) | Run Java, Node.js, Gradle, **JBang** scripts and catalogs, or any GitHub release binary or jar without installing it, with **gg.cmd**. |
| `tools` | [`read-onenote`](skills/tools/read-onenote/SKILL.md) | Read **OneNote** notebooks, sections, and pages as Markdown through the local COM interface of OneNote desktop on Windows, without an MCP server. |
| `git` | [`magic-merge-commit`](skills/git/magic-merge-commit/SKILL.md) | Fix merge conflicts of a stacked pull request after its base branch was **squash-merged** into `main`, with a "magic" merge commit built by **jbang**. |
| `notations` | [`fmc`](skills/notations/fmc/SKILL.md) | Draw **FMC block diagrams** (agents, storages, channels, accesses) as native **PowerPoint** shapes with **python-pptx**, from a `.pptx` stencil or a Python library, exactly as on the FMC reference sheet. |
| `notations` | [`uml`](skills/notations/uml/SKILL.md) | Draw and check **UML 2.5.1** diagrams (class, object, sequence, activity, state machine, use case, communication, component, deployment) with the right arrowheads, triangles, and diamonds: checklist with spec clauses, **TikZ** styles, and a **python-pptx** library. |
| `research` | [`paper-final-check`](skills/research/paper-final-check/SKILL.md) | Go through a **checklist** before a paper leaves the authors: abbreviations introduced before use, no `??`, no undefined references, no leftover TODOs, venue and camera-ready items; a script does the mechanical part on the PDF. |
| `jabref` | _(maintained at JabRef)_ | BibTeX/biblatex management lives in [JabRef's own skills](https://github.com/JabRef/jabref/tree/main/skills/users): [`jabkit`](https://github.com/JabRef/jabref/blob/main/skills/users/jabkit/SKILL.md) (metadata lookup, DOI → BibTeX, consistency check, citation keys, search), `bibtex-library-management`, `pdf-to-bibtex`, `pdf-extract-references`. Not copied here. |
| `research` | [`find-reference`](skills/research/find-reference/SKILL.md) | Find a citable source for one claim by asking **scienceOS** through the Claude in Chrome extension, then verify every DOI and year at doi.org. |

## Install

These are plain skill folders — use whichever fits your setup:

- **Copy into Claude Code** — drop a skill directory into `~/.claude/skills/`, e.g.
  `~/.claude/skills/prose-check-markdown/`. Claude discovers it on the next session.
- **skills CLI** — install the whole repo and let telemetry index it:

  ```sh
  npx skills add koppor/koppor-skills
  ```

- **Clone** and reference the scripts directly (see each `SKILL.md` for exact commands).

Per-skill prerequisites (Node, Vale, Docker, JBang, …) are listed in the skill's own
`SKILL.md`.

## Listed on skills.sh

This repo is indexed by [skills.sh](https://www.skills.sh). The directory has no submit
form — it picks up public repos installed through the skills CLI. To (re)seed the index,
run `npx skills add koppor/koppor-skills` with telemetry enabled, then search, e.g.
[skills.sh/?q=vale](https://www.skills.sh/?q=vale).

## Repository layout

```
skills/
  <category>/
    <skill-name>/
      SKILL.md            # required: the skill (YAML frontmatter + Markdown body)
      scripts/            # optional: runnable helpers referenced from SKILL.md
      assets/             # optional: bundled configs / templates
      references/         # optional: deep-dive docs loaded on demand
README.md   LICENSE   CONTRIBUTING.md
```

## Contributing / authoring skills

Conventions for adding a skill or category are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Relationship to `koppor-tex-skills`

The standalone [`claude-tex-skills`](https://github.com/koppor/claude-tex-skills) plugin
marketplace (`koppor-tex-skills`) is archived. Its `compile-tex` skill lives here under
`skills/tex/` and is no longer mirrored — this repo is the only maintained copy.

## License

[MIT](LICENSE).
