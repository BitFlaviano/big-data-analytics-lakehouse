# =============================================================================
# DEMO - Demonstra o pipeline completo com os dados gerados
# =============================================================================
# Executa ETL simulado e gera os mesmos KPIs do modelo Gold.
# Nao requer PySpark - usa pandas para demonstracao pratica.
# =============================================================================

import pandas as pd
import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent.parent
CSV_DIR = BASE_DIR / "data" / "raw" / "csv"
JSON_DIR = BASE_DIR / "data" / "raw" / "json"

print("=" * 70)
print("  BIG DATA ANALYTICS LAKEHOUSE - DEMONSTRACAO")
print("  Arquitetura Medallion: Bronze -> Silver -> Gold")
print("=" * 70)

# ─── 1. BRONZE - CARREGAR DADOS BRUTOS ─────────────────────────────────
print("\n[1/5] CAMADA BRONZE - Carregando dados brutos...")

pacientes = pd.read_csv(CSV_DIR / "pacientes.csv")
medicos = pd.read_csv(CSV_DIR / "medicos.csv")
especialidades = pd.read_csv(CSV_DIR / "especialidades.csv")
convenios = pd.read_csv(CSV_DIR / "convenios.csv")
internacoes = pd.read_csv(CSV_DIR / "internacoes.csv")
enderecos = pd.read_csv(CSV_DIR / "enderecos.csv")

with open(JSON_DIR / "atendimentos.json") as f:
    atendimentos = pd.DataFrame(json.load(f))

print(f"  Pacientes:     {len(pacientes):>5} registros")
print(f"  Medicos:       {len(medicos):>5} registros")
print(f"  Especialidades:{len(especialidades):>5} registros")
print(f"  Convenios:     {len(convenios):>5} registros")
print(f"  Atendimentos:  {len(atendimentos):>5} registros")
print(f"  Internacoes:   {len(internacoes):>5} registros")
print(f"  Enderecos:     {len(enderecos):>5} registros")

# ─── 2. SILVER - LIMPEZA E TRANSFORMACAO ───────────────────────────────
print("\n[2/5] CAMADA SILVER - Transformando dados...")

# Tratamento de nulos
pacientes["nome"] = pacientes["nome"].fillna("NAO INFORMADO")
pacientes["email"] = pacientes["email"].fillna("sememail@email.com")

# Padronizacao
pacientes["sexo"] = pacientes["sexo"].str.strip().str.upper()

# Criacao de faixa etaria
pacientes["data_nascimento"] = pd.to_datetime(pacientes["data_nascimento"])
hoje = datetime.now()
pacientes["faixa_etaria"] = pd.cut(
    (hoje - pacientes["data_nascimento"]).dt.days / 365.25,
    bins=[0, 18, 30, 45, 60, 200],
    labels=["0-17", "18-29", "30-44", "45-59", "60+"],
    include_lowest=True,
).astype(str)

# Enriquecimento dos atendimentos
atendimentos["data_atendimento"] = pd.to_datetime(atendimentos["data_atendimento"])
atendimentos["ano"] = atendimentos["data_atendimento"].dt.year
atendimentos["mes"] = atendimentos["data_atendimento"].dt.month
atendimentos["lucro"] = atendimentos["receita"] - atendimentos["custo"]
atendimentos["margem"] = (atendimentos["lucro"] / atendimentos["receita"] * 100).round(2)
atendimentos["satisfacao_cat"] = pd.cut(
    atendimentos["satisfacao_paciente"],
    bins=[-1, 49, 79, 100],
    labels=["Baixa", "Media", "Alta"],
)

# Internacoes
internacoes["data_entrada"] = pd.to_datetime(internacoes["data_entrada"])
internacoes["data_saida"] = pd.to_datetime(internacoes["data_saida"])
internacoes["dias_internacao"] = (internacoes["data_saida"] - internacoes["data_entrada"]).dt.days
internacoes["ano"] = internacoes["data_entrada"].dt.year
internacoes["mes"] = internacoes["data_entrada"].dt.month

# Remocao de atendimentos sem paciente
antes = len(atendimentos)
atendimentos = atendimentos.dropna(subset=["id_paciente"])
print(f"  Atendimentos removidos (sem paciente): {antes - len(atendimentos)}")
print(f"  Faixas etarias criadas: {sorted(pacientes['faixa_etaria'].unique())}")

# ─── 3. GOLD - MODELO DIMENSIONAL STAR SCHEMA ──────────────────────────
print("\n[3/5] CAMADA GOLD - Construindo modelo dimensional...")

# Joins dimensionais (simulando Star Schema)
fato = (
    atendimentos
    .merge(pacientes[["id_paciente", "faixa_etaria", "sexo"]], on="id_paciente")
    .merge(medicos[["id_medico", "id_especialidade"]], on="id_medico")
    .merge(especialidades, on="id_especialidade")
    .merge(convenios, on="id_convenio")
)

print(f"  FatoAtendimento: {len(fato)} linhas x {len(fato.columns)} colunas")
print(f"  Dimensoes: Paciente, Medico, Especialidade, Convenio, Tempo")

# ─── 4. KPIs E METRICAS ANALITICAS ─────────────────────────────────────
print("\n[4/5] CALCULANDO KPIS...\n")

print("-" * 70)
print("  KPI 1 - RECEITA POR ESPECIALIDADE (TOP 5)")
print("-" * 70)
kpi1 = (
    fato.groupby("nome_especialidade")
    .agg(
        Atendimentos=("id_atendimento", "count"),
        Receita=("receita", "sum"),
        Custo=("custo", "sum"),
        Lucro=("lucro", "sum"),
        Margem=("margem", "mean"),
        Ticket_Medio=("receita", "mean"),
    )
    .round(2)
    .sort_values("Receita", ascending=False)
    .head(5)
)
print(kpi1.to_string())

print("\n" + "-" * 70)
print("  KPI 2 - SATISFACAO POR FAIXA ETARIA")
print("-" * 70)
kpi2 = (
    fato.groupby("faixa_etaria")
    .agg(
        Atendimentos=("id_atendimento", "count"),
        Satisfacao_Media=("satisfacao_paciente", "mean"),
        Receita_Media=("receita", "mean"),
    )
    .round(1)
)
print(kpi2.to_string())

print("\n" + "-" * 70)
print("  KPI 3 - RECEITA MENSAL")
print("-" * 70)
kpi3 = (
    fato.groupby(["ano", "mes"])
    .agg(
        Atendimentos=("id_atendimento", "count"),
        Receita=("receita", "sum"),
        Custo=("custo", "sum"),
        Lucro=("lucro", "sum"),
    )
    .round(2)
)
print(kpi3.to_string())

print("\n" + "-" * 70)
print("  KPI 4 - TICKET MEDIO POR CONVENIO")
print("-" * 70)
kpi4 = (
    fato.groupby("nome_convenio")
    .agg(
        Atendimentos=("id_atendimento", "count"),
        Receita_Total=("receita", "sum"),
        Ticket_Medio=("receita", "mean"),
        Satisfacao=("satisfacao_paciente", "mean"),
    )
    .round(2)
    .sort_values("Receita_Total", ascending=False)
)
print(kpi4.to_string())

print("\n" + "-" * 70)
print("  KPI 5 - DIAGNOSTICOS COM MAIS INTERNACOES (TOP 5)")
print("-" * 70)
kpi5 = (
    internacoes.groupby("diagnostico_principal")
    .agg(
        Total=("id_internacao", "count"),
        Dias_Total=("dias_internacao", "sum"),
        Media_Dias=("dias_internacao", "mean"),
    )
    .round(1)
    .sort_values("Total", ascending=False)
    .head(5)
)
print(kpi5.to_string())

# ─── 5. RESUMO EXECUTIVO ───────────────────────────────────────────────
print("\n" + "=" * 70)
print("  [5/5] RESUMO EXECUTIVO - DASHBOARD")
print("=" * 70)
print(f"  Indicador                        Valor")
print(f"  {"-"*46}")
print(f"  Total de Pacientes              {len(pacientes):>8}")
print(f"  Total de Atendimentos           {len(atendimentos):>8}")
print(f"  Total de Internacoes            {len(internacoes):>8}")
print(f"  Receita Total                  R$ {atendimentos['receita'].sum():>10,.2f}")
print(f"  Custo Total                    R$ {atendimentos['custo'].sum():>10,.2f}")
print(f"  Lucro Total                    R$ {atendimentos['lucro'].sum():>10,.2f}")
print(f"  Margem Media                      {atendimentos['margem'].mean():>7.1f}%")
print(f"  Ticket Medio                   R$ {atendimentos['receita'].mean():>10,.2f}")
print(f"  Satisfacao Media                  {atendimentos['satisfacao_paciente'].mean():>7.1f}/100")
print(f"  Tempo Medio Internacao            {internacoes['dias_internacao'].mean():>7.1f} dias")
print(f"  Pacientes Alta Satisfacao         {(atendimentos['satisfacao_paciente']>=80).sum():>8}")
print(f"  Custo Total Internacoes         R$ {internacoes['dias_internacao'].sum():>10,} dias")

print("\n" + "=" * 70)
print("  FLUXO COMPLETO DO PIPELINE")
print("=" * 70)
print("""
  FONTES                    CAMADAS                  CONSUMO
  ┌────────┐    ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐
  │ CSV    │───▶│ BRONZE │─▶│ SILVER │─▶│  GOLD  │─▶│DASHBOARD│
  │ JSON   │    │ (Delta)│  │ (Delta)│  │(Star   │  │(Power BI)
  │ API    │    │ Dados  │  │ Dados  │  │ Schema)│  │ KPIs   │
  │ Banco  │    │ Brutos │  │ Tratad │  │ Modelo │  │ Graficos
  └────────┘    └────────┘  └────────┘  └────────┘  └────────┘
""")

print("Proximo passo: abra o arquivo dashboard.md para ver o guia do Power BI")
print("OU execute: jupyter notebook notebooks/01_exploracao_dados.ipynb")
