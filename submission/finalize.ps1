# After `node build_deck.js`: add fade transitions, embed fonts, export a PDF (needs PowerPoint on Windows).
$src = Join-Path $PSScriptRoot "NeuroRoute_SNH26_submission.pptx"
$tmp = Join-Path $PSScriptRoot "NeuroRoute_SNH26_submission_embedded.pptx"
$pdf = Join-Path $PSScriptRoot "NeuroRoute_SNH26_submission.pdf"
$pp = New-Object -ComObject PowerPoint.Application
$d = $pp.Presentations.Open($src, $false, $false, $false)
foreach ($s in $d.Slides) { $s.SlideShowTransition.EntryEffect = 3849; $s.SlideShowTransition.Duration = 0.6 }   # fade smoothly
$d.SaveAs($tmp, 24, -1)   # .pptx with TrueType fonts embedded
$d.SaveAs($pdf, 32)       # PDF
$d.Close(); $pp.Quit()
Move-Item -Force $tmp $src
