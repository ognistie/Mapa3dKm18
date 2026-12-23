# KM 18 no Unreal Engine

Estado em 22/12/2026. É um jogo de navegador que roda neste computador: o Unreal desenha o mundo e a página mostra o vídeo, com a interface por cima. Nada é publicado na internet.

## Quem faz o quê

| Parte | Responsabilidade | Onde |
|---|---|---|
| Dados | catálogo único de locais e ruas, com fonte, data e estado de confirmação | `scripts/catalogo.py` → `public/data/catalogo.json` |
| Modelos | lotes, ruas, lojas, móveis, pessoas e texturas, com arquivos `.blend` editáveis | `scripts/unreal/` (Blender) → `art/unreal/` |
| Mundo e jogo | mapa, luz, personagem, câmera, colisão, portas, lojas por proximidade, rótulos no mundo | `unreal/KM18/Scripts/` → `Content/KM18` |
| Interface | busca, ficha, mapa pequeno, hora, qualidade, ajuda e avisos | `src/jogo/` (React) |
| Ponte | mensagens entre página e jogo: comandos vão, estado volta | `src/jogo/ponte.ts` e `BP_Controle` |
| Execução local | site, sinalização e Unreal, só em `127.0.0.1` | `scripts/local.mjs` |

O mapa antigo em MapLibre e Three.js foi preservado: abre em **Ajustes → Abrir o mapa de alagamentos** (ou `?mapa`). Ele cuida de alagamentos e não recebe os novos cenários.

## Abrir e usar

Requisitos: Windows, Unreal Engine 5.9 e placa compatível com DirectX 12. Num clone novo, rode primeiro `unreal/KM18/Preparar.ps1`: ele copia da engine instalada o conteúdo da Epic que não pode ser redistribuído. Depois regere as pessoas (última seção).

- Editor: abra `unreal/KM18/KM18.uproject` ou rode `Abrir-Editor.ps1`. O mapa inicial é `/Game/KM18/Maps/KM18`.
- Jogo em tela cheia, sem o editor: `Rodar-Jogo.ps1`.

| Ação | Controle |
|---|---|
| Andar / correr | WASD / Shift |
| Olhar ou girar a câmera | arrastar com o mouse |
| Zoom | roda do mouse |
| Interagir ou abrir a ficha do local | E |
| Alternar rua e vista aérea | V, ou os botões Rua e Aérea |
| Buscar | / (Esc fecha e limpa) |
| Toque (sem teste em aparelho) | dedo à esquerda anda, à direita olha |

A barra inferior controla rua ou aérea e a hora. A busca abre a ficha do local, com **Ir até a porta**. Enquanto se digita, as teclas não movem a pessoa. A interface fica na página: `Rodar-Jogo.ps1` abre só o mundo, para diagnóstico.

## Matriz visual

Em `art/unreal/entrega/`: `antes-depois-dia.jpg` e `antes-depois-noite.jpg` (mesmas câmeras, antes à esquerda; em `r04` e `r05` o local escolhido mudou), `r01`–`r09` (estado atual), `lojas-no-navegador.jpg` e `passeio.mp4` (71 s contínuos, gravados na página em tempo real).

| Categoria | O que mudou nesta etapa | O que ainda falta |
|---|---|---|
| Edificações | cores e acabamentos por lote, vãos profundos, muros com pintura e cartazes, coberturas menos manchadas | empenas cegas lisas; o desenho das fachadas não veio de levantamento |
| Ruas e calçadas | asfalto, calçada e sinalização refeitos; pátios de estacionamento | poucas marcas de uso |
| Vegetação | trepadeiras, canteiros e vasos | poucas espécies |
| Luz | noite escura com lojas e postes acesos; a mudança de hora assenta em cerca de 2 s perto da pessoa (eram cerca de 20 s) | céu noturno liso |
| Pessoas | pedestres com roupas variadas; atendentes nas lojas | rosto e cabelo simples de perto |
| Veículos | retoques de material | motos simples; sem interior |
| Estação | largo de chegada livre e fachada com letreiro | volume aproximado, sem interior |

## Lojas em que dá para entrar

Legião Rock'n Beer (bar), Drogaria São Paulo, Minimercado Extra, Oxxo, Swift e Salão Ponto Chic. Cada interior é um nível separado, carregado perto da porta e descarregado longe dela. **Todos os interiores são ilustrativos**, e a ficha diz isso. Os letreiros usam o nome e cores aproximadas, sem logotipos.

O catálogo tem 222 locais: 9 com nome e posição em duas fontes, 212 em uma só e 1 com fontes divergentes. Isso confirma o cadastro, não que a loja esteja aberta hoje. Só 4 têm horário publicado nas fontes; os demais aparecem como não verificados. Nenhuma entrada foi conferida em campo.

## Recorte

![Mapa do recorte](recorte.svg)

`python scripts/recorte.py` refaz o desenho. "Lado direito da Autonomistas" foi lido como o lado norte, no sentido Centro → Barueri: ferrovia e estação. Falta confirmar. A área bege tem fachadas e comércio detalhados; fora dela, inclusive ao norte da avenida, os volumes são mais simples.

## Dados e limites

- Origem: lon -46.793872877353195, lat -23.530233920229968. Metros leste/norte; no Unreal, centímetros com Y invertido.
- Trecho: Av. Olavo Bilac, R. Prof. José de Azevedo Minhoto, R. Gasparino Lunardi e Av. Hildebrando de Lima.
- Vias e contornos: OpenStreetMap e bases já citadas em `arquitetura.md`. Comércios: Overture Maps e OSM, com data no painel.
- **Alturas:** Google Open Buildings 2.5D Temporal, 2023 (CC BY 4.0). Mediana dos pixels dentro de cada lote, convertida em pavimentos; 787 das 826 edificações da base têm estimativa.
- **Árvores:** Meta/WRI High Resolution Canopy Height v1 (CC BY 4.0). Máximos locais de copa com 3 m ou mais, com a altura estimada. Arbustos de quintal e a vegetação além de 690 m são ilustrativos.
- **Vias:** mãos, lombadas e faixas de pedestres do OpenStreetMap, consulta de 22/12/2026. O ponto da Olavo Bilac não tem abrigo no cadastro e aparece só com a placa.
- **Google Maps:** consultado apenas como referência visual (malha amarela do cruzamento Minhoto × Bilac, pouca arborização da Minhoto). Nenhuma imagem, textura ou malha do Google Maps ou do Google Earth foi copiada.
- **Aproximados, não levantados em campo:** divisão dos lotes, fachadas, cores, espécies das árvores, mobiliário e entradas dos comércios.
- Veículos e pedestres são simulação, e a tela informa isso.
- Horários de transporte: indisponíveis, nenhum foi inventado. A Estação Comandante Sampaio usa contorno e trilhos do OpenStreetMap; fachada e ponto de acesso são aproximados.
- Clima: Open-Meteo, com hora do dado na tela.

## Medições

RTX 3050 6 GB Laptop, i5-13450HX, 15,7 GB de RAM, em 22/12/2026.

**Jogo sozinho** (`UnrealEditor -game`, sem janela, não empacotado, 1600×900, perfil Médio = 60% da resolução interna com TSR), mesmo percurso e câmeras:

| Cena | Versão | Quadro médio | p95 | Máximo | GPU média | VRAM |
|---|---|---|---|---|---|---|
| Rua, caminhando, 15 s | antes | 11,6 ms | 12,9 ms | 23,1 ms | 11,0 ms | 3,0 GB |
| | depois, 2 execuções | 12,5 e 12,8 ms | 16,4 e 17,5 ms | 318 e 111 ms | 11,7 e 11,9 ms | 3,1 GB |
| Aérea, 12 s | antes | 10,7 ms | 12,1 ms | 14,7 ms | 10,1 ms | 3,0 GB |
| | depois, 2 execuções | 11,2 e 10,9 ms | 13,0 e 12,3 ms | 28,5 e 15,7 ms | 10,5 e 10,3 ms | 3,1 GB |

A rua ficou cerca de 10% mais cara, e há um engasgo isolado na caminhada, ainda sem causa isolada (suspeita: chegada do primeiro interior).

**No navegador** (Edge sem janela, 1760×832, limite de 60 quadros):

| Situação | Quadros por segundo | p95 entre quadros | Perdidos |
|---|---|---|---|
| Rua, andando junto às lojas, 10 s | 57 | 27,7 ms | 0 |
| Vista aérea, 8 s | 59 | 21 ms | 0 |
| Parado diante do bar, Leve / Médio | 59 / 60 | 21 ms | não contado |
| Parado diante do bar, Alto | 56 | 27,5 ms | não contado |

As luzes das lojas derrubavam a rua para 41 quadros; agora só uma por loja projeta sombra e as distantes são cortadas. A primeira troca de qualidade pode travar a imagem por alguns segundos enquanto o Unreal prepara os efeitos. Abertura: 35 a 67 s; depois de mudar o cenário, a primeira pode levar 3 min. Memória de vídeo em uso na máquina: 3,5 a 3,8 GB. O atraso entre tecla e imagem não foi medido.

Repetir: `Rodar-Jogo.ps1 -Roteiro -Largura 1600 -Altura 900`, depois `python Scripts/metricas.py`.

## Testes de percurso

- **Pela página, 19 de 19:** digitar na busca não move a pessoa; andar, correr e parar; entrar e sair das seis lojas; vista aérea e volta ao mesmo lugar; nenhum erro no navegador.
- **Volta completa:** com o parâmetro `-Volta`, a pessoa caminhou os 425 m da calçada interna, pelas quatro ruas, sem nenhuma parada; os 12 veículos simulados circularam entre 1,7 e 2,2 km cada. Resumo em `Scripts/volta.py`.
- **Calçadas:** `Scripts/varre_calcada.py` varre as duas rotas com a cápsula do pedestre (não repetido nesta etapa).
- **Rotas simuladas:** `03_mapa.py` recarrega o mapa e falha se o traçado das rotas se perder.
- **Celular:** só a disposição da tela foi vista, em 390×844 emulado. O toque não foi testado em aparelho.

## Site local com o Unreal dentro

`npm run local` abre o site em `http://127.0.0.1:5180` com o jogo do Unreal dentro da página (Pixel Streaming 2). O Unreal roda sem janela neste computador e manda vídeo; teclado e mouse voltam pela mesma conexão. **Ajustes → Abrir o mapa de alagamentos** leva ao mapa antigo.

- Requisitos: Unreal 5.9 (pasta padrão ou `KM18_UNREAL`), `npm install` e o conteúdo criado por `Preparar.ps1`.
- Tudo escuta só em `127.0.0.1` (portas 5180, 8888 e 8889), e o servidor recusa páginas de outra origem. Ctrl+C fecha o jogo junto.
- Resolução fixa de 1760×832; mude com `npm run local -- --largura 1600 --altura 900`. Trocar a resolução durante a transmissão derrubou a placa de vídeo no teste, por isso o site não a ajusta à janela.
- Um visitante por vez: abas extras controlam a mesma pessoa.

## Executável independente: bloqueado pelo Windows

Compilador instalado, e o jogo compilou uma vez. Dois problemas do empacotamento foram corrigidos em `Empacotar.ps1` e `DefaultGame.ini`. Nas tentativas seguintes o **Controle Inteligente de Aplicativos** do Windows bloqueou `KM18ModuleRules.dll`, arquivo sem assinatura que o Unreal compila aqui. Nenhum pacote foi gerado. Desligar essa proteção é decisão de quem usa o computador; o site local não depende dela.

## Transmissão pela internet: não montada

Para uso público seria preciso uma máquina com GPU por visitante, servidor de sinalização e TURN. Nada foi contratado.

## Pendências

1. Confirmar o recorte ao norte da Autonomistas e detalhar esse lado.
2. Levar o detalhe da área bege às outras ruas e abrir mais lojas pelo catálogo.
3. Conferir em campo ou por fotos próprias: fachadas, entradas, comércios em atividade, alturas e árvores.
4. Isolar o engasgo da caminhada e medir o atraso entre tecla e imagem.
5. Testar o toque em aparelho.
6. Clima: temperatura e condição aparecem na tela, mas chuva e nuvens não alteram a cena.
7. Gerar e medir o executável independente (bloqueado pelo Windows, ver acima).
8. Transmissão pela internet: fase futura.

## Regerar

Catálogo: `python scripts/catalogo.py`. Blender 5.3, em ordem: `scripts/unreal/texturas.py`, `kit.py`, `trecho.py` (usa `lojas.py` e `moveis.py`). As alturas e copas vêm de `art/unreal/satelite.json`; para refazê-lo, `npm i --no-save geotiff` e `node scripts/unreal/satelite.mjs`. Editor aberto com `Abrir-Editor.ps1 -Automacao`; de `unreal/KM18`:

1. `python Scripts/send.py Scripts/01_materiais.py 400` e `bash Scripts/importa_tudo.sh <nomes dos GLB>`;
2. `python Scripts/send.py Scripts/00_exporta_corpo.py 60`, depois `scripts/unreal/pessoa.py` no Blender;
3. `bash Scripts/monta.sh`.

Antes de um commit, com o editor fechado: `python unreal/KM18/Scripts/limpa_caminhos.py` e `scripts/unreal/limpa_blend.py` no Blender. Eles tiram o nome do usuário do Windows dos arquivos.

`monta.sh` recria o mapa: ajustes feitos à mão no editor se perdem. O solo usa 100% dos triângulos na malha de reserva do Nanite; sem isso a colisão abre furos e o pedestre trava.

A pasta do projeto está no OneDrive, que criou cópias em conflito de capturas durante os testes. Prefira pausar a sincronização ao trabalhar ou mover o repositório.
