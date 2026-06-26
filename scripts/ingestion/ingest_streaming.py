# =============================================================================
# Ingestão de Streaming (Kafka) para a camada Bronze
# =============================================================================
# Consome tópicos do Kafka e escreve em tempo real na camada Bronze (Delta).
# Simula monitoramento de pacientes em tempo real.
# =============================================================================

import logging
from pathlib import Path
from pyspark.sql import DataFrame
from pyspark.sql.functions import col, from_json, current_timestamp, lit
from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, DoubleType, TimestampType
)

from utils.spark_session import build_spark_session

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent.parent.parent
BRONZE_DIR = str(BASE_DIR / "data" / "bronze")

KAFKA_BROKER = "localhost:9092"
KAFKA_TOPIC = "vitalis.atendimentos.realtime"

# ─── SCHEMA DO STREAMING ──────────────────────────────────────────────────────
STREAM_SCHEMA = StructType([
    StructField("id_paciente", IntegerType(), True),
    StructField("id_leito", IntegerType(), True),
    StructField("frequencia_cardiaca", IntegerType(), True),
    StructField("pressao_sistolica", IntegerType(), True),
    StructField("pressao_diastolica", IntegerType(), True),
    StructField("temperatura", DoubleType(), True),
    StructField("saturacao_oxigenio", IntegerType(), True),
    StructField("timestamp_leitura", TimestampType(), True),
    StructField("alerta", StringType(), True),
])


def ingest_streaming(spark):
    """Configura streaming de Kafka para Bronze."""
    logger.info(f"Configurando streaming: {KAFKA_BROKER}/{KAFKA_TOPIC}")

    df_stream = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BROKER)
        .option("subscribe", KAFKA_TOPIC)
        .option("startingOffsets", "latest")
        .option("failOnDataLoss", "false")
        .load()
    )

    # Parse JSON do payload
    df_parsed = df_stream.select(
        from_json(col("value").cast("string"), STREAM_SCHEMA).alias("data")
    ).select("data.*")

    # Adicionar metadados
    df_enriched = df_parsed.withColumn("ingested_at", current_timestamp())
    df_enriched = df_enriched.withColumn("source", lit("kafka"))

    # Escrever na Bronze (checkpoint para recovery)
    query = (
        df_enriched.writeStream
        .format("delta")
        .option("checkpointLocation", f"{BRONZE_DIR}/streaming_monitoramento/_checkpoints")
        .option("mergeSchema", "true")
        .outputMode("append")
        .trigger(processingTime="30 seconds")
        .start(f"{BRONZE_DIR}/streaming_monitoramento")
    )

    logger.info("Streaming iniciado. Aguardando dados do Kafka...")
    query.awaitTermination()


def simulate_streaming_data():
    """Simula dados de monitoramento para testes (caso não haja Kafka real)."""
    import random
    import json
    from datetime import datetime
    from kafka import KafkaProducer
    import time

    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BROKER,
            value_serializer=lambda v: json.dumps(v).encode("utf-8")
        )
        logger.info("Simulando dados de streaming...")

        pacientes = list(range(1, 51))
        while True:
            data = {
                "id_paciente": random.choice(pacientes),
                "id_leito": random.randint(101, 300),
                "frequencia_cardiaca": random.randint(60, 100),
                "pressao_sistolica": random.randint(100, 180),
                "pressao_diastolica": random.randint(60, 120),
                "temperatura": round(random.uniform(35.5, 39.5), 1),
                "saturacao_oxigenio": random.randint(88, 100),
                "timestamp_leitura": datetime.now().isoformat(),
                "alerta": random.choice(["normal", "normal", "normal", "atencao", "critico"]),
            }
            producer.send(KAFKA_TOPIC, value=data)
            time.sleep(2)

    except Exception as e:
        logger.warning(f"Simulador Kafka não disponível: {e}")
        logger.warning("Execute o docker-compose para iniciar o Kafka.")


def main():
    spark = build_spark_session("IngestaoStreaming")

    try:
        ingest_streaming(spark)
    except Exception as e:
        logger.error(f"Erro no streaming: {e}")
        logger.info("Iniciando modo de simulação...")
        simulate_streaming_data()

    spark.stop()


if __name__ == "__main__":
    main()
