# =============================================================================
# Ingestão de Banco Relacional (PostgreSQL) para a camada Bronze
# =============================================================================
# Conecta ao PostgreSQL via JDBC e extrai tabelas para a Bronze em Delta.
# =============================================================================

import logging
from pathlib import Path
from delta.tables import DeltaTable

from utils.spark_session import build_spark_session

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent.parent.parent
BRONZE_DIR = str(BASE_DIR / "data" / "bronze")

JDBC_URL = "jdbc:postgresql://localhost:5432/vitalis_db"
JDBC_PROPERTIES = {
    "user": "vitalis",
    "password": "vitalis123",
    "driver": "org.postgresql.Driver",
    "fetchsize": "10000",
}

TABELAS = [
    "paciente", "medico", "especialidade",
    "atendimento", "internacao", "convenio", "endereco"
]


def ingest_table(spark, table_name: str):
    """Extrai uma tabela do PostgreSQL e salva como Delta na Bronze."""
    delta_path = f"{BRONZE_DIR}/{table_name}"

    logger.info(f"Extraindo tabela relacional: {table_name}")

    df = (
        spark.read.format("jdbc")
        .option("url", JDBC_URL)
        .option("dbtable", table_name)
        .option("user", JDBC_PROPERTIES["user"])
        .option("password", JDBC_PROPERTIES["password"])
        .option("driver", JDBC_PROPERTIES["driver"])
        .option("fetchsize", JDBC_PROPERTIES["fetchsize"])
        .load()
    )

    logger.info(f"Registros extraídos de {table_name}: {df.count()}")

    df.write.format("delta").mode("overwrite").save(delta_path)
    logger.info(f"Tabela {table_name} salva na Bronze")


def main():
    spark = build_spark_session("IngestaoRelacional-Bronze")
    logger.info("=== INGESTÃO RELACIONAL → BRONZE ===")

    for tabela in TABELAS:
        try:
            ingest_table(spark, tabela)
        except Exception as e:
            logger.error(f"Erro ao ingerir tabela {tabela}: {e}")

    spark.stop()
    logger.info("Ingestão relacional concluída!")


if __name__ == "__main__":
    main()
