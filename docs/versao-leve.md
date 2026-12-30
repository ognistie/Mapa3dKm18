# KM 18 leve

Estado em 30/12/2026. O mesmo bairro do Unreal, desenhado direto pelo navegador (WebGL 2). Não precisa de Unreal, de placa de vídeo dedicada nem de instalação além do Node. A versão Unreal continua existindo e não foi trocada.

## Abrir

Dois cliques em `Abrir-KM18-Leve.cmd`, ou:

```powershell
npm run leve
```

Abre `http://127.0.0.1:5181/?leve`. Na página do Unreal, **Ajustes** tem o atalho para cá, e aqui há o atalho de volta. `npm run build` leva o jogo junto para `dist/`.

| Ação | Controle |
|---|---|
| Andar / correr / pular | WASD ou setas / Shift / Espaço |
| Olhar, aproximar | arrastar, roda do mouse |
| Interagir, sentar, pedalar, **dirigir** | E |
| Celular | dedo à esquerda anda, à direita olha, pinça aproxima |

## Como foi feito

| Parte | Onde |
|---|---|
| Pacote do bairro: 100 m por quadra, três níveis de detalhe, piso andável de 25 cm, volume de colisão da câmera e luz do céu por vértice | `scripts/leve/gera.mjs` → `public/leve/` |
| Mundo: carregamento por quadra, mobília repetida desenhada de uma vez, descarte do que está escondido, sombras em duas distâncias, resolução que se adapta | `src/leve/mundo.ts` |
| Superfícies, janelas com sala atrás do vidro, noite, molhado, céu | `src/leve/sombreador.ts` |
| Trânsito, pessoas e roupas | `src/leve/vida.ts` |
| Chuva | `src/leve/agua.ts` |
| Personagem, câmera, carro, bicicleta, lojas | `src/leve/motor.ts` |

A interface é a mesma do Unreal (`src/jogo/Jogo.tsx`): busca, fichas, minimapa, hora, personagem. Regerar o pacote: `npm run gera:leve`, cerca de 2 min 40 s; precisa dos GLB do Blender.

Pessoas, árvores e arbustos são próprios, gerados por código. O conteúdo da Epic usado no Unreal não pode ser redistribuído e não entra aqui.

## O que veio do OpenStreet3D

O [OpenStreet3D](https://openstreet3d.org) só tem ruas dos Estados Unidos. **Osasco não está na base**, então nenhum dado, código ou modelo de lá foi usado. Aproveitei duas ideias dos exemplos: a rua responde a altura e se dá para andar em qualquer ponto, e a chuva corre para o vizinho mais baixo sobre relevo real. As duas foram escritas do zero sobre a base que o projeto já tinha.

![Joli Materiais no fim da tarde, versão leve](imagens/leve-joli.jpg)

## Chuva

Botão da nuvem: de chuva fraca a 150 mm/h, com opção de bocas de lobo entupidas. A água é calculada em casas de 2 m no bairro inteiro, com velocidade pela fórmula de Manning; prédios barram e bocas de lobo engolem. O tempo corre acelerado: um minuto de jogo vale perto de uma hora de chuva. **Ver de cima** leva ao ponto mais fundo por perto.

É **ilustrativa**. O relevo vem de satélite, em grade de 10 m, e não há galerias, córregos canalizados nem infiltração real. Buracos do modelo viram poças fundas que podem não existir. Não serve como alerta nem indica risco em nenhum endereço. Emergência: 199.

![Chuva à noite, antes e depois do reflexo dos postes](imagens/leve-chuva-noite.jpg)

## Qualquer computador

A primeira abertura escolhe a qualidade pela placa de vídeo, e **Ajustes** troca entre Leve, Médio e Alto. Enquanto se joga:

- a nitidez sobe e desce sozinha para manter o ritmo, primeiro pela média e depois pelos trancos;
- se nem assim der, a qualidade desce um nível e a escolha fica guardada. Quem escolhe à mão em Ajustes não é contrariado até fechar a página;
- sem aceleração de vídeo no navegador entra o **modo econômico**: sem sombra projetada, alcance curto e imagem menor, com o mesmo bairro, as mesmas lojas e os mesmos comandos. O aviso na tela explica como ligar a aceleração.

## Som

Rua ao longe, carros que passam (com lado e distância), passos, passos na água, vento na bicicleta, motor com trocas de marcha e chuva, que fica abafada dentro da loja e do carro. Tudo é gerado por código em `src/leve/som.ts`: não há arquivo de áudio para baixar. Começa no primeiro toque ou tecla, porque o navegador não deixa antes, silencia com a página escondida e desliga em **Ajustes**.

## Medições

30/12/2026, i5-13450HX com 15,7 GB, tela de 144 Hz, Chromium sem janela, 1280×720, nenhum outro programa pesado aberto. Três repetições do mesmo percurso de cinco cenas (rua correndo, Hildebrando, estação, bar e aérea), cada uma com o navegador reaberto. `p95` é o tempo que 95% dos quadros não passam.

| Placa integrada Intel UHD, qualidade Leve | Repetição 1 | 2 | 3 |
|---|---|---|---|
| Quadros por segundo | 74,1 | 74,4 | 76,1 |
| p95 | 27,8 ms | 27,8 ms | 27,8 ms |
| Pior quadro | 63 ms | 56 ms | 49 ms |
| Abrir, primeira vez / de novo | 5,9 s / 1,0 s | 2,1 s / 1,0 s | 2,0 s / 1,0 s |
| Memória do navegador inteiro | 953 MB | 940 MB | 974 MB |

| RTX 3050 6 GB, qualidade Alta | Repetição 1 | 2 | 3 | 1920×1080 |
|---|---|---|---|---|
| Quadros por segundo (limite da tela: 144) | 143,9 | 143,9 | 144,0 | 143,9 |
| p95 | 7,2 ms | 7,2 ms | 7,2 ms | 7,2 ms |
| Pior quadro | 28 ms | 21 ms | 14 ms | 28 ms |
| Abrir, primeira vez / de novo | 6,7 s / 1,0 s | 2,2 s / 1,0 s | 2,3 s / 1,0 s | 4,6 s / 1,0 s |
| Memória do navegador inteiro | 1.337 MB | 1.327 MB | 1.521 MB | 1.593 MB |

| Outras condições, uma medição cada, com outro programa ocupando o computador | Quadros por segundo | p95 |
|---|---|---|
| Intel UHD, 1920×1080, Leve | 61,6 | 34,7 ms |
| Intel UHD, 1280×720, Médio | 57,4 | 34,7 ms |
| Intel UHD, processador quatro vezes mais lento (simulado) | 59,0 | 34,7 ms |
| Sem placa de vídeo, modo econômico | 11,3 | 118 ms |
| Sem placa de vídeo, antes do modo econômico | 1,8 | 923 ms |

Comparação com o Unreal no mesmo dia, computador e bairro, na RTX 3050: 53,9 a 59,2 quadros por segundo (limite de 60), 54 s para abrir do zero e 13,0 a 13,5 GB de memória. As imagens não são equivalentes: o Unreal tem luz, sombras e pessoas mais ricas.

**Alvo de p95 até 20 ms: atingido na RTX 3050, não atingido na placa integrada.** Nela, Hildebrando, estação e aérea ficam em 20,9 ms; correndo na rua e em frente ao bar, 27,8 ms. Com a tela em 144 Hz o tempo só cai em degraus de 6,9 ms, então 20,8 e 27,8 são três e quatro degraus. O processador gasta cerca de 2,3 ms por quadro: o limite é a placa integrada.

**Resistência, 30 minutos seguidos:** 696 lugares, 232 idas a lojas, trocas de hora, chuva e vista aérea. Nenhum erro, nenhuma queda. A memória foi de 1.239 MB aos 5 minutos para 1.258 MB aos 30, sem crescer. Lojas conferidas à parte, cada uma visitada duas vezes: nenhuma vazia ao chegar nem ao descer da vista aérea; ao descer, a loja está completa em 52 ms (pior caso, 66 ms).

**Passeio contínuo, 2 min 53 s gravados sem corte:** bar, 320 m de bicicleta, carro, drogaria, vista aérea e chuva à noite, sem travar e sem erro.

## Estado de cada parte

| Parte | Situação |
|---|---|
| Bairro inteiro, 13 lojas com interior, andar, correr, pular, sentar | VALIDADO NO JOGO |
| Bicicleta (320 m sem parar) e carro (285 m, com curvas) | VALIDADO NO JOGO |
| Abrir, andar, entrar na loja, pedalar, dirigir, chuva, troca de qualidade, toque emulado | VALIDADO AUTOMATICAMENTE (`tests/browser/leve.spec.ts`) |
| Som: volume de cada camada, silêncio antes do toque, ligar e desligar | VALIDADO AUTOMATICAMENTE; o timbre não foi ouvido por ninguém |
| Pacote, piso, colisão, altura do trânsito, vaga do carro, luz e conservação da água | VALIDADO AUTOMATICAMENTE (`tests/leve.test.ts`) |
| Água da chuva, luz de rebatimento, reflexo dos postes no molhado, pessoas, árvores | APROXIMAÇÃO VISUAL |
| Medição nas duas placas, três repetições, e 30 minutos de resistência | VALIDADO NO JOGO |
| Toque em celular de verdade, outros navegadores além do Chromium | NÃO EXECUTADO |

Limites conhecidos: carros em garagem fechada não saem, porque o portão não abre; as pessoas são simples de perto.
