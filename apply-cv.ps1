# ============================================================
# apply-cv.ps1 — CV Editör artifact'inden indirilen cv-en.html /
# cv-tr.html dosyalarını repoya uygular:
#   1. İndirilenler'deki en yeni cv-XX*.html dosyasını bulur, doğrular
#   2. cv\cv-XX.html üzerine kopyalar
#   3. PDF dışa aktarımı için Chrome'u açar (Ctrl+P, A4,
#      kenar boşluğu yok, arka plan grafikleri açık)
#   4. index.html'deki cv/cv-XX.pdf?v=N sürümünü artırır
#   5. git commit + push
# Kullanım: apply-cv.bat'a çift tıkla (veya: powershell -File apply-cv.ps1)
# Anahtarlar: -NoPdf (Chrome/PDF adımını atla), -NoGit (commit/push atla)
# ============================================================
param(
  [string]$DownloadsDir = (Join-Path $env:USERPROFILE 'Downloads'),
  [switch]$NoPdf,
  [switch]$NoGit
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $MyInvocation.MyCommand.Path
$applied = @()

foreach ($lang in 'en', 'tr') {
  $cand = Get-ChildItem -Path $DownloadsDir -File -ErrorAction SilentlyContinue |
          Where-Object { $_.Name -match "^cv-$lang.*\.(html|txt)$" } |
          Sort-Object LastWriteTime -Descending | Select-Object -First 1
  if (-not $cand) { Write-Host "[$lang] Indirilenler'de cv-$lang*.html (veya .txt) bulunamadi, atlandi."; continue }

  $content = [IO.File]::ReadAllText($cand.FullName)
  if ($content.IndexOf('<header class="band">') -lt 0 -or $content.IndexOf('SAVE_NAME') -lt 0) {
    Write-Host "[$lang] $($cand.Name) bir CV kaynak dosyasina benzemiyor, atlandi."
    continue
  }

  $target = Join-Path $repo "cv\cv-$lang.html"
  if ((Get-FileHash $cand.FullName).Hash -eq (Get-FileHash $target).Hash) {
    Write-Host "[$lang] $($cand.Name) mevcut dosyayla ayni, atlandi."
    continue
  }

  Write-Host "[$lang] $($cand.Name) ($($cand.LastWriteTime.ToString('dd.MM.yyyy HH:mm'))) -> cv\cv-$lang.html"
  $ok = Read-Host '  Uygulansin mi? (E/h)'
  if ($ok -and $ok.Trim().ToLower().StartsWith('h')) { continue }

  Copy-Item $cand.FullName $target -Force
  Rename-Item $cand.FullName ("applied-" + $cand.Name) -Force
  $applied += $lang
}

if (-not $applied) { Write-Host 'Uygulanacak degisiklik yok.'; exit 0 }

if (-not $NoPdf) {
  $chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
              "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
              "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") |
            Where-Object { Test-Path $_ } | Select-Object -First 1
  foreach ($lang in $applied) {
    $page = "file:///$(($repo -replace '\\','/'))/cv/cv-$lang.html"
    Write-Host "[$lang] Chrome aciliyor: Ctrl+P -> A4, kenar boslugu Yok, arka plan grafikleri ACIK -> 'cv\cv-$lang.pdf' uzerine kaydet."
    if ($chrome) { Start-Process $chrome $page } else { Start-Process $page }
  }
  Read-Host "PDF'leri kaydettikten sonra devam icin Enter'a bas" | Out-Null
}

$idx = Join-Path $repo 'index.html'
$html = [IO.File]::ReadAllText($idx)
foreach ($lang in $applied) {
  $rx = [regex]"cv/cv-$lang\.pdf\?v=(\d+)"
  $m = $rx.Match($html)
  if ($m.Success) {
    $n = [int]$m.Groups[1].Value + 1
    $html = $rx.Replace($html, "cv/cv-$lang.pdf?v=$n")
    Write-Host "[$lang] index.html: ?v=$($m.Groups[1].Value) -> ?v=$n"
  }
}
[IO.File]::WriteAllText($idx, $html, (New-Object Text.UTF8Encoding $false))

if (-not $NoGit) {
  Push-Location $repo
  try {
    foreach ($lang in $applied) { git add "cv/cv-$lang.html" "cv/cv-$lang.pdf" }
    git add index.html
    git commit -m "Update CV content ($($applied -join ', '))"
    git push
    Write-Host 'Commit ve push tamamlandi.'
  } finally { Pop-Location }
}
