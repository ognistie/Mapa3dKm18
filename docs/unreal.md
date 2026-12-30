# KM 18 no Unreal Engine

Estado em 30/12/2026. É um jogo de navegador que roda neste computador: o Unreal desenha o mundo e a página mostra o vídeo, com a interface por cima. Nada é publicado na internet.

Para computadores sem placa dedicada existe a [versão leve](versao-leve.md), com o mesmo bairro desenhado pelo próprio navegador.

> **Importado em 30/12:** lotes, lojas, texturas escaneadas, luminárias e ajustes de 26 a 30/12 já estão no Unreal. Medições novas em [Conteúdo de 30/12](#conteúdo-de-3012); as demais tabelas são das datas indicadas.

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
| Examinar um objeto e devolver | E, e E de novo |
| Sentar e levantar | E, e E de novo (ou andar) |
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
| `video-1-caminhada-entre-setores.mp4` | 68 s contínuos por quatro ruas: Licínio de Castro, Autonomistas, Alexandre Baptistone e Comandante Sampaio |
| `video-2-entrar-e-sair-das-lojas.mp4` | B2 Outlet e Drogaria Comandante Sampaio |
| `video-3-fachadas-e-produtos.mp4` | Nova Senzala, Ferragens KM18 e The Pet |
| `video-4-bicicleta.mp4` | subir, pedalar a 27 km/h, frear, fazer a curva e descer |
| `video-5-bairro-de-cima.mp4` | o bairro inteiro e o entorno |
| `video-6-noite.mp4` | do fim da tarde à noite, sem corte |
| `video-7-da-b2-ate-dentro-da-joli.mp4` | 79 s contínuos: B2 Outlet, drogaria, travessia da avenida e interior da Joli |
| `video-8-sentar-e-examinar.mp4` | examinar e devolver objetos, sentar e levantar, em lojas e num banco de rua |
| `lojas-no-navegador.jpg` | as 13 lojas por dentro |
| `antes-depois-dia.jpg`, `antes-depois-noite.jpg` | mesmas nove câmeras de antes, antes à esquerda |
| `passeio.mp4` | etapa anterior, para comparação |

Fachadas antes e depois, com a mesma câmera e a mesma luz. São capturas do editor do Unreal, sem retoque:

![Antes e depois, parte 1](imagens/fachadas-antes-depois-1.jpg)
![Antes e depois, parte 2](imagens/fachadas-antes-depois-2.jpg)

| Categoria | O que mudou | O que ainda falta |
|---|---|---|
| Edificações | bairro inteiro com fachadas, portões, telhados e comércio | fora das 29 unidades desenhadas por referência, são geradas por regra; empenas cegas lisas |
| Ruas e calçadas | 49 km de calçada e circulação contínua entre setores | borda irregular entre piso e grama em terrenos abertos |
| Entorno | quadras e ruas no horizonte, no lugar de casas soltas | é ilustrativo |
| Pessoas | quatro corpos, rosto, roupas trocáveis e pedalada com mãos e pés presos | cabelo simples de perto |
| Veículos | 18 carros e 6 motos, com rodas, freio, piloto e motorista | motorista igual em todos; bancos simples |
| Estação | frente da Autonomistas com largo e estacionamento | volume aproximado, sem interior |

## Lojas em que dá para entrar

São 13: Legião Rock'n Beer, Drogaria São Paulo, Minimercado Extra, Oxxo, Swift e Salão Ponto Chic, no núcleo; Drogaria Comandante Sampaio, B2 Outlet, Diferencial Salas, Joli, Comércio de Ferragens KM18, The Pet e Nova Senzala Restaurante, na Autonomistas e nas ruas vizinhas. Cada interior é um nível separado, carregado na primeira aproximação e depois só escondido ou mostrado: descarregar e voltar deixava a loja vazia.

Cada ramo tem teto, luz e piso próprios, definidos em `TETO` e `PISO` de `scripts/unreal/lojas.py`:

| Ramo | Teto | Luz |
|---|---|---|
| Bar | laje escura | pendentes |
| Farmácia | forro modular | painéis de LED |
| Conveniência | forro modular frio | calhas tubulares |
| Mercado | telha aparente com treliças, pé-direito alto | calhas suspensas |
| Congelados | gesso liso | plafons |
| Roupas | laje preta com dutos | trilhos com refletores |
| Móveis | madeira ripada | plafons e pendentes |
| Construção | telha aparente com treliças | refletores industriais |
| Ferragens | laje com vigas | calhas tubulares |
| Pet | PVC em réguas | plafons |
| Salão | gesso com sanca iluminada | plafons |
| Restaurante | madeira escura ripada | pendentes |

**Os 13 interiores são ilustrativos.** Só o ramo da loja vem de fonte; distribuição, móveis e produtos foram criados para o jogo. O que dá para fazer dentro: abrir geladeiras, sentar (Nova Senzala, Diferencial e Ponto Chic, além dos 106 bancos de rua), examinar um objeto sem marca e devolvê-lo, e ver os dados da loja no balcão. O objeto é sempre o mesmo, então não se duplica, e volta sozinho quando a pessoa se afasta. Não há compra, pagamento nem contato com a loja.

O catálogo tem 773 locais e 134 ruas: 5 confirmados, 370 prováveis, 397 a verificar e 1 com fontes divergentes. As mudanças estão em `docs/estabelecimentos-mudancas.json`. Isso confirma o cadastro, não que a loja esteja aberta hoje. Só 6 têm horário publicado nas fontes; os demais aparecem como não verificados. Nenhuma entrada foi conferida em campo.

## Fachadas desenhadas por referência

O cadastro `art/unreal/referencias.json` guarda 36 unidades, uma a uma: nome, endereço, ligação com o catálogo, o que foi visto, o que foi criado, divergências entre as fontes e o que falta. Situação cadastral, de funcionamento e visual são campos separados. A lista completa está em [cobertura.md](cobertura.md).

- **28 têm fachada própria**, desenhada depois de consultar uma imagem de rua (`scripts/unreal/referencias.py`). A imagem serviu só para olhar: volume, cor, letreiro, portas e vagas foram modelados do zero, sem copiar textura nem malha. As medidas são estimadas.
- **3 estão no catálogo, mas sem imagem que confirme a fachada:** Cacau Show, Lavanderia Lavô e Salão Ponto Chic. Continuam com o desenho genérico do ramo. A 29ª unidade desenhada, Guru Motos, também não foi vista no número dela: ganhou só a faixa simples do conjunto.
- **4 não foram colocadas no mapa** por falta de coordenada segura: Óticas Panin, Rei do Óleo, Panificadora La Florence e Supermercado Tentação.
- **Correção:** a antiga "B2 Surf Shop Outlet" é loja de roupas. Aparece como B2 Outlet, e a busca pelo nome antigo ainda a encontra.
- Nenhuma imagem prova que a loja está aberta hoje. As datas vão de novembro de 2021 a julho de 2025, e a ficha no jogo mostra a de cada uma, junto com o que foi visto e o que foi inventado.

## Divisão dos lotes pela planta

`scripts/planta_lotes.py` lê os traços da planta fornecida e acha as regiões fechadas entre muros e construções. O resultado, em `art/unreal/planta-lotes.json`, substitui a divisão que antes era sorteada. Onde a planta não tem contorno utilizável, fica o lote antigo, de satélite. Unidades já conferidas em imagem de rua não mudam.

A folha foi alinhada por trechos aos contornos de satélite (deslocamento médio de 2,2 m, maior de 5,7 m). Data e autoria dela não foram confirmadas, então as medidas são estimativas, sem valor cadastral. A situação de cada unidade está em [inventario.md](inventario.md) e `inventario.csv`.

## Desenhos gerados por regra

O resto do bairro segue o gerador:

Cada construção de rua do bairro recebe um desenho próprio, sorteado entre os que cabem na largura, na altura e no uso do lote: 3.798 lotes, contra 84 na quadra-piloto. Há 129 desenhos de comércio e serviço com nome, 14 de ponto sem nome, 35 casas e sobrados, 10 prédios e 9 galpões.

- **Comércio pelo ramo:** cada tipo tem símbolo em relevo, cor, vitrine e móveis próprios, para ser reconhecido sem ler a placa. O ramo vem do cadastro (Overture e OpenStreetMap) e, quando falta, do nome.
- **Sem repetir na quadra:** desenho, cor e acabamento formam uma assinatura por lote. Nenhuma se repete na mesma quadra; no bairro inteiro, repetem-se em quadras diferentes. Lojas vizinhas do mesmo ramo (menos de 20 m) usam um segundo desenho; não resta par vizinho com o mesmo desenho.
- **Ladeira:** cada porta abre na altura da calçada em frente dela e, quando sobra desnível, ganha degraus.
- Os desenhos são ilustrativos: mostram o tipo de comércio, não a fachada real. Não há logotipos, e as cores das agências bancárias são aproximadas.

![Ruas do bairro no navegador](imagens/ruas-do-bairro.jpg)
![Comércios, parte 1](imagens/catalogo-comercios-1.jpg)
![Comércios, parte 2, e pontos sem nome](imagens/catalogo-comercios-2.jpg)
![Casas e sobrados](imagens/catalogo-casas.jpg)
![Prédios e galpões](imagens/catalogo-predios-galpoes.jpg)

Código em `scripts/unreal/desenhos.py`, `desenhos_lojas.py` e `desenhos_casas.py`. `previa_catalogo.py` fotografa os desenhos e `estat_lotes.py` conta cobertura e repetição.

## Personagem e pessoas

Quatro corpos, rosto que pisca e guarda-roupa de cima, baixo, calçado, cabelo e acessórios, trocados em **Personagem** na barra de baixo. As pessoas da rua usam as mesmas peças (`scripts/unreal/corpos.py`, `roupa.py`, `cabelo.py`). Quem pilota moto usa capacete fechado. As barras das blusas e saias são conferidas com as pernas em seis posições, para a coxa não furar o tecido ao andar. A saia e o vestido acompanham a coxa também ao pedalar.

## Veículos

18 carros e 6 motos genéricos, sem marca (`carro.py`, `moto.py`). A frota pesa mais para hatches, sedãs compactos e picapes pequenas, que são os mais comuns na rua; as proporções lembram os populares brasileiros, sem copiar nenhum modelo. Os que circulam têm motorista e interior visíveis. Estacionados não repetem modelo nem cor com o vizinho, e as motos ficam no descanso. Nos 63 que circulam, as rodas giram com a velocidade e as da frente esterçam, a luz de freio acende, há redução na curva e a moto inclina com o piloto.

## Varredura de falhas

`falhas.py` percorre todos os lotes do bairro. No começo contava 1.458 falhas; agora não resta nenhuma (detalhe em `docs/falhas.json`). Veículos expostos em revendas e oficinas não contam como falha, e portas altas com degraus também não. Quatro veículos que ficariam em cima da calçada ou dentro de prédio são retirados na geração.

A primeira versão da varredura olhava só os cantos dos lotes e não via 164 construções que atravessavam o asfalto. Elas foram cortadas na guia ou retiradas, e a varredura passou a conferir o contorno inteiro. Por isso o número inicial estava subestimado.

## Bicicletas

Há 29, em pontos espalhados pelo bairro e marcados no mapa pequeno. São parte do jogo, não um serviço real de aluguel. A pessoa sobe, pedala com rodas e pedais ligados à velocidade, freia e desce ao lado. A bicicleta fica onde foi deixada até o jogo fechar. Montado não se entra em loja: uma barreira segura a bicicleta na porta.

## Área coberta

![Mapa da área](recorte.svg)

O bairro inteiro, cerca de 150 ha em 48 setores com nomes fixos (A1 a H6). O nível de detalhe de cada setor está em [cobertura.md](cobertura.md): quantas fachadas por referência ele tem e o que foi conferido em cada unidade. Fora delas, as fachadas são geradas, com o comércio da base. `python scripts/recorte.py` refaz os dois.

O limite é o contorno do IBGE simplificado em `src/region.json`. Não foi encontrado limite oficial da prefeitura, e listas de CEP também põem no Km 18 números da Autonomistas (5317 a 5501) que esse contorno deixa de fora. Além do limite, casas, quadras e ruas do horizonte são ilustrativas.

**Estação Comandante Sampaio:** a frente mostrada é a da Av. dos Autonomistas, com o largo, o estacionamento e o caminho de pedestres até a entrada. Posições do OpenStreetMap (caminho 464231221); fachada e totem são aproximados. Contexto: [Wikipedia](https://en.wikipedia.org/wiki/Comandante_Sampaio_(CPTM)) e [ABC do ABC](https://abcdoabc.com.br/viamobilidade-realiza-obras-de-melhorias-em-sete-estacoes-das-linhas-8-e-9-2/).

## Dados e limites

- Origem: lon -46.793872877353195, lat -23.530233920229968. Metros leste/norte; no Unreal, centímetros com Y invertido.
- Vias e contornos: OpenStreetMap e bases já citadas em `arquitetura.md`. Comércios: Overture Maps e OSM, com data no painel.
- **Alturas:** Google Open Buildings 2.5D Temporal, 2023 (CC BY 4.0). Mediana dos pixels dentro de cada lote, convertida em pavimentos. Contornos que faltavam no OpenStreetMap foram estimados dessa mesma base (429, em `art/unreal/complemento.json`).
- **Árvores:** Meta/WRI High Resolution Canopy Height v1 (CC BY 4.0). Máximos locais de copa com 3 m ou mais, com a altura estimada. Arbustos de quintal e a vegetação além de 690 m são ilustrativos.
- **Vias:** mãos, lombadas e faixas de pedestres do OpenStreetMap, consulta de 22/12/2026. O ponto da Olavo Bilac não tem abrigo no cadastro e aparece só com a placa.
- **Google Maps:** consultado apenas como referência visual (malha amarela do cruzamento Minhoto × Bilac, pouca arborização da Minhoto). Nenhuma imagem, textura ou malha do Google Maps ou do Google Earth foi copiada.
- **Texturas escaneadas:** Poly Haven, CC0: asfalto e reboco (Rob Tuytel), tijolinho (Rob Tuytel), piso de concreto (Dimitrios Savva e Rico Cilliers), parede de concreto (Dario Barresi e Charlotte Baglioni) e telha (Amal Kumar). `scripts/unreal/texturas_escaneadas.py` ajusta a cor e grava em 2K; as demais texturas são geradas pelo projeto.
- **Aproximados, não levantados em campo:** medidas dos lotes, fachadas, cores, espécies das árvores, mobiliário e entradas dos comércios.
- Veículos e pedestres são simulação, e a tela informa isso.
- **Transporte:** a ficha da estação traz operadora, linha, acesso e banheiro, da página oficial da ViaMobilidade (26/12/2026). Horário de funcionamento, próximo trem e linhas da parada de ônibus aparecem como indisponíveis, com o motivo; nenhum foi inventado. 
- Clima: Open-Meteo, com hora do dado na tela.

## Medições

RTX 3050 6 GB Laptop, i5-13450HX, 15,7 GB de RAM, com o bairro inteiro carregado, no Edge sem janela, limite de 60 quadros.

**Medida atual, em 24/12/2026, com as fachadas por referência.** Três repetições do mesmo percurso, com o jogo reaberto em cada uma e o cache já formado (quente). Cada célula traz as três:

| Cena | Quadros/s | p50 | p95 | p99 | Pior quadro | Acima de 50 ms |
|---|---|---|---|---|---|---|
| Rua, junto às lojas | 59,2 · 59,7 · 58,5 | 20,8 ms | 27,7 · 27,7 · 27,8 ms | 27,9 · 27,9 · 28,1 ms | 41,8 · 34,6 · 55,5 ms | 0 · 0 · 1 |
| Autonomistas, correndo | 57,5 · 58,4 · 58,2 | 20,8 ms | 27,8 · 27,7 · 27,7 ms | 27,9 · 27,9 · 27,9 ms | 34,7 · 34,6 · 34,7 ms | 0 |
| Aérea perto | 59,2 · 59,7 · 59,3 | 20,8 ms | 27,8 · 21,0 · 27,7 ms | 27,9 · 27,8 · 27,8 ms | 28,1 · 27,9 · 27,9 ms | 0 |
| Aérea, bairro inteiro | 59,4 · 59,3 · 59,7 | 20,8 ms | 27,7 · 27,2 · 21,0 ms | 27,8 · 27,8 · 27,8 ms | 34,8 · 27,9 · 27,9 ms | 0 |
| Aérea em movimento | 59,1 · 59,2 · 58,8 | 20,8 ms | 27,7 · 27,7 · 20,9 ms | 27,8 · 27,9 · 27,8 ms | 28,0 · 27,9 · 27,9 ms | 0 |

- Nenhum quadro passou de 100 ms nas cenas. Fora delas, há uma pausa de 56 ms cerca de 2,3 s depois de abrir. O alvo de 60 quadros quase foi atingido: a média fica entre 57,5 e 59,7.
- **Cache frio** (primeira vez depois de mudar o mapa), uma medição só: 58,0 a 59,7 quadros por segundo, pior quadro 48,5 ms.
- **Abertura até poder andar:** 34, 31 e 34 s com cache quente; 38 s na primeira vez depois de mudar o mapa. Reabrir só a página, com o jogo ligado, leva cerca de 4 s.
- **Memória de vídeo em uso na máquina:** até 4,1 GB (antes, 3,9 GB).
- **Atraso entre comando e imagem:** duas medições de 30 giros de câmera, com mediana de 71 e 88 ms e p95 de 86 e 104 ms.
- **Memória do computador é o limite mais apertado.** O jogo reserva cerca de 12 GB e quase não cresce com o uso (11,9 GB ao abrir, 12,2 GB depois dos percursos). A aba do navegador caiu duas vezes nesta etapa, em cerca de 30 aberturas, as duas com 2 a 3 GB livres e uma delas com duas sessões ao mesmo tempo. A página em si fica estável, em torno de 140 MB, por isso a causa provável é falta de folga na máquina; isso não foi provado. Recarregar a página resolve. Feche outros programas pesados antes de jogar.

**Investigação e medidas anteriores, de 23/12/2026** (as tabelas seguintes são da primeira versão do bairro inteiro, para comparar):

- O quadro isolado de cerca de 140 ms na aérea do bairro inteiro não apareceu nesta medição nem nos traços gravados, então sua causa exata não foi capturada. O traço mostrou o que mais pesava ali: os 773 rótulos eram refeitos num quadro só, até 21 ms, quatro vezes por segundo. Agora são refeitos em oito partes, na ordem de prioridade, e o pior caso medido caiu para 2,9 ms. Em outra medição sobraram duas pausas seguidas de cerca de 62 ms fora dos trechos da tabela, junto de um envio de estado ao navegador que demorou 66 ms.
- As pausas longas ao abrir (a maior de 1,7 s) acontecem nos primeiros 2,3 s, enquanto o bairro termina de carregar. A tela de espera agora só sai quando o vídeo passa 0,9 s sem trancos, com limite de 5 s (`src/jogo/abertura.ts`).
- Para investigar uma pausa: `node scripts/local.mjs --rastro` grava `Saved/Traces/site.utrace`, e `Scripts/engasgo.py` lista o que custou caro nos quadros longos.
- Os desenhos novos não pesaram: jogo sozinho em 1600×900, 13,9 ms na rua e 13,2 ms na aérea, contra 14,2 e 14,0 antes. O que limitava era o processador. Cada um dos 63 veículos examinava o caminho a cada quadro; agora examina 10 vezes por segundo, e o que está fora da tela também atualiza nesse ritmo. A lógica caiu de cerca de 13 para 9 ms por quadro (valor típico).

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

## Conteúdo de 30/12

Página 1760×832, RTX 3050, nenhum outro programa pesado. Quadros por segundo e p95 em três repetições; só a primeira com o jogo recém-aberto.

| Percurso | Repetição 1 | 2 | 3 |
|---|---|---|---|
| Rua, junto às lojas | 58,3 / 27,7 ms | 57,6 / 21,3 ms | 53,9 / 27,7 ms |
| Autonomistas, correndo | 55,8 / 27,8 ms | 56,3 / 27,6 ms | 55,5 / 27,8 ms |
| Aérea, perto | 58,6 / 27,7 ms | 59,2 / 27,7 ms | 58,6 / 27,8 ms |
| Aérea, bairro inteiro | 59,0 / 21,0 ms | 59,0 / 27,7 ms | 57,2 / 27,8 ms |
| Aérea em movimento | 59,0 / 27,7 ms | 58,8 / 27,7 ms | 56,7 / 27,8 ms |

![Joli, Drogaria Comandante Sampaio, Legião e Cacau Show no Unreal, 30/12](imagens/unreal-lojas-3012.jpg)

- Nenhuma pausa acima de 50 ms dentro das cenas; fora delas, uma de 83 ms na primeira repetição.
- Abrir do zero: 53,8 s, contra 31 a 41 s antes. Abrir a página com o jogo já no ar: 3,9 a 4,8 s.
- Memória reservada: 13,0 a 13,5 GB. **O alvo de reduzir 25% não foi atingido; ela subiu.** Vídeo: 3,9 GB.
- Alvos de p95 até 20 ms e abertura até 25 s não atingidos no Unreal. A versão leve cumpre os três na RTX ([medições](versao-leve.md#medições)).

## Testes de percurso

- **Código e página, 30/12:** 74 testes de código e 50 no navegador, 6 deles da versão leve.
- **Lojas com o conteúdo de 30/12, 13 de 13:** entrar e sair a pé, uma vez cada, sem erro no navegador. Revisita, interações e casos difíceis abaixo são de 24/12 e não foram repetidos.
- **Lojas, 42 de 42:** entrar e sair das 13, com revisita; busca que não move a pessoa; andar, correr e parar; vista aérea e volta ao mesmo lugar; nenhum erro no navegador.
- **Interações, 28 de 28:** examinar e devolver o mesmo objeto sem duplicar, aviso que some na devolução, sentar e levantar em cadeira, sofá e banco de rua.
- **Casos difíceis, 11 de 11:** soltar o comando ao perder o foco ou abrir a busca com tecla apertada; diagonal na mesma velocidade da reta; montar, vista aérea montado, destravar, descer e andar; montado não entra na loja.
- **Volta a pé (medida na versão anterior, não repetida agora):** com `-Volta`, a pessoa completou os 425 m da calçada interna sem parar. Os 63 carros simulados circularam, nenhum parado por metade do tempo ou mais. Em três esquinas apertadas a rota deles passa rente a um prédio.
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
4. Confirmar as fachadas de Cacau Show, Lavô, Ponto Chic e Guru Motos, e o ponto exato de Óticas Panin, Rei do Óleo, La Florence e Supermercado Tentação. O mural citado perto da Hildebrando de Lima, 230, não foi localizado. Fotos feitas no local resolvem todos. Melhorar cabelo e a borda entre piso e grama.
5. Testar o toque em aparelho; medir os perfis Leve e Alto.
6. Clima: temperatura e condição aparecem na tela, mas no Unreal chuva e nuvens não alteram a cena. Na versão leve há chuva com água no relevo.
7. Gerar e medir o executável independente (bloqueado pelo Windows, ver acima).
8. Transmissão pela internet: fase futura.
9. Reduzir a memória reservada pelo jogo e investigar a queda da aba do navegador. A versão leve contorna o problema, usando cerca de 0,9 GB.
10. Reduzir a memória do Unreal com o conteúdo novo: subiu de cerca de 12 para 13,0 a 13,5 GB.

## Regerar

Catálogo: `python scripts/catalogo.py`; quem já está publicado só sai se a confiança na base cair abaixo de 0,55 (lugar novo precisa de 0,75). Blender 5.3, em ordem: `scripts/unreal/texturas.py`, `kit.py`, `trecho.py` (usa `lojas.py`, `moveis.py` e `desenhos.py`; a base vem de `osm.py` e `complemento.py`). As alturas e copas vêm de `art/unreal/satelite.json`; para refazê-lo, `npm i --no-save geotiff` e `node scripts/unreal/satelite.mjs`. Editor aberto com `Abrir-Editor.ps1 -Automacao`; de `unreal/KM18`:

1. `python Scripts/send.py Scripts/01_materiais.py 400` e `bash Scripts/importa_tudo.sh <nomes dos GLB>`. Para importar só o que mudou: `assinatura_glb.py` antes e depois de gerar, e `mudou_glb.py`. Se `kit.py` mudou, inclua `kit` na lista: sem as peças novas o `03_mapa.py` para no meio, e rodar `07_roteiro.py` em seguida grava o mapa incompleto;
2. `python Scripts/send.py Scripts/00_exporta_corpo.py 60`, depois `scripts/unreal/pessoas_todas.sh` e `Scripts/08_pessoas.py`;
3. `python Scripts/send.py Scripts/09_ciclista.py 200` (animações de pedalar);
4. `bash Scripts/monta.sh`. Remontar o mapa inteiro com imagem passou de 19 GB de memória. Abra o editor com `-Extra:"-nullrhi"` para montar sem desenhar: fica em cerca de 13,6 GB e termina em pouco mais de 2 minutos.

Antes de um commit, com o editor fechado: `python unreal/KM18/Scripts/limpa_caminhos.py` e `scripts/unreal/limpa_blend.py` no Blender. Eles tiram o nome do usuário do Windows dos arquivos.

`monta.sh` recria o mapa `KM18`, mas preserva o que for feito à mão no nível `KM18_Ajustes`. Correções de lote, cor ou posição ficam em `art/unreal/ajustes.json` e entram em toda geração. O solo usa 100% dos triângulos na malha de reserva do Nanite; sem isso a colisão abre furos e o pedestre trava.

A pasta do projeto está no OneDrive, que criou cópias em conflito de capturas durante os testes. Prefira pausar a sincronização ao trabalhar ou mover o repositório.
