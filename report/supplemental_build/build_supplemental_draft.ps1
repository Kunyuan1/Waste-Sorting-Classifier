$ErrorActionPreference = 'Stop'
$spec = Join-Path $PSScriptRoot 'supp_spec.json'     # written by supplemental_content.py
$out  = Join-Path (Split-Path $PSScriptRoot -Parent) 'supplemental.docx'
$pdf  = Join-Path (Split-Path $PSScriptRoot -Parent) 'supplemental_first_draft.pdf'
if (Test-Path $out) { throw 'supplemental.docx already exists; not overwriting' }

$blocks = Get-Content -Raw -Encoding UTF8 $spec | ConvertFrom-Json

$word = New-Object -ComObject Word.Application
$alreadyOpen = $word.Documents.Count
$doc = $word.Documents.Add()
$sel = $word.Selection
foreach ($m in 'TopMargin', 'BottomMargin', 'LeftMargin', 'RightMargin') { $doc.PageSetup.$m = 72 }
$doc.Styles.Item('Normal').Font.Name = 'Calibri'
$doc.Styles.Item('Normal').Font.Size = 11
$doc.Styles.Item('Normal').ParagraphFormat.SpaceAfter = 6

function Write-Runs($text) {
    # **bold** and `code` inline; everything else plain
    $parts = [regex]::Split($text, '(\*\*.+?\*\*|`.+?`)')
    foreach ($part in $parts) {
        if ($part -eq '') { continue }
        if ($part.StartsWith('**') -and $part.EndsWith('**')) {
            $sel.Font.Bold = 1; $sel.TypeText($part.Substring(2, $part.Length - 4)); $sel.Font.Bold = 0
        } elseif ($part.StartsWith('`') -and $part.EndsWith('`')) {
            $old = $sel.Font.Name; $sel.Font.Name = 'Consolas'; $sel.TypeText($part.Trim('`')); $sel.Font.Name = $old
        } else { $sel.TypeText($part) }
    }
}

function Start-Para($style) { $sel.Style = $doc.Styles.Item($style); $sel.Font.Bold = 0; $sel.Font.Italic = 0 }

foreach ($b in $blocks) {
    if ($b.title)    { Start-Para 'Title'; $sel.Font.Size = 20; $sel.TypeText($b.title); $sel.TypeParagraph() }
    elseif ($b.subtitle) { Start-Para 'Subtitle'; $sel.TypeText($b.subtitle); $sel.TypeParagraph() }
    elseif ($b.h1)   { Start-Para 'Heading 1'; $sel.TypeText($b.h1); $sel.TypeParagraph() }
    elseif ($b.h2)   { Start-Para 'Heading 2'; $sel.TypeText($b.h2); $sel.TypeParagraph() }
    elseif ($b.p)    { Start-Para 'Normal'; Write-Runs $b.p; $sel.TypeParagraph() }
    elseif ($b.bullets) {
        foreach ($item in $b.bullets) { Start-Para 'List Bullet'; Write-Runs $item; $sel.TypeParagraph() }
    }
    elseif ($b.ref)  {
        Start-Para 'Normal'; $sel.ParagraphFormat.LeftIndent = 24; $sel.ParagraphFormat.FirstLineIndent = -24
        $sel.Font.Size = 10; $sel.TypeText($b.ref); $sel.TypeParagraph()
        $sel.ParagraphFormat.LeftIndent = 0; $sel.ParagraphFormat.FirstLineIndent = 0; $sel.Font.Size = 11
    }
    elseif ($b.code) {
        Start-Para 'Normal'; $sel.ParagraphFormat.LeftIndent = 18
        $sel.Font.Name = 'Consolas'; $sel.Font.Size = 9
        $sel.TypeText(($b.code -replace "`n", [string][char]11))
        $sel.TypeParagraph()
        $sel.ParagraphFormat.LeftIndent = 0; $sel.Font.Name = 'Calibri'; $sel.Font.Size = 11
    }
    elseif ($b.image) {
        Start-Para 'Normal'; $sel.ParagraphFormat.Alignment = 1
        $pic = $sel.InlineShapes.AddPicture($b.image)
        $pic.LockAspectRatio = -1; $pic.Width = [double]$b.width * 72
        $sel.TypeParagraph(); $sel.ParagraphFormat.Alignment = 0
        Start-Para 'Caption'; $sel.TypeText($b.caption); $sel.TypeParagraph()
    }
    elseif ($b.table) {
        Start-Para 'Normal'
        $rows = $b.table.Count; $cols = $b.table[0].Count
        $t = $doc.Tables.Add($sel.Range, $rows, $cols)
        $t.Style = 'Table Grid'
        for ($r = 1; $r -le $rows; $r++) { for ($c = 1; $c -le $cols; $c++) {
            $cell = $t.Cell($r, $c).Range
            $cell.Text = [string]$b.table[$r - 1][$c - 1]
            $cell.Font.Size = 9.5
            $cell.ParagraphFormat.SpaceAfter = 0
        } }
        $t.Rows.Item(1).Range.Font.Bold = 1
        $t.Rows.Item(1).Shading.BackgroundPatternColor = 15132390   # light grey
        $t.AutoFitBehavior(1); $t.AutoFitBehavior(2)
        $sel.EndKey(6) | Out-Null
        Start-Para 'Caption'; $sel.TypeText($b.caption); $sel.TypeParagraph()
    }
}

$doc.SaveAs2($out, 16)
$doc.ExportAsFixedFormat($pdf, 17)
"pages: " + $doc.ComputeStatistics(2)
$doc.Close()
if ($alreadyOpen -eq 0 -and $word.Documents.Count -eq 0) { $word.Quit() }
"saved $out"
