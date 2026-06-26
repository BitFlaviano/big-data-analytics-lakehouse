-- =============================================================================
-- VIEWS ANALÍTICAS PARA DASHBOARD
-- =============================================================================
-- Views pré-agregadas para consumo direto por ferramentas de BI (Power BI,
-- Tableau, Metabase, etc.), otimizando performance de dashboards.
-- =============================================================================

SET search_path TO star_schema;

-- ─── VW_KPI_ATENDIMENTOS_MENSAIS ─────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_kpi_atendimentos_mensais AS
SELECT
    t.ano,
    t.mes,
    t.nome_mes,
    COUNT(fa.id_atendimento) AS total_atendimentos,
    COUNT(DISTINCT fa.id_paciente) AS pacientes_atendidos,
    ROUND(SUM(fa.receita_total)::NUMERIC, 2) AS receita_total,
    ROUND(SUM(fa.custo_total)::NUMERIC, 2) AS custo_total,
    ROUND(SUM(fa.lucro)::NUMERIC, 2) AS lucro_total,
    ROUND(AVG(fa.satisfacao_paciente)::NUMERIC, 1) AS satisfacao_media,
    ROUND((SUM(fa.receita_total) / COUNT(fa.id_atendimento))::NUMERIC, 2) AS ticket_medio,
    ROUND((SUM(fa.lucro) / NULLIF(SUM(fa.receita_total), 0) * 100)::NUMERIC, 2) AS margem_percentual
FROM fato_atendimento fa
JOIN dim_tempo t ON fa.id_tempo = t.id_tempo
GROUP BY t.ano, t.mes, t.nome_mes;

COMMENT ON VIEW vw_kpi_atendimentos_mensais IS 'KPIs mensais de atendimentos para dashboard executivo';

-- ─── VW_KPI_INTERNACOES_MENSAIS ──────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_kpi_internacoes_mensais AS
SELECT
    t.ano,
    t.mes,
    t.nome_mes,
    COUNT(fi.id_internacao) AS total_internacoes,
    ROUND(AVG(fi.dias_internacao)::NUMERIC, 1) AS tempo_medio_permanencia,
    SUM(fi.dias_internacao) AS total_dias_internacao,
    COUNT(DISTINCT fi.id_leito) AS leitos_ocupados,
    ROUND((COUNT(DISTINCT fi.id_leito)::NUMERIC / 150 * 100), 1) AS taxa_ocupacao
FROM fato_internacao fi
JOIN dim_tempo t ON fi.id_tempo_entrada = t.id_tempo
GROUP BY t.ano, t.mes, t.nome_mes;

COMMENT ON VIEW vw_kpi_internacoes_mensais IS 'KPIs mensais de internações hospitalares';

-- ─── VW_TOP_MEDICOS ──────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_top_medicos AS
SELECT
    m.nome_medico,
    e.nome_especialidade,
    COUNT(fa.id_atendimento) AS total_atendimentos,
    ROUND(AVG(fa.satisfacao_paciente)::NUMERIC, 1) AS satisfacao_media,
    ROUND(SUM(fa.receita_total)::NUMERIC, 2) AS receita_gerada,
    ROUND(SUM(fa.lucro)::NUMERIC, 2) AS lucro_gerado,
    ROW_NUMBER() OVER (ORDER BY COUNT(fa.id_atendimento) DESC) AS rank_atendimentos,
    ROW_NUMBER() OVER (ORDER BY AVG(fa.satisfacao_paciente) DESC) AS rank_satisfacao
FROM fato_atendimento fa
JOIN dim_medico m ON fa.id_medico = m.id_medico
JOIN dim_especialidade e ON m.id_especialidade = e.id_especialidade
GROUP BY m.nome_medico, e.nome_especialidade;

COMMENT ON VIEW vw_top_medicos IS 'Ranking de médicos por atendimentos e satisfação';

-- ─── VW_ANALISE_CONVENIOS ────────────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_analise_convenios AS
SELECT
    c.nome_convenio,
    c.tipo_convenio,
    COUNT(fa.id_atendimento) AS qtd_atendimentos,
    COUNT(DISTINCT fa.id_paciente) AS qtd_pacientes,
    ROUND(SUM(fa.receita_total)::NUMERIC, 2) AS receita_total,
    ROUND(SUM(fa.custo_total)::NUMERIC, 2) AS custo_total,
    ROUND((SUM(fa.receita_total) / COUNT(fa.id_atendimento))::NUMERIC, 2) AS ticket_medio,
    ROUND(AVG(fa.satisfacao_paciente)::NUMERIC, 1) AS satisfacao_media
FROM fato_atendimento fa
JOIN dim_convenio c ON fa.id_convenio = c.id_convenio
GROUP BY c.nome_convenio, c.tipo_convenio;

COMMENT ON VIEW vw_analise_convenios IS 'Análise de desempenho por convênio/plano de saúde';

-- ─── VW_DIAGNOSTICOS_FREQUENTES ──────────────────────────────────────────────
CREATE OR REPLACE VIEW vw_diagnosticos_frequentes AS
SELECT
    c.codigo_cid,
    c.descricao_cid,
    COUNT(fi.id_internacao) AS total_internacoes,
    ROUND(AVG(fi.dias_internacao)::NUMERIC, 1) AS media_permanencia,
    SUM(fi.dias_internacao) AS total_dias,
    DENSE_RANK() OVER (ORDER BY COUNT(fi.id_internacao) DESC) AS ranking
FROM fato_internacao fi
JOIN dim_cid c ON fi.cid_principal = c.codigo_cid
GROUP BY c.codigo_cid, c.descricao_cid;

COMMENT ON VIEW vw_diagnosticos_frequentes IS 'Principais diagnósticos e tempo de internação associado';
