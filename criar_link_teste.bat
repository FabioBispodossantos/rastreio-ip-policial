@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Ambiente nao encontrado. Rode primeiro o instalar_e_testar.bat
  pause
  exit /b 1
)
".venv\Scripts\python.exe" manage.py criar_link_teste
echo.
echo O link acima foi salvo tambem em LINK_DE_TESTE.txt
pause
