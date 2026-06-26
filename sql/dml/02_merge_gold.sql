-- =============================================================================
-- MERGE INTO - Carga Incremental nas Tabelas Gold
-- =============================================================================
-- Exemplo de MERGE (UPSERT) para carga incremental no modelo dimensional.
-- Útil quando há atualizações parciais em dimensões (SCD Tipo 1).
-- =============================================================================

SET search_path TO star_schema;

-- ─── DIM_PACIENTE (UPSERT) ───────────────────────────────────────────────────
MERGE INTO dim_paciente AS target
USING staging.paciente_atualizacao AS source
ON target.id_paciente = source.id_paciente
WHEN MATCHED AND (
    target.nome_paciente <> source.nome
    OR target.telefone <> source.telefone
    OR target.email <> source.email
) THEN UPDATE SET
    nome_paciente = source.nome,
    telefone = source.telefone,
    email = source.email,
    faixa_etaria = CASE
        WHEN EXTRACT(YEAR FROM AGE(source.data_nascimento)) < 18 THEN '0-17'
        WHEN EXTRACT(YEAR FROM AGE(source.data_nascimento)) < 30 THEN '18-29'
        WHEN EXTRACT(YEAR FROM AGE(source.data_nascimento)) < 45 THEN '30-44'
        WHEN EXTRACT(YEAR FROM AGE(source.data_nascimento)) < 60 THEN '45-59'
        ELSE '60+'
    END
WHEN NOT MATCHED THEN INSERT (
    id_paciente, nome_paciente, cpf, data_nascimento, sexo,
    faixa_etaria, email, telefone, id_convenio, id_endereco
) VALUES (
    source.id_paciente, source.nome, source.cpf, source.data_nascimento,
    source.sexo,
    CASE
        WHEN EXTRACT(YEAR FROM AGE(source.data_nascimento)) < 18 THEN '0-17'
        WHEN EXTRACT(YEAR FROM AGE(source.data_nascimento)) < 30 THEN '18-29'
        WHEN EXTRACT(YEAR FROM AGE(source.data_nascimento)) < 45 THEN '30-44'
        WHEN EXTRACT(YEAR FROM AGE(source.data_nascimento)) < 60 THEN '45-59'
        ELSE '60+'
    END,
    source.email, source.telefone, source.id_convenio, source.id_endereco
);

-- ─── FATO_ATENDIMENTO (INSERT INCREMENTAL) ───────────────────────────────────
-- Como o fato é imutável (atendimentos não são alterados), usamos INSERT
-- apenas para novos registros.

INSERT INTO fato_atendimento (
    id_atendimento, id_paciente, id_medico, id_convenio, id_tempo,
    tipo_atendimento, custo_total, receita_total, lucro, margem_percentual,
    duracao_total_minutos, satisfacao_paciente, satisfacao_categorizada, ano, mes
)
SELECT
    s.id_atendimento,
    s.id_paciente,
    s.id_medico,
    s.id_convenio,
    TO_NUMBER(TO_CHAR(s.data_atendimento, 'YYYYMMDD'), '99999999') AS id_tempo,
    s.tipo_atendimento,
    s.custo,
    s.receita,
    s.receita - s.custo AS lucro,
    CASE WHEN s.receita > 0
         THEN ((s.receita - s.custo) / s.receita * 100)
         ELSE 0 END AS margem_percentual,
    s.duracao_minutos,
    s.satisfacao_paciente,
    CASE
        WHEN s.satisfacao_paciente >= 80 THEN 'Alta'
        WHEN s.satisfacao_paciente >= 50 THEN 'Media'
        ELSE 'Baixa'
    END AS satisfacao_categorizada,
    EXTRACT(YEAR FROM s.data_atendimento) AS ano,
    EXTRACT(MONTH FROM s.data_atendimento) AS mes
FROM staging.novos_atendimentos s
WHERE NOT EXISTS (
    SELECT 1 FROM fato_atendimento f
    WHERE f.id_atendimento = s.id_atendimento
);
