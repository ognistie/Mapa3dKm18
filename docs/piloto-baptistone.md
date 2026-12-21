# Rua Alexandre Baptistone · piloto navegável

No mapa, selecione **Trecho piloto**. Use WASD ou clique no chão, arraste para girar e use a roda para aproximar ou afastar. Em **Mudar local**, as distâncias são em linha reta. A busca e o mapa priorizam o maior fragmento de cada rua. Em **Ajustes**, compare a posição com Street View e Earth.

## Escopo e evidências

A base de comparação foi 4d5fb62. A inspeção inicial mostrou vãos cegos, portões repetidos e calçadas lisas. O recorte para os módulos usa o centro em -23.530539, -46.797430 e raio de 114 m. O teste seleciona paredes com pelo menos 4 m de comprimento voltadas para o eixo da via, a menos de 16 m dele. Fachadas de lojas já associadas e lotes com modelos completos têm prioridade. Ver [referências locais](baptistone.md) e [limites da planta](planta-km18.md).

O catálogo local contém dois sinais de parada da Avenida Olavo Bilac em até 115 m, nós OSM 5682343782 e 5682343783. A loja mais próxima catalogada fica a aproximadamente 146 m do centro. Não há parada de ônibus cadastrada nesse raio. O piloto tem cobertura parcial do conjunto desejado de comércio e transporte. A ausência de pontos na base não prova ausência no território. Nenhuma nova posição foi inferida das imagens. O itinerário de ônibus continua sendo uma simulação sobre dados GTFS. O catálogo de alagamentos tem um registro sem geometria validada.

A referência de volume e sombra veio de jijij.mp4 em torno de 5 s. De grfrfr.mp4, aos 17 s, veio a prioridade de preservar marcos como a torre recuada. A sequência noturna de koajsais.mp4 aos 46 s continua como meta de legibilidade. Os links externos do YouTube e X do texto não puderam ser avaliados. As imagens são referências de linguagem visual. Não há levantamento individual de fachadas, cores, guias ou altura.

## Modelos e montagem

| Arquivo | Função |
| --- | --- |
| scripts/baptistone.py | Geração determinística em Blender 4.3.2 com cena limpa |
| art/km18/Baptistone.blend | Quatro objetos separados para edição em metros |
| public/models/baptistone.glb | 304.256 bytes, geometria e cores por vértice, autoria procedural deste projeto |
| src/district.ts | Encaixe, materiais e lotes de instâncias |
| src/street-visibility.ts | Descarte fora da câmera no modo econômico sem sombras |

Portal0 usa ripas de madeira, Portal1 usa venezianas horizontais e Portal2 usa perfis verticais. Cada módulo tem largura nominal de 5 m e frente +Z no Three.js. JanelaJardim é centrada no vão superior. A posição horizontal no arquivo Blender separa as peças para edição e é ignorada na montagem. Para regenerar, use `blender --background --factory-startup --python-exit-code 1 --python scripts/baptistone.py` na raiz. Salve edições manuais em outra cópia antes de regenerar.

O material padrão do Three.js recebe variação procedural de rugosidade por cor e grão em coordenadas locais. Vidro opaco e sombras de contato pintadas são aproximações. Os acessórios não possuem colisão individual. A colisão de fachada usa a pegada original. A vista aérea mantém seus volumes simplificados.

## Ensaio

Com o Vite em 127.0.0.1 na porta 5173, execute `node scripts/benchmark.mjs nova-amostra`. Capturas bairro.jpg, rua.jpg, percurso.jpg e medidas.json ficam em artifacts/nova-amostra. Comparar com artifacts/base e artifacts/piloto. Chromium via Playwright, Windows, ANGLE Vulkan SwiftShader por CPU, 1280 × 800, buffer adaptativo estabilizado em 704 × 440, cena diurna, câmera inicial de 4,3 m. Após 5 s parado, avanço W por aproximadamente 8,5 s. Tráfego e carregamento assíncrono não são determinísticos. Uma amostra por versão.

| Indicador | Inicial | Piloto |
| --- | ---: | ---: |
| FPS médio | 8,04 | 7,88 |
| Quadro mediano em ms | 126,5 | 128,1 |
| P95 em ms | 135,7 | 139,6 |
| Máximo em ms | 139,6 | 172,3 |
| Chamadas no HUD final | 76 | 82 |
| Triângulos no HUD final | 136.142 | 128.312 |
| Geometrias | 114 | 118 |
| Heap JS aproximado em MB | 239 | 239 |
| Transferência GLB em bytes | 2.120.020 | 2.424.576 |
| Seleção até Idle em ms | 4.968 | 5.840 |

O primeiro ensaio com os módulos marcou 6,59 FPS e 185.898 triângulos. A limitação de distância e a compactação das instâncias visíveis reduziram essa carga. O heap não mede VRAM. O teste não demonstra ganho de FPS sobre a base. Antes de replicar, medir em GPU física e celular real, revisar o custo do sombreamento e dos veículos, comparar entardecer e noite e verificar as fachadas em campo. As metas de 60 FPS e 30 FPS continuam abertas.
