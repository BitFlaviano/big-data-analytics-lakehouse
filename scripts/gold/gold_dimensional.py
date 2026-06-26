# =============================================================================
# Pipeline Gold - Modelo Dimensional (Star Schema)
# =============================================================================
# Constrói as tabelas dimensão e fato no esquema estrela a partir dos
# dados tratados na camada Silver.
#
# Esquema:
#
#   DimTempo ← FatoAtendimento → DimPaciente
#                       ↓
#                  DimMedico → DimEspecialidade
#                       ↓
#                DimConvenio → DimLocalidade
# =============================================================================

import logging
from pathlib import Path
from pyspark.sql import DataFrame
from pyspark.sql.functions import (
    col, row_number, monotonically_increasing_id, year, month, dayofmonth,
    dayofweek, dayofyear, weekofyear, quarter, when, lit, date_format, to_date,
    concat, lpad
)
from delta.tables import DeltaTable

from utils.spark_session import build_spark_session

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent.parent.parent
SILVER_DIR = str(BASE_DIR / "data" / "silver")
GOLD_DIR = str(BASE_DIR / "data" / "gold")


# ─── DIMENSÕES ────────────────────────────────────────────────────────────────

def build_dim_tempo(spark, start_year=2020, end_year=2025) -> DataFrame:
    """Gera a dimensão calendário completa."""
    logger.info("Construindo DimTempo...")
    rows = []
    for year in range(start_year, end_year + 1):
        for month in range(1, 13):
            for day in range(1, 32):
                try:
                    date_str = f"{year:04d}-{month:02d}-{day:02d}"
                    from datetime import datetime
                    dt = datetime.strptime(date_str, "%Y-%m-%d")
                    rows.append({
                        "id_tempo": int(f"{year}{month:02d}{day:02d}"),
                        "data_completa": date_str,
                        "ano": year,
                        "mes": month,
                        "dia": day,
                        "nome_mes": dt.strftime("%B"),
                        "nome_dia_semana": dt.strftime("%A"),
                        "dia_semana_num": dt.weekday(),
                        "dia_ano": int(dt.strftime("%j")),
                        "semana_ano": int(dt.isocalendar()[1]),
                        "trimestre": (month - 1) // 3 + 1,
                        "ano_mes": f"{year}{month:02d}",
                        "flag_fim_semana": 1 if dt.weekday() >= 5 else 0,
                        "flag_feriado": 0,
                    })
                except ValueError:
                    continue

    df = spark.createDataFrame(rows)
    logger.info(f"  DimTempo gerada: {df.count()} registros")
    return df


def build_dim_paciente(spark) -> DataFrame:
    """Constrói dimensão paciente a partir da Silver."""
    logger.info("Construindo DimPaciente...")
    df = spark.read.format("delta").load(f"{SILVER_DIR}/paciente")
    dim = df.select(
        col("id_paciente").alias("id_paciente"),
        col("nome").alias("nome_paciente"),
        col("cpf"),
        col("data_nascimento"),
        col("sexo"),
        col("faixa_etaria"),
        col("email"),
        col("telefone"),
        col("id_convenio"),
        col("id_endereco"),
    )
    logger.info(f"  DimPaciente: {dim.count()} registros")
    return dim


def build_dim_medico(spark) -> DataFrame:
    """Constrói dimensão médico."""
    logger.info("Construindo DimMedico...")
    df = spark.read.format("delta").load(f"{SILVER_DIR}/medico")
    dim = df.select(
        col("id_medico"),
        col("nome").alias("nome_medico"),
        col("crm"),
        col("id_especialidade"),
        col("email").alias("email_medico"),
    )
    logger.info(f"  DimMedico: {dim.count()} registros")
    return dim


def build_dim_especialidade(spark) -> DataFrame:
    """Constrói dimensão especialidade."""
    logger.info("Construindo DimEspecialidade...")
    df = spark.read.format("delta").load(f"{SILVER_DIR}/especialidade")
    dim = df.select(
        col("id_especialidade"),
        col("nome_especialidade"),
        col("area"),
    )
    logger.info(f"  DimEspecialidade: {dim.count()} registros")
    return dim


def build_dim_convenio(spark) -> DataFrame:
    """Constrói dimensão convênio/plano de saúde."""
    logger.info("Construindo DimConvenio...")
    df = spark.read.format("delta").load(f"{SILVER_DIR}/convenio")
    dim = df.select(
        col("id_convenio"),
        col("nome_convenio"),
        col("tipo_padrao").alias("tipo_convenio"),
        col("desconto_percentual"),
    )
    logger.info(f"  DimConvenio: {dim.count()} registros")
    return dim


def build_dim_localidade(spark) -> DataFrame:
    """Constrói dimensão localidade a partir de endereços."""
    logger.info("Construindo DimLocalidade...")
    df = spark.read.format("delta").load(f"{SILVER_DIR}/endereco")
    dim = df.select(
        col("id_endereco").alias("id_localidade"),
        col("cidade").alias("nome_cidade"),
        col("estado").alias("sigla_estado"),
        col("regiao"),
        col("bairro"),
    ).dropDuplicates(["id_localidade"])
    logger.info(f"  DimLocalidade: {dim.count()} registros")
    return dim


def build_dim_cid(spark) -> DataFrame:
    """Constrói dimensão CID (Classificação Internacional de Doenças)."""
    logger.info("Construindo DimCID...")
    internacoes = spark.read.format("delta").load(f"{SILVER_DIR}/internacao")
    cids = internacoes.select(
        col("cid_principal").alias("codigo_cid"),
    ).dropDuplicates().filter(col("codigo_cid").isNotNull())

    from pyspark.sql.types import StructType, StructField, StringType
    schema_desc = StructType([
        StructField("codigo_cid", StringType(), True),
        StructField("descricao_cid", StringType(), True),
    ])
    from pyspark.sql.functions import lit
    cid_descricoes = {
        "A00": "Cólera", "A01": "Febre tifoide", "B20": "HIV", "C50": "Neoplasia de mama",
        "E10": "Diabetes tipo 1", "E11": "Diabetes tipo 2", "F32": "Depressão",
        "F41": "Ansiedade", "I10": "Hipertensão", "I21": "IAM", "I50": "ICC",
        "J15": "Pneumonia bacteriana", "J45": "Asma", "K29": "Gastrite",
        "M54": "Lombalgia", "N39": "ITU", "R10": "Dor abdominal",
        "R51": "Cefaleia", "S06": "TCE", "Z00": "Check-up"
    }

    import pandas as pd
    pdf = pd.DataFrame({
        "codigo_cid": list(cid_descricoes.keys()),
        "descricao_cid": list(cid_descricoes.values()),
    })
    descricoes = spark.createDataFrame(pdf)

    dim = cids.join(descricoes, on="codigo_cid", how="left")
    logger.info(f"  DimCID: {dim.count()} registros")
    return dim


# ─── FATOS ────────────────────────────────────────────────────────────────────

def build_fato_atendimento(spark) -> DataFrame:
    """Constrói a tabela FatoAtendimento no esquema estrela."""
    logger.info("Construindo FatoAtendimento...")
    atendimentos = spark.read.format("delta").load(f"{SILVER_DIR}/atendimento")
    internacoes = spark.read.format("delta").load(f"{SILVER_DIR}/internacao")

    fato = atendimentos.select(
        col("id_atendimento"),
        col("id_paciente"),
        col("id_medico"),
        col("id_convenio"),
        col("data_atendimento"),
        col("tipo_atendimento"),
        col("custo").alias("custo_total"),
        col("receita").alias("receita_total"),
        col("lucro"),
        col("margem_percentual"),
        col("duracao_minutos").alias("duracao_total_minutos"),
        col("satisfacao_paciente"),
        col("satisfacao_categorizada"),
        col("ano"),
        col("mes"),
    )

    from pyspark.sql.functions import date_format
    fato = fato.withColumn("id_tempo",
                           date_format(col("data_atendimento"), "yyyyMMdd").cast("int"))

    logger.info(f"  FatoAtendimento: {fato.count()} registros")
    return fato


def build_fato_internacao(spark) -> DataFrame:
    """Constrói a tabela FatoInternacao."""
    logger.info("Construindo FatoInternacao...")
    df = spark.read.format("delta").load(f"{SILVER_DIR}/internacao")

    fato = df.select(
        col("id_internacao"),
        col("id_paciente"),
        col("id_medico_responsavel").alias("id_medico"),
        col("data_entrada"),
        col("data_saida"),
        col("dias_internacao"),
        col("motivo_internacao"),
        col("diagnostico_principal"),
        col("cid_principal"),
        col("id_leito"),
        col("ano"),
        col("mes"),
    )

    fato = fato.withColumn("id_tempo_entrada",
                           date_format(col("data_entrada"), "yyyyMMdd").cast("int"))
    fato = fato.withColumn("id_tempo_saida",
                           date_format(col("data_saida"), "yyyyMMdd").cast("int"))

    logger.info(f"  FatoInternacao: {fato.count()} registros")
    return fato


# ─── MAIN ──────────────────────────────────────────────────────────────────────

def save_gold(df: DataFrame, name: str):
    """Salva tabela na camada Gold."""
    path = f"{GOLD_DIR}/{name}"
    logger.info(f"Salvando Gold: {name}")
    (df.write.format("delta")
     .mode("overwrite")
     .option("mergeSchema", "true")
     .save(path))


def main():
    spark = build_spark_session("ModelagemGold")
    logger.info("=" * 60)
    logger.info("PIPELINE GOLD - MODELO DIMENSIONAL (STAR SCHEMA)")
    logger.info("=" * 60)

    # Criar Dimensões
    dim_tempo = build_dim_tempo(spark)
    dim_paciente = build_dim_paciente(spark)
    dim_medico = build_dim_medico(spark)
    dim_especialidade = build_dim_especialidade(spark)
    dim_convenio = build_dim_convenio(spark)
    dim_localidade = build_dim_localidade(spark)
    dim_cid = build_dim_cid(spark)

    # Salvar dimensões
    save_gold(dim_tempo, "dim_tempo")
    save_gold(dim_paciente, "dim_paciente")
    save_gold(dim_medico, "dim_medico")
    save_gold(dim_especialidade, "dim_especialidade")
    save_gold(dim_convenio, "dim_convenio")
    save_gold(dim_localidade, "dim_localidade")
    save_gold(dim_cid, "dim_cid")

    # Criar Fatos
    fato_atendimento = build_fato_atendimento(spark)
    fato_internacao = build_fato_internacao(spark)

    save_gold(fato_atendimento, "fato_atendimento")
    save_gold(fato_internacao, "fato_internacao")

    logger.info("=" * 60)
    logger.info("MODELO DIMENSIONAL CRIADO COM SUCESSO!")
    logger.info("Dimensões: dim_tempo, dim_paciente, dim_medico, dim_especialidade, dim_convenio, dim_localidade, dim_cid")
    logger.info("Fatos: fato_atendimento, fato_internacao")
    logger.info("=" * 60)

    # Mostrar estatísticas
    for name in ["dim_tempo", "dim_paciente", "dim_medico", "dim_especialidade",
                  "dim_convenio", "dim_localidade", "dim_cid",
                  "fato_atendimento", "fato_internacao"]:
        try:
            cnt = spark.read.format("delta").load(f"{GOLD_DIR}/{name}").count()
            logger.info(f"  {name}: {cnt} registros")
        except:
            pass

    spark.stop()


if __name__ == "__main__":
    main()
