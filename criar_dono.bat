@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Ambiente nao encontrado. Rode primeiro o instalar_e_testar.bat
  pause
  exit /b 1
)
".venv\Scripts\python.exe" manage.py criar_dono
echo.
echo As credenciais foram salvas em CREDENCIAIS_DONO.txt
pause
