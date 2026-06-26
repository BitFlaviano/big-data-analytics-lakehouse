# =============================================================================
# Schema Definitions - Definições de schemas para cada entidade
# =============================================================================
# Schemas PySpark para leitura e validação estruturada dos dados.
# =============================================================================

from pyspark.sql.types import (
    StructType, StructField,
    StringType, IntegerType, DecimalType, DateType, TimestampType
)

# ─── SCHEMA PACIENTE ──────────────────────────────────────────────────────────
schema_paciente = StructType([
    StructField("id_paciente", IntegerType(), True),
    StructField("nome", StringType(), True),
    StructField("cpf", StringType(), True),
    StructField("data_nascimento", DateType(), True),
    StructField("sexo", StringType(), True),
    StructField("telefone", StringType(), True),
    StructField("email", StringType(), True),
    StructField("id_endereco", IntegerType(), True),
    StructField("id_convenio", IntegerType(), True),
])

# ─── SCHEMA MEDICO ────────────────────────────────────────────────────────────
schema_medico = StructType([
    StructField("id_medico", IntegerType(), True),
    StructField("nome", StringType(), True),
    StructField("crm", StringType(), True),
    StructField("id_especialidade", IntegerType(), True),
    StructField("email", StringType(), True),
])

# ─── SCHEMA ESPECIALIDADE ─────────────────────────────────────────────────────
schema_especialidade = StructType([
    StructField("id_especialidade", IntegerType(), True),
    StructField("nome_especialidade", StringType(), True),
    StructField("area", StringType(), True),
])

# ─── SCHEMA ATENDIMENTO ───────────────────────────────────────────────────────
schema_atendimento = StructType([
    StructField("id_atendimento", IntegerType(), True),
    StructField("id_paciente", IntegerType(), True),
    StructField("id_medico", IntegerType(), True),
    StructField("id_convenio", IntegerType(), True),
    StructField("data_atendimento", TimestampType(), True),
    StructField("tipo_atendimento", StringType(), True),
    StructField("custo", DecimalType(10, 2), True),
    StructField("receita", DecimalType(10, 2), True),
    StructField("duracao_minutos", IntegerType(), True),
    StructField("satisfacao_paciente", IntegerType(), True),
])

# ─── SCHEMA INTERNACAO ────────────────────────────────────────────────────────
schema_internacao = StructType([
    StructField("id_internacao", IntegerType(), True),
    StructField("id_paciente", IntegerType(), True),
    StructField("id_medico_responsavel", IntegerType(), True),
    StructField("data_entrada", TimestampType(), True),
    StructField("data_saida", TimestampType(), True),
    StructField("id_leito", IntegerType(), True),
    StructField("motivo_internacao", StringType(), True),
    StructField("diagnostico_principal", StringType(), True),
    StructField("cid_principal", StringType(), True),
])

# ─── SCHEMA CONVENIO ──────────────────────────────────────────────────────────
schema_convenio = StructType([
    StructField("id_convenio", IntegerType(), True),
    StructField("nome_convenio", StringType(), True),
    StructField("tipo", StringType(), True),
    StructField("desconto_percentual", DecimalType(5, 2), True),
])

# ─── DITIONÁRIO DE SCHEMAS ────────────────────────────────────────────────────
SCHEMAS = {
    "paciente": schema_paciente,
    "medico": schema_medico,
    "especialidade": schema_especialidade,
    "atendimento": schema_atendimento,
    "internacao": schema_internacao,
    "convenio": schema_convenio,
}
