# Passeio pelo KM 18

Entre no passeio em terceira pessoa. Use **Mudar local**, busque **Ranchão do Pescador** e escolha **Ir para este local**. Para visitar a **Praça do Samba**, use o atalho **Praças**. Toque ou clique no chão livre em até 25 m para andar em linha reta. Arraste para girar a câmera. WASD ou as setas interrompem o deslocamento automático.

## Como interpretar a cena

O ponto do catálogo permanece na coordenada de origem. Para mostrar uma vitrine, o sistema procura uma fachada voltada para a rua a até 11 m do ponto. Quando a geometria é inadequada, o lugar continua disponível na busca. A fachada, as árvores, os bancos das praças e os caminhos internos são interpretações visuais. As áreas verdes seguem quatro polígonos do OpenStreetMap. O relevo é aproximado e não serve para estimar alagamentos.

## Atualização opcional

O projeto já inclui os arquivos processados. Para refazer a extração, crie a pasta .cache na raiz, mantenha as bases viárias locais e execute scripts/overture.sql com DuckDB 1.4.3 e conexão à internet. A consulta usa a edição 2026-11-18.0. Se ela sair do catálogo, revise o esquema e as licenças antes de trocar de edição.

1. Execute npm run prepare:places se o recorte OSM local foi atualizado.
2. Execute npm run prepare:business para filtrar os pontos por limite do bairro, fonte CDLA-Permissive-2.0, confiança mínima de 0,90, endereço e proximidade à rua. Confira possíveis duplicatas e divergências.
3. Execute npm run prepare:infill para recortar as edificações complementares, excluindo sobreposições. Mantenha a camada ODbL separada e preserve os créditos de Google Open Buildings e Overture.
4. Execute npm i --no-save geotiff e node scripts/prepare-heights.mjs depois de qualquer passo que recrie buildings.geojson ou infill.geojson; em seguida, npm run prepare:scene.
5. Para regenerar os modelos, execute blender --background --factory-startup --python scripts/build-street-kit.py com Blender 4.3.2. O script substitui os arquivos km18.blend e km18.glb em public/models. Salve edições manuais em outra cópia antes da geração.
6. Execute npm test, npm run check:data, npm run build e npm run test:browser. Confira a câmera, os letreiros e a correspondência dos endereços antes de publicar.

Consulte a [documentação de lugares](https://docs.overturemaps.org/guides/places/), as [atribuições da Overture](https://docs.overturemaps.org/attribution/) e os [créditos do OpenStreetMap](https://www.openstreetmap.org/copyright).
