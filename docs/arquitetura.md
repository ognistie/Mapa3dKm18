# Modelo territorial 3D — 04/12/2026

## Decisão

### Atualização de imersão

`scripts/enrich-scene.ts` separa geometrias documentais de elementos visuais. `src/street-dimensions.ts` mantém parâmetros de largura por classe e interpreta somente valores métricos explícitos. Nesta amostra não há larguras OSM informadas: os 208 trechos recebem valores ilustrativos. Calçadas e meio-fio também não são levantados em campo.

Buffers em metros geram pavimento e envoltória de calçadas. A diferença entre a união externa e a união dos pavimentos mantém cruzamentos desobstruídos. Os volumes de exibição são recortados pela superfície das vias; o arquivo original de pegadas continua preservado. Fachadas procedurais são elementos decorativos separados, com limite de detalhes por edificação. Não são evidências de portas, janelas ou acessos reais.

`src/navigation.ts` controla posição contínua em uma aresta, distância percorrida e reversão. `requestAnimationFrame` integra velocidade × tempo com limite de delta para evitar saltos após ocultação da página. Curvas suaves ajustam o olhar; cruzamentos escolhem a conexão mais alinhada à direção vista. Não há teletransporte entre ruas durante o movimento. Teclas são mantidas em estado, sem depender de repetição do sistema. A câmera usa altura dos olhos configurável e suaviza rotação.

Os dados da via são associados às arestas do grafo para não assumir o nome da rua adjacente ao selecionar uma viela perto de cruzamento. O ponto inicial do seletor é calculado no meio do comprimento, não pelo índice do vértice. Arrastar para olhar não deve acionar a consulta de edificação ao soltar o botão.

`MiniMap.tsx` desenha orientação e posição sem outra API. Ajustes incluem velocidade, altura, campo de visão, luz artística e detalhes; tela cheia depende da API do navegador. O módulo de estilo está em `urban-scene.ts`. Fachadas têm visibilidade por zoom e podem ser desativadas; a carga inicial dos dados permanece. FPS em GPU de celular físico ainda não foi medido.

Substituir o raster regional por geometrias locais recortadas ao KM 18. MapLibre renderiza solo, vias e extrusões; Turf processa interseções e a rede de caminhada. Sem backend, banco, API cartográfica em runtime ou extração de conteúdo Google.

O Google segue como possibilidade futura de fotorealismo; o componente de prova anterior não é carregado pela interface. A necessidade atual de remover todo o entorno e minimizar custo é atendida pelo modelo vetorial aberto, com aparência de maquete.

## Responsabilidades

### Pontos de interesse e clima

- `prepare-places.ts`: extrai nós ou áreas cadastradas do mesmo snapshot OSM, verifica pertença ao bairro e preserva as coordenadas originais de nós. Áreas recebem ponto representativo interno com precisão explicitamente diferente. Não faz scraping ou geocodificação Google.
- `places.ts`: valida IDs, tipos, URLs HTTPS, coordenadas, atribuição e procedência. Falha do catálogo não bloqueia a cena.
- `street-furniture.ts`: produz objetos simbólicos a partir desses pontos. Abrigos/bancos respeitam atributos explícitos. Não simula fases de semáforos ou operação do transporte.
- `PlacesExplorer.tsx`: busca por nome/endereço/via de referência, categorias, distância virtual, fontes e ações de câmera. Distâncias ordenam registros, não constituem rotas ou tempo real.
- Marcadores DOM são atualizados em movimento e limitados a proximidade de 180 m na caminhada para reduzir poluição visual; o catálogo continua contendo toda a amostra. Localizar no mapa não altera coordenadas dos dados. Mobiliário segue o filtro de categoria.
- `weather-service.ts`: consulta Open-Meteo, valida unidades e formato temporal, mantém cache de 15 minutos e classifica dado antigo. Latitude/longitude são públicas e fixas; a resposta é regional.
- `WeatherCard.tsx`: estado de carregamento, timeout, erro, repetição e última informação marcada como desatualizada quando há falha posterior. A integração não interfere na câmera, luz artística ou decisões de risco.

Fontes consultadas em 04/12/2026: [políticas OSM](https://operations.osmfoundation.org/policies/api/), [Open-Meteo](https://open-meteo.com/en/docs), [termos meteorológicos](https://open-meteo.com/en/terms), [restrições Google Places](https://cloud.google.com/maps-platform/terms/maps-service-terms), [registro municipal de endereço Swift](https://osasco.sp.gov.br/site/wp-content/uploads/2023/07/iomo-2475.pdf#page=77). As referências de endereço não certificam coordenadas, entrada ou funcionamento atual.

Não há integração Google Maps/Places instalada que permita esta extração no motor atual. A busca de plugins não encontrou um conector Maps adequado. O mapa principal utiliza dados OSM/CDLA e oferece somente links externos de conferência Google, sem misturar atribuições.

- `scripts/prepare-neighborhood.ts`: lê os snapshots, recorta polígonos de edificações e linhas de vias, preserva proveniência e registra alturas ilustrativas.
- `src/region.json`: contorno canônico simplificado, com fonte e limitação. A fonte atribui o dado ao Censo 2022; não foi verificado contra a malha original. Não tratar como limite municipal atualizado e certificado.
- `src/neighborhood.ts`: pertença ao polígono, construção do grafo, seleção de ponto inicial, escolha de vizinho conforme direção do olhar e cálculo do alvo da câmera.
- `src/OpenMap.tsx`: cena 3D, navegação aérea e ao nível da rua, seleção de rua e consulta às edificações. A câmera de rua parte de cerca de 2,5 m sobre um terreno plano.
- `src/data.ts` e `public/data/records.geojson`: catálogo histórico independente, com validação e procedência. Não derive alagamentos da cena 3D.
- `App.tsx`: interface, filtros e seleção de evidências.

## Recorte e movimento

Edificações são intersectadas com o polígono irregular, não apenas selecionadas por centroide. As linhas são divididas na borda e conservadas pelo ponto interno de cada segmento. O grafo preserva vértices OSM e subdivide arestas em passos de até 3 m, conservando apenas pontos internos. Não há saltos arbitrários entre ruas durante uma caminhada; o seletor é um reposicionamento explícito.

MaxBounds limita a câmera aérea a uma caixa envolvente. Não representa o bairro: o recorte real dos dados é o polígono. Interações de rua mantêm o ponto virtual no grafo; o alvo do olhar pode apontar para o exterior, que não contém elementos de outros bairros.

Não há cálculo de acessibilidade real, interior de imóveis, detecção de veículos, permissões de entrada, pavimento físico, travessias seguras ou modelagem de calçadas. Caminhada é apenas uma interação virtual.

## Fontes e reprodução

Arquivos brutos em `.cache/` (ignorados no Git):

1. `boundary.geojson`: https://www.teraserv.com.br/ferramentas/coordenadas-de-bairros/sp/osasco/km-18/contorno.geojson?baixar=1
2. `osm-map.json`: https://api.openstreetmap.org/api/0.6/map.json?bbox=-46.8067,-23.5342,-46.7882,-23.5227
3. `building-links.csv`: https://bfppub.blob.core.windows.net/%24web/2026-11-12/dataset-links.csv
4. `buildings-ms.csv.gz`: selecionar Location=Brazil e QuadKey=210311121 nesse índice e baixar a URL declarada. O arquivo contém GeoJSON por linha compactado, apesar da extensão.

Depois, executar `npm run prepare:neighborhood`. Baixar os snapshots só ao atualizar os dados; não repetir consultas a cada acesso ao aplicativo. A API OSM direta funcionou após falhas dos endpoints Overpass; não existe dependência desses endpoints em runtime.

SHA256 dos snapshots usados:

| Arquivo | SHA256 |
| --- | --- |
| boundary.geojson | F50C98BA432822903AA4B0A13F32922940D2BA57B39C139705A0D7081345836F |
| osm-map.json | 7FE056AA525828FCED6F9172BA0CA30B2F9DCF61282A5C81BA55B3E6C237FA6D |
| buildings-ms.csv.gz | 7B813149EA64BC5CE14FD34A57BEA3202496D33BFD9A2447AF2B4BA3ECB430A8 |

A base Microsoft é licenciada em [CDLA Permissive 2.0](https://cdla.dev/permissive-2-0/); texto em `public/data/LICENSE-CDLA-Permissive-2.0.txt`. O complemento OSM é [ODbL](https://www.openstreetmap.org/copyright), identificado por feição. A atribuição fica visível no mapa. Os originais municipais sobre alagamento permanecem em seus sites, sem redistribuição dos documentos.

## Fidelidade e evolução

Contagem final: 1.738 polígonos de edificações, 208 trechos de vias. Não equivalem a imóveis individualizados ou 208 ruas. A detecção automática pode representar vários telhados como uma feição, omitir áreas e divergir do arruamento. Alturas desconhecidas recebem 6 m explicitamente ilustrativos. Não foram criadas coordenadas fictícias para completar a malha.

Sem relevo ou levantamento de drenagem: não calcular profundidade ou risco a partir desse modelo. Melhorias futuras: conferir limites originais IBGE/Prefeitura, revisar telhados e alturas, importar suscetibilidade com sua escala, adicionar terreno licenciado e avaliar fotorealismo separadamente. O motor WebGL e seu worker são os principais assets de código; o build avisa que um chunk é grande. Desempenho em celular físico permanece sem medição.

## Falhas

Se edificações ou vias não carregarem, exibir erro e permitir nova tentativa; o catálogo continua acessível. Falha no catálogo não deve ser mostrada como zero ocorrências. Não há escrita externa, efeitos irreversíveis ou retentativas automáticas de APIs.
