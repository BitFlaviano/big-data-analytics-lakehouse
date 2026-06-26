# Boas Práticas

## Engenharia de Dados

1. **Imutabilidade na Bronze**: Nunca alterar dados originais. A Bronze é append-only.
2. **Idempotência**: Pipelines devem produzir o mesmo resultado quando reexecutados com os mesmos dados de entrada.
3. **Incremental sempre que possível**: Processar apenas deltas, não dados completos.
4. **Versionamento de schemas**: Usar `mergeSchema=true` do Delta Lake para evoluir schemas sem quebrar pipelines.
5. **Particionamento inteligente**: Particionar por colunas de alta cardinalidade usadas em filtros (ano, mês).
6. **Compressão Snappy**: Equilíbrio entre taxa de compressão e velocidade de leitura.
7. **Otimização de shuffles**: Evitar `groupBy` e `join` sem particionamento adequado.
8. **Checkpointing**: Salvar checkpoints periodicamente para recovery.

## Data Warehouse (Modelagem Dimensional - Kimball)

1. **Star Schema preferido**: Mais simples e performático que Snowflake para a maioria dos casos de BI.
2. **Surrogate Keys**: Usar chaves artificiais nas dimensões, não depender de chaves naturais.
3. **SCD (Slowly Changing Dimensions)**: Tipo 1 (sobrescrever) para atributos não críticos; Tipo 2 (nova linha) para atributos históricos.
4. **Dimensão conformada**: Dimensões compartilhadas entre fatos (ex: DimTempo em todos os fatos).
5. **Granularidade clara**: Cada fato deve ter um grão bem definido (ex: uma linha por atendimento).
6. **Medidas aditivas**: Projetar medidas que possam ser somadas através de todas as dimensões.
7. **Evitar事实表 com muitos joins**: Pré-agregar em views materializadas quando necessário.

## ETL/ELT

1. **Preferir ELT sobre ETL**: Transformar dentro do lakehouse (Spark) ao invés de antes da carga.
2. **Audit columns**: Toda tabela deve ter `created_at`, `updated_at`, `source_file`, `batch_id`.
3. **Erro é dado**: Nunca silenciar exceções; registrar em log e em tabela de erros.
4. **Carga incremental com MERGE**: Usar `MERGE INTO` do Delta Lake para upserts eficientes.
5. **Validação antes da carga**: Sempre validar dados antes de escrever na camada alvo.
6. **Testes de esquema**: Garantir que schemas de entrada correspondem ao esperado.

## SQL

1. **CTEs sobre subqueries**: CTEs (`WITH ... AS`) são mais legíveis e performáticas.
2. **Window Functions**: Preferir `ROW_NUMBER()`, `LAG()`, `LEAD()` a self-joins.
3. **Índices apenas em Gold**: Índices em tabelas dimensionais onde há joins frequentes.
4. **Constraints no banco Gold**: Primary keys e foreign keys para integridade referencial.
5. **Views para abstração**: Views analíticas protegem o consumidor de mudanças no modelo físico.
6. **EXPLAIN ANALYZE**: Sempre analisar planos de execução para consultas lentas.

## PySpark

1. **DataFrame API > RDD**: DataFrame API tem otimizações Catalyst e Tungsten.
2. **Evitar UDFs quando possível**: UDFs Python são lentas; usar funções nativas do Spark SQL.
3. **Broadcast joins**: Usar `broadcast()` para dimensões pequenas (ex: dim_tempo).
4. **Cache estratégico**: Cachear DataFrames reutilizados múltiplas vezes.
5. **Particionamento adequado**: Ajustar `spark.sql.shuffle.partitions` (200 padrão, ajustável).
6. **Repartition vs Coalesce**: `coalesce()` para reduzir partições sem shuffle; `repartition()` para aumentar.
7. **Avoid collect()**: Nunca trazer dados para o driver a menos que estritamente necessário.
8. **Configurar retry e timeout**: Parâmetros como `spark.sql.broadcastTimeout` e `spark.network.timeout`.

## Git

1. **Commits atômicos**: Cada commit = uma mudança lógica e coesa.
2. **Mensagens descritivas**: `feat: add silver transformation pipeline` ao invés de `update`.
3. **Branch strategy**: `main` -> `develop` -> `feature/*`.
4. **Code review**: Todo código deve ser revisado antes de mergir.
5. **.gitignore**: Ignorar `data/`, `.pyc`, `.ipynb_checkpoints/`, `__pycache__/`.
6. **Versionamento de dados**: Não versionar dados grandes no Git; usar DVC ou Delta Lake.

## Docker

1. **Imagens leves**: Usar `python:3.12-slim` como base, não versões full.
2. **Multi-stage builds**: Separar build de runtime.
3. **Volumes para dados**: Montar volumes para dados persistentes (`data/`).
4. **Healthcheck**: Configurar healthcheck para todos os serviços.
5. **Redes**: Usar redes nomeadas para comunicação entre containers.
6. **Variáveis de ambiente**: Configurações via env vars, nunca hardcoded.

## Apache Airflow

1. **DAGs idempotentes**: Mesma DAG executada duas vezes produz o mesmo resultado.
2. **Task Groups**: Agrupar tarefas relacionadas para organização visual.
3. **Retry com backoff**: Configurar `retries=3, retry_delay=timedelta(minutes=5)`.
4. **Alertas**: Configurar notificações para falhas (Slack, e-mail).
5. **Pool de recursos**: Gerenciar concorrência com pools do Airflow.
6. **Variáveis e Connections**: Usar variáveis do Airflow para parâmetros configuráveis.

## BI e Analytics

1. **Star Schema no Power BI**: Modelo dimensional importado diretamente do Gold.
2. **Medidas DAX > colunas calculadas**: Medidas são calculadas em tempo de consulta, mais eficientes.
3. **Cardinalidade**: Relacionamentos 1:* de dimensão para fato.
4. **Drill Through**: Configurar drill through de KPI para detalhe.
5. **Performance**: Fechar consultas com filtros antes de carregar dados.
6. **Design consistente**: Paleta de cores, fontes, formatação padronizada.
