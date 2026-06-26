# =============================================================================
# Ingestão de JSON para a camada Bronze (Delta Lake)
# =============================================================================
# Lê arquivos JSON (inclusive aninhados) e escreve em formato Delta na Bronze.
# =============================================================================

import logging
from pathlib import Path
from pyspark.sql.functions import col
from delta.tables import DeltaTable

from utils.spark_session import build_spark_session

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent.parent.parent
RAW_JSON = str(BASE_DIR / "data" / "raw" / "json")
BRONZE_DIR = str(BASE_DIR / "data" / "bronze")


def ingest_json_atendimentos(spark):
    """Ingere atendimentos.json para a camada Bronze."""
    json_path = f"{RAW_JSON}/atendimentos.json"
    delta_path = f"{BRONZE_DIR}/atendimento"

    logger.info(f"Ingerindo JSON plano: {json_path} → {delta_path}")

    df = (
        spark.read.format("json")
        .option("multiline", "true")
        .option("mode", "PERMISSIVE")
        .load(json_path)
    )

    df = df.select(
        col("id_atendimento").cast("int"),
        col("id_paciente").cast("int"),
        col("id_medico").cast("int"),
        col("id_convenio").cast("int"),
        col("data_atendimento").cast("timestamp"),
        col("tipo_atendimento").cast("string"),
        col("custo").cast("decimal(10,2)"),
        col("receita").cast("decimal(10,2)"),
        col("duracao_minutos").cast("int"),
        col("satisfacao_paciente").cast("int"),
    )

    df.write.format("delta").mode("overwrite").save(delta_path)
    logger.info(f"Registros ingeridos: {df.count()}")


def ingest_json_nested(spark):
    """Ingere JSON aninhado, explodindo estruturas para a Bronze."""
    json_path = f"{RAW_JSON}/atendimentos_nested.json"
    delta_path = f"{BRONZE_DIR}/atendimento_nested"

    logger.info(f"Ingerindo JSON aninhado: {json_path} → {delta_path}")

    df = (
        spark.read.format("json")
        .option("multiline", "true")
        .option("mode", "PERMISSIVE")
        .load(json_path)
    )

    df.write.format("delta").mode("overwrite").option("mergeSchema", "true").save(delta_path)
    logger.info(f"JSON aninhado salvo (esquema preservado). Total registros: {df.count()}")


def main():
    spark = build_spark_session("IngestaoJSON-Bronze")
    logger.info("=== INGESTÃO JSON → BRONZE ===")

    ingest_json_atendimentos(spark)
    ingest_json_nested(spark)

    spark.stop()
    logger.info("Ingestão JSON concluída!")


if __name__ == "__main__":
    main()
