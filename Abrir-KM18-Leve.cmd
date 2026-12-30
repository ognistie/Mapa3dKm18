@echo off
title KM 18 leve - deixe esta janela aberta
cd /d "%~dp0"
where node >nul 2>nul || (echo Falta o Node.js 24. Instale por https://nodejs.org e abra de novo. & pause & exit /b 1)
if not exist node_modules call npm ci
call npm run leve
echo.
echo O site foi fechado. Se houve erro, a mensagem esta acima.
pause
