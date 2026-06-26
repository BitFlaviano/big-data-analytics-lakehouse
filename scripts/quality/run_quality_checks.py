# =============================================================================
# Quality Checks - Validação das Camadas Gold
# =============================================================================

import logging
from pathlib import Path
from utils.spark_session import build_spark_session
from utils.quality_checker import QualityChecker

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent.parent.parent
GOLD_DIR = str(BASE_DIR / "data" / "gold")


def main():
    spark = build_spark_session("QualityChecks")
    qc = QualityChecker(spark)

    logger.info("=" * 60)
    logger.info("EXECUTANDO QUALITY CHECKS - CAMADA GOLD")
    logger.info("=" * 60)

    tables = {
        "dim_paciente": "id_paciente",
        "dim_medico": "id_medico",
        "dim_convenio": "id_convenio",
        "dim_tempo": "id_tempo",
        "dim_especialidade": "id_especialidade",
        "dim_localidade": "id_localidade",
        "dim_cid": "codigo_cid",
        "fato_atendimento": "id_atendimento",
        "fato_internacao": "id_internacao",
    }

    for table, pk in tables.items():
        try:
            df = spark.read.format("delta").load(f"{GOLD_DIR}/{table}")
            count = df.count()
            logger.info(f"  {table}: {count} registros")

            # PK not null
            qc.check_not_null(df, pk, table, "error")

            # Unicidade da PK
            qc.check_unique(df, pk, table, "warn")

            # Nulos em colunas críticas
            if table == "fato_atendimento":
                qc.check_not_null(df, "id_paciente", table, "error")
                qc.check_not_null(df, "id_medico", table, "error")
                qc.check_range(df, "satisfacao_paciente", table, 0, 100, "error")
                qc.check_positive(df, "custo_total", table, "warn")

            if table == "fato_internacao":
                qc.check_not_null(df, "id_paciente", table, "error")
                qc.check_positive(df, "dias_internacao", table, "warn")

            if table == "dim_paciente":
                qc.check_not_null(df, "nome_paciente", table, "error")

        except Exception as e:
            logger.error(f"Erro ao verificar {table}: {e}")

    # Relatório
    report = qc.generate_report()
    logger.info("\n=== RELATÓRIO DE QUALIDADE ===")
    report.select("table", "column", "check", "passed", "failures", "severity").show(100, truncate=False)

    summary = qc.summary()
    logger.info(f"Total de checks: {summary['total_checks']}")
    logger.info(f"Passed: {summary['passed']}")
    logger.info(f"Failed: {summary['failed']}")

    if summary['failed'] > 0:
        logger.warning("ALGUNS CHECKS DE QUALIDADE FALHARAM!")
    else:
        logger.info("TODOS OS CHECKS DE QUALIDADE PASSARAM!")

    spark.stop()


if __name__ == "__main__":
    main()
