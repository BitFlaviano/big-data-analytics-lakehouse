# Arquitetura do Projeto

## Visão Geral

Este projeto implementa uma **Arquitetura Medallion (Data Lakehouse)** utilizando **Delta Lake** sobre **Apache Spark**, seguindo as melhores práticas de engenharia de dados para ambientes analíticos modernos.

## Arquitetura Medallion

A arquitetura Medallion organiza os dados em três camadas de qualidade crescente:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        ARQUITETURA MEDALLION                                │
├─────────────┬─────────────────────┬───────────────────┬─────────────────────┤
│   BRONZE    │      SILVER         │       GOLD        │      ANALYTICS      │
│ (Dados      │  (Dados Tratados)   │ (Dados Analíticos)│  (Consumo)          │
│  Brutos)    │                     │                   │                     │
├─────────────┼─────────────────────┼───────────────────┼─────────────────────┤
│ Cópia fiel  │ Limpeza            │ Modelo            │ Dashboards          │
│ dos dados   │ Deduplicação       │ Dimensional       │ Relatórios          │
│ originais   │ Padronização       │ (Star Schema)     │ Machine Learning    │
│ Formato     │ Tratamento nulos   │ Métricas/KPIs     │ Data Science        │
│ original    │ Enriquecimento     │ Agregações        │                     │
│ (CSV/JSON/  │ Quality Checks     │                 │                     │
│  Parquet)   │                     │                   │                     │
└─────────────┴─────────────────────┴───────────────────┴─────────────────────┘
```

### Fluxo de Dados Detalhado

```
FONTES DE DADOS
    │
    ├── CSV (Pacientes, Médicos, Convênios)
    ├── JSON (Atendimentos, Estruturas Aninhadas)
    ├── Excel (Dados Financeiros)
    ├── API REST (Prontuário Eletrônico)
    ├── PostgreSQL (Dados Relacionais)
    └── Kafka (Streaming em Tempo Real)
    │
    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                           INGESTÃO                                           │
│  - Leitura de múltiplos formatos                                             │
│  - Validação de schema                                                       │
│  - Escrita em Delta Lake (modo append)                                       │
│  - Preservação do dado original (cópia fiel)                                 │
└──────────────────────────────────────────────────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│  CAMADA BRONZE  (data/bronze/)                                              │
│  Formato: Delta Lake                                                         │
│  Modo: Append (dados imutáveis)                                              │
│  Particionamento: ano/mes                                                    │
│  - Dados exatamente como recebidos                                           │
│  - Schema evolutivo (mergeSchema)                                            │
│  - Versionamento automático (Delta Lake)                                    │
│  - Ideal para auditoria e reprocessamento                                    │
└──────────────────────────────────────────────────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│  CAMADA SILVER  (data/silver/)                                              │
│  Formato: Delta Lake                                                         │
│  Modo: Overwrite (substitui a cada execução)                                 │
│  Particionamento: ano/mes                                                    │
│  Transformações:                                                             │
│   ├── Remoção de duplicatas                                                  │
│   ├── Tratamento de valores nulos                                            │
│   ├── Padronização de strings (lower/trim)                                  │
│   ├── Criação de colunas derivadas (faixa etária, margem)                   │
│   ├── Filtragem de registros inválidos                                       │
│   ├── Enriquecimento com dados externos                                      │
│   └── Quality Checks (nulos, unicidade, intervalos)                         │
└──────────────────────────────────────────────────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│  CAMADA GOLD  (data/gold/)                                                  │
│  Formato: Delta Lake                                                         │
│  Modo: Overwrite                                                             │
│  Modelo: Star Schema (Esquema Estrela)                                       │
│                                                                              │
│  Dimensões:              Fatos:                                              │
│   ├── dim_tempo          ├── fato_atendimento                                │
│   ├── dim_paciente       └── fato_internacao                                 │
│   ├── dim_medico                                                             │
│   ├── dim_especialidade                                                      │
│   ├── dim_convenio                                                           │
│   ├── dim_localidade                                                         │
│   └── dim_cid                                                                │
└──────────────────────────────────────────────────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│  DASHBOARDS & CONSUMO                                                        │
│  - Power BI / Metabase / Superset                                            │
│  - Consultas SQL analíticas                                                  │
│  - Notebooks Jupyter (Data Science)                                          │
│  - APIs de Machine Learning                                                  │
└──────────────────────────────────────────────────────────────────────────────┘
```

## Modelo Dimensional (Star Schema)

```
                     ┌─────────────────┐
                     │   DimTempo      │
                     │                 │
                     │ id_tempo (PK)   │
                     │ data_completa   │
                     │ ano             │
                     │ mes             │
                     │ trimestre       │
                     │ ...             │
                     └────────┬────────┘
                              │
         ┌────────────────────┼────────────────────┐
         │                    │                    │
┌────────▼────────┐  ┌───────▼────────┐  ┌────────▼────────┐
│  DimPaciente    │  │FatoAtendimento │  │ DimMedico       │
│                 │  │                │  │                 │
│ id_paciente(PK) │◄─┤ id_paciente(FK)│  │ id_medico(PK)   │◄─┐
│ nome            │  │ id_medico(FK)  ├──┤ crm             │  │
│ faixa_etaria    │  │ id_tempo(FK)   │  │ id_especialidade│  │
│ ...             │  │ id_convenio(FK)│  │ ...             │  │
└─────────────────┘  │ custo_total    │  └────────┬────────┘  │
                     │ receita_total  │           │           │
┌─────────────────┐  │ satisfacao     │  ┌────────▼────────┐  │
│ DimConvenio     │  │ ...            │  │DimEspecialidade  │  │
│                 │◄─┤                │  │                  │  │
│ id_convenio(PK) │  └────────────────┘  │ id_especialidade│  │
│ nome_convenio   │                      │ nome_espec. (PK)├──┘
│ tipo_convenio   │                      │ area            │
└─────────────────┘                      └─────────────────┘
```

## Justificativas Técnicas

| Decisão | Alternativa | Justificativa |
|---------|------------|---------------|
| Delta Lake | Parquet puro | Versionamento, ACID transactions, time travel, schema evolution |
| Medallion | Single zone | Separação clara de responsabilidades, rastreabilidade |
| Star Schema | Snowflake | Simplicidade, performance em BI, compreensão universal |
| PySpark | Pandas | Escalabilidade horizontal, processamento distribuído |
| Snappy compression | Gzip | Equilíbrio entre taxa de compressão e velocidade de leitura |
| Particionamento por ano/mes | Por data | Granularidade adequada para filtragem temporal comum |
| Airflow | Cron | Orquestração, dependências, monitoramento, retry |

## Tecnologias e Versões

| Componente | Versão | Função |
|-----------|--------|--------|
| Python | 3.12+ | Linguagem principal |
| PySpark | 3.5+ | API Python para Apache Spark |
| Apache Spark | 3.5+ | Motor de processamento distribuído |
| Delta Lake | 3.2+ | Camada de armazenamento com ACID |
| Parquet | - | Formato colunar de armazenamento |
| Apache Airflow | 2.9+ | Orquestração de pipelines |
| PostgreSQL | 16+ | Banco operacional e staging |
| Docker | 24+ | Containerização do ambiente |
| Power BI | - | Visualização e dashboards |

## Princípios Arquiteturais

1. **Imutabilidade**: Dados na Bronze nunca são alterados (append-only)
2. **Evolução de Schema**: Schemas evoluem sem quebrar pipelines existentes
3. **Separation of Concerns**: Cada camada tem responsabilidade única
4. **Idempotência**: Pipelines podem ser reexecutados com o mesmo resultado
5. **Auditabilidade**: Versionamento permite rastrear qualquer mudança
6. **Desacoplamento**: Fontes de dados independentes dos modelos de consumo
7. **Performance**: Particionamento, compressão e otimizações de consulta
