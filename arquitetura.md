# Arquitetura e fluxo

Este documento descreve como o crm-vagas funciona por dentro. A fonte é o manual do sistema que eu mantenho atualizado a cada mudança no fluxo, porque documento desatualizado é pior que documento nenhum: ele faz você confiar no que não é mais verdade.

## A ideia em cinco linhas

O fluxo é um funil de vagas. Toda vez que roda, ele junta vagas de várias portas, lê a página de cada anúncio, joga fora o que não serve, pontua o resto de 0 a 100 com critério meu, grava tudo no banco, uma vaga, uma linha, e me manda um resumo só com o que vale a pena olhar hoje. Nada é publicado e nada é respondido em meu nome. O fluxo organiza e avisa. Quem se candidata sou eu.

## As portas de entrada

O sistema começou com uma porta só e foi ganhando outras, conforme fui percebendo possibilidades de ampliação:

- **Alerta por e-mail:** os alertas de vaga do LinkedIn chegam no Gmail, uma vaga por mensagem no começo, depois em digest. Um Google Apps Script arquiva e entrega os links para o fluxo.
- **Coleta na nuvem:** tarefas no Apify rodam buscas por cidade e cargo em agenda própria, Belo Horizonte todo dia, capitais remotas ao longo da semana. A coleta roda na nuvem 24 horas e não depende do meu notebook ligado. O processamento roda quando a máquina está de pé. Essa separação é decisão registrada, não acidente.
- **Fila do painel:** vaga que eu confirmo manualmente volta para análise pela mesma régua.
- **Muse:** a porta mais nova, quinta do fluxo. Um agente de IA também capta vaga e classifica modalidade, lendo o anúncio com regra combinada e nunca chutando quando o texto não diz. Entra com selo de origem próprio, como as outras.

Cada porta grava um selo de origem na vaga. Isso permite medir depois qual fonte traz vaga boa e qual só traz volume. Fonte nova entra fácil, mas entra medida.

O fluxo roda de hora em hora durante o dia, das 6h40 às 23h40. Começou manual, comigo apertando o botão, e virou relógio quando a medição mostrou que vaga boa fecha rápido demais para esperar eu lembrar de ligar. Hoje são 45 nós, e o manual acompanha cada versão.

## O caminho de uma vaga

1. **Junta e deduplica.** As portas se encontram e a mesma vaga, reconhecida pelo código do anúncio, entra uma vez só, mesmo que apareça em duas buscas.
2. **Já existe no banco?** Se já existe, registra a nova visualização e não reprocessa. Custo de análise não se paga duas vezes pela mesma vaga.
3. **Lê o anúncio.** Título, empresa, cidade, descrição e modalidade. Vaga da coleta já vem com parte dos dados e pula esta etapa.
4. **Pré-filtro determinístico.** Empresa bloqueada, anúncio em outro idioma e veto de regra saem antes de gastar IA. Regra clara não precisa de modelo para decidir.
5. **IA extrai fatos.** O modelo lê o anúncio e extrai os campos que importam para decidir: cargo, modalidade, regime, remuneração quando existe, requisitos e sinais de alerta. O custo em tokens de cada análise é registrado, porque IA sem medição de custo vira surpresa no fim do mês.
6. **Nota, trilha e veto.** A pontuação é determinística, por critério meu versionado: liderança, natureza da atividade, cargo na lista-alvo, remuneração e setor, com penalidade para venda predominante a pessoa física. A IA extrai fato, quem pontua é a régua.
7. **Grava no banco.** SQLite, uma vaga, uma linha, com histórico completo e análise registrada em tabela própria, que nunca é sobrescrita. Dá para comparar como a mesma vaga foi avaliada em momentos diferentes.
8. **Resumo do dia.** E-mail só com aprovadas e vagas em observação, ordenadas por nota. O resto fica no banco para medição, não na minha caixa de entrada.

## O banco por trás

SQLite em arquivo único, sem servidor, modelado por mim. Princípios que eu não abro mão:

- **Tudo vira evento.** Candidatura, entrevista, teste, descarte e mudança de fase são linhas na tabela de interações.
- **Histórico é imutável.** Nada é sobrescrito sem deixar rastro. Correção vira evento novo.
- **Estágio não é status final.** O estágio diz onde a vaga está, o status final diz se ela terminou. São campos separados, porque processo pausado não é processo encerrado.
- **Auditoria automática.** Triggers gravam toda mudança de etapa e de status final, com valor anterior, valor novo, data e origem.
- **Análise append-only.** Cada rodada de IA gera linha nova. Critério mudou, a avaliação antiga continua lá para comparar.

## Um sistema dinâmico

Nada aqui nasceu pronto nem ficou parado. As fontes mudaram, o critério de pontuação teve várias versões, a lista de cargos foi ampliada quando a medição mostrou o buraco, e cada ajuste importante virou decisão registrada em ADR. O manual do fluxo é atualizado no mesmo dia em que o fluxo muda, por regra.

É assim que eu acredito que processo bom funciona: acompanha, mede, aprimora. E repete.

---

Regis Rosa, Belo Horizonte. Executivo comercial e de marketing em transição para Dados e IA.
