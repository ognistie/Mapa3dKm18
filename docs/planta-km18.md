# Integração da planta do KM 18

Em 16/12/2026, a folha vetorial fornecida pelo usuário acrescentou 93 contornos à cena de 1.868 feições. O mapa e o passeio usam a mesma coleção de 1.961 feições. Uma face fechada pode representar parte de uma construção. A contagem não equivale a imóveis cadastrados.

Em **Alagamentos → Território → Comparar com a planta do KM 18**, use a vista superior. As vias pavimentadas aparecem em azul. A partir do zoom 16 aparecem os muros em laranja e as edificações em roxo. A sobreposição mostra inclusive divergências com a cena existente. A malha de rotas e as larguras das ruas foram preservadas.

## Procedimento

Com Python 3.11, PyMuPDF, NumPy e Shapely 2 instalados, execute `python scripts/plan.py caminho/km18.pdf` na raiz do projeto. O script verifica o SHA-256 da folha antes de aplicar os pontos de controle. Outra edição exige recalibração. A folha original permanece fora do repositório. Confirmar autoria, data do levantamento e direitos de redistribuição antes da publicação.

O PDF contém escala local. O ajuste de rotação, escala e translação usa dez cruzamentos da malha OSM e dois pontos separados para verificação. Os desvios nestes dois foram de 5,77 m e 2,17 m. Eles medem diferenças com o mapa existente e não estabelecem precisão cadastral. Não há correção local para deformações.

O arquivo plan-lines.geojson guarda os traços recortados ao bairro. O arquivo plan.geojson contém apenas faces da camada CONTORNO_EDIFICACOES entre 24 e 2.000 m², sem furos e com espaço interno para um círculo de 1,5 m de raio. A margem de 35 cm evita contato com vias, calçadas, praças e construções previamente modeladas. Essa margem não compensa o erro de alinhamento.

Na geração inicial, a verificação geométrica encontrou zero interseções dos 93 novos polígonos com os volumes anteriores, asfalto e calçadas. A altura de 6 m, cores, uso e fachadas continuam ilustrativos. Muros da camada de comparação não geram obstáculos. Não inferir alagamentos a partir das hachuras do PDF.

No jogo do Unreal, a mesma folha define a divisão dos lotes: veja [unreal.md](unreal.md#divisão-dos-lotes-pela-planta).
