# Verificação — modelo 3D do KM 18

Data: 04/12/2026.

- Build TypeScript/Vite passou. Aviso de chunk grande do motor WebGL; não é falha de compilação.
- 25 testes de dados/geometria/clima passaram: recorte, navegação, dimensões, preservação de coordenadas de nós OSM, URLs e IDs de pontos, abrigos/bancos conforme cadastro, unidades meteorológicas, referência temporal e identificação de dados antigos.
- 24 cenários distintos de navegador em Chromium: 16 existentes passaram na execução completa; após corrigir a ação de entorno antes da cena estar pronta, os 8 cenários de locais e temperatura passaram na repetição direcionada. Viewports 1440×1000 e 390×844.
- Validador do catálogo passou: 1 registro histórico e 0 geometrias de ocorrências. Edificações não são ocorrências de alagamento.

Testes de navegador: catálogo e foco por teclado; ausência de requisições Google/tiles; falha e recuperação do catálogo; falha de arquivo 3D; avanço/retorno contínuos por botões e W; Escape; seleção da Avenida Comandante Sampaio e da Viela Treze de Maio; velocidade, iluminação e detalhes; minimapa; olhar por arraste de mouse e gesto de toque via protocolo Chromium; posição preservada durante o olhar; dimensões do canvas, ausência de transbordamento e captura visual.

O teste de seleção de viela detectou a utilização indevida do nome da rua adjacente no cruzamento. Corrigido com ponto inicial no meio do comprimento e informação de via por aresta. A interação de arraste foi verificada em uma área livre do canvas, sem sobrepor o minimapa.

Capturas inspecionadas: `artifacts/desktop.png`, `artifacts/mobile.png`, `artifacts/desktop-street.png` e `artifacts/mobile-street.png`. O modelo é uma maquete de volumes, não imagens fotográficas.

Na prévia integrada, a cena detalhada iniciou corretamente com antialiasing. O navegador integrado recusou a API de tela cheia; o aplicativo mostrou a mensagem de indisponibilidade e manteve a navegação. Tela cheia depende do suporte/permissão do navegador. Em desktop, a cena ocupa a altura da janela e os painéis têm rolagem independente.

Não verificados: dispositivos físicos, outros navegadores, FPS real em GPU limitada, correspondência de cada telhado com levantamento atual, alturas e larguras reais, limite original IBGE e atualizações municipais. Os 208 trechos não possuem largura cadastrada nesta amostra; larguras e calçadas são ilustrativas e os modelos de sinalização são simbólicos. Fachadas são decoração procedural. Sem ativação de Google Maps, Street View, faturamento ou publicação.

## Locais e temperatura

Catálogo: 60 pontos cadastrados no OSM — 21 semáforos, 11 placas, 6 paradas, 21 comércios e 1 serviço. Os nós mantêm as coordenadas do snapshot; áreas recebem ponto representativo e não uma suposta entrada. Precisão de campo, existência atual de cada negócio e posição dos suportes físicos não foram certificadas. Não foram importados dados Google Places. Objetos 3D de mobiliário são símbolos, não levantamentos arquitetônicos ou fases operacionais.

Open-Meteo respondeu na consulta de integração feita pelo terminal. Os testes de navegador usam resposta meteorológica controlada para verificar formato e erros, sem tratar a temperatura de fixture como valor real. O aplicativo consulta a fonte ao abrir, periodicamente enquanto visível e ao voltar para a aba. A prévia real depende da conectividade da API; clima indisponível não bloqueia o mapa.

Na prévia integrada, a API real também respondeu e o indicador exibiu 22,4 °C durante a conferência (valor pontual, não fixado no aplicativo). Os 6 registros de parada apareceram no filtro. A via de referência prioriza arruamento veicular para não nomear a parada pela calçada/viela mais próxima; continua sendo uma referência automática, sem nome oficial presumido.

Falhas verificadas: HTTP 503 do clima e do catálogo de pontos, repetição bem-sucedida, fonte inválida, unidade errada, dado antigo/futuro. Um teste geométrico excedeu 5 s quando executado com Chromium concorrente; o limite específico foi ampliado para 15 s, preservando as mesmas verificações de interseção.
