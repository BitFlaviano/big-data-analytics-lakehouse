# =============================================================================
# Ingestão de API REST para a camada Bronze
# =============================================================================
# Exemplo de consumo de API REST simulando prontuário eletrônico.
# =============================================================================

import requests
import json
import logging
from pathlib import Path
from datetime import datetime
from utils.spark_session import build_spark_session

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent.parent.parent
BRONZE_DIR = str(BASE_DIR / "data" / "bronze")

API_BASE = "https://api.vitalis-saude.com/v1"
API_TIMEOUT = 30  # segundos


def fetch_patients(page: int = 1, limit: int = 100) -> dict:
    """Busca pacientes da API REST."""
    url = f"{API_BASE}/pacientes"
    params = {"page": page, "limit": limit}
    try:
        resp = requests.get(url, params=params, timeout=API_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Erro na chamada API: {e}")
        raise


def fetch_appointments(date_from: str = None, date_to: str = None) -> dict:
    """Busca atendimentos da API com filtro de data."""
    url = f"{API_BASE}/atendimentos"
    params = {}
    if date_from:
        params["data_inicio"] = date_from
    if date_to:
        params["data_fim"] = date_to
    try:
        resp = requests.get(url, params=params, timeout=API_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Erro na chamada API: {e}")
        raise


def save_to_bronze(data: list, table_name: str, spark):
    """Salva dados da API na camada Bronze em Delta."""
    if not data:
        logger.warning(f"Nenhum dado retornado para {table_name}")
        return

    df = spark.createDataFrame(data)
    delta_path = f"{BRONZE_DIR}/{table_name}_api"

    # Adicionar metadados de origem
    from pyspark.sql.functions import lit, current_timestamp
    df = df.withColumn("source_api", lit(API_BASE))
    df = df.withColumn("ingested_at", current_timestamp())

    df.write.format("delta").mode("append").option("mergeSchema", "true").save(delta_path)
    logger.info(f"API → Bronze: {table_name}_api - {len(data)} registros")


def main():
    spark = build_spark_session("IngestaoAPI")
    logger.info("=" * 60)
    logger.info("INGESTÃO API REST → BRONZE")
    logger.info("=" * 60)

    # Exemplo: buscar pacientes (página 1)
    try:
        patients = fetch_patients(page=1, limit=100)
        save_to_bronze(patients.get("data", []), "paciente", spark)
    except Exception as e:
        logger.error(f"Falha ao buscar pacientes da API: {e}")

    # Exemplo: buscar atendimentos do último mês
    try:
        from datetime import timedelta
        date_to = datetime.now().strftime("%Y-%m-%d")
        date_from = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        appointments = fetch_appointments(date_from, date_to)
        save_to_bronze(appointments.get("data", []), "atendimento", spark)
    except Exception as e:
        logger.error(f"Falha ao buscar atendimentos da API: {e}")

    spark.stop()
    logger.info("Ingestão API concluída!")


if __name__ == "__main__":
    main()
