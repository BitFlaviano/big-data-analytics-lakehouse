-- =============================================================================
-- DML - INSERT na Camada Silver (dados tratados)
-- =============================================================================
-- Script de exemplo para popula as tabelas silver a partir da bronze.
-- Em produção, isto é feito pelo PySpark. Aqui está a representação SQL.
-- =============================================================================

SET search_path TO silver;

-- ─── PACIENTE (Silver) ───────────────────────────────────────────────────────
INSERT INTO silver.paciente (id_paciente, nome, cpf, data_nascimento, sexo,
                              telefone, email, id_endereco, id_convenio, faixa_etaria)
SELECT
    id_paciente,
    nome,
    cpf,
    data_nascimento,
    sexo,
    telefone,
    COALESCE(email, 'sememail@email.com'),
    id_endereco,
    id_convenio,
    CASE
        WHEN EXTRACT(YEAR FROM AGE(data_nascimento)) < 18 THEN '0-17'
        WHEN EXTRACT(YEAR FROM AGE(data_nascimento)) < 30 THEN '18-29'
        WHEN EXTRACT(YEAR FROM AGE(data_nascimento)) < 45 THEN '30-44'
        WHEN EXTRACT(YEAR FROM AGE(data_nascimento)) < 60 THEN '45-59'
        ELSE '60+'
    END AS faixa_etaria
FROM bronze.paciente
ON CONFLICT (id_paciente) DO UPDATE SET
    nome = EXCLUDED.nome,
    faixa_etaria = EXCLUDED.faixa_etaria;

-- ─── ATENDIMENTO (Silver) ───────────────────────────────────────────────────
INSERT INTO silver.atendimento (id_atendimento, id_paciente, id_medico, id_convenio,
                                 data_atendimento, tipo_atendimento, custo, receita,
                                 duracao_minutos, satisfacao_paciente, ano, mes, lucro)
SELECT
    id_atendimento,
    id_paciente,
    id_medico,
    id_convenio,
    data_atendimento,
    CASE WHEN tipo_atendimento IN ('consulta','exame','procedimento','urgencia')
         THEN tipo_atendimento ELSE 'OUTROS' END,
    COALESCE(custo, 0),
    COALESCE(receita, 0),
    duracao_minutos,
    satisfacao_paciente,
    EXTRACT(YEAR FROM data_atendimento),
    EXTRACT(MONTH FROM data_atendimento),
    COALESCE(receita, 0) - COALESCE(custo, 0) AS lucro
FROM bronze.atendimento
WHERE id_paciente IS NOT NULL
ON CONFLICT (id_atendimento) DO NOTHING;
