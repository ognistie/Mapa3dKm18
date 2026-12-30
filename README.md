# KM 18 — mapa virtual 3D

Maquete navegável do KM 18, Osasco/SP, recortada ao bairro. Edificações aproximadas, ruas selecionáveis, exploração ao nível da rua e catálogo separado de registros históricos de alagamento. Não usa Google Maps ou tiles externos na cena principal e não exige chave ou faturamento.

## Ateliê de modelos 3D

Abra **Ateliê 3D** no cabeçalho para examinar 12 módulos originais, o personagem animado e um estudo de trecho com 28 pegadas do bairro. A biblioteca inclui casas, comércios ilustrativos, prédio, árvores, flores e mobiliário. Arquivos Blender/GLB, integração, reprodução e limites em [modelos 3D](docs/modelos-3d.md).

## Passeio livre em terceira pessoa

Escolha **Passeio em terceira pessoa** para começar na Rua Antônio Zanco. Use WASD ou setas, Shift para correr e arraste para olhar. Em **Mudar local**, selecione uma via ou local para traçar uma rota virtual. **Mapa** retorna ao observatório e **Retomar passeio** recupera a posição na sessão. Consulte [controles, arquitetura, fontes e limites](docs/passeio.md). Todos os acessos à rua abrem a visão em terceira pessoa.

## Executar no Windows

Node.js 24 foi usado no desenvolvimento. Na pasta do projeto:

```powershell
npm ci
npm run dev
```

Abra http://127.0.0.1:5173/. Ctrl+C encerra o servidor. `npm run build` gera `dist/`; `npm run preview` serve esse build localmente.

### Versão leve: o jogo em qualquer computador

Dois cliques em `Abrir-KM18-Leve.cmd` (ou `npm run leve`) abrem o mesmo bairro desenhado direto pelo navegador, sem Unreal e sem placa de vídeo dedicada, em `http://127.0.0.1:5181/?leve`. Dá para andar, entrar nas 13 lojas, pedalar, dirigir e simular chuva no relevo. Medições e limites em [docs/versao-leve.md](docs/versao-leve.md).

### Com os gráficos do Unreal

Com o Unreal Engine 5.9 instalado, dois cliques em `Abrir-KM18.cmd` (ou `npm run local`) abrem o site com o jogo do Unreal dentro da página, em `http://127.0.0.1:5180`. O endereço só funciona enquanto essa janela estiver aberta. O jogo cobre o bairro inteiro, com 13 lojas em que dá para entrar e bicicletas para pedalar. Detalhes em [docs/unreal.md](docs/unreal.md).

## Explorar o bairro

- Arraste para deslocar a visão aérea; use zoom e rotação do mapa.
- **Recentrar** restaura a visão geral. **Alagamentos** abre o catálogo histórico.
- Escolha uma rua pelo nome, clique no pavimento ou use **Explorar ao redor** no catálogo de locais. Dentro da cena, use **Mudar local** para escolher outro destino.
- O passeio inicia na Rua Antônio Zanco quando nenhum destino foi escolhido. A posição é preservada ao sair para o mapa e retomar. Use **Ajustes** para mudar a qualidade gráfica ou voltar ao início.
- As edificações selecionáveis no mapa mantêm suas fontes. O passeio usa relevo aproximado e 26 referências de lombadas. Veja [dados e limites do passeio](docs/passeio.md).

As superfícies das vias usam polígonos em metros, em vez de espessura em pixels. Valores ilustrativos usados quando não há cadastro: avenidas 8–11 m conforme classe, ruas locais 6 m, serviço 4 m, vielas 2,5 m e caminhos 1,6–1,8 m. Calçadas ilustrativas de 1,4 m e desnível de 0,15 m são omitidas nas vielas/caminhos ou onde o OSM informa `sidewalk=no`. São parâmetros de protótipo, não medidas reais do bairro. Nenhuma das 208 feições de via desta amostra tem largura cadastrada no OSM; todas as larguras atuais são ilustrativas.

A sinalização pintada é decorativa. Não representa faixas ou condições viárias reais, nem deve ser usada para planejar travessias, acessibilidade ou drenagem. Em **Dimensões desta via**, consulte os parâmetros e a origem da largura.

## Dados e precisão

**1.868 volumes e 208 trechos de vias** estão recortados ao contorno. A base original tem 1.738 edificações e a camada complementar traz 130 volumes do Google Open Buildings via Overture. A contagem representa feições da maquete. 1.850 volumes têm altura estimada por satélite, sem medição em campo.

- Contorno: polígono simplificado atribuído ao IBGE/Censo 2022, obtido via [Teraserv](https://www.teraserv.com.br/ferramentas/coordenadas-de-bairros/sp/osasco/km-18). O original do IBGE e alterações municipais posteriores ainda precisam de conferência. Esse recorte pode diferir do bairro no uso cotidiano.
- Edificações: [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints), release 12/11/2026, partição 210311121; complementadas por OSM onde não se sobrepõem. Telhados detectados automaticamente podem conter erros e omissões.
- Vias: [OpenStreetMap](https://www.openstreetmap.org/copyright), consulta de 04/12/2026. A rede virtual não é recomendação de acesso ou rota segura.
- Alturas: mediana por edificação do [Google Open Buildings 2.5D Temporal](https://sites.research.google/gr/open-buildings/temporal/), 2023, CC BY 4.0 (`scripts/prepare-heights.mjs`). Os 18 volumes sem evidência suficiente mantêm **6 m ilustrativos**. A origem aparece na consulta à edificação. Sem fachadas reais, relevo, medição de terreno ou simulação hidráulica.

Os dados fora do contorno são removidos por interseção geométrica. A câmera aérea tem limites retangulares de deslocamento, mas as geometrias visíveis e os pontos da rede de caminhada ficam no polígono irregular. O entorno vazio é intencional. Para evitar paredes bloqueando vias de largura aproximada, os volumes de exibição são ajustados ao corredor ilustrativo; as pegadas originais permanecem separadas em `buildings.geojson`.

O catálogo histórico contém a descrição de um trecho da Av. Comandante Sampaio em documento municipal de 2011, sem geometria publicada. Data dos eventos desconhecida. Esse registro não é uma ocorrência atual nem é georreferenciado a partir da maquete. Consulte a camada SGB/IPT em Alagamentos e o [guia da versão 1.0](docs/versao-1.md).

Metadados: `public/data/neighborhood-metadata.json`. Contrato do catálogo: `src/data.ts`. GeoJSON em WGS84, longitude/latitude. Dados de edificações e vias não entram no catálogo de alagamentos.

## Locais cadastrados e mobiliário urbano

O botão **Locais reais** abre busca e filtros para 205 registros dentro do contorno. São 67 referências do OpenStreetMap e 138 comércios e serviços adicionais da Overture. A cobertura é parcial e o funcionamento atual pode variar. Consulte o [guia de atualização](docs/bairro.md).

Os pontos de nós usam exatamente a longitude/latitude cadastrada. Estabelecimentos mapeados como áreas usam um ponto representativo dentro da área: não é a entrada do imóvel. Nenhum endereço foi geocodificado por aproximação para completar o catálogo. O painel mostra coordenadas, fonte, via próxima e limites de precisão. **Ver no mapa** centraliza o ponto; **Explorar ao redor** posiciona a câmera na rede de ruas próxima e volta o olhar para o local, sem mover o marcador.

Exemplos incluídos: Swift, Drogaria São Paulo, Oxxo, The Pet, Center Piva, Armazem 18, bancos e postos de combustível. O endereço da Swift tem uma referência documental municipal adicional de 2023; isso não certifica sua coordenada ou operação atual. Cadastro comercial não significa loja aberta.

Semáforos e placas têm representação 3D simbólica nas referências cadastradas. A orientação, dimensões e posição física do suporte não foram medidas. As lentes não indicam a fase real do sinal. Abrigos e bancos são desenhados somente quando os atributos da parada informam sua presença. Não foram inventadas linhas, horários ou nomes oficiais de paradas.

Dados: `public/data/places.geojson`, procedência em `places-metadata.json`; atualização local com `npm run prepare:places` usando o snapshot OSM. O script também produz fixtures mínimas de nós para testar preservação de coordenadas, sem depender do cache bruto para rodar testes.

Não houve importação de Google Places. Seus [termos específicos](https://cloud.google.com/maps-platform/terms/maps-service-terms) restringem o uso desse conteúdo em mapa não Google. Os links **Conferir este ponto no Google Maps** são URLs externas construídas com as coordenadas independentes do OSM; não representam validação ou associação a um cadastro Google. Fontes externas e cadastros podem divergir. Para precisão de campo, conferir cada posição, entrada, suporte, sentido da via e funcionamento com fontes municipais e levantamento local.

## Temperatura do dia

O indicador do cabeçalho consulta [Open-Meteo](https://open-meteo.com/en/docs) para a região do KM 18: temperatura atual de modelo, sensação, umidade e mínima/máxima previstas para o dia. Exibe o horário da referência em São Paulo, fonte e aviso de dado antigo. Não é leitura de uma estação instalada no bairro e pode corresponder a uma célula meteorológica cujo centro fica fora do recorte.

A consulta ocorre na abertura e a cada 15 minutos enquanto a página está visível. Há cache em memória, atualização manual, timeout e tratamento de indisponibilidade, sem valores substitutos fictícios. Dados com mais de uma hora ou referência incoerente são identificados como desatualizados. Sem permissão de geolocalização: a coordenada consultada é fixa e pública, no bairro.

A API gratuita é destinada a uso não comercial conforme [condições atuais](https://open-meteo.com/en/terms). Reavaliar o plano antes de uso comercial ou aumento de tráfego. A atribuição permanece visível. A cena 3D continua funcionando quando a API está indisponível.

## Custos e Google (cena principal)

`npm run prepare:scene` gera `urban-surfaces.geojson`, `urban-details.geojson` e `scene-buildings.geojson` a partir dos arquivos locais. Execute após atualizar a base com `prepare:neighborhood`. O enriquecimento pode levar alguns minutos; não é executado ao abrir o mapa. A cena detalhada tem vários MB; desligar detalhes reduz a renderização, mas não evita o download inicial. Considere compactação HTTP ao publicar.

A cena principal é servida por arquivos locais, sem franquias ou chamadas de APIs cartográficas externas. Requer apenas o computador do usuário; a tipografia web possui fallback caso não haja conexão externa. Hospedagem pública poderá ter custo e não foi contratada.

A prova anterior `src/GoogleMap.tsx` foi mantida como referência, mas saiu da interface: não oferece o recorte vetorial deste modelo e não é carregada pela aplicação. Não é necessário configurar `.env.local` para a maquete. Fotorealismo e Street View seriam uma integração diferente, sujeita a cobertura, termos e preços do Google, com autorização prévia para faturamento.

## Verificar

```powershell
npm run build
npm test
npm run check:data
# Navegador oficial de testes, instalado uma vez:
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location) '.cache\browsers'
npm exec -- playwright install chromium
npm run test:browser
```

Os testes verificam recorte de todas as edificações, pontos de caminhada dentro do bairro, movimento por vias, filtros, erros de dados e interface desktop/celular. Ver [registro de verificação](docs/verificacao.md).

## Reproduzir o processamento geográfico

Não é necessário baixar nada para usar o aplicativo: os GeoJSON finais já estão incluídos. Para atualizar as fontes, veja [arquitetura e proveniência](docs/arquitetura.md). O comando `npm run prepare:neighborhood` lê os arquivos brutos de `.cache/`; não efetua downloads automaticamente. A partição Microsoft inteira tem cerca de 148 MB compactados e não é enviada ao navegador. O arquivo final de edificações tem cerca de 1,13 MB.

Antes de publicar ou modificar a base, confira o contorno original com a Prefeitura/IBGE e preserve fontes e licenças. A base Microsoft é CDLA Permissive 2.0; o texto acompanha os arquivos. Vias e complementos OSM são ODbL. Não houve publicação ou ativação de serviço pago.

Histórico não é situação atual. Ausência de registros não significa ausência de risco. O modelo não substitui orientações da Defesa Civil.

[Contexto, metas e critérios de entrega do KM 18](docs/contexto-e-metas.md)

[Versão Unreal Engine: abrir, usar, medições e pendências](docs/unreal.md)
