@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Teste no celular - Tunel publico
taskkill /F /IM cloudflared.exe >nul 2>&1
if exist cloudflared_out.txt del cloudflared_out.txt

if not exist ".venv\Scripts\python.exe" (
  echo Ambiente nao encontrado. Rode primeiro o instalar_e_testar.bat
  pause
  exit /b 1
)

echo ============================================================
echo   TESTE NO CELULAR - endereco publico temporario
echo ============================================================
echo.

REM 1) Baixar o cloudflared (so na primeira vez) — curl e rapido; PowerShell e o reserva
set "CF_URL=https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
if not exist "cloudflared.exe" (
  echo [1/3] Baixando o cloudflared ^(~70 MB, aguarde^)...
  curl -L --fail --silent --show-error -o cloudflared.exe "%CF_URL%"
)
if not exist "cloudflared.exe" (
  echo     curl indisponivel, tentando pelo PowerShell...
  powershell -NoProfile -Command "$ProgressPreference='SilentlyContinue'; try { Invoke-WebRequest -Uri $env:CF_URL -OutFile 'cloudflared.exe' -UseBasicParsing } catch { Write-Host $_; exit 1 }"
)
if not exist "cloudflared.exe" (
  echo.
  echo ERRO ao baixar o cloudflared. Verifique a conexao com a internet / firewall.
  pause
  exit /b 1
)

REM 2) Subir um servidor SO PARA O TESTE, na porta 8800, aceitando o host do tunel
echo [2/3] Subindo o servidor de teste (porta 8800)...
set "ALLOWED_HOSTS=*"
set "DEBUG=False"
set "SECURE_SSL_REDIRECT=False"
REM cloudflared conecta de 127.0.0.1 e repassa o IP real em CF-Connecting-IP
set "PROXIES_CONFIAVEIS=127.0.0.1"
start "Servidor de teste (porta 8800)" ".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8800 --insecure
timeout /t 3 >nul

REM 3) Abrir o tunel publico
echo [3/3] Abrindo o tunel publico...
echo.
echo ============================================================
echo   O ENDERECO PUBLICO vai aparecer abaixo, nesta forma:
echo       https://algumas-palavras.trycloudflare.com
echo.
echo   No celular, use esse endereco + /r/7fJyN7HnDsrfUtNO
echo   Exemplo:
echo       https://algumas-palavras.trycloudflare.com/r/7fJyN7HnDsrfUtNO
echo.
echo   >>> Para ENCERRAR o teste: feche esta janela.  <<<
echo   (isso desliga o tunel e fecha a exposicao)
echo ============================================================
echo.
cloudflared.exe tunnel --url http://127.0.0.1:8800 > cloudflared_out.txt 2>&1
echo.
echo Tunel encerrado.
pause
