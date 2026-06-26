# =============================================================================
# Spark Session Builder - Utilitário compartilhado
# =============================================================================

from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip
import logging

logger = logging.getLogger(__name__)


def build_spark_session(app_name: str = "BigDataAnalyticsLakehouse") -> SparkSession:
    """Cria e retorna uma SparkSession configurada com Delta Lake."""
    builder = (
        SparkSession.builder.appName(app_name)
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.databricks.delta.retentionDurationCheck.enabled", "false")
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.adaptive.coalescePartitions.enabled", "true")
        .config("spark.databricks.delta.autoCompact.enabled", "true")
        .config("spark.databricks.delta.optimizeWrite.enabled", "true")
        .config("spark.sql.parquet.compression.codec", "snappy")
    )
    spark = configure_spark_with_delta_pip(builder).getOrCreate()
    logger.info(f"SparkSession criada: {app_name}")
    return spark
