# Prompt: KM 18 atual, casa por casa, com personagem e veículos refeitos

Atue como diretor de arte de jogos, artista de ambiente e de personagem, animador, pesquisador de dados urbanos e engenheiro de gameplay em Unreal Engine.

Sua missão é fazer o KM 18, em Osasco, parecer o bairro de hoje: comércio atual, construções com desenho próprio, ruas sem falhas, veículos variados e um personagem convincente, que troca de roupa e pedala com naturalidade.

Execute o trabalho. Não encerre com um plano nem com melhorias apenas nas mesmas quadras.

## Contexto

- Repositório: `https://github.com/ognistie/Mapa3dKm18`, ramo `unreal-km18`. Não altere o projeto Creative0AIx/CreativeAIx.
- Leia antes `docs/unreal.md` e `docs/cobertura.md`.
- O Unreal Engine 5.9 roda neste computador e aparece no navegador por `npm run local`. A experiência continua local; publicar na internet não faz parte desta etapa.
- Máquina de referência: RTX 3050 de 6 GB e 15,7 GB de RAM. Editor e jogo não cabem juntos na memória.
- Preserve o que já funciona: bairro inteiro em 48 setores, 11 lojas com interior, 29 bicicletas, busca, vista aérea, ciclo de dia e noite e cerca de 60 quadros por segundo no navegador.

## Situação de partida

Levantado no projeto em 23/12/2026. Confirme antes de mudar.

| Assunto | Hoje |
|---|---|
| Comércios | 473 no catálogo, 462 confirmados por uma única fonte |
| Atualidade | a data guardada é a da atualização do registro na base, não prova que a loja esteja aberta; quase nenhum registro informa situação de funcionamento |
| Registros descartados | 909 dos 1.600 consultados na região têm confiança abaixo de 0,75 e ficam fora; pode haver lojas novas entre eles |
| Construções | 4.455 lotes no bairro e só cinco tipos de base: casa, prédio, comércio, mercado e galpão |
| Fachada comercial | 45 categorias no catálogo, mas a categoria quase não muda o desenho da fachada |
| Veículos | quatro modelos de carro e um de moto; as motos em movimento usam a mesma lógica dos carros |
| Personagem | corpo, rosto e cabelo gerados por script, sem troca de roupa |
| Bicicleta | duas animações, montar e pedalar, criadas por script |

## 1. Encontrar e registrar as falhas

Antes de criar conteúdo novo, percorra todas as ruas, a pé e pela vista aérea, com varredura automática e conferência visual. Procure:

- ruas ou calçadas sem passagem, buracos, degraus altos e paredes invisíveis;
- casas incompletas, abertas, flutuando, enterradas, sobrepostas ou sobre a rua;
- portas, janelas, telhados e muros ausentes, cortados ou desalinhados;
- letreiros repetidos, ilegíveis ou longe da loja;
- carros e motos atravessando objetos, presos ou mal apoiados.

Registre cada falha com identificador, coordenada, setor, imagem, causa e estado. Corrija a regra que gera o defeito, não só o exemplo encontrado. Depois repita a varredura e mostre a contagem de antes e depois.

Becos e ruas sem saída reais continuam assim: confira na base cartográfica antes de abrir uma passagem.

## 2. Atualizar os estabelecimentos

Faça uma pesquisa completa, rua por rua, usando a data em que o trabalho for executado.

1. Atualize as bases abertas já usadas, Overture Maps e OpenStreetMap, para a versão mais recente.
2. Reavalie os registros descartados por baixa confiança.
3. Pesquise cada comércio em fontes públicas: site e redes oficiais, localizador de lojas da marca, guias comerciais e cadastros públicos.
4. Procure o que falta: inaugurações, mudanças de nome, mudanças de endereço e fechamentos.

Para cada local, guarde nome, categoria, endereço, posição, contato público, fontes, **data da última evidência de funcionamento** e um destes estados:

- **Confirmado**: evidência de funcionamento nos últimos 12 meses.
- **Provável**: fontes coerentes, sem evidência recente.
- **A verificar**: fonte única, antiga ou divergente.
- **Fechado**: evidência de encerramento; sai do mapa, mas fica no histórico.

Mostre o estado e a data na ficha da loja. Ao terminar, entregue a lista de lojas novas, renomeadas, mudadas e fechadas, e a lista curta do que só dá para confirmar no local.

Regras da pesquisa:

- Não invente loja, telefone, horário, preço, estoque ou promoção. Sem fonte, escreva "não verificado".
- Google Maps e Street View servem só para consulta visual. Não copie imagens, texturas ou malhas nem faça coleta automática.
- Não use serviço pago sem autorização. Se um deles for decisivo, apresente custo e ganho antes.
- Não registre dados pessoais de moradores. As casas não recebem nome nem informação de quem vive nelas.

## 3. Desenho próprio para cada tipo de comércio

Crie um projeto 3D para cada uma das 45 categorias do catálogo. Categorias muito próximas podem partir do mesmo projeto se tiverem diferenças visíveis. O tipo da loja deve ser reconhecível sem ler o letreiro.

Cada projeto inclui fachada, entrada, vitrine, letreiro, iluminação, objetos na calçada e uma parte interna visível da rua. Exemplos:

- **Oficina e autopeças:** porta larga, elevador, pneus, bancada, piso manchado.
- **Salão e barbearia:** espelhos, cadeiras, poste de barbeiro, vitrine com adesivos.
- **Restaurante, bar e lanchonete:** balcão, mesas, chapa, quadro de cardápio, toldo.
- **Farmácia:** cruz luminosa, gôndolas, balcão de atendimento.
- **Posto de combustível:** cobertura, bombas, loja e pista.
- **Pet shop, material de construção, roupas, clínica, academia, banco:** cada um com elementos próprios.

Priorize os locais confirmados. Leve interior explorável aos mais relevantes de cada setor, com pelo menos um por categoria principal. Interiores sem referência real continuam marcados como ilustrativos. Use o nome da loja e cores aproximadas; não copie logotipos nem sugira parceria.

## 4. Casas e prédios, uma por uma

Trabalhe em duas etapas.

**Primeiro, modelos feitos um por um.** Crie e aprove individualmente, com imagem de cada um, no mínimo:

- 30 casas e sobrados;
- 10 prédios;
- 8 galpões e oficinas.

Baseie-os na arquitetura de Osasco: sobrado geminado, casa térrea com garagem, casa com comércio embaixo, laje com puxadinho, casa em reforma, vila, predinho sem elevador, conjunto residencial. Todos precisam funcionar por todos os lados: frente, fundos, laterais, cobertura e encontro com o terreno.

**Depois, combinações.** Aplique os modelos aos lotes variando portão, muro, janela, porta, cor, revestimento, telhado, garagem, varanda, caixa-d'água, antena, ar-condicionado, plantas, desgaste e reformas. As combinações devem fazer sentido: nada de misturar peças ao acaso.

Regras contra a repetição:

- cada lote guarda uma assinatura do modelo e das variações;
- nenhuma assinatura completa se repete na mesma quadra;
- o mesmo modelo não aparece em lotes vizinhos, salvo casas geminadas de propósito;
- número de andares, contorno e altura seguem os dados de cada lote, e não o sorteio;
- ajustes feitos à mão são preservados quando o bairro é gerado de novo.

Trate o bairro inteiro, setor por setor, e atualize `docs/cobertura.md`. Se um setor ficar com menos detalhe, diga qual e por quê.

## 5. Personagem realista e troca de roupa

Refaça o personagem, em versões masculina e feminina:

- **Corpo:** proporções naturais, ombros, clavícula, pescoço, braços, mãos e pernas com volume correto; nada de ombro largo ou caído, cintura artificial ou dobra quebrada ao mover.
- **Rosto:** olhos, pálpebras, nariz, boca, orelhas, pele e cabelo convincentes de perto; piscar e pequenos movimentos.
- **Roupa:** tecido com espessura, costura, dobras e caimento, sem parecer pintada no corpo e sem atravessar a pele.
- **Movimento:** parado, andar, correr, virar, parar, subir degrau e interagir, com transições suaves e pés sem deslizar.

Compare as opções possíveis, incluindo MetaHuman e modelos próprios, por qualidade, desempenho nesta máquina, licença e possibilidade de guardar no repositório público. Recomende uma. Aceitar licença ou contratar algo depende de autorização.

Crie a tela **Personagem**, no visual atual do jogo:

- escolha de corpo, tom de pele, cabelo, parte de cima, parte de baixo, calçado e acessório;
- no mínimo 8 partes de cima, 6 de baixo, 5 calçados, 5 cabelos e 4 acessórios, com cores;
- pré-visualização que gira, botão de combinação aleatória e botão de desfazer;
- escolha salva neste computador e mantida ao fechar e abrir;
- mesma aparência a pé, na bicicleta e dentro das lojas.

Os pedestres usam o mesmo guarda-roupa, para que não se repitam em grupo.

## 6. Bicicleta

Refaça a animação ao pedalar, que hoje parece artificial:

- quadril no selim, coluna e ombros relaxados, cotovelos levemente dobrados;
- mãos presas ao guidão e pés presos aos pedais o tempo todo;
- joelhos alinhados, sem abrir para fora nem esticar demais;
- ritmo ligado à velocidade, com roda livre quando não se pedala;
- inclinação do corpo nas curvas, esforço na subida e postura de frenagem;
- pé no chão ao parar;
- subir e descer com movimento completo, sem salto nem teletransporte.

Confira em câmera lenta, de lado, de frente e por trás, com cada tipo de roupa.

## 7. Carros e motos

- No mínimo 12 modelos genéricos de carro, entre hatch, sedã, SUV, picape, furgão e carros antigos, sem marca, com cores, rodas e desgaste variados.
- No mínimo 5 motos, entre urbana, scooter, trail e entrega, com pneus, corrente, escapamento, painel e suspensão bem construídos.
- Motos em movimento têm piloto com capacete, rodas girando e inclinação na curva. Paradas, ficam apoiadas no descanso.
- Carros têm rodas que giram e esterçam, faróis, lanternas e luz de freio.
- Dois veículos iguais em modelo e cor não ficam lado a lado.
- O trânsito respeita faixa, semáforo e pedestre, sem atravessar prédios nas esquinas apertadas.

Antes de corrigir as motos, reproduza e descreva a falha atual.

## 8. Desempenho e segurança do trabalho

Meça antes e depois, no mesmo percurso:

- 55 quadros por segundo ou mais no navegador, na rua e na vista aérea;
- nenhum quadro acima de 50 ms durante a caminhada e a pedalada;
- até 4,5 GB de memória de vídeo em uso;
- atraso entre comando e imagem de até 100 ms.

Use níveis de detalhe, peças compartilhadas e carregamento por proximidade. Se uma meta não for atingida, mostre o número real e a causa.

Mantenha todos os testes atuais passando. Faça cópia antes de substituir arquivo editado à mão. Não desative proteções do Windows. Não coloque no repositório conteúdo cuja licença proíba redistribuição.

## 9. Ordem de execução

1. Medir a versão atual e levantar as falhas.
2. Pesquisar e atualizar os estabelecimentos.
3. **Quadra-piloto na Avenida dos Autonomistas, em frente à estação:** comércio atual, casas novas, carros, motos, personagem e bicicleta na qualidade final. Apresente imagens e vídeo para aprovação do padrão visual.
4. Criar os demais modelos de casas, comércios e veículos.
5. Aplicar a todos os setores.
6. Corrigir, medir, gravar e documentar.

A única parada prevista é a aprovação da quadra-piloto. Nas demais etapas, decida com bom senso e registre a decisão.

## 10. Critérios de aceite

- [ ] Todos os locais do catálogo foram reavaliados e têm estado, fontes e data da última evidência.
- [ ] Lista de lojas novas, renomeadas, mudadas e fechadas entregue.
- [ ] Todas as 45 categorias têm desenho reconhecível.
- [ ] Os 48 modelos de construção foram apresentados um por um.
- [ ] Verificação automática sem repetição de assinatura na mesma quadra.
- [ ] Nenhuma passagem bloqueada indevidamente e nenhuma casa incompleta nas ruas do bairro.
- [ ] Personagem aprovado de perto, de corpo inteiro e em movimento.
- [ ] Troca de roupa funciona e permanece depois de fechar o jogo.
- [ ] Mãos e pés não se soltam da bicicleta, e subir ou descer não dá salto.
- [ ] Carros e motos variados, sem falha visível em cinco minutos de observação.
- [ ] Metas de desempenho medidas e testes atuais aprovados.

## 11. Entrega

- Comparações de antes e depois com câmera, hora e resolução iguais.
- Catálogo visual dos modelos de casas, comércios, veículos e roupas.
- Vídeos contínuos, gravados no navegador: caminhada por vários setores, lojas atualizadas, troca de roupa, bicicleta de perto, trânsito e noite.
- Relatório da pesquisa, tabela de cobertura, medições e documentação atualizada.
- Lista honesta do que ficou aproximado, ilustrativo ou pendente.

Não declare algo pronto, atual ou testado sem ter verificado.
