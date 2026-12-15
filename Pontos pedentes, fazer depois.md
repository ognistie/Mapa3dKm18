# KM 18 3D — Pendências até a versão 2.0

Revisão de 15/12/2026 sobre a versão [567aa00](https://github.com/ognistie/Mapa3dKm18/commit/567aa00). Consulte também o [documento de contexto e metas](docs/contexto-e-metas.md).

Marque cada item após registrar a evidência no repositório. Para testes, informe versão, dispositivo e resultado. Para dados geográficos, informe fonte, data, licença e precisão.

## 1. Corrigir falhas e medir a versão atual

- [ ] **Pluviômetros.** A consulta local retornou seis estações, mas a publicação trouxe `stations: null`. Comparar as respostas da Prefeitura no computador e no GitHub Actions. Registrar erros de conexão e de leitura em `scripts/monitor.mjs`. Testar a publicação com dados válidos, indisponíveis e vencidos. Preservar a distinção entre ausência de leitura e chuva zero.
- [ ] **Avisos do INMET.** Conferir município, fuso horário, início e término. Testar a expiração com a página aberta, falha da fonte e retorno da conexão. Exibir origem e horário da atualização.
- [ ] **Desempenho de referência.** As amostras de 5 e 7 FPS no Chromium automatizado antecedem a ampliação dos modelos. Medir novamente em computador com GPU e celular físicos. Fazer três percursos de 60 segundos por cenário na Rua Antônio Zanco, Praça do Samba e área comercial. Registrar resolução, FPS mediano, tempo de quadro no percentil 95, memória, chamadas de desenho e triângulos.
- [ ] **Navegação móvel.** Em Android e iOS físicos, testar toque, rotação, câmera, troca de rua, GPS recusado e fora do bairro, recálculo após desvio e abertura de links compartilhados. Confirmar que o GPS é desligado ao sair do passeio.

## 2. Melhorar a fidelidade e o passeio

- [ ] **Edificações.** Há 90 pegadas compatíveis com módulos entre 1.868. Classificar as 1.778 restantes por formato, dimensão e declive. Criar variantes para os grupos mais comuns e manter volumes simplificados onde o encaixe invadir ruas ou lotes vizinhos. Atualizar a contagem e justificar exceções.
- [ ] **Ruas e fachadas.** Conferir alturas, entradas, nomes e posições de comércios, calçadas, vielas, lombadas, vegetação e desníveis com fontes licenciadas ou levantamento de campo. Identificar os elementos ilustrativos na interface.
- [ ] **Cenário.** Revisar postes, cabos, bueiros, bocas de lobo, luz, sombras e reflexos. Verificar se objetos flutuam, atravessam fachadas ou bloqueiam trajetos. Ampliar os interiores visitáveis e testar o retorno à posição anterior.
- [ ] **Trânsito.** Implementar prioridades, conversões e filas nos cruzamentos. Testar paradas no vermelho e retomadas sem sobreposição. Conferir os trechos das 27 linhas importadas com o GTFS e validar sentidos, paradas e continuidade. Identificar a circulação como simulada.
- [ ] **Personagem e pedestres.** Refinar aceleração, frenagem, travessias e animações. Testar caminhada e corrida em esquinas, rampas, obstáculos e veículos em movimento. Verificar que a câmera não atravessa paredes e que o personagem consegue sair de espaços estreitos.

## 3. Validar as informações de alagamento

- [ ] **Histórico de 2011.** Resolver a divergência nos nomes dos cruzamentos da Avenida Comandante Sampaio. Manter a ocorrência sem coordenadas até haver evidência suficiente. Registrar se a fonte identifica um ponto ou apenas um trecho.
- [ ] **Drenagem.** Obter cadastro municipal de galerias, bocas de lobo, cotas e saídas. Conferir licença, coordenadas, conectividade e cobertura. Manter a drenagem cadastrada separada dos objetos decorativos.
- [ ] **Escoamento.** Comparar o modelo experimental com episódios observados, documentar erros e revisar a resolução do relevo. Distinguir visualmente registros históricos, relatos, suscetibilidade e simulação. A simulação não deve orientar decisões de emergência.

## 4. Preparar a comunidade para uso público

- [ ] **Hospedagem.** O serviço de contas, fotos e moderação funciona localmente. Escolher hospedagem com HTTPS e armazenamento persistente dentro do orçamento. Testar a API em ambiente de homologação antes de ativá-la no site público.
- [ ] **Privacidade e operação.** Designar moderador, definir retenção e exclusão de fotos e relatos, limitar envios abusivos e testar permissões, expiração de sessão e remoção de metadados. Restaurar um backup em ambiente isolado e conferir a integridade dos registros.

## 5. Otimizar e validar a entrega final

- [ ] **Renderização.** Usar as medições da etapa 1 para priorizar os gargalos. Ajustar níveis de detalhe de prédios e árvores, descarte de objetos ocultos, instanciamento, carregamento por proximidade e qualidade adaptativa. Verificar desaparecimentos ao virar esquinas.
- [ ] **Recursos.** Comparar Draco e Meshopt por tamanho, tempo de decodificação e memória. Validar texturas KTX2 em aparelhos com e sem suporte. Medir o trabalho restante na thread principal e mover cálculos geográficos pesados para Web Workers quando houver ganho.
- [ ] **Metas de fluidez.** Repetir o protocolo inicial, inclusive com chuva e após cinco trocas de rua. Atingir mediana de 60 FPS no computador e 30 FPS no celular. Anexar os resultados por dispositivo.
- [ ] **PWA.** Validar instalação, atualização e reabertura offline em aparelhos físicos. Conferir se o cache preserva o passeio e exclui fotos, sessões, GPS e respostas privadas.
- [ ] **Publicação.** Rodar `npm test`, `npm run check:data`, `node tests/community.mjs`, `npm run build -- --base=/Mapa3dKm18/`, `node tests/offline.mjs` e `npm run test:browser`. Conferir o site após uma execução agendada do GitHub Actions, ensaiar a reversão e registrar limitações residuais antes de fechar a versão.
