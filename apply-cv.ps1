# ============================================================
# apply-cv.ps1 — src/cv.json'daki değişiklikleri yayınlar:
#   1. python src/build.py  (cv/*.html + cv/*.pdf + index.html; tek kaynak: src/cv.json)
#   2. git commit + push
#
# Eski akış (CV Editör artifact'inden indirilen HTML'leri kopyalama +
# Chrome ile elle PDF alma) kaldırıldı: cv/*.html artık üretilen dosya,
# elle uygulanan kopya bir sonraki build'de ezilir. Metin sadece
# src/cv.json'da değişir.
#
# Kullanım: apply-cv.bat'a çift tıkla (veya: powershell -File apply-cv.ps1)
# Anahtarlar: -NoPdf (PDF üretme, hızlı önizleme), -NoGit (commit/push atla)
# ============================================================
param(
  [switch]$NoPdf,
  [switch]$NoGit
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $MyInvocation.MyCommand.Path

# WeasyPrint, GTK3 DLL'lerini bu değişkenle bulur (bkz. CLAUDE.md)
$gtkBin = 'C:\Program Files\GTK3-Runtime Win64\bin'
if (-not $env:WEASYPRINT_DLL_DIRECTORIES -and (Test-Path $gtkBin)) {
  $env:WEASYPRINT_DLL_DIRECTORIES = $gtkBin
}

# python bul — WindowsApps'teki store stub'ı gerçek kurulum değildir, atla
$python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $python -or $python -like '*WindowsApps*') {
  $python = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
}
if (-not (Test-Path $python)) {
  Write-Host 'python bulunamadi. Python kurup tekrar dene.'
  exit 1
}

$buildArgs = @((Join-Path $repo 'src\build.py'))
if ($NoPdf) { $buildArgs += '--no-pdf' }
& $python @buildArgs
if ($LASTEXITCODE -ne 0) {
  Write-Host 'Build basarisiz (tasma uyarisina bak) - commit yapilmadi.'
  exit 1
}

if (-not $NoGit) {
  Push-Location $repo
  try {
    git add src/cv.json cv/cv-en.html cv/cv-tr.html cv/cv-en.pdf cv/cv-tr.pdf index.html
    $staged = git diff --cached --name-only
    if (-not $staged) { Write-Host 'Degisiklik yok, commit atlandi.'; exit 0 }
    git commit -m 'Update CV (build from cv.json)'
    git push
    Write-Host 'Commit ve push tamamlandi.'
  } finally { Pop-Location }
}
