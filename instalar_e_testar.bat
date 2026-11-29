@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================================
echo   Sistema de Captura de IP - instalacao e teste
echo ============================================================
echo.

REM 1) Ambiente virtual
if not exist ".venv\Scripts\python.exe" (
  echo [1/5] Criando ambiente virtual...
  py -3 -m venv .venv 2>nul || python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
  echo.
  echo ERRO: nao foi possivel criar o ambiente virtual.
  echo Verifique se o Python 3.11+ esta instalado e no PATH.
  echo.
  pause
  exit /b 1
)
set "PY=.venv\Scripts\python.exe"

echo [2/5] Instalando dependencias (pode demorar na 1a vez)...
"%PY%" -m pip install --upgrade pip >nul
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 ( echo. & echo ERRO ao instalar dependencias. & pause & exit /b 1 )

echo [3/5] Preparando banco de dados...
"%PY%" manage.py migrate
"%PY%" manage.py criar_perfis

echo [4/5] Criando dados de teste e link...
"%PY%" manage.py criar_dados_teste

echo [5/5] Iniciando o servidor...
echo.
echo   Abra no navegador o LINK DE TESTE mostrado acima.
echo   Painel:  http://127.0.0.1:8000/painel/
echo   Login admin: a senha esta no arquivo CREDENCIAIS_TESTE.txt
echo.
echo   Para parar o servidor: feche esta janela ou pressione Ctrl+C.
echo ============================================================
"%PY%" manage.py runserver
pause
