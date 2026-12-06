param([string]$Arquivo, [string]$Saida)
New-Item -ItemType Directory -Force $Saida | Out-Null
Get-ChildItem $Saida -Filter "s*.png" | Remove-Item -Force
$ppt = New-Object -ComObject PowerPoint.Application
try {
  $apres = $ppt.Presentations.Open($Arquivo, $true, $false, $false)
  foreach ($s in $apres.Slides) { $s.Export((Join-Path $Saida ("s{0:D2}.png" -f $s.SlideIndex)), "PNG", 1600, 900) }
  "slides: $($apres.Slides.Count)"
  $apres.Close()
} finally { $ppt.Quit(); [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) }
