@echo off
title KM 18 - deixe esta janela aberta
cd /d "%~dp0"
call npm run local
echo.
echo O site foi fechado. Se houve erro, a mensagem esta acima.
pause
