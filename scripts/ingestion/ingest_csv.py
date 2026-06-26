# =============================================================================
# Ingestão de CSV para a camada Bronze (Delta Lake)
# =============================================================================
# Lê arquivos CSV do diretório data/raw/csv/ e escreve em formato Delta
# na camada Bronze, preservando os dados originais (cópia fiel).
# =============================================================================

import logging
from pathlib import Path
from pyspark.sql import DataFrame
from delta.tables import DeltaTable

from utils.spark_session import build_spark_session
from utils.schema_definitions import SCHEMAS

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent.parent.parent
RAW_CSV = str(BASE_DIR / "data" / "raw" / "csv")
BRONZE_DIR = str(BASE_DIR / "data" / "bronze")


def ingest_csv_to_bronze(spark, table_name: str, schema, csv_file: str):
    """Lê um CSV e escreve como Delta na Bronze."""
    csv_path = f"{RAW_CSV}/{csv_file}"
    delta_path = f"{BRONZE_DIR}/{table_name}"

    logger.info(f"Ingerindo {csv_path} → {delta_path}")

    df = (
        spark.read.format("csv")
        .option("header", "true")
        .option("delimiter", ","")
        .option("encoding", "UTF-8")
        .option("inferSchema", "false")
        .schema(schema)
        .load(csv_path)
    )

    record_count = df.count()
    logger.info(f"Registros lidos: {record_count}")

    if DeltaTable.isDeltaTable(spark, delta_path):
        df.write.format("delta").mode("append").option("mergeSchema", "true").save(delta_path)
        logger.info(f"Dados appended à tabela Delta existente: {table_name}")
    else:
        df.write.format("delta").mode("overwrite").save(delta_path)
        logger.info(f"Tabela Delta criada: {table_name}")

    return record_count


def main():
    spark = build_spark_session("IngestaoCSV-Bronze")
    logger.info("=== INGESTÃO CSV → BRONZE ===")

    arquivos = [
        ("paciente", "pacientes.csv"),
        ("medico", "medicos.csv"),
        ("especialidade", "especialidades.csv"),
        ("convenio", "convenios.csv"),
        ("internacao", "internacoes.csv"),
        ("endereco", "enderecos.csv"),
    ]

    total = 0
    for table_name, csv_file in arquivos:
        schema = SCHEMAS.get(table_name)
        if not schema:
            logger.warning(f"Schema não encontrado para {table_name}")
            continue
        count = ingest_csv_to_bronze(spark, table_name, schema, csv_file)
        total += count

    logger.info(f"Ingestão concluída! Total de registros: {total}")
    spark.stop()


if __name__ == "__main__":
    main()
