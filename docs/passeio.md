# Passeio em terceira pessoa · 14/12/2026

## Como conferir

Execute `npm ci` e `npm run dev`. Abra o endereço do Vite e escolha **Passeio em terceira pessoa**. Comece na Rua Antônio Zanco, entre as áreas densas do conjunto de edificações, perto da Rua Elzo Pitteri e da Rua Tenente João Ferreira. O mesmo gerador atende ao resto do bairro.

- WASD ou setas deslocam o personagem em relação à câmera. Shift acelera. Arraste o mouse ou o dedo para girar e inclinar. Em telas pequenas há botões de toque. Para controle padrão, use os dois analógicos e o primeiro botão para correr. O gamepad físico ainda precisa de validação.
- Em **Mudar local**, procure Swift, Estação, Ônibus ou uma via. **Traçar rota a pé** desenha o percurso virtual no chão, no minimapa e no mapa ao sair. O comprimento é o total inicial entre nós da rede. A linha não se recalcula e não certifica calçadas, entradas, acessibilidade ou segurança. **Ir para este local** reposiciona o visitante e limpa o percurso.
- Abra **Ajustes** para consultar desempenho, mudar qualidade, ocultar a sugestão de proximidade, recuperar a posição inicial ou solicitar tela cheia. Os valores são amostras do navegador. O tempo é a média aproximada derivada dos FPS, e a memória é representada pela contagem de geometrias, sem medição de bytes.
- **Mapa** guarda posição, orientação horizontal e percurso na sessão do componente. Escolha **Retomar passeio** para voltar. Recarregar a página apaga a sessão. Todos os acessos ao passeio usam a câmera em terceira pessoa.

## Responsabilidades e limites

O observatório usa React, MapLibre e os GeoJSON existentes. A área do mapa fica oculta durante o passeio, mantendo seu contexto para retorno. O módulo de passeio carrega Three.js sob demanda e possui seu próprio canvas WebGL2. Não há composição dos dois renderizadores no mesmo quadro. A opção evita converter o estilo cartográfico em uma cena de jogo e permite remover o modo sem migrar o catálogo. O custo é manter o contexto do mapa em memória. WebGPU, bibliotecas de física e serviços adicionais ficaram fora deste incremento. O controlador usa altura amostrada e colisões horizontais.

- `scripts/prepare-walk.ts` une os pavimentos uma vez e lê nós de travessia OSM. Após atualizar as superfícies, execute `npm run prepare:walk` com o arquivo local `.cache/osm-map.json`. A aplicação consome o resultado versionável `public/data/walk.json`. O recorte de 04/12/2026 contém 116 referências de travessia. Faixas só são desenhadas quando há via compatível. Formato, largura, tinta, sentido e suporte de sinalização são ilustrativos.
- `src/walk-world.ts` preserva longitude e latitude em WGS84 e converte ao redor de −46,7988°, −23,529°. X aponta a leste, Z ao sul, Y para cima. A escala local aproximada é de 102.110 m por grau de longitude e 110.753 m por grau de latitude. O índice de 16 m consulta paredes e obstáculos. Passos de até 12 cm limitam a travessia de paredes. A câmera encurta o braço ao detectar colisão. A rota A* usa o grafo importado e pode falhar em componentes isolados.
- `src/district.ts` usa o polígono de cada volume da cena, agrupa edificações e objetos em setores de 80 m, separa triângulos do chão em grupos de 110 m e cria instâncias próximas. As fachadas, vitrines, toldos, portões, árvores, lixeiras e postes são composição procedural. Não há vínculo validado entre vitrine e estabelecimento. O mapa inicial ainda transfere seus arquivos originais, incluindo detalhes. O carregamento espacial se aplica à geração gráfica do passeio.
- `src/avatar.ts` gera o personagem articulado. `src/promenade.ts` controla entrada, gravidade, passagem pela guia, animação, câmera amortecida, luz, névoa, materiais, resolução adaptável e descarte de GPU. O piso acompanha a superfície suavizada com acréscimos para guias e lombadas. Não há levantamento das rampas. As colisões usam os volumes e suportes principais, sem simular saliências decorativas, veículos ou acessos privados. Áreas livres entre volumes podem ser percorridas virtualmente.
- `src/Explore.tsx` pausa controles em menus, exibe dados do catálogo e trata falhas do arquivo de piso e de WebGL. A saída para o mapa permite nova tentativa. A interface recebe posição até quatro vezes por segundo. `src/transport.ts` separa programação, previsão e estimativa. Nenhum registro operacional é criado sem correspondência e fonte.

## Fontes e verificação

Mantêm-se as atribuições de [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL), Microsoft (CDLA Permissive 2.0) e do contorno via Teraserv descritas no README. Telefones e horários, quando presentes, são os campos públicos do recorte OSM, sem confirmação de atividade. Nenhum dado do Google foi incorporado.

Consulta em 14/12/2026, horário de São Paulo.

- [ViaMobilidade](https://trilhos.motiva.com.br/viamobilidade8e9/linha-8---diamante/comandante-sampaio/) indica o acesso A na Av. dos Autonomistas, 5100. O [nó da estação](https://www.openstreetmap.org/node/4593692582) fica fora do limite adotado. O destino é uma [travessia de referência](https://www.openstreetmap.org/node/12999156250) na avenida, aproximadamente 115 m em linha reta do nó. A ligação final e o portão não foram aferidos. [Operação da linha](https://trilhos.motiva.com.br/viamobilidade8e9/linha-8---diamante/) e [Próximo Trem](https://proximotrem.viamobilidade.com.br/) ficam em consultas externas. A segunda página não retornou conteúdo textual utilizável.
- [Prefeitura](https://osasco.sp.gov.br/companhia-municipal-de-transportes-de-osasco/) e [CMTO](https://cmto.com.br/itinerario.php) oferecem consulta de itinerários. O [GTFS da ARTESP](https://dadosabertos.artesp.sp.gov.br/dataset/gtfs) cobre transporte metropolitano, descreve interpolação de passagens e calendário sem exceções de feriados. Não foi confirmada integração municipal GTFS ou GTFS-RT com correspondência às seis paradas OSM. Para habilitá-la, verificar autorização, identificadores, sentido, lado, calendário e exceções antes de exibir horários.
- As páginas de contexto da Wikipédia abriram. Wikimapia não retornou texto útil. O PDF municipal indicado, a busca Google Maps e o site da Viação Osasco não ficaram acessíveis pela ferramenta de consulta. Nenhum deles fundamentou geometria ou horários.

## Relevo e mobiliário urbano

O arquivo [Skadi S24W047](https://s3.amazonaws.com/elevation-tiles-prod/skadi/S24/S24W047.hgt.gz) foi obtido em 14/12/2026 via [Mapzen Terrain Tiles na AWS](https://registry.opendata.aws/terrain-tiles/). Dados globais de elevação SRTM e GMTED2010, USGS. Consulte as [atribuições do projeto](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Para reproduzir, salve a quadrícula em `.cache/S24W047.hgt.gz`, mantenha o recorte OSM original em `.cache/osm-map.json` e execute `npm run prepare:relief`. A execução normal usa apenas o pequeno recorte local `src/relief.json`.

A grade tem espaçamento de um segundo de arco, cerca de 30 metros. A interpolação cúbica suaviza a superfície. O zero vertical da cena é 740 m e a escala não tem exagero vertical. As elevações podem conter influência de vegetação e telhados. São aproximações para o passeio, inadequadas para análise de drenagem, acessibilidade ou engenharia. O mapa aéreo permanece esquemático. Em 26 nós OSM com traffic_calming=hump associados a vias, o perfil parabólico de 10 cm por 3,5 m, a largura e a pintura são ilustrativos. O arquivo mantém as coordenadas e IDs para revisão.

As capturas de satélite enviadas serviram de referência visual geral. Nenhuma textura foi extraída do Google. Cores, árvores, carros estacionados, pedestres e fachadas são ilustrações geradas localmente. As posições e espécies das árvores não foram verificadas. Pedestres simulados usam pequenos trajetos em trechos de calçada livres na amostragem. A preferência de movimento reduzido mantém os figurantes parados.

## Verificação do primeiro incremento, antes do relevo

Em 14/12/2026 passaram o build com TypeScript, 27 testes unitários, o validador do catálogo e os 26 testes Playwright (`npm run test:browser -- --timeout=60000`). O catálogo tem um registro histórico sem geometria. O build avisa sobre o tamanho do pacote MapLibre.

Após pré-otimizar as dependências no Vite, o teste de entrada, deslocamento, transporte, rota e retomada passou nos dois perfis. O Chromium automatizado mostrou amostras de 3 FPS, 81 chamadas e 141.928 triângulos no desktop (1440 × 1000), e 13 FPS, 73 chamadas e 80.040 triângulos em uma amostra móvel (390 × 844), com outra de 6 FPS na retomada. As metas de 60 e 30 FPS não foram demonstradas. As medições incluem automação com captura e não representam um teste físico de GPU ou celular. Verifique o painel Ajustes no dispositivo de destino.

## Validação da navegação unificada

Use **Mudar local → Lombadas** e escolha a Avenida Olavo Bilac. O atalho procura um nó da rua aproximadamente 12 m antes do ponto e orienta a câmera para a lombada. A seta no minimapa mostra a direção da câmera. O poste ilustrativo de uma placa ou semáforo pode ser deslocado para a margem quando o nó está sobre o eixo. A coordenada do cadastro original permanece disponível.

Build, catálogo e 28 testes unitários passaram. A bateria inicial do navegador teve 25 sucessos e um teste de catálogo que aguardava o cartão antes de abrir Alagamentos. O teste corrigido e os dois novos testes do atalho passaram em execuções direcionadas. O cenário de passeio completo registrou amostras de 2 FPS no perfil desktop antes da última redução de distância dos objetos, e de 6 a 7 FPS no móvel emulado. O desempenho em GPU física e a fidelidade de cada endereço continuam sem validação. O pacote MapLibre permanece acima do limite de aviso do Vite.
