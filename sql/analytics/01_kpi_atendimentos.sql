-- =============================================================================
-- Consultas Analíticas - KPIs de Atendimento
-- =============================================================================
-- Utiliza Window Functions e CTEs para análises avançadas.
-- =============================================================================

SET search_path TO star_schema;

-- ─── 1. TICKET MÉDIO POR MÊS ─────────────────────────────────────────────────
-- KPI: Receita média por atendimento, com variação mês a mês.
WITH receita_mensal AS (
    SELECT
        t.ano,
        t.mes,
        COUNT(fa.id_atendimento) AS qtd_atendimentos,
        ROUND(SUM(fa.receita_total)::NUMERIC, 2) AS receita_total,
        ROUND((SUM(fa.receita_total) / COUNT(fa.id_atendimento))::NUMERIC, 2) AS ticket_medio
    FROM fato_atendimento fa
    JOIN dim_tempo t ON fa.id_tempo = t.id_tempo
    GROUP BY t.ano, t.mes
)
SELECT
    ano,
    mes,
    qtd_atendimentos,
    receita_total,
    ticket_medio,
    ROUND(
        (ticket_medio - LAG(ticket_medio) OVER (ORDER BY ano, mes))
        / NULLIF(LAG(ticket_medio) OVER (ORDER BY ano, mes), 0) * 100, 2
    ) AS variacao_percentual
FROM receita_mensal
ORDER BY ano, mes;

-- ─── 2. TEMPO MÉDIO DE PERMANÊNCIA POR ESPECIALIDADE ─────────────────────────
SELECT
    e.nome_especialidade,
    COUNT(fi.id_internacao) AS total_internacoes,
    ROUND(AVG(fi.dias_internacao)::NUMERIC, 2) AS tempo_medio_permanencia,
    ROUND(MAX(fi.dias_internacao)::NUMERIC, 2) AS max_dias,
    ROUND(MIN(fi.dias_internacao)::NUMERIC, 2) AS min_dias
FROM fato_internacao fi
JOIN dim_medico m ON fi.id_medico = m.id_medico
JOIN dim_especialidade e ON m.id_especialidade = e.id_especialidade
GROUP BY e.nome_especialidade
ORDER BY tempo_medio_permanencia DESC;

-- ─── 3. SATISFAÇÃO MÉDIA POR MÉDICO (RANKING) ────────────────────────────────
SELECT
    m.nome_medico,
    e.nome_especialidade,
    COUNT(fa.id_atendimento) AS total_atendimentos,
    ROUND(AVG(fa.satisfacao_paciente)::NUMERIC, 1) AS satisfacao_media,
    RANK() OVER (PARTITION BY e.id_especialidade ORDER BY AVG(fa.satisfacao_paciente) DESC) AS rank_especialidade
FROM fato_atendimento fa
JOIN dim_medico m ON fa.id_medico = m.id_medico
JOIN dim_especialidade e ON m.id_especialidade = e.id_especialidade
GROUP BY m.nome_medico, e.nome_especialidade, e.id_especialidade
ORDER BY e.nome_especialidade, rank_especialidade;

-- ─── 4. TAXA DE OCUPAÇÃO HOSPITALAR (MENSAL) ─────────────────────────────────
WITH capacidade_total AS (
    SELECT 150 AS total_leitos  -- capacidade fixa do hospital
),
ocupacao_mensal AS (
    SELECT
        t.ano,
        t.mes,
        COUNT(DISTINCT fi.id_leito) AS leitos_ocupados,
        SUM(fi.dias_internacao) AS total_dias_internacao,
        (SELECT COUNT(*) FROM dim_tempo WHERE ano = t.ano AND mes = t.mes) AS dias_no_mes
    FROM fato_internacao fi
    JOIN dim_tempo t ON fi.id_tempo_entrada = t.id_tempo
    GROUP BY t.ano, t.mes
)
SELECT
    om.ano,
    om.mes,
    om.leitos_ocupados,
    ct.total_leitos,
    ROUND((om.leitos_ocupados::NUMERIC / ct.total_leitos * 100), 1) AS taxa_ocupacao,
    ROUND((om.total_dias_internacao::NUMERIC / (ct.total_leitos * om.dias_no_mes) * 100), 1) AS taxa_ocupacao_ajustada
FROM ocupacao_mensal om
CROSS JOIN capacidade_total ct
ORDER BY om.ano, om.mes;

-- ─── 5. READMISSÃO EM 30 DIAS ────────────────────────────────────────────────
WITH readmissao AS (
    SELECT
        p.id_paciente,
        fi.id_internacao,
        fi.data_saida,
        LEAD(fi.data_entrada) OVER (
            PARTITION BY p.id_paciente ORDER BY fi.data_entrada
        ) AS proxima_internacao
    FROM fato_internacao fi
    JOIN dim_paciente p ON fi.id_paciente = p.id_paciente
)
SELECT
    COUNT(DISTINCT id_paciente) AS total_pacientes_internados,
    COUNT(DISTINCT CASE
        WHEN proxima_internacao IS NOT NULL
         AND proxima_internacao <= data_saida + INTERVAL '30 days'
        THEN id_paciente
    END) AS readmitidos_30_dias,
    ROUND(
        (COUNT(DISTINCT CASE
            WHEN proxima_internacao IS NOT NULL
             AND proxima_internacao <= data_saida + INTERVAL '30 days'
            THEN id_paciente
        END)::NUMERIC / NULLIF(COUNT(DISTINCT id_paciente), 0)) * 100, 2
    ) AS taxa_readmissao_30d
FROM readmissao;

-- ─── 6. RECEITA POR CONVÊNIO (PIVOT SIMULADO) ────────────────────────────────
SELECT
    c.tipo_convenio,
    t.ano,
    COUNT(fa.id_atendimento) AS qtd_atendimentos,
    ROUND(SUM(fa.receita_total)::NUMERIC, 2) AS receita_total,
    ROUND(AVG(fa.receita_total)::NUMERIC, 2) AS ticket_medio,
    ROUND(SUM(fa.lucro)::NUMERIC, 2) AS lucro_total,
    ROUND((SUM(fa.lucro) / NULLIF(SUM(fa.receita_total), 0) * 100)::NUMERIC, 2) AS margem_percentual
FROM fato_atendimento fa
JOIN dim_convenio c ON fa.id_convenio = c.id_convenio
JOIN dim_tempo t ON fa.id_tempo = t.id_tempo
GROUP BY c.tipo_convenio, t.ano
ORDER BY t.ano, c.tipo_convenio;

-- ─── 7. TOP 10 DIAGNÓSTICOS (INTERNAÇÕES) ────────────────────────────────────
SELECT
    c.codigo_cid,
    c.descricao_cid,
    COUNT(fi.id_internacao) AS total_internacoes,
    ROUND(AVG(fi.dias_internacao)::NUMERIC, 1) AS tempo_medio_permanencia,
    SUM(fi.dias_internacao) AS total_dias_internacao
FROM fato_internacao fi
JOIN dim_cid c ON fi.cid_principal = c.codigo_cid
GROUP BY c.codigo_cid, c.descricao_cid
ORDER BY total_internacoes DESC
LIMIT 10;

-- ─── 8. CUSTO MÉDIO POR TIPO DE ATENDIMENTO ──────────────────────────────────
SELECT
    fa.tipo_atendimento,
    COUNT(*) AS qtd,
    ROUND(AVG(fa.custo_total)::NUMERIC, 2) AS custo_medio,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY fa.custo_total)::NUMERIC, 2) AS mediana_custo,
    ROUND(SUM(fa.custo_total)::NUMERIC, 2) AS custo_total,
    ROUND(SUM(fa.receita_total)::NUMERIC, 2) AS receita_total,
    ROUND((SUM(fa.lucro) / NULLIF(SUM(fa.receita_total), 0) * 100)::NUMERIC, 2) AS margem
FROM fato_atendimento fa
GROUP BY fa.tipo_atendimento
ORDER BY custo_total DESC;
