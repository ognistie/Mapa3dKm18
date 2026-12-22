# KM 18 no Unreal Engine

Estado em 22/12/2026. O projeto web continua preservado; o Unreal reutiliza os mesmos dados geográficos e identificadores.

## Abrir e usar

Requisitos: Windows, Unreal Engine 5.9 e placa compatível com DirectX 12. Num clone novo, rode primeiro `unreal/KM18/Preparar.ps1`: ele copia da engine instalada o conteúdo da Epic que não pode ser redistribuído. Depois regere as pessoas (última seção).

- Editor: abra `unreal/KM18/KM18.uproject` ou rode `Abrir-Editor.ps1`. O mapa inicial é `/Game/KM18/Maps/KM18`.
- Jogo em tela cheia, sem o editor: `Rodar-Jogo.ps1`.

| Ação | Controle |
|---|---|
| Andar / correr | WASD / Shift |
| Olhar ou girar a câmera | arrastar com o mouse |
| Zoom | roda do mouse |
| Local mais próximo | E |
| Alternar rua e vista aérea | V, ou os botões Rua e Aérea |
| Toque (sem teste em aparelho) | dedo à esquerda anda, à direita olha |

A barra inferior controla hora do dia e perfil gráfico. A busca e os pinos abrem o painel do local.

## Matriz visual

Capturas em `art/unreal/entrega/`, 1600×900, perfil Médio.

| Categoria | Antes (web) | Intervenção no Unreal | Evidência | O que ainda falta |
|---|---|---|---|---|
| Edificações | volumes simples | 357 lotes com fachadas, aberturas, coberturas, caixas-d'água e altura estimada por satélite | `r03`, `r05` | repetição de texturas nas coberturas |
| Ruas e calçadas | faixas planas | guia, rebaixos, faixas, malha amarela, lombadas, remendos, placas | `r02`, `r09` | faixa de terra junto a algumas fachadas |
| Vegetação | copas esquemáticas | árvores posicionadas e dimensionadas por satélite, com folhas e vento | `r01`, `passeio.mp4` | poucas espécies |
| Luz | iluminação fixa | Lumen, sombras virtuais; dia, entardecer, noite | `r01`, `r06`, `r07`, `r08` | noite escura vista de cima |
| Pessoas | figuras simples | corpo com roupa, rosto e cabelo, animado | `r02`, `r05` | rosto e cabelo simples de perto; pedestres simulados com roupa de uma só cor |
| Veículos | caixas | 4 modelos de carroceria contínua, com vidros, rodas raiadas e retrovisores | `r02`, `r09` | motos ainda simples; sem interior |
| Interface | painéis variados | busca, painel, clima, hora e gráficos numa só identidade | todas `r*` | créditos em letra pequena |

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
- Horários de transporte: indisponíveis, nenhum foi inventado. A Estação Comandante Sampaio não é tratada como acesso confirmado.
- Clima: Open-Meteo, com hora do dado na tela.

## Medições

RTX 3050 6 GB Laptop, i5-13450HX, 15,7 GB de RAM. Processo `UnrealEditor -game` (conteúdo **não empacotado**), sem janela, 1600×900, perfil Médio (60% da resolução interna, ampliada por TSR). Uma execução em 22/12/2026, com tráfego e pedestres em movimento e sem capturas durante a medição.

| Cena | Quadro médio | p95 | Máximo | GPU média | VRAM | RAM do processo |
|---|---|---|---|---|---|---|
| Rua, caminhando, 15 s | 11,6 ms | 12,9 ms | 23,1 ms | 11,0 ms | 3,0 GB | 3,9 GB |
| Aérea, 12 s | 10,7 ms | 12,1 ms | 14,7 ms | 10,1 ms | 3,0 GB | 3,5 GB |

O pico de 211 ms de uma medição anterior vinha das capturas de tela feitas durante o trecho. Não há medição de tempo de carga, dos perfis Leve e Alto, do pacote nem de streaming. `passeio.mp4` foi gravado quadro a quadro a 30 qps: serve como prova visual, não de desempenho.

Repetir: `Rodar-Jogo.ps1 -Roteiro -Largura 1600 -Altura 900`, depois `python Scripts/metricas.py`.

## Testes de percurso

- **Volta completa:** com `-Volta`, a pessoa caminhou os 425 m da calçada interna, pelas quatro ruas, sem parar. Resumo em `Scripts/volta.py`.
- **Calçadas:** `Scripts/varre_calcada.py` varre as duas rotas com a cápsula do pedestre. A interna está livre; na externa resta uma placa de rua no caminho dos pedestres simulados.
- **Busca:** "drog" retorna Drogaria São Paulo e Drogasil (`r10`). O texto foi inserido pelo roteiro, não digitado.
- **Tráfego:** na mesma volta, os 12 veículos simulados rodaram entre 1,7 e 2,2 km cada, sem parar.
- **Rotas simuladas:** `03_mapa.py` recarrega o mapa e falha se o traçado das rotas se perder. Esse defeito deixava tráfego e pedestres parados, sem mensagem de erro.

## Executável independente: bloqueado

Falta o compilador C++. As árvores (ProceduralVegetationEditor, que traz GeometryScripting) e o clima (HttpBlueprint) usam plugins ausentes do `UnrealGame.exe` pronto, então o Unreal precisa gerar outro executável. Uma tentativa anterior sem compilador falhou por isso.

1. Instale o Visual Studio Build Tools 2022 com MSVC 14.44 e o SDK 26100 do Windows 11. A instalação exige aceitar a licença da Microsoft.
2. Rode `Empacotar.ps1`. O script confere o compilador antes de começar e grava o pacote em `%USERPROFILE%\Tools\KM18_Pacote`.

O script foi reescrito para compilar, mas o empacotamento completo **ainda não foi executado**.

## Pixel Streaming: não montado

Quatro peças separadas:

1. aplicativo Unreal empacotado, numa máquina com GPU (cada visitante consome uma instância);
2. servidor de sinalização e página de streaming (`Engine/Plugins/Media/PixelStreaming2/Resources/WebServers`, obtidos por `get_ps_servers.bat`, que faz download);
3. site web, que pode continuar no GitHub Pages e apenas apontar para o endereço do streaming;
4. dados (`locais.json`, catálogo e Open-Meteo).

O GitHub Pages não executa o Unreal. Depende do pacote acima e, para uso público, de hospedagem com GPU paga. Nada foi contratado.

## Pendências

1. Instalar o compilador, empacotar e medir o pacote.
2. Testar à mão: teclado na busca, arraste do mouse, roda e colisão da câmera.
3. Toque: implementado (esquerda anda, direita olha), **não testado** em tela de toque.
4. Medir tempo de carga e os perfis Leve e Alto.
5. Só a calçada interna foi caminhada de ponta a ponta; outras ruas podem ter obstáculos.
6. Conferir em campo: fachadas, entradas dos comércios, espécies das árvores e alturas.
7. Clima: a temperatura e a condição aparecem na tela, mas chuva e nuvens não alteram a cena.
8. Pixel Streaming.

## Regerar

Blender 5.3, em ordem: `scripts/unreal/kit.py`, `trecho.py`. As alturas e copas vêm de `art/unreal/satelite.json`; para refazê-lo, `npm i --no-save geotiff` e `node scripts/unreal/satelite.mjs`. Editor aberto com `Abrir-Editor.ps1 -Automacao`; de `unreal/KM18`:

1. `python Scripts/send.py Scripts/01_materiais.py 400` e `bash Scripts/importa_tudo.sh <nomes dos GLB>`;
2. `python Scripts/send.py Scripts/00_exporta_corpo.py 60`, depois `scripts/unreal/pessoa.py` no Blender;
3. `bash Scripts/monta.sh`.

`monta.sh` recria o mapa: ajustes feitos à mão no editor se perdem. O solo usa 100% dos triângulos na malha de reserva do Nanite; sem isso a colisão abre furos e o pedestre trava.

A pasta do projeto está no OneDrive, que criou cópias em conflito de capturas durante os testes. Prefira pausar a sincronização ao trabalhar ou mover o repositório.
