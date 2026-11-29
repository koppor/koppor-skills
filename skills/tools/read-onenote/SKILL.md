---
name: read-onenote
description: Read Microsoft OneNote notebooks, sections, and pages as Markdown through the local COM interface of OneNote desktop on Windows, without an MCP server, Microsoft Graph, or a login. Use when a task needs the content of a OneNote page, an onenote: link must be resolved, or notes must be searched or exported.
license: MIT
---

# Read OneNote

[`scripts/onenote.ps1`](scripts/onenote.ps1) reads what OneNote desktop has open: it lists
notebooks, sections, and pages, searches them, and prints pages as Markdown.
It only reads. It needs Windows and OneNote desktop (the Microsoft 365 app, not the web app).
OneNote starts in the background when it is not running.

## Run

Run the script with **Windows PowerShell 5.1** (`powershell.exe`).
In PowerShell 7 (`pwsh`), the COM call fails with
`Unexpected HRESULT has been returned from a call to a COM component`.
The same command line works from `pwsh`, `cmd`, and Git Bash:

```sh
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/onenote.ps1 <arguments>
```

| Arguments | Result |
| --- | --- |
| _(none)_ | All notebooks with their sections and page counts |
| `-Notebook N` | Pages of all sections of notebook `N` |
| `-Notebook N -Section S` | Pages of one section, indented by sub-page level, with the last-modified date |
| `-Notebook N -Section S -Page 'Tips*'` | Matching pages as Markdown (`-Page` is a wildcard pattern) |
| `-Link 'onenote:...'` | The page that a "Copy Link to Page" link points to |
| `-Find 'text'` | Full-text search, one `notebook \| section \| page` line per hit; add `-Notebook N` to narrow |
| `-OutDir DIR` | With `-Page` or `-Link`: write one `.md` file per page and print the paths |
| `-Xml` | With `-Page` or `-Link`: the raw page XML instead of Markdown |

Quote names with spaces. Start with the listing; guess no names.

## What the Markdown contains

- The outline as nested `-` items, numbered lists as `1.`.
- Links as `[text](url)`, including `onenote:` links to other pages. Bold and italics are kept.
- Tables as Markdown tables.
- To-do tags as `[ ]` and `[x]`.
- Images as `[image]`, with the text OneNote recognized in them when there is some.
  The picture itself is not exported.
- Attached files as `[attached file: name]`.

Colors, fonts, the position of outlines on the page, ink, and audio are dropped.
Use `-Xml` when one of these matters.

## Pitfalls

- **Only open notebooks are visible.** A notebook that exists in OneDrive but is not opened in
  OneNote desktop does not appear in the listing.
- **Sync state:** the script returns the local state. Changes made on another device appear
  after OneNote has synced.
- **`-Link` matches by name.** The `page-id` of a link is not the ID the COM interface uses.
  The script takes the section and the page title from the link and looks for exactly that
  title. Add `-Notebook N` when several notebooks have a section of that name.
  After a page was renamed, an old link does not resolve; list the section instead.
- **`https://onedrive.live.com/view.aspx?...` links** are for the browser.
  Use the `onenote:` link that is copied together with it.
- **Search** uses the Windows Search index. Without the index, `-Find` returns nothing,
  and it does not search text in images.
- **Password-protected sections** return no content until they are unlocked in OneNote.
- **Section groups** show up in the section path (`Group / Section`). `-Section` takes the plain
  section name; the recycle bin is skipped.

## Writing to OneNote

Not covered. The COM interface offers `UpdatePageContent`, but a wrong update destroys notes
that have no version control. Keep this skill read-only.

## Other platforms

On macOS and Linux there is no COM interface. The alternative is the Microsoft Graph API
(`/me/onenote/pages/{id}/content`), which needs an app registration and a login.
