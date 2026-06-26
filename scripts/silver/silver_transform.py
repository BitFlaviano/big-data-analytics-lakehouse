# =============================================================================
# Pipeline Silver - Transformação e Limpeza dos Dados
# =============================================================================
# Lê dados da camada Bronze, aplica:
#   - Validação de esquema
#   - Tratamento de nulos
#   - Deduplicação
#   - Padronização de formatos
#   - Enriquecimento
# e escreve na camada Silver (Delta Lake).
# =============================================================================

import logging
from pathlib import Path
from pyspark.sql import DataFrame
from pyspark.sql.functions import (
    col, when, lower, trim, coalesce, lit, datediff, current_timestamp, md5, concat_ws
)
from pyspark.sql.types import DateType, DecimalType, IntegerType, StringType
from delta.tables import DeltaTable

from utils.spark_session import build_spark_session
from utils.quality_checker import QualityChecker

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent.parent.parent
BRONZE_DIR = str(BASE_DIR / "data" / "bronze")
SILVER_DIR = str(BASE_DIR / "data" / "silver")


# ─── UTILITÁRIOS DE QUALIDADE ─────────────────────────────────────────────────

def remove_duplicates(df: DataFrame, primary_key: str) -> DataFrame:
    """Remove duplicatas mantendo a primeira ocorrência."""
    antes = df.count()
    df_dedup = df.dropDuplicates([primary_key])
    depois = df_dedup.count()
    if antes != depois:
        logger.info(f"Duplicatas removidas em {primary_key}: {antes - depois}")
    return df_dedup


def treat_nulls(df: DataFrame, column_defaults: dict) -> DataFrame:
    """Trata valores nulos com valores padrão."""
    for col_name, default in column_defaults.items():
        df = df.withColumn(col_name, coalesce(col(col_name), lit(default)))
    return df


def standardize_strings(df: DataFrame, columns: list) -> DataFrame:
    """Padroniza strings: trim e lower case."""
    for c in columns:
        df = df.withColumn(c, trim(lower(col(c))))
    return df


# ─── TRANSFORMAÇÕES ESPECÍFICAS ──────────────────────────────────────────────

def transform_paciente(spark) -> DataFrame:
    logger.info("Transformando: paciente")
    df = spark.read.format("delta").load(f"{BRONZE_DIR}/paciente")

    df = remove_duplicates(df, "id_paciente")
    df = treat_nulls(df, {"nome": "NAO INFORMADO", "cpf": "000.000.000-00", "email": "sememail@email.com"})
    df = df.withColumn("faixa_etaria",
                       when(col("data_nascimento").isNotNull(),
                            when(datediff(current_timestamp(), col("data_nascimento")) / 365.25 < 18, "0-17")
                            .when(datediff(current_timestamp(), col("data_nascimento")) / 365.25 < 30, "18-29")
                            .when(datediff(current_timestamp(), col("data_nascimento")) / 365.25 < 45, "30-44")
                            .when(datediff(current_timestamp(), col("data_nascimento")) / 365.25 < 60, "45-59")
                            .otherwise("60+"))
                       .otherwise("INDEFINIDA"))

    logger.info(f"  Registros após transformação: {df.count()}")
    return df


def transform_medico(spark) -> DataFrame:
    logger.info("Transformando: medico")
    df = spark.read.format("delta").load(f"{BRONZE_DIR}/medico")
    df = remove_duplicates(df, "id_medico")
    df = treat_nulls(df, {"nome": "NAO INFORMADO", "email": "sememail@vitalis-saude.com"})
    df = df.withColumn("hash_medico", md5(concat_ws("|", col("id_medico"), col("crm"))))
    logger.info(f"  Registros após transformação: {df.count()}")
    return df


def transform_atendimento(spark) -> DataFrame:
    logger.info("Transformando: atendimento")
    df = spark.read.format("delta").load(f"{BRONZE_DIR}/atendimento")

    df = remove_duplicates(df, "id_atendimento")
    df = df.filter(col("id_paciente").isNotNull())
    df = df.withColumn("ano", col("data_atendimento").cast("year"))
    df = df.withColumn("mes", col("data_atendimento").cast("month"))
    df = df.withColumn("lucro", col("receita") - col("custo"))
    df = df.withColumn("margem_percentual",
                       when(col("receita") > 0,
                            (col("lucro") / col("receita") * 100)).otherwise(lit(0)))
    df = df.withColumn("tipo_atendimento_padrao",
                       when(col("tipo_atendimento").isin("consulta", "exame", "procedimento", "urgencia"),
                            col("tipo_atendimento")).otherwise("OUTROS"))

    df = df.withColumn("satisfacao_categorizada",
                       when(col("satisfacao_paciente") >= 80, "Alta")
                       .when(col("satisfacao_paciente") >= 50, "Media")
                       .otherwise("Baixa"))

    logger.info(f"  Registros após transformação: {df.count()}")
    return df


def transform_internacao(spark) -> DataFrame:
    logger.info("Transformando: internacao")
    df = spark.read.format("delta").load(f"{BRONZE_DIR}/internacao")

    df = remove_duplicates(df, "id_internacao")
    df = treat_nulls(df, {"motivo_internacao": "NAO INFORMADO", "diagnostico_principal": "NAO INFORMADO"})
    df = df.withColumn("dias_internacao",
                       when(col("data_saida").isNotNull() & col("data_entrada").isNotNull(),
                            datediff(col("data_saida"), col("data_entrada"))).otherwise(lit(0)))
    df = df.withColumn("ano", col("data_entrada").cast("year"))
    df = df.withColumn("mes", col("data_entrada").cast("month"))

    logger.info(f"  Registros após transformação: {df.count()}")
    return df


def transform_convenio(spark) -> DataFrame:
    logger.info("Transformando: convenio")
    df = spark.read.format("delta").load(f"{BRONZE_DIR}/convenio")
    df = remove_duplicates(df, "id_convenio")
    df = df.withColumn("tipo_padrao", trim(lower(col("tipo"))))
    logger.info(f"  Registros após transformação: {df.count()}")
    return df


def transform_especialidade(spark) -> DataFrame:
    logger.info("Transformando: especialidade")
    df = spark.read.format("delta").load(f"{BRONZE_DIR}/especialidade")
    df = remove_duplicates(df, "id_especialidade")
    logger.info(f"  Registros após transformação: {df.count()}")
    return df


def transform_endereco(spark) -> DataFrame:
    logger.info("Transformando: endereco")
    df = spark.read.format("delta").load(f"{BRONZE_DIR}/endereco")
    df = remove_duplicates(df, "id_endereco")
    df = standardize_strings(df, ["logradouro", "bairro", "cidade", "estado"])
    df = df.withColumn("regiao",
                       when(col("estado").isin("SP", "RJ", "MG", "ES"), "Sudeste")
                       .when(col("estado").isin("PR", "SC", "RS"), "Sul")
                       .when(col("estado").isin("BA", "SE", "AL", "PE", "PB", "RN", "CE", "PI", "MA"), "Nordeste")
                       .when(col("estado").isin("MT", "MS", "GO", "DF"), "Centro-Oeste")
                       .otherwise("Norte"))
    logger.info(f"  Registros após transformação: {df.count()}")
    return df


# ─── QUALITY CHECKS ───────────────────────────────────────────────────────────

def run_quality_checks(spark, dfs: dict):
    """Executa verificações de qualidade nas tabelas Silver."""
    qc = QualityChecker(spark)

    for table_name, df in dfs.items():
        qc.check_not_null(df, "id_paciente" if table_name in ["paciente", "atendimento"] else "id_medico",
                          table_name)

    report = qc.generate_report()
    report.show(truncate=False)

    summary = qc.summary()
    logger.info(f"Quality Checks: {summary}")
    return summary


# ─── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    spark = build_spark_session("TransformacaoSilver")
    logger.info("=" * 60)
    logger.info("PIPELINE SILVER - TRANSFORMAÇÃO E LIMPEZA")
    logger.info("=" * 60)

    transforms = {
        "paciente": transform_paciente(spark),
        "medico": transform_medico(spark),
        "atendimento": transform_atendimento(spark),
        "internacao": transform_internacao(spark),
        "convenio": transform_convenio(spark),
        "especialidade": transform_especialidade(spark),
        "endereco": transform_endereco(spark),
    }

    # Escrever na camada Silver
    for table_name, df in transforms.items():
        silver_path = f"{SILVER_DIR}/{table_name}"
        logger.info(f"Escrevendo Silver: {table_name} ({df.count()} registros)")

        (df.write.format("delta")
         .mode("overwrite")
         .option("mergeSchema", "true")
         .partitionBy(["ano", "mes"] if "ano" in df.columns else [])
         .save(silver_path))

    # Quality Checks
    run_quality_checks(spark, transforms)

    spark.stop()
    logger.info("Pipeline Silver concluída com sucesso!")


if __name__ == "__main__":
    main()
