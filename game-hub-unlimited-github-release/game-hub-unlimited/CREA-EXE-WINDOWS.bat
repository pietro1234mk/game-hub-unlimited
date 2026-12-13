@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   GAME HUB UNLIMITED - CREA INSTALLER EXE
echo ============================================
echo.
where node >nul 2>nul
if errorlevel 1 (
  echo ERRORE: Node.js non e' installato.
  echo Installa Node.js LTS da https://nodejs.org/ e poi riapri questo file.
  pause
  exit /b 1
)
echo [1/2] Installazione delle dipendenze...
npm install
if errorlevel 1 (
  echo.
  echo ERRORE durante npm install. Controlla la connessione internet.
  pause
  exit /b 1
)
echo.
echo [2/2] Creazione dell'installer Windows...
npm run dist:win
if errorlevel 1 (
  echo.
  echo ERRORE durante la compilazione.
  pause
  exit /b 1
)
echo.
echo FATTO! Cerca i file Setup.exe e portable nella cartella release.
pause
