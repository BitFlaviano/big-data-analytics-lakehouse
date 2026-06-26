# Big Data Analytics Lakehouse

[![PySpark](https://img.shields.io/badge/PySpark-3.5-E25A1C)](https://spark.apache.org/)
[![Delta Lake](https://img.shields.io/badge/Delta_Lake-3.2-004D40)](https://delta.io/)
[![Docker](https://img.shields.io/badge/Docker-24-2496ED)](https://docker.com/)
[![Airflow](https://img.shields.io/badge/Airflow-2.9-017CEE)](https://airflow.apache.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1)](https://postgresql.org/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB)](https://python.org/)

## Visão Geral

**Projeto moderno, modular e didático de Big Data e Analytics** baseado na arquitetura **Medallion (Data Lakehouse)** utilizando **PySpark, Delta Lake, Airflow, Docker e PostgreSQL**.

> **Totalmente parametrizável**: altere o arquivo `config/domain_config.yaml` para adaptar a qualquer domínio de negócio (Saúde, Educação, Varejo, E-commerce, RH, Financeiro, Logística, Agro, Governo, Telecom, Indústria, etc.).

### Arquitetura em Camadas (Medallion)

```
FONTES → INGESTÃO → BRONZE → SILVER → GOLD → DASHBOARD
                      │         │        │
                  Dados Brutos  Dados    Dados
                  (cópia fiel)  Tratados  Analíticos
```

## Tecnologias

| Tecnologia | Versão | Função |
|-----------|--------|--------|
| Python | 3.12+ | Linguagem principal |
| PySpark | 3.5+ | Processamento distribuído |
| Apache Spark | 3.5+ | Engine de processamento |
| Delta Lake | 3.2+ | Formato de armazenamento com versionamento |
| Parquet | - | Formato colunar de alta compressão |
| Apache Airflow | 2.9+ | Orquestração de pipelines |
| PostgreSQL | 16+ | Banco relacional (origem e staging) |
| Docker | 24+ | Containerização |
| Power BI | - | Visualização e dashboards |
| Git/GitHub | - | Versionamento |

## Estrutura do Projeto

```
.
├── config/                    # Configuração do domínio (parametrizável)
│   └── domain_config.yaml     # ← ALTERE AQUI para mudar o domínio
├── data/
│   ├── raw/                   # Dados brutos originais (CSV, JSON, Excel)
│   ├── bronze/                # Dados brutos em Delta Lake
│   ├── silver/                # Dados limpos e padronizados
│   └── gold/                  # Modelo dimensional (estrela)
├── scripts/
│   ├── ingestion/             # Scripts de ingestão de dados
│   ├── bronze/                # Pipeline da camada Bronze
│   ├── silver/                # Pipeline da camada Silver
│   ├── gold/                  # Pipeline da camada Gold
│   ├── quality/               # Quality checks e validações
│   └── utils/                 # Utilitários (schemas, conexões, logs)
├── sql/
│   ├── ddl/                   # CREATE TABLE e ALTER TABLE
│   ├── dml/                   # INSERT, UPDATE, DELETE, MERGE
│   ├── analytics/             # Consultas analíticas (Window Functions, CTEs)
│   └── views/                 # Views analíticas
├── notebooks/                 # Jupyter Notebooks exploratórios
├── dashboards/                # Arquivos .pbix e templates Power BI
├── airflow/
│   └── dags/                  # DAGs do Airflow
├── docker/                    # Dockerfile e docker-compose
├── tests/                     # Testes unitários e de integração
├── docs/                      # Documentação completa
│   ├── arquitetura.md
│   ├── dicionario_dados.md
│   ├── regras_negocio.md
│   ├── governanca.md
│   ├── boas_praticas.md
│   └── escalabilidade.md
└── samples/                   # Dados de amostra
```

## Como Usar

### 1. Configurar o Domínio

Edite `config/domain_config.yaml` e altere as entidades para o seu segmento.

### 2. Subir o Ambiente com Docker

```bash
cd docker
docker-compose up -d
```

### 3. Executar Pipeline Completo

```bash
# Ingestão → Bronze
python scripts/ingestion/ingest_all.py

# Bronze → Silver
python scripts/silver/silver_transform.py

# Silver → Gold
python scripts/gold/gold_dimensional.py

# Quality Checks
python scripts/quality/run_quality_checks.py
```

### 4. Orquestrar com Airflow

Acesse `http://localhost:8080` e ative a DAG `pipeline_completo`.

### 5. Visualizar no Power BI

Abra `dashboards/dashboard_saude.pbix` e conecte ao banco Gold.

## Licença

MIT License - Uso acadêmico e corporativo livre.
