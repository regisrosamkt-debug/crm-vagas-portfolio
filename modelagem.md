# Modelagem de dados: do transacional ao dimensional

Este documento mostra como eu penso modelagem no crm-vagas. O sistema nasceu com um modelo transacional, que é o certo para operar o dia a dia. Para responder pergunta de análise, o desenho muda. Aqui está os dois, e o porquê de cada um.

## O modelo transacional, que opera o sistema

O banco real é SQLite, modelado por mim. As tabelas principais, em versão simplificada para leitura:

- **oportunidades:** uma linha por vaga, com empresa, cargo, modalidade, cidade, nota, etapa atual, datas de entrada e de candidatura e motivo de descarte quando existe.
- **interacoes:** o contexto humano de cada vaga, candidatura, teste, entrevista, contato enviado, observação, sempre com data e texto.
- **historico_status:** a auditoria automática. Triggers gravam toda mudança de etapa e de status final, com valor anterior, valor novo, data e origem da alteração.
- **contatos:** pessoas-chave ligadas à vaga, porque vaga se ganha falando com gente, não só clicando em candidatar.

Esse modelo é normalizado e feito para escrever rápido e sem duplicar: cada fato mora num lugar só, a etapa atual está na linha da vaga, e o histórico guarda o caminho. Para operar o painel, registrar candidatura e não perder nada, ele é o desenho certo.

O problema aparece na hora de analisar. Pergunta simples como "qual foi a conversão por modalidade nas últimas 4 semanas, separando por faixa de nota" vira consulta longa, com junção no histórico, cálculo de data e agrupamento em cima de tabela que foi desenhada para operar, não para responder. Funciona, mas cada pergunta nova custa tempo e erra fácil.

## O modelo dimensional, que responde pergunta

Para análise, eu desenho um esquema estrela sobre o mesmo funil:

**Fato: fato_candidatura**
Uma linha por vaga que entrou no funil, com as medidas que eu quero somar e comparar: nota, dias até o primeiro retorno, dias em cada etapa e os marcadores de passou do corte, candidatou e avançou.

**Dimensões:**
- **dim_empresa:** empresa, setor e porte quando conhecido.
- **dim_cargo:** cargo, nível, liderança ou não, e se está na lista-alvo.
- **dim_modalidade:** remota, híbrida ou presencial, com cidade quando importa.
- **dim_etapa:** etapa alcançada e motivo de descarte quando existe.
- **dim_tempo:** data de entrada, semana, mês e dia da semana, porque vaga que entra na sexta se comporta diferente da que entra na segunda.

Com esse desenho, a pergunta de conversão por modalidade e faixa de nota vira um agrupamento simples sobre a fato, lendo as dimensões. E pergunta nova, como tempo de retorno por setor ou descarte por motivo ao longo dos meses, não exige redesenhar nada: é o mesmo estrela respondendo outro corte.

## Transacional ou dimensional não é disputa

Os dois modelos convivem porque respondem coisas diferentes. O transacional guarda a verdade operacional, uma vaga, um estado atual, histórico completo. O dimensional organiza essa verdade para análise, aceitando duplicar descrição em dimensão para ganhar velocidade e clareza de consulta.

O erro seria tentar fazer um só servir para tudo: painel lento e análise frágil, ou relatório rápido sobre dado que ninguém consegue manter atualizado. No crm-vagas, a fonte continua sendo o SQLite transacional com triggers, e o dimensional é a camada de leitura que eu construo por cima dele.

## O que isso me ensinou

Modelar não é desenhar tabela bonita. É decidir, antes, quais perguntas o negócio vai fazer, e desenhar para responder essas perguntas sem sofrimento. Foi assim no funil de vagas e é assim que eu quero trabalhar com cliente: entender a dor, quantificar o ganho e só então desenhar a solução, com o modelo certo para cada camada.

---

Regis Rosa, Belo Horizonte. Executivo comercial e de marketing em transição para Dados e IA.
