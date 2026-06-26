# Dashboard - Guia de Criação

## Visão Geral

O dashboard consome dados da camada Gold (modelo dimensional) e apresenta indicadores de desempenho da Vitalis Saúde S.A. em múltiplas perspectivas.

## KPIs Principais

| KPI | Fórmula | Tipo | Frequência | Target |
|-----|---------|------|-----------|--------|
| Taxa de Ocupação | leitos_ocupados / total_leitos * 100 | Percentual | Diário | > 85% |
| Tempo Médio Permanência | AVG(dias_internacao) | Dias | Mensal | < 5 dias |
| Custo Médio Atendimento | SUM(custo) / COUNT(atendimentos) | R$ | Mensal | < R$ 350 |
| Readmissão 30 dias | readmitidos / total_altas * 100 | Percentual | Mensal | < 10% |
| NPS Médio | AVG(satisfacao) | Escore | Semanal | > 75 |
| Ticket Médio | SUM(receita) / COUNT(atendimentos) | R$ | Mensal | > R$ 500 |
| Margem Líquida | (receita - custo) / receita * 100 | Percentual | Mensal | > 20% |

## Páginas do Dashboard

### Página 1: Visão Executiva (Overview)

- **Linha superior (Cards)**:
  - Receita Total (Mês) - Card com indicador
  - Qtd. Atendimentos (Mês) - Card
  - Taxa de Ocupação (%) - Card com gauge
  - NPS Médio - Card com indicador de cor
- **Gráfico 1**: Receita x Custo por Mês (Barras agrupadas)
- **Gráfico 2**: Atendimentos por Tipo (Pizza - apenas 4 categorias)
- **Gráfico 3**: Satisfação Média por Mês (Linha com meta)
- **Filtros**: Período (data), Convênio, Especialidade

### Página 2: Atendimentos (Detalhamento)

- **Gráfico 1**: Atendimentos por Dia (Linha - últimos 30 dias)
- **Gráfico 2**: Ticket Médio por Médico (Barra horizontal - Top 10)
- **Gráfico 3**: Distribuição por Faixa Etária (Barra)
- **Gráfico 4**: Mapa de Calor - Atendimentos por Dia da Semana x Hora (Heatmap)
- **Tabela**: Top 10 Médicos por Volume
- **Drill Through**: Click em médico → Detalhes do médico

### Página 3: Financeiro

- **Gráfico 1**: Receita, Custo e Lucro (Linhas múltiplas)
- **Gráfico 2**: Margem por Especialidade (Barra)
- **Gráfico 3**: Receita por Convênio (Barra empilhada 100%)
- **Gráfico 4**: Ticket Médio por Convênio (Barra)
- **Tabela**: Detalhamento financeiro por mês

### Página 4: Internações

- **Gráfico 1**: Dias de Internação (Boxplot por especialidade)
- **Gráfico 2**: Taxa de Ocupação (Linha com meta de 85%)
- **Gráfico 3**: Top 10 Diagnósticos (Barra)
- **Gráfico 4**: Readmissão em 30 dias (Indicador + trend)
- **Mapa**: Distribuição de pacientes por estado (Mapa do Brasil)

### Página 5: Satisfação (NPS)

- **Gráfico 1**: NPS por Médico (Barra - Top 10 e Bottom 10)
- **Gráfico 2**: Evolução do NPS (Linha com média móvel 30 dias)
- **Gráfico 3**: Distribuição NPS - Alta/Média/Baixa (Pizza)
- **Gráfico 4**: NPS por Especialidade (Barra)

### Página 6: Machine Learning

- **Gráfico 1**: Previsão vs Real - Tempo de Internação (Scatter plot)
- **Gráfico 2**: Importância das Variáveis (Barra horizontal)
- **Gráfico 3**: Distribuição dos Erros de Previsão (Histograma)
- **Cards**: RMSE, MAE, R² do modelo

## Medidas DAX (Power BI)

```dax
-- Receita Total
Receita Total = SUM(fato_atendimento[receita_total])

-- Ticket Médio
Ticket Médio = DIVIDE([Receita Total], COUNTROWS(fato_atendimento))

-- Margem %
Margem % = DIVIDE([Receita Total] - [Custo Total], [Receita Total]) * 100

-- Taxa de Ocupação
Taxa Ocupação % = DIVIDE(SUM(fato_internacao[dias_internacao]), [Total Leitos * Dias]) * 100

-- NPS Médio
NPS Médio = AVERAGE(fato_atendimento[satisfacao_paciente])

-- Crescimento Mês Anterior
Crescimento % = 
VAR MesAtual = [Receita Total]
VAR MesAnterior = CALCULATE([Receita Total], PREVIOUSMONTH(dim_tempo[data_completa]))
RETURN DIVIDE(MesAtual - MesAnterior, MesAnterior) * 100

-- Readmissão 30 dias
Readmissão 30d = 
CALCULATE(
    COUNTROWS(fato_internacao),
    FILTER(
        fato_internacao,
        [dias_entre_internacoes] <= 30
    )
)
```

## Estrutura do Arquivo .pbix

```
Modelo:
  ├── dim_tempo (FK: data_completa)
  ├── dim_paciente (FK: id_paciente)
  ├── dim_medico (FK: id_medico)
  ├── dim_especialidade (FK: id_especialidade)
  ├── dim_convenio (FK: id_convenio)
  ├── dim_localidade (FK: id_localidade)
  ├── dim_cid (FK: codigo_cid)
  ├── fato_atendimento (FKs: todas as dimensões)
  └── fato_internacao (FKs: dim_paciente, dim_medico, dim_tempo, dim_cid)
```

## Boas Práticas para o Dashboard

1. **Star Schema**: Relacionamentos 1:N de dimensão para fato
2. **Medidas DAX**: Criar medidas em vez de colunas calculadas
3. **Drill Through**: Configurar de KPI para detalhamento
4. **Parâmetros**: Usar campo de parâmetro para seleção de período
5. **Performance**: Limitar dados ao período selecionado com filtro
6. **Layout**: Design responsivo, paleta de cores acessível
7. **Tooltips**: Adicionar tooltips informativos em cada visual
8. **Alertas**: Configurar alertas de data ultrapassada
