-- =============================================================================
-- Consultas Avançadas: Window Functions, CTEs Recursivas, Análise Temporal
-- =============================================================================

SET search_path TO star_schema;

-- ─── 1. MÉTRICAS ACUMULADAS (YTD) ────────────────────────────────────────────
-- Receita acumulada no ano (YTD) usando Window Function com frame
WITH receita_diaria AS (
    SELECT
        t.data_completa,
        t.ano,
        SUM(fa.receita_total) AS receita_dia
    FROM fato_atendimento fa
    JOIN dim_tempo t ON fa.id_tempo = t.id_tempo
    GROUP BY t.data_completa, t.ano
)
SELECT
    data_completa,
    ano,
    receita_dia,
    SUM(receita_dia) OVER (
        PARTITION BY ano
        ORDER BY data_completa
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS receita_ytd,
    AVG(receita_dia) OVER (
        PARTITION BY ano
        ORDER BY data_completa
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS media_movel_7dias
FROM receita_diaria
WHERE ano = 2024
ORDER BY data_completa;

-- ─── 2. COMPARAÇÃO MÊS A MÊS (LAG) ───────────────────────────────────────────
WITH metricas_mensais AS (
    SELECT
        t.ano,
        t.mes,
        COUNT(fa.id_atendimento) AS total_atendimentos,
        ROUND(SUM(fa.receita_total)::NUMERIC, 2) AS receita_total,
        ROUND(AVG(fa.satisfacao_paciente)::NUMERIC, 1) AS satisfacao_media
    FROM fato_atendimento fa
    JOIN dim_tempo t ON fa.id_tempo = t.id_tempo
    GROUP BY t.ano, t.mes
)
SELECT
    ano,
    mes,
    total_atendimentos,
    receita_total,
    satisfacao_media,
    ROUND(
        (total_atendimentos - LAG(total_atendimentos) OVER (ORDER BY ano, mes))
        / NULLIF(LAG(total_atendimentos) OVER (ORDER BY ano, mes), 0) * 100, 2
    ) AS crescimento_atendimentos_pct,
    ROUND(
        (receita_total - LAG(receita_total) OVER (ORDER BY ano, mes))
        / NULLIF(LAG(receita_total) OVER (ORDER BY ano, mes), 0) * 100, 2
    ) AS crescimento_receita_pct
FROM metricas_mensais
ORDER BY ano, mes;

-- ─── 3. TOP 3 MÉDICOS POR ESPECIALIDADE (ROW_NUMBER) ─────────────────────────
WITH ranking_medicos AS (
    SELECT
        e.nome_especialidade,
        m.nome_medico,
        COUNT(fa.id_atendimento) AS total_atendimentos,
        ROUND(AVG(fa.satisfacao_paciente)::NUMERIC, 1) AS satisfacao_media,
        ROW_NUMBER() OVER (
            PARTITION BY e.id_especialidade
            ORDER BY COUNT(fa.id_atendimento) DESC
        ) AS rank
    FROM fato_atendimento fa
    JOIN dim_medico m ON fa.id_medico = m.id_medico
    JOIN dim_especialidade e ON m.id_especialidade = e.id_especialidade
    GROUP BY e.nome_especialidade, e.id_especialidade, m.nome_medico
)
SELECT *
FROM ranking_medicos
WHERE rank <= 3
ORDER BY nome_especialidade, rank;

-- ─── 4. MÉDIA MÓVEL DE SATISFAÇÃO ────────────────────────────────────────────
SELECT
    t.data_completa,
    ROUND(AVG(fa.satisfacao_paciente)::NUMERIC, 1) AS satisfacao_diaria,
    ROUND(AVG(AVG(fa.satisfacao_paciente)) OVER (
        ORDER BY t.data_completa
        ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
    )::NUMERIC, 1) AS media_movel_30dias
FROM fato_atendimento fa
JOIN dim_tempo t ON fa.id_tempo = t.id_tempo
GROUP BY t.data_completa
ORDER BY t.data_completa;

-- ─── 5. PERCENTUAL ACUMULADO (80/20) ─────────────────────────────────────────
-- Identificar quais diagnósticos representam 80% das internações
WITH diagnostico_internacoes AS (
    SELECT
        c.codigo_cid,
        c.descricao_cid,
        COUNT(fi.id_internacao) AS total_internacoes,
        SUM(COUNT(fi.id_internacao)) OVER () AS total_geral
    FROM fato_internacao fi
    JOIN dim_cid c ON fi.cid_principal = c.codigo_cid
    GROUP BY c.codigo_cid, c.descricao_cid
),
percentual_acumulado AS (
    SELECT
        codigo_cid,
        descricao_cid,
        total_internacoes,
        ROUND((total_internacoes::NUMERIC / total_geral * 100), 2) AS percentual,
        ROUND(SUM(total_internacoes::NUMERIC / total_geral * 100) OVER (
            ORDER BY total_internacoes DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ), 2) AS percentual_acumulado
    FROM diagnostico_internacoes
)
SELECT *
FROM percentual_acumulado
WHERE percentual_acumulado <= 80
ORDER BY total_internacoes DESC;

-- ─── 6. DIFERENÇA ENTRE RECEITA E CUSTO (TENDÊNCIA) ─────────────────────────
SELECT
    t.ano,
    t.mes,
    ROUND(SUM(fa.receita_total)::NUMERIC, 2) AS receita,
    ROUND(SUM(fa.custo_total)::NUMERIC, 2) AS custo,
    ROUND(SUM(fa.receita_total - fa.custo_total)::NUMERIC, 2) AS lucro,
    ROUND(
        (SUM(fa.receita_total) - AVG(SUM(fa.receita_total)) OVER (
            ORDER BY t.ano, t.mes
            ROWS BETWEEN 2 PRECEDING AND 1 PRECEDING
        ))::NUMERIC, 2
    ) AS diferenca_receita_mes_anterior
FROM fato_atendimento fa
JOIN dim_tempo t ON fa.id_tempo = t.id_tempo
GROUP BY t.ano, t.mes
ORDER BY t.ano, t.mes;
