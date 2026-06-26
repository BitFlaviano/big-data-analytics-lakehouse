# Escalabilidade

## Estratégia de Crescimento

O projeto foi projetado para escalar desde um ambiente local (laptop) até clusters distribuídos em cloud, sem alterações significativas na arquitetura.

## Dimensões de Escala

| Dimensão | Cenário Local | Cenário Cloud |
|----------|---------------|---------------|
| Volume | GB | TB - PB |
| Velocidade | Batch diário | Streaming contínuo |
| Variedade | 4 formatos | 10+ formatos |
| Usuários | 1-5 | 100-1000+ |
| Concorrência | 1-2 consultas | 100+ consultas |

## Cloud Providers

### AWS

| Serviço | Função neste Projeto |
|---------|---------------------|
| S3 | Data Lake (substitui `data/`) |
| EMR | Apache Spark gerenciado |
| Glue | Catálogo de dados e ETL serverless |
| MWAA | Airflow gerenciado |
| Redshift | Data Warehouse (alternativa à Gold em PostgreSQL) |
| Athena | Consultas SQL diretas no Data Lake |
| QuickSight | Dashboards (alternativa ao Power BI) |
| Kinesis | Streaming (substitui Kafka) |
| Lake Formation | Governança e controle de acesso |

### Azure

| Serviço | Função neste Projeto |
|---------|---------------------|
| ADLS Gen2 | Data Lake (substitui `data/`) |
| Azure Databricks | Spark + Delta Lake gerenciado |
| Azure Data Factory | Orquestração (alternativa Airflow) |
| Synapse Analytics | Data Warehouse + Analytics |
| Power BI | Dashboards e relatórios |
| Event Hubs | Streaming (substitui Kafka) |
| Purview | Catálogo de dados e lineage |

### Google Cloud

| Serviço | Função neste Projeto |
|---------|---------------------|
| GCS | Data Lake (substitui `data/`) |
| Dataproc | Spark gerenciado |
| BigQuery | Data Warehouse serverless (Gold) |
| Dataflow | Processamento stream/batch |
| Composer | Airflow gerenciado |
| Looker | Dashboards (alternativa Power BI) |
| Pub/Sub | Streaming |

## Databricks (Plataforma Unificada)

```python
# Configuração para Databricks - mínimas mudanças
spark.conf.set("spark.databricks.delta.autoCompact.enabled", "true")
spark.conf.set("spark.databricks.delta.optimizeWrite.enabled", "true")
spark.conf.set("spark.sql.adaptive.enabled", "true")

# Delta Live Tables (DLT) para ETL declarativo
CREATE OR REPLACE STREAMING LIVE TABLE silver_paciente
AS SELECT * FROM STREAM(LIVE.bronze_paciente);
```

## Snowflake

O Snowflake pode ser usado como camada Gold alternativa:

```sql
-- Criar tabelas no Snowflake a partir do Data Lake
CREATE OR REPLACE TABLE gold.fato_atendimento
USING DELTA
LOCATION 's3://data-lake/gold/fato_atendimento/';
```

## Microsoft Fabric

```python
# Fabric OneLake + Spark
df = spark.read.format("delta").load("Tables/bronze/paciente")
df.write.format("delta").mode("overwrite").save("Tables/silver/paciente")
```

## Otimizações para Grande Escala

### Particionamento Dinâmico
```python
df.write.partitionBy("ano", "mes", "tipo_atendimento").format("delta").save(path)
```

### Z-Ordering (Delta Lake)
```python
from delta.tables import DeltaTable
dt = DeltaTable.forPath(spark, "/data/gold/fato_atendimento")
dt.optimize().executeZOrderBy("id_paciente", "id_medico")
```

### Vacuum (limpeza de versões antigas)
```python
dt.vacuum(retentionHours=168)  # 7 dias
```

### Auto-compactação
```python
spark.conf.set("spark.databricks.delta.autoCompact.enabled", "true")
spark.conf.set("spark.databricks.delta.optimizeWrite.enabled", "true")
```

### Particionamento Dinâmico no Spark
```python
spark.conf.set("spark.sql.sources.partitionOverwriteMode", "dynamic")
```

## Arquitetura Cloud de Referência (AWS)

```
┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐
│Kinesis  │   │  S3     │   │  S3     │   │  S3     │
│Streaming│   │Raw Data │   │ Bronze  │   │ Silver  │
└────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘
     │             │             │             │
     ▼             ▼             ▼             ▼
┌──────────────────────────────────────────────────────┐
│                 AWS Glue / EMR (Spark)                │
│  Ingestão → Bronze → Silver → Gold                   │
└──────────────────────────────────────────────────────┘
     │             │             │             │
     ▼             ▼             ▼             ▼
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐
│   Glue   │ │   Glue   │ │   Glue   │ │ Redshift /   │
│ Catalog  │ │ Crawler  │ │  Jobs    │ │ Athena       │
└──────────┘ └──────────┘ └──────────┘ └──────┬───────┘
                                               │
                                               ▼
                                        ┌──────────┐
                                        │QuickSight│
                                        │Dashboard │
                                        └──────────┘
```
