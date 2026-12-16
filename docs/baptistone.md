# Rua Alexandre Baptistone · revisão visual de 16/12/2026

## Como conferir

Na tela inicial escolha Rua Alexandre Baptistone. O seletor usa o segmento mais longo disponível, cerca de 413 m, em vez do primeiro fragmento recortado de 1,94 m. O passeio começa próximo a -23.530539, -46.797430. Em Ajustes, Maps e Google Earth abrem a posição virtual e Street View solicita também a direção da câmera. A imagem disponível pode ficar deslocada do eixo virtual. A consulta externa ocorre ao clicar no link.

## Evidência e interpretação

- [Street View](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=-23.53053877,-46.79743011&heading=6) abriu no nº 526, panorama de fevereiro de 2024. A referência visual mostra portões, sobrados, um volume alto recuado, fiação e veículos estacionados. Não confirma os usos atuais nem alturas.
- [Google Earth](https://earth.google.com/web/search/-23.53053877,-46.79743011) mostrou ocupação densa, telhas cerâmicas intercaladas com coberturas cinzas e claras e vegetação descontínua. Data da imagem aérea não confirmada.
- [Imprensa Oficial de Osasco, abril de 2024](https://osasco.sp.gov.br/wp-content/uploads/2024/04/iomo-2616.pdf#page=100) registra atividade comercial na rua. Não se inferiu que o estabelecimento continue aberto.
- [Planta do KM 18](planta-km18.md) e a malha geográfica existente fornecem os contornos. Não houve importação de imagens ou malhas Google. Não foi criada dependência de API paga.

## Hipóteses do modelo

O volume superior é uma composição de 30 m de altura total dentro de uma pegada agregada da base local. Não representa uma medição. A semente da pegada é verificada no teste geométrico. Mudanças de geometria exigem rever o encaixe. O modelo não cria endereço, acesso ou nova barreira no solo. Fachadas longas usam módulos simplificados. Portões, materiais, cores, posições de postes e copas são ilustrativos.

O script scripts/gardens.py usa Shapely 2 para gerar 1.032 posições candidatas com semente fixa, 84 em praças. O mapa mostra as candidatas. O passeio descarta conflitos próximos e também usa o mobiliário viário preexistente. A quantidade de árvores visíveis varia por distância e disponibilidade de espaço. O script scripts/canopy.py gera art/km18/Copas.blend e public/models/copas.glb em Blender 4.3.2. Cada árvore tem origem no pé do tronco e cor por vértice. A cena ignora o deslocamento de exposição entre exemplares no arquivo de edição.

## Validação

Chromium automatizado, área de 1280 × 800, iluminação diurna e resolução adaptativa. As capturas ficam em artifacts. As leituras do painel são pontuais, sensíveis à carga. Repetir percursos em GPU física antes de avaliar a meta de fluidez. Ver também tests/browser/baptistone.spec.ts e tests/features.test.ts.


| Captura local | FPS pontual | Triângulos |
|---|---:|---:|
| antes-rua.jpg, entrada antiga | 14 | 75.971 |
| comparacao.jpg, entrada antiga revisitada | 7 | 84.003 |
| final-rua.jpg, nova entrada | 5 | 137.372 |
| zanco.jpg, Antônio Zanco | 5 | 121.653 |

A entrada antiga pode ser revisitada com o fragmento #p=-46.7969293,-23.5265933. Há regressão na amostra comparável. Antes de publicar, perfilar CPU e GPU separadamente, priorizar a redução de triângulos em setores fora da vista, validar em celular físico e repetir três percursos controlados. A meta de 60 FPS não foi atingida. O modo econômico dispensa o relevo de materiais e desliga as atualizações de sombra dinâmica. As transformações da malha, as referências de localização e as colisões continuam independentes da qualidade gráfica.
