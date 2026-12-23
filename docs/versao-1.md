# KM 18 · versão 1.0

A entrega reúne os incrementos do roteiro em uma versão integrada.

- 0.3 — Recuperação gradual da distância da câmera após obstáculos. A colisão usa a pegada do imóvel e obstáculos circulares. Objetos móveis continuam decorativos.
- 0.4 — Texturas locais do pacote de arte em asfalto, calçada e reboco. Molduras, cores e intervalos de janelas variam por volume. A identidade do edifício é ilustrativa.
- 0.5 — Em Ajustes, selecione dia, noite, chuva, tempo regional ou ciclo de dois minutos. O modo regional usa a estimativa Open-Meteo ao selecionar. Em falha, mantém luz diurna. Os veículos percorrem trechos retos amostrados e aguardam quando o avatar está à frente. O modelo não representa tráfego real, semáforos sincronizados ou rotas completas.
- 0.6 — Em Mudar local, busque rua e número, por exemplo Rua Antônio Zanco 41. O GPS requer permissão e HTTPS ou localhost. A posição é usada uma vez, sem rastreamento. O ponto de chegada e as rotas virtuais usam a malha viária. A estrela grava o destino localmente. Um toque no minimapa abre a via mais próxima.
- 0.7 — No passeio, abra Ajustes para registrar a posição virtual com a data atual. Em Alagamentos, consulte ou exclua os relatos. Os dados ficam no armazenamento local da origem e podem desaparecer ao limpar o navegador. Não há denúncia oficial, envio a terceiros ou verificação independente.
- 1.0 — A publicação no GitHub Pages foi retirada em 22/12/2026 a pedido. O conteúdo que estava no ar ficou guardado na ramificação `arquivo/site-v1.0`. A compilação local continua com `npm run build`.

## Fontes e reprodução

Os arquivos processados acompanham o projeto. A atualização é opcional.

1. [CNEFE 2022, IBGE, Osasco](https://ftp.ibge.gov.br/Cadastro_Nacional_de_Enderecos_para_Fins_Estatisticos/Censo_Demografico_2022/Arquivos_CNEFE/CSV/Municipio/35_SP/3534401_OSASCO.zip). Extraia o CSV em .cache e execute `node scripts/addresses.mjs`. O recorte conserva uma coordenada por rua e número positivo, sem complementos, com 3.614 referências. A posição pode ser compartilhada e não comprova a localização da entrada.
2. [Carta de suscetibilidade, SGB/IPT, Osasco, 2015](https://rigeo.sgb.gov.br/items/972a3e98-9e38-4227-85c8-f859354b8919). Extraia bc_osasco_sp.zip e sig_osasco_sp.zip em .cache, preservando Hidrografia, Altimetria e 12.Suscetibilidade. Execute scripts/territory.py com DuckDB 1.4.3 e spatial instalado em .cache/duckdb. O script recorta no sistema SIRGAS 2000 UTM 23S e exporta GeoJSON WGS84. A camada representa suscetibilidade de inundação na escala da carta. Os cursos de água não são um cadastro de galerias pluviais. As curvas da carta são independentes do terreno SRTM do passeio.
3. Os 25 serviços adicionais vêm da mesma edição Overture do catálogo. Consulte bairro.md para preparar os dados. A disponibilidade e o endereço de cada loja ainda exigem verificação em campo.

Otimizações finais incluem índice espacial dos obstáculos e redução adaptativa de setores, vegetação e sombras. Para medir, execute `npm run test:browser -- release.spec.ts visitor.spec.ts`. As amostras do Chromium automatizado não substituem medições físicas.