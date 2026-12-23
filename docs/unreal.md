# KM 18 no Unreal Engine

Estado em 23/12/2026. É um jogo de navegador que roda neste computador: o Unreal desenha o mundo e a página mostra o vídeo, com a interface por cima. Nada é publicado na internet.

## Quem faz o quê

| Parte | Responsabilidade | Onde |
|---|---|---|
| Dados | catálogo único de locais e ruas, com fonte, data e estado de confirmação | `scripts/catalogo.py` → `public/data/catalogo.json` |
| Modelos | lotes, ruas, lojas, móveis, pessoas e texturas, com arquivos `.blend` editáveis | `scripts/unreal/` (Blender) → `art/unreal/` |
| Mundo e jogo | mapa, luz, personagem, bicicletas, câmera, colisão, portas, lojas por proximidade, rótulos no mundo | `unreal/KM18/Scripts/` → `Content/KM18` |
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
| Subir ou descer da bicicleta | E, perto dela |
| Pedalar / acelerar / frear | WASD / Shift / Espaço |
| Destravar a pessoa | R: volta ao último ponto livre |
| Alternar rua e vista aérea | V, ou os botões Rua e Aérea |
| Buscar | / (Esc fecha e limpa) |
| Toque (sem teste em aparelho) | dedo à esquerda anda, à direita olha |

A barra inferior controla rua ou aérea e a hora. A busca abre a ficha do local, com **Ir até a porta**. Enquanto se digita, as teclas não movem a pessoa. A interface fica na página: `Rodar-Jogo.ps1` abre só o mundo, para diagnóstico.

## Provas desta etapa

Em `art/unreal/entrega/`, gravadas na página, com o jogo rodando de verdade:

| Arquivo | Mostra |
|---|---|
| `video-1-caminhada-entre-setores.mp4` | 82 s contínuos por quatro ruas: Licínio de Castro, Autonomistas, Alexandre Baptistone e Comandante Sampaio |
| `video-2-entrar-e-sair-das-lojas.mp4` | B2 Surf Shop e Drogaria Comandante Sampaio |
| `video-3-fachadas-e-produtos.mp4` | Nova Senzala, Ferragens KM18 e The Pet |
| `video-4-bicicleta.mp4` | subir, pedalar a 27 km/h, frear, fazer a curva e descer |
| `video-5-bairro-de-cima.mp4` | o bairro inteiro e o entorno |
| `video-6-noite.mp4` | do fim da tarde à noite |
| `lojas-no-navegador.jpg` | as 11 lojas por dentro |
| `antes-depois-dia.jpg`, `antes-depois-noite.jpg` | mesmas nove câmeras de antes, antes à esquerda |
| `passeio.mp4` | etapa anterior, para comparação |

Nas câmeras antigas, todas no núcleo, a mudança é pequena: alguns prédios trocaram de forma porque a base de contornos cresceu. O ganho desta etapa está na área nova.

| Categoria | O que mudou | O que ainda falta |
|---|---|---|
| Edificações | bairro inteiro com fachadas, portões, telhados e comércio | fora do núcleo são geradas por regra; empenas cegas lisas |
| Ruas e calçadas | 49 km de calçada e circulação contínua entre setores | borda irregular entre piso e grama em terrenos abertos |
| Entorno | quadras e ruas no horizonte, no lugar de casas soltas | é ilustrativo |
| Pessoas | quatro corpos, rosto, roupas trocáveis e pedalada com mãos e pés presos | cabelo simples de perto |
| Veículos | 14 carros e 6 motos, com rodas, freio e piloto | carros sem interior nem motorista |
| Estação | frente da Autonomistas com largo e estacionamento | volume aproximado, sem interior |

## Lojas em que dá para entrar

São 11: Legião Rock'n Beer, Drogaria São Paulo, Minimercado Extra, Oxxo, Swift e Salão Ponto Chic, no núcleo; Drogaria Comandante Sampaio, B2 Surf Shop Outlet, Comércio de Ferragens KM18, The Pet e Nova Senzala Restaurante, na Autonomistas e nas ruas vizinhas. Cada interior é um nível separado, carregado na primeira aproximação e depois só escondido ou mostrado: descarregar e voltar deixava a loja vazia. **Todos os interiores são ilustrativos**, e a ficha diz isso. Os letreiros usam o nome e cores aproximadas, sem logotipos e sem indicar parceria.

O catálogo tem 773 locais e 134 ruas: 5 confirmados, 370 prováveis, 397 a verificar e 1 com fontes divergentes. As mudanças estão em `docs/estabelecimentos-mudancas.json`. Isso confirma o cadastro, não que a loja esteja aberta hoje. Só 6 têm horário publicado nas fontes; os demais aparecem como não verificados. Nenhuma entrada foi conferida em campo.

## Quadra-piloto

![Quadra-piloto no navegador](imagens/quadra-piloto.jpg)

A frente da estação, na Av. dos Autonomistas, e as ruas que chegam nela receberam desenho próprio por lote (`scripts/unreal/desenhos.py`): 25 fachadas de comércio por tipo de loja, 6 de ponto sem nome e 10 de casa ou sobrado. Vizinhos não repetem o mesmo desenho. O resto do bairro segue com as fachadas geradas por regra até a aprovação deste piloto.

As cores das agências bancárias são aproximadas; não há logotipos. Interiores vistos pela vitrine são ilustrativos.

## Personagem e pessoas

Quatro corpos, rosto que pisca e guarda-roupa de cima, baixo, calçado, cabelo e acessórios, trocados em **Personagem** na barra de baixo. As pessoas da rua usam as mesmas peças (`scripts/unreal/corpos.py`, `roupa.py`, `cabelo.py`). Quem pilota moto usa capacete fechado. As barras das blusas e saias são conferidas com as pernas em seis posições, para a coxa não furar o tecido ao andar. Pedalando de vestido ou saia, a coxa levantada ainda atravessa o pano.

## Veículos

14 carros e 6 motos genéricos, sem marca (`carro.py`, `moto.py`). Estacionados não repetem modelo nem cor com o vizinho, e as motos ficam no descanso. Nos 63 que circulam, as rodas giram com a velocidade e as da frente esterçam, a luz de freio acende, há redução na curva e a moto inclina com o piloto.

## Varredura de falhas

`falhas.py` percorre todos os lotes do bairro. No começo da etapa contava 1.458 falhas; agora são 35 (detalhe em `docs/falhas.json`). Dez delas são carros e motos expostos dentro de revendas e oficinas, de propósito. Sobram 25: 17 portas altas demais em ladeiras fora do piloto, 3 paredes estreitas sem vão, 3 carros encostados em prédio e 2 na calçada.

A primeira versão da varredura olhava só os cantos dos lotes e não via 164 construções que atravessavam o asfalto. Elas foram cortadas na guia ou retiradas, e a varredura passou a conferir o contorno inteiro. Por isso o número inicial estava subestimado.

## Bicicletas

Há 29, em pontos espalhados pelo bairro e marcados no mapa pequeno. São parte do jogo, não um serviço real de aluguel. A pessoa sobe, pedala com rodas e pedais ligados à velocidade, freia e desce ao lado. A bicicleta fica onde foi deixada até o jogo fechar. Montado não se entra em loja: uma barreira segura a bicicleta na porta.

## Área coberta

![Mapa da área](recorte.svg)

O bairro inteiro, cerca de 150 ha em 48 setores com nomes fixos (A1 a H6). O nível de detalhe de cada setor está em [cobertura.md](cobertura.md): só o núcleo e a frente da estação têm lotes com malha própria; o resto tem fachadas geradas, com o comércio da base. `python scripts/recorte.py` refaz os dois.

O limite é o contorno do IBGE simplificado em `src/region.json`. Não foi encontrado limite oficial da prefeitura, e listas de CEP também põem no Km 18 números da Autonomistas (5317 a 5501) que esse contorno deixa de fora. Além do limite, casas, quadras e ruas do horizonte são ilustrativas.

**Estação Comandante Sampaio:** a frente mostrada é a da Av. dos Autonomistas, com o largo, o estacionamento e o caminho de pedestres até a entrada. Posições do OpenStreetMap (caminho 464231221); fachada e totem são aproximados. Contexto: [Wikipedia](https://en.wikipedia.org/wiki/Comandante_Sampaio_(CPTM)) e [ABC do ABC](https://abcdoabc.com.br/viamobilidade-realiza-obras-de-melhorias-em-sete-estacoes-das-linhas-8-e-9-2/).

## Dados e limites

- Origem: lon -46.793872877353195, lat -23.530233920229968. Metros leste/norte; no Unreal, centímetros com Y invertido.
- Vias e contornos: OpenStreetMap e bases já citadas em `arquitetura.md`. Comércios: Overture Maps e OSM, com data no painel.
- **Alturas:** Google Open Buildings 2.5D Temporal, 2023 (CC BY 4.0). Mediana dos pixels dentro de cada lote, convertida em pavimentos. Contornos que faltavam no OpenStreetMap foram estimados dessa mesma base (429, em `art/unreal/complemento.json`).
- **Árvores:** Meta/WRI High Resolution Canopy Height v1 (CC BY 4.0). Máximos locais de copa com 3 m ou mais, com a altura estimada. Arbustos de quintal e a vegetação além de 690 m são ilustrativos.
- **Vias:** mãos, lombadas e faixas de pedestres do OpenStreetMap, consulta de 22/12/2026. O ponto da Olavo Bilac não tem abrigo no cadastro e aparece só com a placa.
- **Google Maps:** consultado apenas como referência visual (malha amarela do cruzamento Minhoto × Bilac, pouca arborização da Minhoto). Nenhuma imagem, textura ou malha do Google Maps ou do Google Earth foi copiada.
- **Aproximados, não levantados em campo:** divisão dos lotes, fachadas, cores, espécies das árvores, mobiliário e entradas dos comércios.
- Veículos e pedestres são simulação, e a tela informa isso.
- Horários de transporte: indisponíveis, nenhum foi inventado. 
- Clima: Open-Meteo, com hora do dado na tela.

## Medições

RTX 3050 6 GB Laptop, i5-13450HX, 15,7 GB de RAM, em 23/12/2026, com o bairro inteiro carregado.

**Medida atual, com personagens, veículos e fachadas novos** (as tabelas seguintes são da etapa anterior, para comparar):

| Cena | Quadros/s no navegador | p95 | Pior quadro |
|---|---|---|---|
| Rua, junto às lojas | 56,2 | 27,7 ms | 41,7 ms |
| Autonomistas, correndo | 56,4 | 21,1 ms | 34,8 ms |
| Aérea perto | 57,7 | 20,9 ms | 27,9 ms |
| Aérea, bairro inteiro | 54,9 | 21,0 ms | 34,7 ms |
| Aérea em movimento | 56,6 | 27,6 ms | 41,7 ms |

- Atraso entre comando e imagem: mediana de 95 ms, p95 de 118 ms. Memória de vídeo em uso na máquina: 4,0 GB.
- Jogo sozinho em 1600×900: rua 14,2 ms (pior 27,5) e aérea 14,0 ms (pior 23,2), 3,3 GB de vídeo. O limite agora é o processador: a lógica do jogo subiu de cerca de 7 para 14 ms na aérea, com as pessoas em várias peças e os veículos com rodas.
- Testes: 54 de código, 44 no navegador, lojas exploráveis e 11 casos difíceis. Medir com outro jogo aberto derruba os números para cerca de 42 quadros/s.

**Jogo sozinho** (`UnrealEditor -game`, sem janela, 1600×900, perfil Médio), mesmo percurso e câmeras; duas execuções da versão anterior e três desta (a terceira já com o trânsito corrigido):

| Cena | Versão | Quadro médio | p95 | Pior quadro | GPU média | VRAM |
|---|---|---|---|---|---|---|
| Rua, caminhando, 15 s | só o núcleo (22/12) | 12,5 e 12,8 ms | 16,4 e 17,5 ms | 318 e 111 ms | 11,7 e 11,9 ms | 3,1 GB |
| | bairro inteiro | 12,9, 12,7 e 12,6 ms | 18,3, 17,8 e 18,3 ms | **27,7, 24,1 e 31,3 ms** | 12,2, 12,1 e 12,0 ms | 3,2 GB |
| Aérea, 12 s | só o núcleo (22/12) | 11,2 e 10,9 ms | 13,0 e 12,3 ms | 28,5 e 15,7 ms | 10,5 e 10,3 ms | 3,1 GB |
| | bairro inteiro | 10,6, 10,7 e 10,7 ms | 12,1, 12,2 e 12,4 ms | 18,0, 15,5 e 17,0 ms | 10,0, 10,1 e 10,0 ms | 3,2 GB |

O traço de execução apontou uma pausa de 81 ms na limpeza de memória, agora fatiada, e o módulo Python do editor atrasando a partida, agora desligado no jogo. As lojas também deixaram de ser descarregadas. O pior quadro caiu depois dessas mudanças; o peso de cada uma não foi medido em separado.

**No navegador** (Edge sem janela, 1760×832, limite de 60 quadros):

| Situação | Quadros por segundo | p95 | p99 | Pior intervalo | Perdidos |
|---|---|---|---|---|---|
| Rua, andando junto às lojas, 10 s | 59,6 | 21,2 ms | 27,9 ms | 34,7 ms | 0 |
| Autonomistas, correndo, 12 s | 59,7 | 21 ms | 27,8 ms | 34,7 ms | 0 |
| Aérea, bairro inteiro, 8 s | 59,6 | 21 ms | 27,8 ms | 27,8 ms | 0 |
| Aérea em movimento, 8 s | 59,9 | 21 ms | 27,7 ms | 27,8 ms | 0 |

- **Atraso entre comando e imagem:** mediana de 81 ms, p95 de 90 ms (30 giros de câmera; inclui desenho, vídeo e exibição na página).
- **Abertura:** 31 a 41 s. Depois de mudar o cenário, a primeira pode levar mais.
- **Memória de vídeo em uso na máquina:** 3,5 a 3,7 GB.
- **Não medido nesta etapa:** os perfis Leve e Alto com o bairro inteiro, e as partes do vídeo (captura, codificação e decodificação) em separado.

Repetir: `Rodar-Jogo.ps1 -Roteiro -Largura 1600 -Altura 900`, depois `python Scripts/metricas.py`. Para achar engasgos: `python Scripts/engasgo.py` sobre um traço em `Saved/Traces`.

## Testes de percurso

- **Lojas, 38 de 38:** entrar e sair das 11, com revisita; busca que não move a pessoa; andar, correr e parar; vista aérea e volta ao mesmo lugar; nenhum erro no navegador.
- **Casos difíceis, 11 de 11:** soltar o comando ao perder o foco ou abrir a busca com tecla apertada; diagonal na mesma velocidade da reta; montar, vista aérea montado, destravar, descer e andar; montado não entra na loja.
- **Volta a pé:** com `-Volta`, a pessoa completou os 425 m da calçada interna sem parar. Os 63 carros simulados circularam, nenhum parado por metade do tempo ou mais. Em três esquinas apertadas a rota deles passa rente a um prédio.
- **Rotas simuladas:** `03_mapa.py` recarrega o mapa e falha se o traçado das rotas se perder; `Scripts/varre_calcada.py` lista obstáculos.
- **Celular:** a disposição da tela é testada em 390×844 emulado. O toque não foi testado em aparelho.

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

1. Conferir em campo ou por fotos próprias: limite do bairro, fachadas, entradas, comércios em atividade, alturas e árvores.
2. Levar malha própria e lojas com interior aos setores que hoje têm fachada gerada por regra (ver `cobertura.md`).
3. Interior e plataformas da estação.
4. Levar os desenhos da quadra-piloto ao bairro todo, depois da aprovação; ampliar para cerca de 60 tipos de comércio, 30 casas, 10 prédios e 8 galpões. Melhorar cabelo e a borda entre piso e grama.
5. Testar o toque em aparelho; medir os perfis Leve e Alto.
6. Clima: temperatura e condição aparecem na tela, mas chuva e nuvens não alteram a cena.
7. Gerar e medir o executável independente (bloqueado pelo Windows, ver acima).
8. Transmissão pela internet: fase futura.

## Regerar

Catálogo: `python scripts/catalogo.py`. Blender 5.3, em ordem: `scripts/unreal/texturas.py`, `kit.py`, `trecho.py` (usa `lojas.py`, `moveis.py` e `desenhos.py`; a base vem de `osm.py` e `complemento.py`). As alturas e copas vêm de `art/unreal/satelite.json`; para refazê-lo, `npm i --no-save geotiff` e `node scripts/unreal/satelite.mjs`. Editor aberto com `Abrir-Editor.ps1 -Automacao`; de `unreal/KM18`:

1. `python Scripts/send.py Scripts/01_materiais.py 400` e `bash Scripts/importa_tudo.sh <nomes dos GLB>`. Para importar só o que mudou: `assinatura_glb.py` antes e depois de gerar, e `mudou_glb.py`;
2. `python Scripts/send.py Scripts/00_exporta_corpo.py 60`, depois `scripts/unreal/pessoas_todas.sh` e `Scripts/08_pessoas.py`;
3. `python Scripts/send.py Scripts/09_ciclista.py 200` (animações de pedalar);
4. `bash Scripts/monta.sh`.

Antes de um commit, com o editor fechado: `python unreal/KM18/Scripts/limpa_caminhos.py` e `scripts/unreal/limpa_blend.py` no Blender. Eles tiram o nome do usuário do Windows dos arquivos.

`monta.sh` recria o mapa `KM18`, mas preserva o que for feito à mão no nível `KM18_Ajustes`. Correções de lote, cor ou posição ficam em `art/unreal/ajustes.json` e entram em toda geração. O solo usa 100% dos triângulos na malha de reserva do Nanite; sem isso a colisão abre furos e o pedestre trava.

A pasta do projeto está no OneDrive, que criou cópias em conflito de capturas durante os testes. Prefira pausar a sincronização ao trabalhar ou mover o repositório.
