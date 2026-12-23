#!/bin/bash
# Com o editor aberto por Abrir-Editor.ps1 -Automacao: recria jogo, controle, mapa, pessoas e roteiro. Uso: bash Scripts/monta.sh [etapas]
cd "$(dirname "$0")/.."; (echo "ARQ=['vias_00']"; cat Scripts/02_importa.py) > Saved/i_vias_00.py
for e in ${@:-Scripts/04_jogo.py Scripts/05_controle.py Scripts/03_mapa.py Scripts/08_pessoas.py Scripts/07_roteiro.py}; do echo "== $e"; python Scripts/send.py $e 400 | grep -vE "bridge.py|~~~|^OK$" | cut -c1-600; done
