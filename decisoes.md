# Decisões do projeto

Eu registro as decisões do crm-vagas em ADRs, Architecture Decision Records, desde o começo do sistema. São mais de 130 decisões numeradas, cada uma com contexto, decisão e consequência. Aqui vai uma seleção em versão pública, sem dado pessoal e sem detalhe interno de operação. O objetivo é mostrar como eu penso, não só o que o sistema faz.

## ADR-005 — Histórico de status com tabela e triggers no SQLite

**Contexto.** Um funil só serve para medir se cada mudança de etapa ficar registrada. Eu precisava de duas camadas: o contexto humano, o que aconteceu em cada interação, e a auditoria automática, quando cada vaga mudou de etapa e de status final.

**Decisão.** Criar a tabela historico_status e duas triggers no SQLite, uma para mudança de estágio e outra para mudança de status final. Toda alteração grava valor anterior, valor novo, data e origem da alteração, automática, migração ou manual.

**Consequência.** O histórico não depende de ninguém lembrar de registrar. Mesmo que uma interação não atualize o histórico explicitamente, a trigger captura. Foi validado com dados reais em setembro de 2026 e é a base dos relatórios de funil: sem esse registro, não existe conversão por etapa nem tempo até retorno.

## ADR-010 — Critério de qualificação versionado, com pesos e corte

**Contexto.** Em setembro de 2026 meu objetivo de recolocação mudou e o critério em produção ficou incompatível: ele abria exceção que eu não queria mais, penalizava prospecção, que é meu trabalho, e mandava para o e-mail tudo que não fosse eliminado, sem corte por pontuação.

**Decisão.** Nova versão do critério, com pesos somando 100: liderança 38 ou 24, natureza da atividade até 22, cargo na lista-alvo 15, remuneração 15, setor 10 e penalidade de -20 para venda predominante a pessoa física. Faixas de classificação e corte de envio numa constante única e parametrizável, para calibrar com uso real sem mexer no fluxo inteiro.

**Consequência.** O e-mail deixou de ser lista de sobras e passou a levar só o que passou do corte. O custo aceito e registrado: quebrar a comparabilidade com os registros anteriores, porque régua nova não se compara com régua velha. O critério seguiu evoluindo depois, sempre com simulação nos dados reais antes de mudar peso, como no ajuste de remuneração não informada e na ampliação da lista de cargos em dezembro.

## ADR-026 — Painel de medição: esforço, funil e resultado

**Contexto.** Sistema de busca sem medição vira sensação. Eu queria saber, por semana, quantas vagas entraram, quantas passaram dos filtros, quantas passaram do corte, quantas viraram candidatura e quantas avançaram, para ajustar critério com número.

**Decisão.** Construir um painel de medição sobre o histórico do banco, separando esforço, funil e resultado. Numa semana medida foram 232 vagas captadas, 163 depois dos filtros duros, 52 acima do corte e 12 aprovadas para candidatura.

**Consequência.** Cerca de 5% do volume merece meu tempo, e é esse número que justifica o sistema inteiro. Quando algo parece errado, a primeira pergunta é o que a medição diz. Foi assim que descobri que o problema de uma fila vazia não era o corte de nota, era a lista de cargos.

## ADR-139 — Reabrir vaga é decisão humana e vale contra a régua

**Contexto.** O botão de reabrir devolvia a vaga descartada para a fila de análise automática, que reaplicava corte de nota e vetos. Quando a resposta automática era a mesma, a vaga voltava a descartada e eu não conseguia registrar candidatura nem teste. Medido no banco: de 5 reaberturas, 2 avançaram justamente porque a nota passava, ou seja, o mecanismo só funcionava no caso em que a vaga não precisava ser reaberta. Uma vaga com nota 73 caiu pelo veto de trabalho aos sábados, outra com nota 67 caiu pelo corte.

**Decisão.** Reabertura manual é ato do dono, não pedido de nova leitura. A vaga reaberta volta para a fila de decisão humana, fora da fila automática, valendo contra a nota e contra os vetos, sem recalcular a pontuação.

**Consequência.** O sistema sugere e filtra, quem decide sou eu. Automação que desfaz decisão humana explícita não é automação, é teimosia programada. Essa regra vale para qualquer sistema que eu desenhe: o humano pode estar errado, mas a correção dele não pode ser apagada em silêncio pela máquina.

---

Regis Rosa, Belo Horizonte. Executivo comercial e de marketing em transição para Dados e IA.
