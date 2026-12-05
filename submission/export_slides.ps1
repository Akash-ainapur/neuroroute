param([string]$Deck = "D:\Model\SPECTOV\submission\NeuroRoute_SNH26_submission.pptx", [string]$Out = "D:\Model\SPECTOV\submission\qa", [string]$Prefix = "r", [int[]]$Only = @())
New-Item -ItemType Directory -Force $Out | Out-Null
$pp = New-Object -ComObject PowerPoint.Application
$d = $pp.Presentations.Open($Deck, $true, $false, $false)
$n = $d.Slides.Count
for ($i = 1; $i -le $n; $i++) {
  if ($Only.Count -gt 0 -and -not ($Only -contains $i)) { continue }
  $d.Slides.Item($i).Export((Join-Path $Out ("{0}{1:D2}.png" -f $Prefix, $i)), "PNG", 1600, 900)
}
$d.Close(); $pp.Quit()
"exported $n slides"
