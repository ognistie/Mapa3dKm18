# KM 18 3D · contexto e metas até a versão 2.0

## Produto e limites

O objetivo é percorrer o KM 18 em terceira pessoa, reconhecer vias e destinos e investigar evidências de alagamento. A área é o recorte do projeto em Osasco. A representação mistura geometria cadastrada e arte ilustrativa. Os dados são locais sempre que possível, sem API paga. A experiência não fornece rota de emergência, laudo de risco nem previsão hidráulica.

Em 15/12/2026, a referência é a versão 1.0, commit 18f3bee sincronizado em main. Há 1.868 volumes, 33 encaixes de módulos arquitetônicos, 208 trechos viários, 3.614 referências do IBGE e 205 locais. O Chrome do computador registrou 9 FPS em amostra pontual. Os resultados emulados não medem desempenho de um celular físico. Desde 22/12/2026 o produto é um jogo de navegador executado localmente ([docs/unreal.md](unreal.md)); não há publicação na internet.

## Entregas e critérios de saída

As linhas representam trabalho a verificar. A existência do código não encerra uma meta. As responsabilidades abaixo indicam áreas de atuação. Os responsáveis nominais, orçamento e datas limite permanecem a definir.

|Marco e responsável funcional|Dependência|Resultado e evidência exigida|
|---|---|---|
|1.1 · Engenharia gráfica|Cenas padrão, GPU e celular físicos|Medir 3 passagens de 60 s por Antônio Zanco, Praça do Samba e trecho comercial. Registrar resolução, dispositivo, mediana e percentil 95 do tempo por quadro, memória, chamadas e triângulos. Meta de mediana de 60 FPS no desktop e 30 no celular. Repetir em chuva e após cinco trocas de rua.|
|1.1 · Plataforma web|Medição anterior|Comparar Meshopt e Draco e manter a opção que preservar nomes, materiais e esqueleto com menor carga total. Medir KTX2 incluindo transcodificador e alternativa sem suporte. Validar LOD, setores progressivos, descarte por oclusão sem desaparecimentos, instanciamento, qualidade adaptativa e Web Workers. Verificar tolerância à ausência do GLB.|
|1.2 · Arte e geografia|Pegadas, vias e imagens licenciadas|Classificar todos os volumes como detalhados ou simplificados e justificar exceções por escala, polígono ou declive. Conferir alinhamento, portas, alturas, vegetação, postes, fios, bueiros, bocas de lobo, luz, sombra e reflexos. Não promover detalhes decorativos a cadastro. Validar interiores selecionados com retorno à posição inicial.|
|1.3 · Simulação urbana|Malha viária e GTFS|Verificar conversões e prioridade em cruzamentos, parada no vermelho, distância entre carros, ônibus nos trajetos importados e circulação na calçada. Exercitar obstáculos em esquinas, colisões com pedestres e veículos, aceleração, corrida e câmera. Conferir som opcional e movimento reduzido.|
|1.4 · Navegação e acessibilidade|Grafo, HTTPS e aparelhos de teste|Conferir GPS contínuo com permissão, desligamento e recusa, localização fora do bairro, recálculo ao desviar, link de posição e restauração. Instalar PWA e reabrir mapa e passeio sem rede depois da primeira carga. Testar toque e rotação em Android e iOS.|
|1.5 · Comunidade e operação|Servidor persistente, HTTPS e moderador designado|Testar cadastro, expiração, logout, envio de foto, duplicidade, rejeição de conteúdo inválido, moderação, remoção e isolamento de dados. Definir política de privacidade, retenção, atendimento, backup e restauração antes de abrir ao público.|
|1.6 · Geografia e hidrologia|Fontes oficiais, licença e validação de campo|Distinguir registro histórico, relato, suscetibilidade e simulação. Verificar ambos os cruzamentos de 2011, obter rede de galerias, cotas, bocas de lobo e saídas com fonte. Validar pluviômetros, horários, ausência de dados e avisos do INMET. Comparar simulação com episódios conhecidos antes de qualquer uso operacional.|
|2.0 · Coordenação técnica|Todos os critérios acima|Conferir testes no GitHub Actions, instalação limpa, acesso pelo navegador local, atribuições, documentação, teste de reversão e aprovação de riscos residuais. Não chamar o produto de réplica exata.|

## Caminho crítico e decisões

1. Preservar a base de referência e medir primeiro. Geometria, física e orçamento de desenho condicionam a simulação e o teste físico. Acompanhar desempenho novamente após cada mudança gráfica.
2. Em paralelo, validar fontes e implementar navegação local. Endereços não determinam portas. Linhas da ARTESP são intermunicipais, não abrangem todos os ônibus municipais. A posição animada é sintética.
3. Separar publicação estática e API. A conta local e as fotos ficam no servidor operado pelo projeto. O projeto não tem publicação na internet nesta fase. Confirmar operador e tratamento de dados antes de habilitar o painel público. Evitar serviços pagos até existir decisão explícita de custo.
4. Validar as dependências externas antes de promover a versão. O fechamento exige evidências com data, responsável, versão, configuração e resultado por meta.

## Fontes e proveniência

- [Prefeitura, lista de 2011, página 2](https://osasco.sp.gov.br/wp-content/uploads/2020/03/osasco-pts_alagamento.pdf#page=2). A aproximação usa a avenida e os cruzamentos OSM. A divergência entre Nossa Senhora da Conceição e Nossa Senhora da Imaculada Conceição exige confirmação. Manter a geometria de ocorrência nula até validação.
- [ARTESP GTFS](https://dadosabertos.artesp.sp.gov.br/dataset/gtfs), CC Atribuição, edição 20261203. Extrair shapes.txt e trips.txt em .cache e executar node scripts/transit.mjs. Recorte de 27 linhas, uma sequência contínua por linha com pelo menos 180 m. Revalidar datas e trajetos a cada atualização.
- [SGB/IPT e IBGE](versao-1.md). A simulação educativa encaminha excedente à célula vizinha com maior declive. A grade de 30 m tem retenção arbitrária de 4 mm e borda fechada. Ignora galerias, vazão, tempo e infiltração física. Não usar para classificar imóveis.
- [Trânsito Osasco](https://transito.osasco.br/chuva.php) atribui os valores ao CEMADEN. O horário de consulta é distinto do horário informado pela estação. [INMET](https://alertas2.inmet.gov.br/) é a referência de avisos. Ausência de informação não indica segurança.

## Operação e reversão

A cada entrega executar npm test, npm run check:data, node tests/community.mjs, npm run build e os testes Playwright aplicáveis. Testar perda de rede, ausência de dados, chegada fora do recorte e reinstalação. O service worker armazena apenas recursos públicos estáticos. Não incluir sessão, GPS, fotos ou relatos em telemetria ou cache público.

Interromper a promoção se o mapa ficar em branco, o visitante perder colisão, um dado privado ficar exposto, uma fonte antiga parecer atual ou a mediana de FPS cair mais de 15% em dispositivo equivalente. Reverter código com git revert e republicar a última compilação saudável. Nunca reverter o banco sobrescrevendo relatos recentes. Antes de migrar SQLite, obter backup consistente com o serviço parado e ensaiar a restauração em cópia isolada. Em falha da API, manter o mapa e os relatos pessoais disponíveis.

## Serviço opcional de comunidade

Node 24. Em um terminal execute npm run community e em outro npm run dev. No passeio, abra Ajustes e Comunidade. Os usuários compartilham a mesma instância. O primeiro moderador deve criar conta e, após conferir a identidade, o operador executa node scripts/community.mjs admin NOME. Não há senha padrão. O arquivo community.sqlite fica em .km18 no diretório pessoal ou KM18_HOME. O serviço escuta apenas em 127.0.0.1 na porta 8787.

Em hospedagem própria, encaminhar /api à aplicação pelo mesmo domínio HTTPS, definir NODE_ENV=production e compilar com VITE_COMMUNITY=1. A sessão em memória expira em uma hora e cai em reinício. Senha protegida com scrypt. Foto opcional de até 2 MB, convertida para JPEG de até 900 px sem EXIF. Apenas autor e moderação consultam a imagem. Outros usuários autenticados recebem apenas data e coordenadas arredondadas de relatos aprovados. A exclusão é definitiva no banco ativo. Ainda faltam governança e hospedagem compartilhada para uso público.

## Balanço do ciclo de 15/12/2026

|Área|Evidência obtida|Próxima condição para fechar|
|---|---|---|
|Gráficos|Kit Meshopt de 1.254.640 bytes ante 4.540.924. Texturas KTX2, detalhes por zoom e cálculo de escoamento em worker. Amostras de 5 e 7 FPS no Chromium automatizado antes da expansão dos lotes.|Medir em GPU física, testar oclusão e níveis de detalhe, comparar Draco, validar iluminação e atingir as metas de quadros.|
|Arquitetura|90 de 1.868 pegadas compatíveis com módulos, incluindo 34 casas térreas, 49 sobrados, dois prédios e cinco comércios. Interior genérico acessível pelo passeio.|1.778 volumes simplificados. Validar contra levantamento autorizado. A tipologia visual dos 90 é ilustrativa.|
|Ruas|Trechos de 27 linhas do GTFS, fases de sinalização simuladas, colisões móveis e som opcional.|Testar prioridades, conversões, filas, movimento dos pedestres e esquinas. Sem horários nem rastreamento real de veículos.|
|Navegação|GPS opcional, recálculo e compartilhamento. Oito testes de navegador nos perfis de computador e celular. Chromium reabriu mapa, passeio e visitante sem rede após instalação do cache.|Validar GPS, instalação, rotação e desempenho em Android e iOS físicos.|
|Água|Seis estações na consulta municipal, consulta ao INMET por município, referência de avenida e cálculo experimental de escoamento.|Confirmar ocorrência de 2011, obter rede oficial de drenagem e calibrar com medições. Bueiros visuais não representam tubulações.|
|Comunidade|Serviço local com contas, fotos e moderação. Publicação estática separada da API.|Definir operação, hospedagem e privacidade antes de abrir cadastros públicos.|
