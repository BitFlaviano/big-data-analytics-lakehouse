# =============================================================================
# Testes Unitários - Quality Checker
# =============================================================================
# Testa as funcionalidades do QualityChecker com dados mockados.
# =============================================================================

import pytest
from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip
from scripts.utils.quality_checker import QualityChecker


@pytest.fixture(scope="session")
def spark():
    """Cria SparkSession para testes."""
    builder = (
        SparkSession.builder.appName("Test-QualityChecker")
        .master("local[2]")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    )
    spark = configure_spark_with_delta_pip(builder).getOrCreate()
    yield spark
    spark.stop()


@pytest.fixture
def sample_df(spark):
    """DataFrame de exemplo para testes."""
    data = [
        (1, "João", "123.456.789-00", 30),
        (2, "Maria", "987.654.321-00", 25),
        (3, None, "111.222.333-44", None),
        (4, "Ana", "123.456.789-00", -5),  # duplicata de CPF e valor negativo
    ]
    return spark.createDataFrame(data, ["id", "nome", "cpf", "idade"])


def test_check_not_null_pass(spark, sample_df):
    """Verifica se a detecção de nulos funciona."""
    qc = QualityChecker(spark)
    result = qc.check_not_null(sample_df, "cpf", "teste")
    assert result["passed"] is True
    assert result["failures"] == 0


def test_check_not_null_fail(spark, sample_df):
    """Verifica detecção de coluna com nulos."""
    qc = QualityChecker(spark)
    result = qc.check_not_null(sample_df, "nome", "teste")
    assert result["passed"] is False
    assert result["failures"] == 1


def test_check_unique_pass(spark, sample_df):
    """Verifica detecção de unicidade (id é única)."""
    qc = QualityChecker(spark)
    result = qc.check_unique(sample_df, "id", "teste")
    assert result["passed"] is True


def test_check_unique_fail(spark, sample_df):
    """Verifica detecção de duplicatas (cpf tem duplicata)."""
    qc = QualityChecker(spark)
    result = qc.check_unique(sample_df, "cpf", "teste")
    assert result["passed"] is False
    assert result["failures"] >= 1


def test_check_positive_pass(spark, sample_df):
    """Verifica detecção de valores positivos (idade com -5 deve falhar)."""
    qc = QualityChecker(spark)
    result = qc.check_positive(sample_df, "idade", "teste")
    assert result["passed"] is False
    assert result["failures"] == 1


def test_check_range(spark, sample_df):
    """Verifica validação de range."""
    qc = QualityChecker(spark)
    result = qc.check_range(sample_df, "idade", "teste", min_val=0, max_val=120)
    assert result["passed"] is False


def test_summary(spark, sample_df):
    """Verifica o resumo do quality checker."""
    qc = QualityChecker(spark)
    qc.check_not_null(sample_df, "cpf", "teste")
    qc.check_not_null(sample_df, "nome", "teste")
    qc.check_unique(sample_df, "cpf", "teste")

    summary = qc.summary()
    assert summary["total_checks"] == 3
    assert summary["passed"] >= 0
    assert summary["failed"] >= 0
    assert summary["passed"] + summary["failed"] == summary["total_checks"]
