#!/bin/bash
# Importa os GLB em sequencia e reinicia SOMENTE o editor iniciado aqui quando ele passa de 11 GB. Uso: bash Scripts/importa_tudo.sh lotes_00 ...
cd "$(dirname "$0")/.."
abre() { rm -f Saved/Bridge/ready Saved/Bridge/in/*; MSYS_NO_PATHCONV=1 powershell -NoProfile -File Abrir-Editor.ps1 -Automacao -Extra:"-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry" | grep -oE '[0-9]+' > Saved/editor.pid; for i in $(seq 1 240); do [ -f Saved/Bridge/ready ] && return; sleep 1; done; echo "editor nao respondeu"; exit 1; }
fecha() { powershell -NoProfile -Command "Stop-Process -Id $(cat Saved/editor.pid) -Force -EA SilentlyContinue; Start-Sleep 3"; }
vazio() { echo "import unreal; unreal.EditorLoadingAndSavingUtils.new_blank_map(False); unreal.SystemLibrary.collect_garbage()" > Saved/vazio.py; python Scripts/send.py Saved/vazio.py 120 > /dev/null; }  # mapa vazio poupa memoria
[ "$REABRE" = 1 ] && { fecha; abre; vazio; }
vazio
for a in "$@"; do
  (echo "EM_LOTE=True; ARQ=['$a']"; cat Scripts/02_importa.py) > Saved/i_$a.py
  python Scripts/send.py Saved/i_$a.py 900 | tail -3
  m=$(powershell -NoProfile -Command "[int]((Get-Process -Id $(cat Saved/editor.pid)).PrivateMemorySize64/1MB)"); echo "  editor $m MB"
  [ "$m" -gt 9500 ] && { fecha; abre; vazio; }
done
(echo "EM_LOTE=False; ARQ=[]"; cat Scripts/02_importa.py) > Saved/i_fim.py; python Scripts/send.py Saved/i_fim.py 900 | tail -3; echo FIM
