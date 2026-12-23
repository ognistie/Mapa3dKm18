# gera todas as pecas dos corpos pedidos (padrao: os quatro), quatro processos por vez
cd "$(dirname "$0")/../.."; B=(H1 M1 H2 M2); [ $# -gt 0 ] && B=("$@"); L=.cache/km18/roupa; mkdir -p $L; k=0
vai(){ bash /tmp/b.sh "$@" > "$L/log_$3_$4.txt" 2>&1; grep -h "^EXP\|Error\|line " "$L/log_$3_$4.txt"; }
for c in "${B[@]}"; do
  for g in "roupa.py camiseta polo camisa futebol regata" "roupa.py moletom jaqueta manga_longa cropped vestido" "roupa.py jeans social jogger bermuda" "roupa.py short legging saia tenis corrida bota sapatilha chinelo" "cabelo.py curto topete crespo longo rabo coque trancas" "cabelo.py bone capacete capacete_moto oculos fone mochila" "corpos.py"; do set -- $g; f=$1; shift; vai scripts/unreal/$f -- $c "$@" & k=$((k+1)); [ $((k%4)) = 0 ] && wait; done; done; wait; echo FIM
