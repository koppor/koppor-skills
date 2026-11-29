#!/usr/bin/env python3
"""Mechanical final checks of a paper: abbreviations, "??", leftover TODOs, LaTeX log.

Usage:
  python -X utf8 paper_check.py paper.pdf [--log paper.log] [--tex main.tex ...]
                                          [--known API,URL] [--final]

Reads the PDF with PyMuPDF (pip install pymupdf) or, if that is missing, with pdftotext.
Prints findings as Markdown. Exit code 1 if there is at least one finding that blocks, else 0.
The abbreviation part is a candidate list: an agent or the author decides each entry.
"""
import argparse
import re
import shutil
import subprocess
import sys
from collections import defaultdict

# Abbreviations that need no introduction in most venues. Extend with --known.
KNOWN = set("""
PDF URL URI HTTP HTTPS HTML XML JSON YAML API CPU GPU RAM OS IT ID UI GUI CLI IDE SDK
IEEE ACM DOI ISBN ISSN LNCS USA UK EU OK AI RQ CC BY SA ND NC MIT GPL
""".split())

# Looks like an abbreviation: starts with a letter, 2 to 10 characters, at least two upper-case
# letters, and at least as many upper-case as lower-case letters (IaC yes, JabRef no).
TOKEN = re.compile(r"(?<![A-Za-z0-9\-/.])([A-Z][A-Za-z0-9]{1,9})(?![A-Za-z0-9])")


def is_abbreviation(tok):
    upper = sum(c.isupper() for c in tok)
    lower = sum(c.islower() for c in tok)
    return upper >= 2 and upper >= lower


def base(tok):
    """Plural 'PSMs' counts as 'PSM'."""
    return tok[:-1] if tok.endswith("s") and tok[:-1].isupper() and len(tok) > 2 else tok


def pdf_pages(path):
    try:
        import pymupdf
    except ImportError:
        pymupdf = None
    if pymupdf:
        with pymupdf.open(path) as doc:
            return [page.get_text() for page in doc]
    if shutil.which("pdftotext"):
        out = subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
        return out.split("\f")
    sys.exit("Need PyMuPDF (pip install pymupdf) or pdftotext.")


def cut_references(pages):
    """Drop everything from the last 'References' / 'Bibliography' heading on."""
    heading = re.compile(r"^\s*(\d+\.?\s+)?(References|Bibliography|Literatur(verzeichnis)?)\s*$",
                         re.M)
    for i in range(len(pages) - 1, -1, -1):
        hits = list(heading.finditer(pages[i]))
        if hits and i >= len(pages) // 2:
            return pages[:i] + [pages[i][:hits[-1].start()]]
    return pages


def context(text, start, end, width=60):
    left = text[max(0, start - width):start]
    right = text[end:end + width]
    return re.sub(r"\s+", " ", f"{left}[{text[start:end]}]{right}").strip()


def initials_match(abbr, words_before):
    """True if the letters of abbr appear in order in the words before '(ABBR)'."""
    hay = " ".join(words_before).lower()
    pos = 0
    for ch in abbr.lower():
        if not ch.isalnum():
            continue
        pos = hay.find(ch, pos)
        if pos < 0:
            return False
        pos += 1
    return True


def check_abbreviations(pages, known):
    uses = defaultdict(list)    # abbr -> [(page, offset, context)]
    intros = defaultdict(list)  # abbr -> [(page, offset, context, plausible)]
    for pno, text in enumerate(pages, start=1):
        for m in TOKEN.finditer(text):
            tok = m.group(1)
            if not is_abbreviation(tok):
                continue
            abbr = base(tok)
            if abbr in known:
                continue
            before = text[max(0, m.start() - 120):m.start()]
            after = text[m.end():m.end() + 6]
            entry = (pno, m.start(), context(text, m.start(), m.end()))
            # "long form (ABBR)" or "long form (ABBR, ...": introduction
            if re.search(r"\(\s*$", before) and re.match(r"s?\s*[),;:]", after):
                words = re.findall(r"[A-Za-z][A-Za-z\-]*", before)[-(len(abbr) + 4):]
                intros[abbr].append(entry + (initials_match(abbr, words),))
            # "ABBR (long form)": introduction in reverse order
            elif re.match(r"s?\s*\(\s*[A-Za-z]", text[m.end():m.end() + 8]):
                inside = text[m.end():m.end() + 120].split(")")[0]
                words = re.findall(r"[A-Za-z][A-Za-z\-]*", inside)
                if len(words) >= 2 and initials_match(abbr, words):
                    intros[abbr].append(entry + (True,))
                else:
                    uses[abbr].append(entry)
            else:
                uses[abbr].append(entry)

    never, late, once, twice, doubtful = [], [], [], [], []
    for abbr in sorted(set(uses) | set(intros)):
        u, i = uses.get(abbr, []), intros.get(abbr, [])
        if not i:
            never.append((abbr, len(u), u[0]))
            continue
        first_intro = i[0]
        if u and (u[0][0], u[0][1]) < (first_intro[0], first_intro[1]):
            late.append((abbr, u[0], first_intro))
        if not u:
            once.append((abbr, first_intro))
        if len(i) > 1:
            twice.append((abbr, i))
        if not first_intro[3]:
            doubtful.append((abbr, first_intro))
    return never, late, once, twice, doubtful


def check_markers(pages, final):
    findings = []
    patterns = [
        (r"\?\?+", "unresolved reference or citation", True),
        (r"\[\s*\?\s*\]", "unresolved citation", True),
        (r"Error! Reference source not found", "broken Word cross-reference", True),
        (r"\b(TODO|FIXME|XXX|TBD|tbd)\b|\bTodo( \d+)?:", "leftover marker", final),
        (r"\b[Ll]orem ipsum\b", "placeholder text", True),
    ]
    for pno, text in enumerate(pages, start=1):
        for pat, what, blocks in patterns:
            for m in re.finditer(pat, text):
                findings.append((pno, what, context(text, m.start(), m.end(), 40), blocks))
    return findings


def check_log(path):
    findings = []
    patterns = [
        r"LaTeX Warning: Reference `[^']*' on page \d+ undefined",
        r"LaTeX Warning: Citation `[^']*' on page \d+ undefined",
        r"Package (natbib|biblatex) Warning: Citation .* undefined",
        r"LaTeX Warning: Label `[^']*' multiply defined",
        r"LaTeX Warning: There were undefined references",
        r"LaTeX Warning: Label\(s\) may have changed",
        r"Package hyperref Warning: .*destination with the same identifier",
        r"^! .*",
    ]
    with open(path, encoding="utf-8", errors="replace") as f:
        log = f.read()
    # The log wraps at 79 characters; join wrapped lines for matching.
    log = re.sub(r"(?<=.{79})\n", "", log)
    for pat in patterns:
        for m in re.finditer(pat, log, re.M):
            findings.append(m.group(0).strip()[:160])
    return sorted(set(findings))


def check_tex(paths):
    findings = []
    macro = re.compile(r"\\(todo|comment|note|placeholder|fixme|missingfigure)\b(\[[^\]]*\])?\{")
    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as f:
            for lno, line in enumerate(f, start=1):
                code = re.sub(r"(?<!\\)%.*", "", line)
                if re.search(r"\\(re)?newcommand|\\def\b|\\NewDocumentCommand", code):
                    continue
                m = macro.search(code)
                if m:
                    findings.append(f"{path}:{lno}: `{code.strip()[:100]}`")
    return findings


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("pdf")
    ap.add_argument("--log", help="LaTeX .log of the build that produced the PDF")
    ap.add_argument("--tex", nargs="*", default=[], help=".tex sources to scan for \\todo etc.")
    ap.add_argument("--known", default="", help="comma-separated abbreviations to skip")
    ap.add_argument("--final", action="store_true",
                    help="final-final version: TODO markers and \\todo block")
    args = ap.parse_args()

    known = KNOWN | {k.strip() for k in args.known.split(",") if k.strip()}
    all_pages = pdf_pages(args.pdf)
    pages = cut_references(all_pages)
    blocking = 0

    print(f"# Mechanical check: {args.pdf}\n")
    print(f"{len(all_pages)} pages, body checked up to page {len(pages)}"
          f" (references excluded from the abbreviation check).\n")

    markers = check_markers(all_pages, args.final)
    print("## Unresolved references and leftover markers\n")
    if not markers:
        print("None.\n")
    for pno, what, ctx, blocks in markers:
        blocking += blocks
        print(f"- p. {pno}: {what}{'' if blocks else ' (allowed before the final version)'}:"
              f" `{ctx}`")
    print()

    if args.log:
        log = check_log(args.log)
        print("## LaTeX log\n")
        print("None.\n" if not log else "\n".join(f"- `{x}`" for x in log) + "\n")
        blocking += len(log)

    if args.tex:
        tex = check_tex(args.tex)
        print("## Author notes in the sources\n")
        print("None.\n" if not tex else "\n".join(f"- {x}" for x in tex) + "\n")
        if args.final:
            blocking += len(tex)

    never, late, once, twice, doubtful = check_abbreviations(pages, known)
    print("## Abbreviations (candidates, decide each one)\n")
    print("### Never expanded\n")
    print("No `long form (ABBR)` found anywhere. Either introduce it at the first use, or it is"
          " a name (product, venue, standard) that needs none.\n")
    for abbr, n, (pno, _, ctx) in never:
        print(f"- **{abbr}** ({n}x, first p. {pno}): `{ctx}`")
    print("\n### Used before the introduction\n")
    for abbr, (upno, _, uctx), (ipno, _, ictx, _) in late:
        print(f"- **{abbr}**: used p. {upno} `{uctx}`; introduced p. {ipno} `{ictx}`")
    print("\n### Introduced but never used again\n")
    for abbr, (pno, _, ctx, _) in once:
        print(f"- **{abbr}** (p. {pno}): `{ctx}`")
    print("\n### Introduced more than once\n")
    for abbr, items in twice:
        print(f"- **{abbr}**: p. " + ", ".join(str(i[0]) for i in items))
    print("\n### Introduction to verify (long form does not match the letters)\n")
    for abbr, (pno, _, ctx, _) in doubtful:
        print(f"- **{abbr}** (p. {pno}): `{ctx}`")
    blocking += len(late)

    print(f"\nBlocking findings: {blocking} (abbreviation candidates under 'never expanded'"
          " are not counted).")
    sys.exit(1 if blocking else 0)


if __name__ == "__main__":
    main()
