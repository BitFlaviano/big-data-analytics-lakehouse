# =============================================================================
# Quality Checker - Validações de qualidade de dados
# =============================================================================

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.functions import col, count, when, isnan, isnull, lit, sum as spark_sum
import logging

logger = logging.getLogger(__name__)


class QualityChecker:
    """Executor de regras de qualidade sobre DataFrames."""

    def __init__(self, spark: SparkSession):
        self.spark = spark
        self.results = []

    def check_not_null(self, df: DataFrame, column: str, table: str,
                       severity: str = "error") -> dict:
        """Verifica valores nulos em uma coluna."""
        total = df.count()
        nulls = df.filter(col(column).isNull()).count()
        passed = nulls == 0
        result = {
            "table": table, "column": column, "check": "not_null",
            "total": total, "failures": nulls,
            "passed": passed, "severity": severity
        }
        self.results.append(result)
        if not passed and severity == "error":
            logger.error(f"[{table}] Coluna '{column}' tem {nulls} valores nulos")
        return result

    def check_unique(self, df: DataFrame, column: str, table: str,
                     severity: str = "error") -> dict:
        """Verifica unicidade de valores em uma coluna."""
        total = df.count()
        duplicates = df.groupBy(col(column)).count().filter(col("count") > 1).count()
        passed = duplicates == 0
        result = {
            "table": table, "column": column, "check": "unique",
            "total": total, "failures": duplicates,
            "passed": passed, "severity": severity
        }
        self.results.append(result)
        return result

    def check_range(self, df: DataFrame, column: str, table: str,
                    min_val=None, max_val=None, severity: str = "warn") -> dict:
        """Verifica se valores estão dentro de um intervalo."""
        cond = lit(True)
        if min_val is not None:
            cond = cond & (col(column) >= min_val)
        if max_val is not None:
            cond = cond & (col(column) <= max_val)
        out_of_range = df.filter(~cond).count()
        passed = out_of_range == 0
        result = {
            "table": table, "column": column, "check": "range",
            "total": df.count(), "failures": out_of_range,
            "passed": passed, "severity": severity
        }
        self.results.append(result)
        return result

    def check_date_range(self, df: DataFrame, column: str, table: str,
                         min_date: str = None, max_date: str = None,
                         severity: str = "warn") -> dict:
        """Verifica se datas estão dentro do período esperado."""
        cond = lit(True)
        if min_date:
            cond = cond & (col(column) >= min_date)
        if max_date:
            cond = cond & (col(column) <= max_date)
        invalids = df.filter(~cond).count()
        passed = invalids == 0
        result = {
            "table": table, "column": column, "check": "date_range",
            "total": df.count(), "failures": invalids,
            "passed": passed, "severity": severity
        }
        self.results.append(result)
        return result

    def check_positive(self, df: DataFrame, column: str, table: str,
                       severity: str = "warn") -> dict:
        """Verifica se valores numéricos são positivos."""
        negatives = df.filter(col(column) < 0).count()
        passed = negatives == 0
        result = {
            "table": table, "column": column, "check": "positive",
            "total": df.count(), "failures": negatives,
            "passed": passed, "severity": severity
        }
        self.results.append(result)
        return result

    def generate_report(self) -> DataFrame:
        """Gera relatório consolidado das verificações."""
        from pyspark.sql.types import StructType, StructField, StringType, IntegerType, BooleanType
        schema = StructType([
            StructField("table", StringType(), True),
            StructField("column", StringType(), True),
            StructField("check", StringType(), True),
            StructField("total", IntegerType(), True),
            StructField("failures", IntegerType(), True),
            StructField("passed", BooleanType(), True),
            StructField("severity", StringType(), True),
        ])
        rows = [(r["table"], r["column"], r["check"], r["total"],
                 r["failures"], r["passed"], r["severity"])
                for r in self.results]
        return self.spark.createDataFrame(rows, schema)

    def summary(self) -> dict:
        """Resumo dos resultados."""
        total = len(self.results)
        passed = sum(1 for r in self.results if r["passed"])
        failed = total - passed
        return {"total_checks": total, "passed": passed, "failed": failed}
