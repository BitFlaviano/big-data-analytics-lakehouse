# =============================================================================
# Orchestrador de Ingestão Completa → Camada Bronze
# =============================================================================
# Executa todas as ingestões sequencialmente: CSV, JSON e fontes relacionais.
# =============================================================================

import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def main():
    logger.info("=" * 60)
    logger.info("INICIANDO INGESTÃO COMPLETA → CAMADA BRONZE")
    logger.info("=" * 60)

    # 1. CSV
    logger.info("[1/3] Ingerindo dados CSV...")
    from scripts.ingestion.ingest_csv import main as ingest_csv
    ingest_csv()

    # 2. JSON
    logger.info("[2/3] Ingerindo dados JSON...")
    from scripts.ingestion.ingest_json import main as ingest_json
    ingest_json()

    # 3. Banco Relacional
    logger.info("[3/3] Ingerindo dados relacionais...")
    from scripts.ingestion.ingest_relational import main as ingest_relational
    ingest_relational()

    logger.info("=" * 60)
    logger.info("INGESTÃO COMPLETA FINALIZADA COM SUCESSO!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
