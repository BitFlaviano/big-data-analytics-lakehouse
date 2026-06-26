-- =============================================================================
-- DDL - CREATE TABLES (Modelo Dimensional - Star Schema)
-- =============================================================================
-- Database: analytics_gold
-- Esquema: star_schema
--
-- Este script cria todas as tabelas dimensão e fato no esquema estrela,
-- incluindo constraints, índices e comentários.
-- =============================================================================

-- ─── CRIAR SCHEMA ────────────────────────────────────────────────────────────
CREATE SCHEMA IF NOT EXISTS star_schema;
SET search_path TO star_schema;

-- ─── DIMENSÃO TEMPO ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_tempo (
    id_tempo        INTEGER PRIMARY KEY,
    data_completa   DATE NOT NULL,
    ano             INTEGER NOT NULL,
    mes             INTEGER NOT NULL,
    dia             INTEGER NOT NULL,
    nome_mes        VARCHAR(20) NOT NULL,
    nome_dia_semana VARCHAR(20) NOT NULL,
    dia_semana_num  INTEGER NOT NULL,
    dia_ano         INTEGER NOT NULL,
    semana_ano      INTEGER NOT NULL,
    trimestre       INTEGER NOT NULL,
    ano_mes         VARCHAR(6) NOT NULL,
    flag_fim_semana INTEGER DEFAULT 0,
    flag_feriado    INTEGER DEFAULT 0,
    CONSTRAINT chk_flag_fim_semana CHECK (flag_fim_semana IN (0, 1)),
    CONSTRAINT chk_flag_feriado CHECK (flag_feriado IN (0, 1))
);

CREATE INDEX idx_tempo_ano ON dim_tempo(ano);
CREATE INDEX idx_tempo_ano_mes ON dim_tempo(ano_mes);
CREATE INDEX idx_tempo_data ON dim_tempo(data_completa);

COMMENT ON TABLE dim_tempo IS 'Dimensão calendário para análises temporais';
COMMENT ON COLUMN dim_tempo.id_tempo IS 'Chave surrogate no formato YYYYMMDD';
COMMENT ON COLUMN dim_tempo.flag_fim_semana IS '1 se sábado ou domingo, 0 caso contrário';

-- ─── DIMENSÃO PACIENTE ──────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_paciente (
    id_paciente     INTEGER PRIMARY KEY,
    nome_paciente   VARCHAR(200) NOT NULL,
    cpf             VARCHAR(14),
    data_nascimento DATE,
    sexo            CHAR(1),
    faixa_etaria    VARCHAR(20),
    email           VARCHAR(200),
    telefone        VARCHAR(20),
    id_convenio     INTEGER,
    id_endereco     INTEGER,
    CONSTRAINT chk_sexo CHECK (sexo IN ('M', 'F'))
);

CREATE INDEX idx_paciente_faixa_etaria ON dim_paciente(faixa_etaria);
CREATE INDEX idx_paciente_convenio ON dim_paciente(id_convenio);

COMMENT ON TABLE dim_paciente IS 'Dimensão de pacientes';
COMMENT ON COLUMN dim_paciente.faixa_etaria IS 'Faixa etária: 0-17, 18-29, 30-44, 45-59, 60+';

-- ─── DIMENSÃO MÉDICO ────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_medico (
    id_medico        INTEGER PRIMARY KEY,
    nome_medico      VARCHAR(200) NOT NULL,
    crm              VARCHAR(20),
    id_especialidade INTEGER,
    email_medico     VARCHAR(200)
);

CREATE INDEX idx_medico_especialidade ON dim_medico(id_especialidade);

COMMENT ON TABLE dim_medico IS 'Dimensão de médicos';

-- ─── DIMENSÃO ESPECIALIDADE ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_especialidade (
    id_especialidade   INTEGER PRIMARY KEY,
    nome_especialidade VARCHAR(100) NOT NULL,
    area               VARCHAR(50)
);

CREATE INDEX idx_especialidade_area ON dim_especialidade(area);

COMMENT ON TABLE dim_especialidade IS 'Dimensão de especialidades médicas';

-- ─── DIMENSÃO CONVÊNIO ───────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_convenio (
    id_convenio          INTEGER PRIMARY KEY,
    nome_convenio        VARCHAR(100) NOT NULL,
    tipo_convenio        VARCHAR(20),
    desconto_percentual  DECIMAL(5,2) DEFAULT 0
);

CREATE INDEX idx_convenio_tipo ON dim_convenio(tipo_convenio);

COMMENT ON TABLE dim_convenio IS 'Dimensão de convênios e planos de saúde';

-- ─── DIMENSÃO LOCALIDADE ─────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_localidade (
    id_localidade  INTEGER PRIMARY KEY,
    nome_cidade    VARCHAR(100),
    sigla_estado   CHAR(2),
    regiao         VARCHAR(20),
    bairro         VARCHAR(100)
);

CREATE INDEX idx_localidade_estado ON dim_localidade(sigla_estado);
CREATE INDEX idx_localidade_regiao ON dim_localidade(regiao);

COMMENT ON TABLE dim_localidade IS 'Dimensão geográfica (cidade, estado, região)';

-- ─── DIMENSÃO CID ────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_cid (
    codigo_cid   VARCHAR(10) PRIMARY KEY,
    descricao_cid VARCHAR(200)
);

COMMENT ON TABLE dim_cid IS 'Classificação Internacional de Doenças (CID)';

-- ─── FATO ATENDIMENTO ────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS fato_atendimento (
    id_atendimento         INTEGER PRIMARY KEY,
    id_paciente            INTEGER NOT NULL,
    id_medico              INTEGER NOT NULL,
    id_convenio            INTEGER,
    id_tempo               INTEGER NOT NULL,
    tipo_atendimento       VARCHAR(30),
    custo_total            DECIMAL(10,2),
    receita_total          DECIMAL(10,2),
    lucro                  DECIMAL(10,2),
    margem_percentual      DECIMAL(5,2),
    duracao_total_minutos  INTEGER,
    satisfacao_paciente    INTEGER,
    satisfacao_categorizada VARCHAR(10),
    ano                    INTEGER,
    mes                    INTEGER,
    -- Foreign Keys
    CONSTRAINT fk_fato_atendimento_paciente
        FOREIGN KEY (id_paciente) REFERENCES dim_paciente(id_paciente),
    CONSTRAINT fk_fato_atendimento_medico
        FOREIGN KEY (id_medico) REFERENCES dim_medico(id_medico),
    CONSTRAINT fk_fato_atendimento_tempo
        FOREIGN KEY (id_tempo) REFERENCES dim_tempo(id_tempo),
    CONSTRAINT fk_fato_atendimento_convenio
        FOREIGN KEY (id_convenio) REFERENCES dim_convenio(id_convenio)
);

CREATE INDEX idx_fato_atendimento_paciente ON fato_atendimento(id_paciente);
CREATE INDEX idx_fato_atendimento_medico ON fato_atendimento(id_medico);
CREATE INDEX idx_fato_atendimento_tempo ON fato_atendimento(id_tempo);
CREATE INDEX idx_fato_atendimento_convenio ON fato_atendimento(id_convenio);
CREATE INDEX idx_fato_atendimento_ano_mes ON fato_atendimento(ano, mes);
CREATE INDEX idx_fato_atendimento_tipo ON fato_atendimento(tipo_atendimento);

COMMENT ON TABLE fato_atendimento IS 'Tabela fato de atendimentos médicos';
COMMENT ON COLUMN fato_atendimento.margem_percentual IS '(receita - custo) / receita * 100';
COMMENT ON COLUMN fato_atendimento.satisfacao_categorizada IS 'Alta (>=80), Media (50-79), Baixa (<50)';

-- ─── FATO INTERNAÇÃO ─────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS fato_internacao (
    id_internacao         INTEGER PRIMARY KEY,
    id_paciente           INTEGER NOT NULL,
    id_medico             INTEGER NOT NULL,
    id_tempo_entrada      INTEGER NOT NULL,
    id_tempo_saida        INTEGER,
    dias_internacao       INTEGER,
    motivo_internacao     VARCHAR(200),
    diagnostico_principal VARCHAR(200),
    cid_principal         VARCHAR(10),
    id_leito              INTEGER,
    ano                   INTEGER,
    mes                   INTEGER,
    -- Foreign Keys
    CONSTRAINT fk_fato_internacao_paciente
        FOREIGN KEY (id_paciente) REFERENCES dim_paciente(id_paciente),
    CONSTRAINT fk_fato_internacao_medico
        FOREIGN KEY (id_medico) REFERENCES dim_medico(id_medico),
    CONSTRAINT fk_fato_internacao_tempo_entrada
        FOREIGN KEY (id_tempo_entrada) REFERENCES dim_tempo(id_tempo),
    CONSTRAINT fk_fato_internacao_tempo_saida
        FOREIGN KEY (id_tempo_saida) REFERENCES dim_tempo(id_tempo),
    CONSTRAINT fk_fato_internacao_cid
        FOREIGN KEY (cid_principal) REFERENCES dim_cid(codigo_cid)
);

CREATE INDEX idx_fato_internacao_paciente ON fato_internacao(id_paciente);
CREATE INDEX idx_fato_internacao_medico ON fato_internacao(id_medico);
CREATE INDEX idx_fato_internacao_cid ON fato_internacao(cid_principal);
CREATE INDEX idx_fato_internacao_ano_mes ON fato_internacao(ano, mes);

COMMENT ON TABLE fato_internacao IS 'Tabela fato de internações hospitalares';
COMMENT ON COLUMN fato_internacao.dias_internacao IS 'Número de dias entre entrada e saída';
