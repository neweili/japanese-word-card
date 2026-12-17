$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

python -m PyInstaller `
  --noconfirm `
  --clean `
  --onefile `
  --windowed `
  --name "JapaneseWordCard" `
  --add-data "words.csv;." `
  "japanese_word_card.py"

Copy-Item -LiteralPath (Join-Path $PSScriptRoot "words.csv") `
  -Destination (Join-Path $PSScriptRoot "dist\words.csv") -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot "THIRD_PARTY_NOTICES.md") `
  -Destination (Join-Path $PSScriptRoot "dist\THIRD_PARTY_NOTICES.md") -Force

Write-Host "Build complete: $PSScriptRoot\dist\JapaneseWordCard.exe"
