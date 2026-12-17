@echo off
cd /d "%~dp0"
if exist "JapaneseWordCard.exe" (
  start "" "JapaneseWordCard.exe"
) else (
  start "" pythonw "japanese_word_card.py"
)
