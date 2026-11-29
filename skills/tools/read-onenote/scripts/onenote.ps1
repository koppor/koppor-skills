<#
.SYNOPSIS
  Read OneNote notebooks through the COM interface of OneNote desktop. Read-only.

.DESCRIPTION
  Run with Windows PowerShell 5.1 (powershell.exe). PowerShell 7 (pwsh) fails with
  "Unexpected HRESULT has been returned from a call to a COM component".

  No arguments            list notebooks and their sections
  -Notebook [-Section]    list pages (indented by sub-page level, with last-modified date)
  -Page <wildcard>        print matching pages as Markdown (needs -Notebook and -Section)
  -Link <onenote: link>   print the page a "Copy Link to Page" link points to
  -Find <text>            full-text search (Windows Search index), optionally below -Notebook
  -OutDir <dir>           write one .md file per page instead of printing
  -Xml                    print the raw page XML instead of Markdown
#>
param(
  [string]$Notebook,
  [string]$Section,
  [string]$Page,
  [string]$Link,
  [string]$Find,
  [string]$OutDir,
  [switch]$Xml
)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

if ($PSVersionTable.PSVersion.Major -ge 6) {
  Write-Error 'Run this script with Windows PowerShell 5.1: powershell.exe -NoProfile -ExecutionPolicy Bypass -File onenote.ps1 ...'
}

try {
  $on = New-Object -ComObject OneNote.Application
} catch {
  Write-Error "OneNote desktop is not available through COM: $($_.Exception.Message)"
}

function Get-Ns([xml]$doc) {
  $ns = New-Object System.Xml.XmlNamespaceManager($doc.NameTable)
  $ns.AddNamespace('one', $doc.DocumentElement.NamespaceURI)
  return , $ns
}

function Get-XPathLiteral([string]$s) {
  if ($s -notmatch "'") { return "'$s'" }
  return 'concat(' + (($s -split "'" | ForEach-Object { "'$_'" }) -join ', "''", ') + ')'
}

# The text of a paragraph is an HTML fragment. Keep links, bold, and italics; drop the rest.
function Convert-Fragment([string]$html) {
  if (-not $html) { return '' }
  $t = $html -replace "`r?`n", ' '
  $t = [regex]::Replace($t, '(?is)<a\s[^>]*?href="([^"]*)"[^>]*>(.*?)</a>', {
      param($m)
      $text = [regex]::Replace($m.Groups[2].Value, '<[^>]+>', '')
      $href = $m.Groups[1].Value
      # A link whose text is the URL stays a bare URL; angle brackets would not survive the tag removal below.
      if ($text -eq $href) { $href } else { "[$text]($href)" }
    })
  $t = [regex]::Replace($t, "(?is)<span\s[^>]*?font-weight:\s*bold[^>]*>(.*?)</span>", '**$1**')
  $t = [regex]::Replace($t, "(?is)<span\s[^>]*?font-style:\s*italic[^>]*>(.*?)</span>", '*$1*')
  $t = $t -replace '(?i)<br\s*/?>', ' '
  $t = [regex]::Replace($t, '<[^>]+>', '')
  return [System.Net.WebUtility]::HtmlDecode($t).Trim()
}

function Convert-Children($node, [int]$depth, $ns) {
  $lines = @()
  $indent = '  ' * $depth
  foreach ($oe in $node.SelectNodes('one:OE', $ns)) {
    $text = (($oe.SelectNodes('one:T', $ns) | ForEach-Object { Convert-Fragment $_.InnerText }) -join '')
    $number = $oe.SelectSingleNode('one:List/one:Number', $ns)
    $marker = if ($number) { '1.' } else { '-' }
    $tag = $oe.SelectSingleNode('one:Tag', $ns)
    if ($tag) {
      $box = if ($tag.completed -eq 'true') { '[x] ' } else { '[ ] ' }
      $text = $box + $text
    }
    if ($text) { $lines += "$indent$marker $text" }
    foreach ($table in $oe.SelectNodes('one:Table', $ns)) {
      $first = $true
      foreach ($row in $table.SelectNodes('one:Row', $ns)) {
        $cells = foreach ($cell in $row.SelectNodes('one:Cell', $ns)) {
          (($cell.SelectNodes('.//one:T', $ns) | ForEach-Object { Convert-Fragment $_.InnerText }) -join ' / ') -replace '\|', '\|'
        }
        $lines += "$indent| " + (@($cells) -join ' | ') + ' |'
        if ($first) { $lines += "$indent|" + (' --- |' * @($cells).Count); $first = $false }
      }
    }
    foreach ($image in $oe.SelectNodes('one:Image', $ns)) {
      $ocr = $image.SelectSingleNode('one:OCRData/one:OCRText', $ns)
      $ocrText = if ($ocr) { ($ocr.InnerText -replace '\s+', ' ').Trim() } else { '' }
      $lines += if ($ocrText) { "$indent- [image, recognized text: $ocrText]" } else { "$indent- [image]" }
    }
    foreach ($file in $oe.SelectNodes('one:InsertedFile', $ns)) {
      $lines += "$indent- [attached file: $($file.preferredName)]"
    }
    foreach ($children in $oe.SelectNodes('one:OEChildren', $ns)) {
      $lines += Convert-Children $children ($depth + 1) $ns
    }
  }
  return $lines
}

function Convert-PageToMarkdown([string]$pageId, [string]$name) {
  $content = ''
  $on.GetPageContent($pageId, [ref]$content, 0)
  if ($Xml) { return $content }
  $doc = [xml]$content
  $ns = Get-Ns $doc
  $out = @("# $name", '')
  foreach ($outline in $doc.SelectNodes('//one:Outline/one:OEChildren', $ns)) {
    $out += Convert-Children $outline 0 $ns
    $out += ''
  }
  return ($out -join "`n")
}

function Write-Page($pageNode) {
  $md = Convert-PageToMarkdown $pageNode.ID $pageNode.name
  if ($OutDir) {
    if (-not (Test-Path $OutDir)) { New-Item -ItemType Directory -Path $OutDir | Out-Null }
    $extension = if ($Xml) { '.xml' } else { '.md' }
    $file = Join-Path $OutDir ((($pageNode.name -replace '[\\/:*?"<>|]', '_').Trim()) + $extension)
    [System.IO.File]::WriteAllText($file, $md, (New-Object System.Text.UTF8Encoding($false)))
    "$file"
  } else {
    $md
  }
}

function Get-SectionPath($sectionNode) {
  $parts = @($sectionNode.name)
  $parent = $sectionNode.ParentNode
  while ($parent -and $parent.LocalName -eq 'SectionGroup') {
    $parts = @($parent.name) + $parts
    $parent = $parent.ParentNode
  }
  return ($parts -join ' / ')
}

# A link from "Copy Link to Page" names the notebook folder, the section file, and the page title.
if ($Link) {
  $decoded = [System.Uri]::UnescapeDataString($Link)
  if ($decoded -match '/([^/]+)/([^/#]+)\.one#(.*?)&section-id=') {
    $Section = $Matches[2]
    $Page = $Matches[3]
  } else {
    Write-Error 'Cannot parse the link. Expected onenote:...<notebook>/<section>.one#<page>&section-id=...'
  }
}

$hierarchyXml = ''
$on.GetHierarchy('', 4, [ref]$hierarchyXml)   # 4 = hsPages
$hierarchy = [xml]$hierarchyXml
$ns = Get-Ns $hierarchy
$notRecycled = 'not(ancestor::one:SectionGroup[@isRecycleBin="true"])'

if ($Find) {
  $start = ''
  if ($Notebook) {
    $nb = $hierarchy.SelectSingleNode("//one:Notebook[@name=$(Get-XPathLiteral $Notebook)]", $ns)
    if (-not $nb) { Write-Error "Notebook '$Notebook' not found." }
    $start = $nb.ID
  }
  $resultXml = ''
  $on.FindPages($start, $Find, [ref]$resultXml)
  $result = [xml]$resultXml
  $rns = Get-Ns $result
  foreach ($p in $result.SelectNodes('//one:Page', $rns)) {
    $sec = $p.ParentNode
    $nbName = $p.SelectSingleNode('ancestor::one:Notebook', $rns).name
    '{0} | {1} | {2}' -f $nbName, (Get-SectionPath $sec), $p.name
  }
  return
}

if (-not $Notebook -and -not $Section) {
  foreach ($nb in $hierarchy.SelectNodes('//one:Notebook', $ns)) {
    "$($nb.name)"
    foreach ($s in $nb.SelectNodes(".//one:Section[$notRecycled]", $ns)) {
      '  {0}  ({1} pages)' -f (Get-SectionPath $s), $s.SelectNodes('one:Page', $ns).Count
    }
  }
  return
}

$scope = if ($Notebook) { "//one:Notebook[@name=$(Get-XPathLiteral $Notebook)]" } else { '' }
$sectionFilter = if ($Section) { "[@name=$(Get-XPathLiteral $Section)]" } else { '' }
$sections = $hierarchy.SelectNodes("$scope//one:Section$sectionFilter[$notRecycled]", $ns)
if ($sections.Count -eq 0) { Write-Error "No section found for notebook '$Notebook', section '$Section'. Run without arguments to list them." }

if (-not $Page) {
  foreach ($s in $sections) {
    "## $($s.SelectSingleNode('ancestor::one:Notebook', $ns).name) | $(Get-SectionPath $s)"
    foreach ($p in $s.SelectNodes('one:Page', $ns)) {
      '{0}{1}  [{2}]' -f ('  ' * ([int]$p.pageLevel - 1)), $p.name, $p.lastModifiedTime.Substring(0, 10)
    }
  }
  return
}

$found = 0
foreach ($s in $sections) {
  foreach ($p in $s.SelectNodes('one:Page', $ns)) {
    if ($Link) { if ($p.name -ne $Page) { continue } }
    elseif ($p.name -notlike $Page) { continue }
    $found++
    Write-Page $p
  }
}
if ($found -eq 0) { Write-Error "No page matches '$Page'. List the pages with -Notebook and -Section." }
