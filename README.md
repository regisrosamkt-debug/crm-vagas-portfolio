# crm-vagas — um CRM pessoal para busca de emprego, construído com dados

## O problema

Procurar emprego de executivo comercial sênior no Brasil é lidar com volume e com falta de informação. São dezenas de vagas por dia nos alertas, a maioria fora do perfil, salário raramente publicado, processo que fecha a candidatura em poucas horas e empresa que nunca responde. Sem sistema, a busca vira planilha bagunçada e memória.

Eu passei mais de 20 anos vendendo software B2B de forma consultiva, liderando times comercial e de marketing. Quando chegou a minha vez de estar do outro lado, fiz o que eu sempre cobrei dos times: tratei a busca como funil, com captação, qualificação, pontuação, etapas, histórico e medição.

## O que o sistema faz

O crm-vagas capta vagas, filtra, pontua, organiza num funil tipo CRM e mede o resultado.

- **Captação:** o sistema começou simples, com os alertas de vaga do LinkedIn chegando por e-mail, uma vaga por mensagem, cerca de 12 por dia, e um Google Apps Script arquivando e entregando os links para o fluxo. Fui percebendo possibilidades de ampliação e as fontes cresceram: passei a usar o Apify para raspar anúncios públicos e hoje tenho também o Muse trabalhando na captação e na classificação, sempre com a mesma régua de qualificação por cima de qualquer fonte nova.
- **Extração:** um fluxo no n8n lê cada anúncio e extrai os campos que importam para decidir: cargo, empresa, modalidade, cidade, regime, remuneração quando existe, requisitos e sinais de alerta como trabalho aos sábados, só comissão ou idioma acima do básico.
- **Filtros duros:** empresas bloqueadas, vaga fora do português, presencial fora da minha cidade e vetos de regra saem antes da pontuação. Vaga repetida é deduplicada.
- **Pontuação:** cada vaga recebe nota de 0 a 100 por critério meu, não por achismo do modelo. Liderança pesa mais, depois natureza da atividade, cargo na lista-alvo, remuneração e setor, com penalidade para venda predominante a pessoa física. Corte em 70 para entrar na fila de decisão.
- **Funil:** painel próprio com etapas Analisada, Candidatada e Acompanhar, histórico completo por vaga, motivo registrado em cada descarte e tarefa de follow-up quando me candidato.
- **Medição:** relatórios de funil por semana, quantas entraram, quantas passaram do corte, quantas viraram candidatura e quantas avançaram. É com esse número que eu ajusto o critério, não no sentimento.

Numa semana medida, foram 232 vagas captadas, 163 depois dos filtros duros, 52 acima do corte de pontuação e 12 aprovadas por mim para candidatura. Cerca de 5% do volume inicial merece o meu tempo. O sistema existe para achar esses 5% rápido, antes de a vaga fechar.

## Decisões que valem contar

- **Remuneração não informada não zera a vaga.** No Brasil, não publicar salário é o normal. Simulei cenários com os dados reais do banco antes de mudar o peso: subir o valor de "não informada" de 8 para 12 pontos mantinha a fila prioritária enxuta, enquanto igualar a salário adequado explodia a fila. A decisão foi tomada com simulação, não com opinião.
- **O buraco era cargo, não corte.** Quando percebi que vagas que eu aceitaria estavam ficando fora, medi de novo. Baixar o corte de 70 para 65 adicionava só 5 vagas em 6 dias e não resolvia. O problema era a lista de cargos-alvo, que não incluía funções operacionais que hoje fazem sentido para mim. Ampliei a lista e ajustei a penalidade de B2C de -20 para -10, acompanhando o volume.
- **Reabrir vaga é decisão humana.** Se eu reabro uma vaga descartada, ela volta para a minha fila mesmo abaixo do corte ou contra um veto. O sistema sugere, quem decide sou eu. Essa regra nasceu de um erro real, em que a vaga reaberta caía de novo na régua automática e eu não conseguia registrar a candidatura.
- **Registro só vale com leitura de volta.** Toda escrita no sistema é conferida lendo o registro de volta. Resposta de sucesso da API não prova nada, e eu aprendi isso do jeito chato.

A seleção completa de decisões registradas está em [decisoes.md](decisoes.md).

## Como foi construído

Eu desenhei o sistema, modelei o banco SQLite e dirigi agentes de IA para construir e evoluir o código, revisando cada entrega. Não escrevi cada linha à mão, e não finjo que escrevi. Meu papel foi o de quem entende o problema, define critério, testa contra dado real e decide. É o mesmo papel que eu quero exercer como Forward Deployed Engineer: entender a dor do cliente, desenhar a solução com dados e IA e acompanhar até o ganho aparecer.

Ferramentas: n8n, SQLite, Google Apps Script, Apify, Python, SQL, APIs de modelos de linguagem, Muse e um painel web próprio rodando na minha máquina.

## Um sistema dinâmico, como qualquer processo deve ser

Nada aqui nasceu pronto nem ficou parado. As fontes de captação mudaram, o critério de pontuação já teve várias versões, a lista de cargos foi ampliada quando a medição mostrou o buraco, e cada ajuste importante virou decisão registrada. É assim que eu acredito que processo bom funciona: acompanha, mede, aprimora. E repete. Sistema que não muda com o que os dados mostram vira enfeite, e eu não construí isso para enfeitar, construí para decidir melhor e mais rápido.

## O que vem a seguir

- Modelo dimensional do funil, com fato de candidatura e dimensões de empresa, cargo, modalidade, etapa e tempo, para responder perguntas que o modelo transacional responde mal.
- Análises em Python sobre o histórico: conversão por etapa, tempo até retorno e efeito de cada ajuste de critério.
- Alertas de urgência para vaga de nota alta, porque vaga boa fecha rápido.

---

Regis Rosa, Belo Horizonte. Executivo comercial e de marketing em transição para Dados e IA.
