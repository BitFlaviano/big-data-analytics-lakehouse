# Conclusão

## Resumo do Projeto

Este projeto apresentou a construção completa de um **Data Lakehouse** moderno baseado na **Arquitetura Medallion** (Bronze → Silver → Gold) utilizando **PySpark, Delta Lake, Airflow, Docker e PostgreSQL**, com aplicação no domínio da Saúde (Vitalis Saúde S.A.).

### O que foi construído:

| Componente | Descrição |
|-----------|-----------|
| Fontes de Dados | CSV, JSON, API REST, PostgreSQL, Kafka (streaming) |
| Ingestão | Pipeline modular para múltiplos formatos |
| Camada Bronze | Dados brutos em Delta Lake (append-only) |
| Camada Silver | Dados limpos, padronizados e enriquecidos |
| Camada Gold | Modelo dimensional Star Schema (7 dimensões, 2 fatos) |
| KPIs | 7 indicadores de desempenho com fórmulas e targets |
| SQL | DDL, DML, MERGE, Window Functions, CTEs, Views |
| PySpark | Scripts completos de ETL com quality checks |
| Airflow | DAG de orquestração do pipeline completo |
| Docker | Ambiente completo containerizado |
| Machine Learning | Modelo de previsão de tempo de internação |
| Governança | LGPD, segurança, catálogo, lineage |
| Dashboard | Guia completo para Power BI com medidas DAX |

### Parametrização

O projeto foi projetado para ser **totalmente adaptável** a qualquer domínio de negócio. Para alterar o segmento, basta modificar o arquivo `config/domain_config.yaml`:

```yaml
domain:
  name: "varejo"          # Altere aqui
  display_name: "Varejo"
  company: "RedeMart S.A."
  
  entities:
    product:              # Entidades do novo domínio
      table: "produto"
      # ...
```

As entidades, métricas, regras de negócio e indicadores são todos lidos deste arquivo de configuração central, garantindo que o código permaneça inalterado.

### Tecnologias e Conceitos Aplicados

- **Data Lakehouse**: União do melhor do Data Lake (flexibilidade, baixo custo) com Data Warehouse (ACID, performance, governança)
- **Arquitetura Medallion**: Separação clara de responsabilidades em 3 camadas
- **Delta Lake**: Versionamento, time travel, schema evolution, ACID transactions
- **Star Schema**: Modelagem dimensional otimizada para BI
- **ELT**: Transformação dentro do lakehouse, não antes da carga
- **Idempotência**: Pipelines podem ser reexecutados sem efeitos colaterais

### Trabalhos Futuros

1. **Streaming em tempo real**: Expandir o consumo de Kafka para dashboards ao vivo
2. **Catálogo de dados**: Integrar com Apache Atlas ou Amundsen
3. **Data Mesh**: Aplicar conceitos de domínios descentralizados
4. **Feature Store**: Centralizar features para Machine Learning
5. **DataOps**: CI/CD para pipelines de dados com Great Expectations
6. **Custos em Cloud**: Implementar tagging e monitoramento de custos
7. **MLOps**: Integrar MLflow para gerenciamento do ciclo de vida de modelos

## Referências Bibliográficas (ABNT)

> ARMSTRONG, D. et al. **The Data Lakehouse: A New Generation of Data Architecture**. Databricks, 2021. Disponível em: https://databricks.com/research/data-lakehouse

> INMON, W. H. **Building the Data Warehouse**. 4. ed. New York: Wiley, 2005.

> KIMBALL, R.; ROSS, M. **The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling**. 3. ed. Indianapolis: Wiley, 2013.

> KREPS, J.; NARKHEDE, N.; RAO, J. **Kafka: A Distributed Messaging System for Log Processing**. In: Proceedings of the 6th International Workshop on Networking Meets Databases (NetDB), 2011.

> ZAHARIA, M. et al. **Apache Spark: A Unified Engine for Big Data Processing**. Communications of the ACM, v. 59, n. 11, p. 56-65, 2016.

> ARMBRUST, M. et al. **Delta Lake: High-Performance ACID Table Storage over Cloud Object Stores**. Proceedings of the VLDB Endowment, v. 13, n. 12, p. 3411-3424, 2020.

> BRASIL. **Lei nº 13.709, de 14 de agosto de 2018**. Lei Geral de Proteção de Dados Pessoais (LGPD). Diário Oficial da União, Brasília, 2018.

> DATABRICKS. **Medallion Architecture**. Databricks Documentation, 2024. Disponível em: https://docs.databricks.com/en/lakehouse/medallion.html

> APACHE SOFTWARE FOUNDATION. **Apache Airflow Documentation**. 2024. Disponível em: https://airflow.apache.org/docs/

> MICROSOFT. **Power BI Data Modeling Best Practices**. Microsoft Learn, 2024. Disponível em: https://learn.microsoft.com/en-us/power-bi/guidance/star-schema

---

**Projeto desenvolvido como referência para Arquitetura de Dados Moderna, Engenharia de Dados, Big Data e Analytics.**

*Licença MIT - Uso livre para fins acadêmicos e corporativos.*
