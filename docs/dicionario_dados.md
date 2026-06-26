# Dicionário de Dados

## Convenções

- **PK**: Primary Key (Chave Primária)
- **FK**: Foreign Key (Chave Estrangeira)
- **Tipo**: Tipo de dado conforme PostgreSQL/PySpark

---

## Camada Gold - Modelo Dimensional

### dim_tempo - Dimensão Calendário

| Coluna | Tipo | PK/FK | Descrição | Exemplo |
|--------|------|-------|-----------|---------|
| id_tempo | INTEGER | PK | Chave surrogate (YYYYMMDD) | 20240115 |
| data_completa | DATE | - | Data completa | 2024-01-15 |
| ano | INTEGER | - | Ano | 2024 |
| mes | INTEGER | - | Mês (1-12) | 1 |
| dia | INTEGER | - | Dia do mês (1-31) | 15 |
| nome_mes | VARCHAR(20) | - | Nome do mês | Janeiro |
| nome_dia_semana | VARCHAR(20) | - | Nome do dia | Segunda-feira |
| dia_semana_num | INTEGER | - | Número do dia (0=segunda) | 0 |
| dia_ano | INTEGER | - | Dia do ano (1-366) | 15 |
| semana_ano | INTEGER | - | Semana do ano (1-53) | 3 |
| trimestre | INTEGER | - | Trimestre (1-4) | 1 |
| ano_mes | VARCHAR(6) | - | Ano e mês concatenados | 202401 |
| flag_fim_semana | INTEGER | - | 1 se sábado/domingo | 0 |
| flag_feriado | INTEGER | - | 1 se feriado | 0 |

### dim_paciente - Dimensão Paciente

| Coluna | Tipo | PK/FK | Descrição |
|--------|------|-------|-----------|
| id_paciente | INTEGER | PK | Identificador único do paciente |
| nome_paciente | VARCHAR(200) | - | Nome completo |
| cpf | VARCHAR(14) | - | CPF (mascarado para LGPD) |
| data_nascimento | DATE | - | Data de nascimento |
| sexo | CHAR(1) | - | M ou F |
| faixa_etaria | VARCHAR(20) | - | 0-17, 18-29, 30-44, 45-59, 60+ |
| email | VARCHAR(200) | - | E-mail de contato |
| telefone | VARCHAR(20) | - | Telefone de contato |
| id_convenio | INTEGER | FK | Chave para dim_convenio |
| id_endereco | INTEGER | FK | Chave para dim_localidade |

### dim_medico - Dimensão Médico

| Coluna | Tipo | PK/FK | Descrição |
|--------|------|-------|-----------|
| id_medico | INTEGER | PK | Identificador único do médico |
| nome_medico | VARCHAR(200) | - | Nome completo |
| crm | VARCHAR(20) | - | Registro profissional |
| id_especialidade | INTEGER | FK | Chave para dim_especialidade |
| email_medico | VARCHAR(200) | - | E-mail corporativo |

### dim_especialidade - Dimensão Especialidade

| Coluna | Tipo | PK/FK | Descrição |
|--------|------|-------|-----------|
| id_especialidade | INTEGER | PK | Identificador único |
| nome_especialidade | VARCHAR(100) | - | Nome da especialidade |
| area | VARCHAR(50) | - | Área (Clínica/Cirúrgica) |

### dim_convenio - Dimensão Convênio

| Coluna | Tipo | PK/FK | Descrição |
|--------|------|-------|-----------|
| id_convenio | INTEGER | PK | Identificador único |
| nome_convenio | VARCHAR(100) | - | Nome do convênio |
| tipo_convenio | VARCHAR(20) | - | Privado/Público/Particular |
| desconto_percentual | DECIMAL(5,2) | - | Percentual de desconto |

### dim_localidade - Dimensão Localidade

| Coluna | Tipo | PK/FK | Descrição |
|--------|------|-------|-----------|
| id_localidade | INTEGER | PK | Identificador único |
| nome_cidade | VARCHAR(100) | - | Nome da cidade |
| sigla_estado | CHAR(2) | - | Sigla do estado (UF) |
| regiao | VARCHAR(20) | - | Região geográfica |
| bairro | VARCHAR(100) | - | Nome do bairro |

### dim_cid - Dimensão CID

| Coluna | Tipo | PK/FK | Descrição |
|--------|------|-------|-----------|
| codigo_cid | VARCHAR(10) | PK | Código CID-10 |
| descricao_cid | VARCHAR(200) | - | Descrição da doença |

### fato_atendimento - Fato dos Atendimentos

| Coluna | Tipo | PK/FK | Descrição |
|--------|------|-------|-----------|
| id_atendimento | INTEGER | PK | Identificador do atendimento |
| id_paciente | INTEGER | FK | Chave para dim_paciente |
| id_medico | INTEGER | FK | Chave para dim_medico |
| id_convenio | INTEGER | FK | Chave para dim_convenio |
| id_tempo | INTEGER | FK | Chave para dim_tempo |
| tipo_atendimento | VARCHAR(30) | - | consulta/exame/procedimento/urgencia |
| custo_total | DECIMAL(10,2) | - | Custo total do atendimento |
| receita_total | DECIMAL(10,2) | - | Receita gerada |
| lucro | DECIMAL(10,2) | - | receita_total - custo_total |
| margem_percentual | DECIMAL(5,2) | - | (lucro/receita)*100 |
| duracao_total_minutos | INTEGER | - | Duração em minutos |
| satisfacao_paciente | INTEGER | - | Nota 0-100 |
| satisfacao_categorizada | VARCHAR(10) | - | Alta/Media/Baixa |
| ano | INTEGER | - | Ano do atendimento |
| mes | INTEGER | - | Mês do atendimento |

### fato_internacao - Fato das Internações

| Coluna | Tipo | PK/FK | Descrição |
|--------|------|-------|-----------|
| id_internacao | INTEGER | PK | Identificador da internação |
| id_paciente | INTEGER | FK | Chave para dim_paciente |
| id_medico | INTEGER | FK | Chave para dim_medico |
| id_tempo_entrada | INTEGER | FK | Chave para dim_tempo (entrada) |
| id_tempo_saida | INTEGER | FK | Chave para dim_tempo (saída) |
| dias_internacao | INTEGER | - | Duração em dias |
| motivo_internacao | VARCHAR(200) | - | Motivo registrado |
| diagnostico_principal | VARCHAR(200) | - | Diagnóstico principal |
| cid_principal | VARCHAR(10) | FK | Código CID |
| id_leito | INTEGER | - | Identificador do leito |
| ano | INTEGER | - | Ano de entrada |
| mes | INTEGER | - | Mês de entrada |

## Camada Bronze (Dados Brutos)

A camada Bronze mantém os dados exatamente como recebidos das fontes, com schema original preservado. Consulte os arquivos de schema em `scripts/utils/schema_definitions.py` para detalhes.
