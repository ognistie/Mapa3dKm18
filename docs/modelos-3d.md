# Ateliê e biblioteca 3D · 15/12/2026

O projeto agora inclui uma biblioteca original de 12 módulos métricos, um visitante com esqueleto e três animações, e um estudo Blender de um trecho da Rua Antônio Zanco. É um incremento de modelagem; não é uma reconstrução fotogramétrica ou cadastral do bairro inteiro.

## Usar

Execute `npm ci` e `npm run dev`. Abra **Ateliê 3D** no cabeçalho (ou `/?atelier`). Escolha um modelo, gire com o mouse, aproxime com a roda e use o botão direito para deslocar. A opção **Mostrar malha** ajuda a examinar a geometria. O personagem oferece Idle, Walk e Run. **Trecho do bairro** carrega o estudo geográfico separado. Há download de GLB.

O passeio normal mantém as pegadas, colisões e o relevo anteriores. Carrega o visitante articulado novo, árvores instanciadas e floreiras nas praças. Abrigos e bancos detalhados substituem os módulos básicos somente nos registros com esses atributos. O kit básico e o personagem procedural continuam como alternativas em caso de falha no carregamento. O novo mobiliário conserva o comportamento anterior de colisões aproximadas, sem colisores para cada saliência.

O passeio usa 33 encaixes ilustrativos na base atual. São 10 casas térreas, 16 sobrados, 2 prédios e 5 exemplos comerciais sem vínculo com estabelecimentos reais. A frente aponta para a via próxima. O retângulo que inclui beirais e sacadas precisa caber na pegada e o desnível entre vértices deve ficar em até 65 cm. A seleção visual utiliza dimensões, via e índice da geometria. As colisões seguem a pegada original. As demais construções e as vitrines do catálogo continuam com a representação anterior. A altura visual pode diferir da maquete aérea.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `public/models/km18-pro.glb` | Casa térrea, sobrado, café, mercado, prédio, duas árvores, floreira, banco, abrigo, poste e rua/calçada |
| `public/models/visitor.glb` | Visitante de aproximadamente 1,82 m, mochila, esqueleto e animações Idle, Walk e Run |
| `public/models/km18-study.glb` | Estudo do trecho com 28 volumes das pegadas existentes e superfícies unidas de `walk.json` |
| `public/models/km18-assets.json` | Dimensões e descrição dos módulos, origem geográfica e limites do estudo |
| `art/km18/KM18_Atelier.blend` | Fonte editável com biblioteca, rig, estudo, materiais e texturas empacotadas |
| `art/km18/AssetLibrary.blend` | Biblioteca importada do GLB para conferir o resultado portátil |
| `art/km18/asset-library.png` | Render da biblioteca |
| `art/km18/km18-aerial.png` e `km18-street.png` | Renders do estudo, não capturas do aplicativo |

Os módulos usam metros, origem no piso e frente em −Y no Blender / +Z no glTF. O controlador existente olha para −Z; a integração gira o personagem em 180°. O kit usa cores por vértice, uma geometria por módulo, compatível com instancing. O estudo preserva materiais; recursos de material do Blender podem diferir no glTF.

## Reproduzir

Com Blender 4.3+ e as dependências Node instaladas:

```sh
node scripts/prepare-asset-ground.mjs
blender -b -t 6 --python scripts/build-neighborhood-assets.py
blender -b -t 4 --python scripts/render-asset-library.py
```

O primeiro script recorta superfícies já unidas, evitando sobreposição de retângulos nas junções. O segundo recria biblioteca, rig, estudo e renders. O terceiro confere o GLB em um estúdio. A geração é local e usa semente fixa; não baixa modelos de terceiros.

## Fidelidade e licença

O estudo usa a origem WGS84 −46,8043323°, −23,5274567°, com as escalas locais aproximadas do projeto. Contém apenas pegadas inteiras dentro de uma janela de 96 × 96 m; superfícies viárias cobrem uma janela maior. Objetos de detalhamento são ilustrativos. As alturas são as do arquivo do projeto, incluindo suas estimativas. O terreno do estudo é plano; o passeio existente continua com a superfície SRTM aproximada. Não usar o estudo para engenharia, acesso, tráfego ou drenagem.

Árvores, flores, mobiliário e fachadas não foram levantados em campo. Os abrigos de demonstração do estudo não certificam existência de parada naquele ponto. Não foram criados comércios reais, linhas, horários ou rastreamento de transporte.

Modelos originais e código de geração: disponibilizados pelo autor deste incremento sob CC0-1.0 para os assets; preserva-se a licença existente do projeto para o código da aplicação. O estudo derivado das geometrias mantém as atribuições e condições do README: ruas e complementos OpenStreetMap/ODbL, Microsoft/CDLA Permissive 2.0 e contorno atribuído ao Censo 2022 via Teraserv. Esta declaração não relicencia os dados geográficos de terceiros.

## Verificação local

Execute npm test, npm run build, npm run check:data e npm run test:browser -- district.spec.ts visitor.spec.ts. O teste de encaixe cobre orientação, limites e colisão. No Chromium, a sequência Idle, Walk, Run e retorno a Idle foi exercitada com teclado. O deslocamento por toque foi testado no perfil móvel.

Na amostra após a corrida, o detalhamento por distância e a redução adaptativa de sombras diminuíram a contagem de triângulos de 388.701 para 277.905 no perfil desktop e de 268.585 para 170.529 no móvel. As leituras pontuais ficaram em 2 e 8 FPS respectivamente. O desempenho em GPU física e celular real permanece sem medição.