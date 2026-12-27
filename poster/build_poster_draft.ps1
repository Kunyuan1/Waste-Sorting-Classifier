# Builds the FIRST DRAFT of the poster (poster/poster.pptx, 48 x 36 in) by
# scripting PowerPoint, from the figures in poster/figures/ and the numbers in
# FINDINGS F20-F26. Kept as a record of how the draft was made: the author then
# edits poster.pptx by hand, so this script refuses to run if it already exists.
#
#   powershell -ExecutionPolicy Bypass -File poster/build_poster_draft.ps1
#
# AI assistance: written by Claude (Anthropic), 2026-11-28, at the author's
# request; the poster text is a draft for the author to revise. See SOURCES.md section 8.

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$proj   = Split-Path $PSScriptRoot -Parent
$pptx   = "$proj\poster\poster.pptx"
$pdf    = "$proj\poster\poster_first_draft.pdf"
if (Test-Path $pptx) { throw 'poster.pptx already exists; this script only creates the first draft and never overwrites edits' }

function RGB($r, $g, $b) { return $r + 256 * $g + 65536 * $b }
$INK     = RGB 11 11 11
$MUTED   = RGB 82 81 78
$BAND    = RGB 28 92 171     # dark blue
$TINT    = RGB 231 240 251   # light blue
$WHITE   = RGB 255 255 255
$FONT    = 'Segoe UI'

$app  = New-Object -ComObject PowerPoint.Application
while ($app.Presentations.Count -gt 0 -and $app.Presentations.Item(1).FullName -notlike '*.pptx') { $app.Presentations.Item(1).Close() }
$pres = $app.Presentations.Add(0)          # no window
$pres.PageSetup.SlideWidth  = 3456         # 48 in x 72 pt
$pres.PageSetup.SlideHeight = 2592         # 36 in
$slide = $pres.Slides.Add(1, 12)           # blank layout

function Set-Text($shape, $paras, $size, $bullets) {
    # paras: array of strings; "Lead|rest" makes "Lead" bold.
    $plain = @()
    foreach ($p in $paras) { $plain += ($p -replace '\|', '') }
    $tr = $shape.TextFrame.TextRange
    $tr.Text = ($plain -join "`r")
    $tr.Font.Name = $FONT; $tr.Font.Size = $size; $tr.Font.Color.RGB = $INK
    $tr.ParagraphFormat.SpaceAfter = [int]($size * 0.45)
    for ($i = 0; $i -lt $paras.Count; $i++) {
        $para = $tr.Paragraphs($i + 1)
        if ($bullets) {
            $para.ParagraphFormat.Bullet.Visible = -1
            $para.ParagraphFormat.Bullet.Character = 8226
            $para.IndentLevel = 1
        }
        $bar = $paras[$i].IndexOf('|')
        if ($bar -gt 0) { $para.Characters(1, $bar).Font.Bold = -1 }
    }
    if ($bullets) {
        $shape.TextFrame.Ruler.Levels(1).FirstMargin = 0
        $shape.TextFrame.Ruler.Levels(1).LeftMargin = [int]($size * 1.0)
    }
}

function Add-Box($x, $y, $w, $paras, $size, $bullets, $fill) {
    $s = $slide.Shapes.AddTextbox(1, $x, $y, $w, 50)
    $s.TextFrame.WordWrap = -1
    $s.TextFrame.AutoSize = 1
    $s.TextFrame.MarginLeft = 12; $s.TextFrame.MarginRight = 12
    $s.TextFrame.MarginTop = 10; $s.TextFrame.MarginBottom = 10
    if ($fill) { $s.Fill.Visible = -1; $s.Fill.ForeColor.RGB = $fill; $s.Line.Visible = -1; $s.Line.ForeColor.RGB = $BAND; $s.Line.Weight = 3 }
    Set-Text $s $paras $size $bullets
    return $s.Top + $s.Height
}

function Add-Heading($x, $y, $w, $text) {
    $s = $slide.Shapes.AddTextbox(1, $x, $y, $w, 60)
    $s.Fill.Visible = -1; $s.Fill.ForeColor.RGB = $BAND
    $s.TextFrame.WordWrap = -1; $s.TextFrame.AutoSize = 1
    $s.TextFrame.MarginLeft = 18; $s.TextFrame.MarginTop = 8; $s.TextFrame.MarginBottom = 8
    $tr = $s.TextFrame.TextRange
    $tr.Text = $text; $tr.Font.Name = $FONT; $tr.Font.Size = 44; $tr.Font.Bold = -1; $tr.Font.Color.RGB = $WHITE
    return $s.Top + $s.Height + 14
}

function Add-Pic($x, $y, $w, $path) {
    $img = [System.Drawing.Image]::FromFile($path)
    $h = $w * $img.Height / $img.Width
    $img.Dispose()
    $p = $slide.Shapes.AddPicture($path, 0, -1, $x, $y, $w, $h)
    return $p.Top + $p.Height
}

function Add-Caption($x, $y, $w, $text) {
    $s = $slide.Shapes.AddTextbox(1, $x, $y, $w, 40)
    $s.TextFrame.WordWrap = -1; $s.TextFrame.AutoSize = 1
    $tr = $s.TextFrame.TextRange
    $tr.Text = $text; $tr.Font.Name = $FONT; $tr.Font.Size = 24; $tr.Font.Italic = -1; $tr.Font.Color.RGB = $MUTED
    return $s.Top + $s.Height
}

# ---------------- Title band ----------------
$titleBar = $slide.Shapes.AddShape(1, 0, 0, 3456, 330)
$titleBar.Fill.ForeColor.RGB = $BAND; $titleBar.Line.Visible = 0
$t = $slide.Shapes.AddTextbox(1, 72, 40, 3312, 160)
$t.TextFrame.WordWrap = -1
$tr = $t.TextFrame.TextRange
$tr.Text = 'Which Bin? Sorting Waste Photos for the Region of Peel: a Human, Colour Rules, Deep Learning and an LLM Compared'
$tr.Font.Name = $FONT; $tr.Font.Size = 80; $tr.Font.Bold = -1; $tr.Font.Color.RGB = $WHITE
$t2 = $slide.Shapes.AddTextbox(1, 72, 230, 3312, 70)
$tr = $t2.TextFrame.TextRange
$tr.Text = 'Kunyuan Hu  ·  CSC211H5 Applied Artificial Intelligence Fundamentals  ·  University of Toronto Mississauga  ·  Fall 2026'
$tr.Font.Name = $FONT; $tr.Font.Size = 40; $tr.Font.Color.RGB = $WHITE

$top = 390; $gap = 54
$x1 = 72;   $w1 = 800
$x2 = $x1 + $w1 + $gap; $w2 = 1600
$x3 = $x2 + $w2 + $gap; $w3 = 3456 - 72 - $x3

# ---------------- Column 1 ----------------
$y = Add-Heading $x1 $top $w1 '1  Task and motivation'
$y = Add-Box $x1 $y $w1 @(
    'Input|: one 256 × 256 colour photo of a single waste item.',
    'Output|: the curbside stream, as in the Region of Peel: recycling (blue cart), organics (green cart) or garbage (grey cart).',
    'Why it matters|: wrong items contaminate recycling, and Peel tags carts with an "oops" sticker. Peel''s rules surprise people (foam cups are recyclable; coffee-cup lids are garbage) and changed in January 2026.',
    'Not disposal advice|: a simplified 3-bin scheme. Clothing, shoes and full aerosols, which Peel sends to drop-off, are labelled garbage.'
) 26 $true $null

$y = Add-Heading $x1 ($y + 30) $w1 '2  Data and evaluation'
$y = Add-Box $x1 $y $w1 @(
    'Data|: 14,500 photos of 29 item types [1], each type mapped to a bin by Peel''s rules [2, 3]. Tea bags dropped (mostly mislabelled).',
    'Split|: 70/15/15 by item type and photo style: 10,150 training, 2,146 validation, 2,204 test (69% recycling, 10% organics, 21% garbage).',
    'Metric: macro-F1|, the average of the three bins'' F1. Always answering "recycling" gets 69% accuracy but only 0.27 macro-F1.',
    'Fair test|: choices made on training and validation photos; each approach run once on the test set. The human labelled 45 test photos (15 per bin).',
    'Leak found and measured|: 1,048 test photos (48%) have the same picture in training, so every approach is also scored on the 1,156 without a copy.'
) 26 $true $null
$picW = 300
$yPic = Add-Pic ($x1 + 12) ($y + 6) $picW "$proj\report\figure1_ex011.png"
$null = Add-Caption ($x1 + $picW + 30) ($y + 60) ($w1 - $picW - 40) 'Example input: foam cups (test photo ex_011). Expected output: recycling.'
$y = $yPic

$y = Add-Heading $x1 ($y + 30) $w1 '3  The four approaches'
$y = Add-Box $x1 $y $w1 @(
    'All four get the same photo and give one of the same three bins.',
    'Human|: I labelled the 45 photos from memory, about 20 s each. Informed: I had studied Peel''s rules.',
    'Rule (OpenCV)|: average hue and saturation of the photo''s centre. Brown and vivid → organics; colourless → garbage; else recycling. Thresholds set on training photos.',
    'Deep learning (DL)|: MobileNetV2 pretrained on ImageNet [4], frozen, plus a new 64-unit layer and a 3-way output (82,179 trained weights). Hidden size chosen on validation.',
    'LLM|: Gemma 4 (gemma4:e4b) run locally with Ollama [5]. Photo attached, Peel''s rules in the prompt, answer forced to one of the 3 bins, temperature 0. Prompt v3 chosen on 150 validation photos.'
) 26 $true $null
$col1Bottom = $y

# ---------------- Column 2: results and examples ----------------
$y = Add-Heading $x2 $top $w2 '4  Results: macro-F1 of each approach'
$y = Add-Pic $x2 $y $w2 "$proj\poster\figures\results.png"
$y = Add-Box $x2 ($y + 6) $w2 @(
    'Deep learning is best|: 0.94 on all test photos, but 0.995 on photos it had seen a copy of and 0.89 on the rest. 0.89 is its fair score.',
    'Copies did not help the others|: the rule (0.43) and the LLM (0.61) never trained on photos and score the same with or without a copy.',
    'Human vs deep learning is undecided|: 0.91 vs 0.96 on the 45 shared photos, but the 95% interval for the difference is −0.06 to +0.15. An observed difference, not a win.'
) 27 $true $null

$y = Add-Heading $x2 ($y + 24) $w2 '5  Examples and failure patterns'
$y = Add-Pic $x2 $y $w2 "$proj\poster\figures\examples.png"
$y = Add-Box $x2 ($y + 4) $w2 @(
    'Human and rule|: trip on Peel''s rules (cup lids called recycling).',
    'Rule|: judges colour, not material (pale foam → garbage, brown cardboard → organics).',
    'LLM|: recognises items but follows habits from elsewhere (67 of 76 foam cups, 65 of 76 paper cups called garbage).',
    'DL|: rare errors (a magazine called garbage). Clothing counts as "garbage" only in our 3-bin scheme.'
) 26 $true $null
$col2Bottom = $y

# ---------------- Column 3: trade-offs, conclusion ----------------
$y = Add-Heading $x3 $top $w3 '6  Trade-offs and responsible use'
$tbl = $slide.Shapes.AddTable(5, 2, $x3, $y, $w3, 250)
$rows = @(@('Measured on a laptop CPU', 'Seconds per photo'), @('Human', 'about 20'), @('Rule', '0.005'), @('Deep learning', '0.17'), @('LLM (prompt v3 / v4)', '2.9–4.8 / about 9'))
for ($r = 1; $r -le 5; $r++) { for ($c = 1; $c -le 2; $c++) {
    $cell = $tbl.Table.Cell($r, $c).Shape.TextFrame.TextRange
    $cell.Text = $rows[$r - 1][$c - 1]; $cell.Font.Name = $FONT; $cell.Font.Size = 26
    if ($r -eq 1) { $cell.Font.Bold = -1 }
} }
$y = $tbl.Top + $tbl.Height + 12
$y = Add-Box $x3 $y $w3 @(
    'Cost and capacity|: all four ran on a laptop CPU, with no GPU and no fees. Deep learning sorts about 350 photos a minute; the LLM 12 to 21; a person about 3.',
    'Sustainability|: on the same laptop the LLM takes about 17 to 28× longer per photo than deep learning, so it uses that much more computing; its "thinking" mode is 19× slower again.',
    'Explainability|: the rule shows its numbers (the rose can was right only by default). Asking the LLM for a reason first (v4, tried after the test run) raised validation macro-F1 from 0.68 to 0.84 at 3× the time, and its reasons expose misrecognitions. DL gives no reason by itself.'
) 26 $true $null

$y = Add-Caption $x3 ($y + 10) $w3 'LLM prompt log: macro-F1 on 150 validation photos'
$pt = $slide.Shapes.AddTable(5, 2, $x3, $y + 4, $w3, 250)
$prow = @(@('v0: the three bins only', '0.557'), @('v2: + Peel''s sorting rules', '0.627'), @('v3: − "anything else → garbage" (tested)', '0.678'), @('v4: + reason before answer (after test)', '0.841'), @('v5: + "Peel differs from elsewhere"', '0.668'))
for ($r = 1; $r -le 5; $r++) { for ($c = 1; $c -le 2; $c++) {
    $cell = $pt.Table.Cell($r, $c).Shape.TextFrame.TextRange
    $cell.Text = $prow[$r - 1][$c - 1]; $cell.Font.Name = $FONT; $cell.Font.Size = 24
    if ($r -eq 4) { $cell.Font.Bold = -1 }
} }
$pt.Table.Columns(1).Width = $w3 - 150; $pt.Table.Columns(2).Width = 150
$pt.Table.FirstRow = 0
$y = $pt.Top + $pt.Height

$y = Add-Heading $x3 ($y + 30) $w3 '7  Conclusion'
$y = Add-Box $x3 $y $w3 @(
    'Recommendation|: use deep learning for a photo-based sorting aid. It is the most accurate on photos it has never seen (0.89), fast (0.17 s per photo on a laptop) and free to run.',
    'Main limitation|: trained and tested on web photos with many duplicates and a simplified 3-bin labelling, so accuracy on real kitchen photos is unknown, and no photo shows a hazard symbol.',
    'Next time|: remove duplicates before splitting, and test on my own phone photos.'
) 27 $true $TINT

$y = Add-Box $x3 ($y + 16) $w3 @(
    '[1] Alistair King. 2024. Recyclable and Household Waste Classification. Kaggle.  [2] Circular Materials. 2025. Peel Region.  [3] Region of Peel. 2026. Waste Sorter.  [4] Mark Sandler et al. 2018. MobileNetV2: Inverted Residuals and Linear Bottlenecks. In Proc. CVPR.  [5] Ollama. 2026. gemma4.  Full references, GenAI statement and details: supplemental report.'
) 22 $false $null
$col3Bottom = $y

"column bottoms (limit 2520): col1 {0:N0}, col2 {1:N0}, col3 {2:N0}" -f $col1Bottom, $col2Bottom, $col3Bottom

$pres.SaveAs($pptx)
$pres.SaveAs($pdf, 32)
$pres.Close()
"saved $pptx and draft PDF"
