# Inventário do bairro

Gerado por `scripts/inventario.py`. A lista completa, com uma linha por unidade, está em `docs/inventario.csv`.

- **Contorno pela planta**: a divisão do lote veio da planta fornecida (`km18.pdf`). Data e autoria da folha não foram confirmadas, e as medidas são estimativas. O restante vem de satélite.
- **Área da planta coberta**: parte da área construída na planta que tem construção no jogo.
- **Vista em imagem de rua**: fachada conferida só por consulta. Nenhuma imagem foi copiada.
- **Integrada**: já está no mapa do Unreal. **Validada**: alguém visitou a unidade dentro do jogo e registrou.
- As demais fachadas usam modelos do kit e são **provisórias**: não representam a construção real.

| Setor | Unidades | Contorno pela planta ou conferido | Área da planta coberta | Com estabelecimento | Vistas em imagem de rua | Desenho próprio | Integradas | Validadas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A2 | 46 | 100% | 92% | 2 | 0 | 0 | 0 | 0 |
| A3 | 88 | 100% | 91% | 4 | 0 | 0 | 0 | 0 |
| A4 | 130 | 95% | 91% | 1 | 0 | 0 | 0 | 0 |
| A5 | 118 | 98% | 94% | 6 | 0 | 0 | 0 | 0 |
| A6 | 35 | 43% | 93% | 10 | 0 | 0 | 0 | 0 |
| B2 | 204 | 97% | 93% | 8 | 0 | 0 | 0 | 0 |
| B3 | 307 | 97% | 92% | 2 | 0 | 0 | 0 | 0 |
| B4 | 303 | 95% | 93% | 3 | 0 | 0 | 0 | 0 |
| B5 | 188 | 95% | 95% | 15 | 0 | 0 | 0 | 0 |
| B6 | 10 | 100% | 89% | 2 | 0 | 0 | 0 | 0 |
| C2 | 111 | 95% | 88% | 13 | 0 | 0 | 0 | 0 |
| C3 | 280 | 99% | 92% | 11 | 0 | 0 | 0 | 0 |
| C4 | 267 | 96% | 92% | 12 | 0 | 0 | 0 | 0 |
| C5 | 106 | 97% | 97% | 24 | 0 | 0 | 0 | 0 |
| D1 | 73 | 63% | 91% | 1 | 0 | 0 | 0 | 0 |
| D2 | 197 | 98% | 89% | 35 | 0 | 0 | 0 | 0 |
| D3 | 208 | 94% | 84% | 18 | 0 | 0 | 0 | 0 |
| D4 | 195 | 93% | 91% | 37 | 0 | 0 | 0 | 0 |
| D5 | 23 | 100% | 100% | 6 | 0 | 0 | 0 | 0 |
| E1 | 25 | 100% | 84% | 0 | 0 | 0 | 0 | 0 |
| E2 | 275 | 93% | 89% | 42 | 4 | 4 | 0 | 0 |
| E3 | 261 | 98% | 90% | 20 | 0 | 0 | 0 | 0 |
| E4 | 158 | 97% | 93% | 40 | 5 | 5 | 0 | 0 |
| F2 | 238 | 99% | 90% | 45 | 5 | 5 | 0 | 0 |
| F3 | 252 | 96% | 91% | 11 | 5 | 5 | 0 | 0 |
| F4 | 171 | 95% | 90% | 40 | 8 | 9 | 0 | 0 |
| G2 | 186 | 97% | 91% | 19 | 0 | 0 | 0 | 0 |
| G3 | 84 | 88% | 93% | 15 | 0 | 0 | 0 | 0 |
| G4 | 31 | 97% | 86% | 3 | 0 | 0 | 0 | 0 |
| H1 | 5 | 100% | 85% | 0 | 0 | 0 | 0 | 0 |
| H2 | 33 | 97% | 90% | 3 | 0 | 0 | 0 | 0 |
| **Total** | 4608 | 95% | 91% | 448 | 27 | 28 | 0 | 0 |

![Mapa do inventário](imagens/inventario.png)

## Estabelecimentos sem lote

329 registros das bases públicas não têm lote no jogo: a coordenada não permite escolher uma construção com segurança, ou o ramo não tem loja de rua. Continuam na busca, na posição da fonte.

| Grupo | Sem lote |
| --- | ---: |
| Saúde | 148 |
| Serviços | 78 |
| Alimentação | 35 |
| Compras | 23 |
| Beleza | 23 |
| Veículos | 22 |
