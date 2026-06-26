# =============================================================================
# DAG Airflow - Pipeline Completo: Bronze → Silver → Gold
# =============================================================================
# Orquestra todo o pipeline de dados com execução diária.
# Inclui: ingestão, transformação, modelagem dimensional e quality checks.
# =============================================================================

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.dummy import DummyOperator
from airflow.operators.email import EmailOperator
from airflow.utils.dates import days_ago
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

# ─── CONFIGURAÇÃO PADRÃO ──────────────────────────────────────────────────────
default_args = {
    "owner": "engenharia_dados",
    "depends_on_past": False,
    "email_on_failure": True,
    "email_on_retry": False,
    "email": ["admin@vitalis-saude.com"],
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "execution_timeout": timedelta(hours=4),
}

# ─── FUNÇÕES DE EXECUÇÃO ──────────────────────────────────────────────────────
def run_ingestion(**context):
    """Executa ingestão de todas as fontes para a camada Bronze."""
    from scripts.ingestion.ingest_all import main as ingest
    ingest()
    logger.info("Ingestão concluída")


def run_silver(**context):
    """Executa transformação Silver."""
    from scripts.silver.silver_transform import main as silver
    silver()
    logger.info("Transformação Silver concluída")


def run_gold(**context):
    """Executa modelagem dimensional Gold."""
    from scripts.gold.gold_dimensional import main as gold
    gold()
    logger.info("Modelagem Gold concluída")


def run_quality_checks(**context):
    """Executa verificações de qualidade nos dados Gold."""
    from scripts.quality.run_quality_checks import main as quality
    quality()
    logger.info("Quality checks concluídos")


def check_data_freshness(**context):
    """Verifica se os dados estão atualizados."""
    import os
    from datetime import datetime
    gold_path = "/opt/data/gold/fato_atendimento"
    if os.path.exists(gold_path):
        mtime = os.path.getmtime(gold_path)
        dt = datetime.fromtimestamp(mtime)
        hours_ago = (datetime.now() - dt).total_seconds() / 3600
        if hours_ago > 48:
            raise Exception(f"Dados Gold desatualizados! Última atualização: {dt}")
    logger.info("Freshness check OK")


# ─── DAG ──────────────────────────────────────────────────────────────────────
with DAG(
    dag_id="pipeline_completo",
    default_args=default_args,
    description="Pipeline completo: Ingestão → Bronze → Silver → Gold → Quality",
    schedule_interval="0 6 * * *",  # 06:00 todos os dias
    start_date=days_ago(1),
    catchup=False,
    tags=["lakehouse", "medallion", "saude"],
    doc_md="""
    # Pipeline Completo - Big Data Analytics Lakehouse

    Pipeline de dados completo que executa:
    1. **Ingestão**: Carrega dados de CSV, JSON, API e banco relacional para Bronze
    2. **Silver**: Limpa, padroniza e enriquece os dados
    3. **Gold**: Constrói modelo dimensional (Star Schema)
    4. **Quality**: Executa verificações de qualidade
    5. **Freshness**: Valida atualização dos dados

    ## Fluxo
    ```
    Ingestão → Bronze → Silver → Gold → Quality → Fim
    ```
    """,
) as dag:

    # Tasks
    start = DummyOperator(task_id="inicio", dag=dag)

    ingestao = PythonOperator(
        task_id="ingestao_bronze",
        python_callable=run_ingestion,
        provide_context=True,
        dag=dag,
    )

    silver = PythonOperator(
        task_id="transformacao_silver",
        python_callable=run_silver,
        provide_context=True,
        dag=dag,
    )

    gold = PythonOperator(
        task_id="modelagem_gold",
        python_callable=run_gold,
        provide_context=True,
        dag=dag,
    )

    quality = PythonOperator(
        task_id="quality_checks",
        python_callable=run_quality_checks,
        provide_context=True,
        dag=dag,
    )

    freshness = PythonOperator(
        task_id="verificar_freshness",
        python_callable=check_data_freshness,
        provide_context=True,
        dag=dag,
    )

    # Notificação opcional
    notify = EmailOperator(
        task_id="notificar_sucesso",
        to=["admin@vitalis-saude.com"],
        subject="Pipeline Big Data executado com sucesso!",
        html_content="<h3>Pipeline Completo Executado com Sucesso!</h3>"
                     "<p>Camadas Bronze, Silver e Gold atualizadas.</p>"
                     "<p>Data: {{ execution_date }}</p>",
        dag=dag,
    )

    end = DummyOperator(task_id="fim", dag=dag)

    # ─── Dependências ────────────────────────────────────────────────
    start >> ingestao >> silver >> gold >> quality >> freshness >> notify >> end
