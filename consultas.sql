-- Consultas SQL do crm-vagas, em versão de demonstração.
--
-- A estrutura segue a ideia do banco real: oportunidades com etapa e nota,
-- e historico_status gravado por triggers a cada mudança de etapa.
-- Os nomes de tabela e coluna aqui são simplificados para leitura.
-- Nenhum dado real entra neste arquivo.

-- ---------------------------------------------------------------------------
-- 1. Funil da semana: captadas, acima do corte, candidatadas, em processo
-- ---------------------------------------------------------------------------
-- A pergunta de negócio: quantos por cento do volume merece meu tempo?

SELECT
    COUNT(*) AS captadas,
    SUM(CASE WHEN nota >= 70 THEN 1 ELSE 0 END) AS acima_do_corte,
    SUM(CASE WHEN etapa IN ('CANDIDATADA', 'EM_PROCESSO') THEN 1 ELSE 0 END) AS candidatadas,
    SUM(CASE WHEN etapa = 'EM_PROCESSO' THEN 1 ELSE 0 END) AS em_processo
FROM oportunidades
WHERE data_entrada >= date('now', '-7 days');

-- ---------------------------------------------------------------------------
-- 2. Conversão por modalidade
-- ---------------------------------------------------------------------------
-- Remota avança mais que presencial? Se sim, vale pesar modalidade na nota.
-- Hoje modalidade filtra, não pontua. Esta consulta é a evidência para
-- decidir se isso muda, com dado, não com impressão.

SELECT
    modalidade,
    COUNT(*) AS total,
    SUM(CASE WHEN etapa IN ('CANDIDATADA', 'EM_PROCESSO') THEN 1 ELSE 0 END) AS avancaram,
    ROUND(
        100.0 * SUM(CASE WHEN etapa IN ('CANDIDATADA', 'EM_PROCESSO') THEN 1 ELSE 0 END)
        / COUNT(*), 1
    ) AS taxa_avanco_pct
FROM oportunidades
GROUP BY modalidade
ORDER BY taxa_avanco_pct DESC;

-- ---------------------------------------------------------------------------
-- 3. Motivos de descarte mais frequentes
-- ---------------------------------------------------------------------------
-- Descarte sem motivo registrado não ensina nada. Com motivo, dá para ver
-- se estou perdendo vaga boa por requisito específico, por localização
-- ou simplesmente porque a oportunidade expirou antes de eu decidir.
-- Expirada alta é problema de velocidade, não de critério.

SELECT
    motivo_descarte,
    COUNT(*) AS quantidade
FROM oportunidades
WHERE etapa = 'DESCARTADA'
GROUP BY motivo_descarte
ORDER BY quantidade DESC;

-- ---------------------------------------------------------------------------
-- 4. Tempo até o primeiro retorno, usando o histórico de status
-- ---------------------------------------------------------------------------
-- O historico_status é gravado por trigger a cada mudança de etapa.
-- Com ele, dá para medir quanto tempo a empresa leva para responder
-- depois da candidatura, e congelar processo sem retorno há 45 dias
-- em vez de ficar esperando para sempre.

SELECT
    o.empresa,
    o.cargo,
    CAST(julianday(h.data_alteracao) - julianday(o.data_candidatura) AS INTEGER)
        AS dias_ate_retorno
FROM oportunidades o
JOIN historico_status h
    ON h.id_oportunidade_ref = o.id
   AND h.campo_alterado = 'etapa'
   AND h.valor_novo = 'EM_PROCESSO'
WHERE o.data_candidatura IS NOT NULL
ORDER BY dias_ate_retorno;

-- ---------------------------------------------------------------------------
-- 5. Nota prevê avanço? Faixas de nota contra etapa alcançada
-- ---------------------------------------------------------------------------
-- Se a faixa 85+ não avança mais que a faixa 70-84, o critério está
-- mal calibrado. Foi medindo assim que descobri que o buraco era a
-- lista de cargos, não o corte de 70.

SELECT
    CASE
        WHEN nota >= 85 THEN '85+'
        WHEN nota >= 70 THEN '70-84'
        ELSE 'abaixo de 70'
    END AS faixa_nota,
    COUNT(*) AS total,
    SUM(CASE WHEN etapa IN ('CANDIDATADA', 'EM_PROCESSO') THEN 1 ELSE 0 END) AS avancaram
FROM oportunidades
GROUP BY faixa_nota
ORDER BY faixa_nota DESC;
