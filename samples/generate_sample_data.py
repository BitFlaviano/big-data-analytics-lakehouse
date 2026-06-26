# =============================================================================
# Gerador de Dados de Amostra - Big Data Analytics Lakehouse
# =============================================================================
# Gera arquivos CSV, JSON e Excel simulando dados reais do domínio configurado.
# Use este script para popular data/raw/ com dados de exemplo.
# =============================================================================

import csv
import json
import random
import os
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

# ─── CONFIGURAÇÃO ─────────────────────────────────────────────────────────────
NUM_PACIENTES = 100
NUM_MEDICOS = 20
NUM_ESPECIALIDADES = 15
NUM_CONVENIOS = 8
NUM_ATENDIMENTOS = 500
NUM_INTERNACOES = 100
NUM_ENDERECOS = 80

SEED = 42
random.seed(SEED)

# ─── DADOS AUXILIARES ─────────────────────────────────────────────────────────
NOMES_MASC = ["João Silva", "Pedro Santos", "Lucas Oliveira", "Carlos Souza",
              "Fernando Lima", "Roberto Alves", "Marcos Pereira", "André Costa"]
NOMES_FEM = ["Maria Silva", "Ana Oliveira", "Clara Santos", "Juliana Costa",
             "Beatriz Souza", "Larissa Lima", "Patrícia Alves", "Camila Pereira"]
SOBRENOMES = ["Silva", "Santos", "Oliveira", "Souza", "Lima", "Alves",
              "Pereira", "Costa", "Ferreira", "Rodrigues", "Martins", "Araújo"]

ESPECIALIDADES = [
    ("Clínica Geral", "Clínica"),
    ("Cardiologia", "Clínica"),
    ("Pediatria", "Clínica"),
    ("Ortopedia", "Cirúrgica"),
    ("Oftalmologia", "Cirúrgica"),
    ("Dermatologia", "Clínica"),
    ("Neurologia", "Clínica"),
    ("Psiquiatria", "Clínica"),
    ("Ginecologia", "Clínica"),
    ("Urologia", "Cirúrgica"),
    ("Otorrinolaringologia", "Cirúrgica"),
    ("Endocrinologia", "Clínica"),
    ("Gastroenterologia", "Clínica"),
    ("Infectologia", "Clínica"),
    ("Oncologia", "Clínica"),
]

CID_CODES = ["A00", "A01", "B20", "C50", "E10", "E11", "F32", "F41",
             "I10", "I21", "I50", "J15", "J45", "K29", "M54", "N39",
             "R10", "R51", "S06", "Z00"]

DIAGNOSTICOS = [
    "Hipertensão arterial", "Diabetes mellitus tipo 2", "Pneumonia",
    "Insuficiência cardíaca", "Fratura de fêmur", "Infarto agudo do miocárdio",
    "Transtorno depressivo", "Asma brônquica", "Infecção urinária",
    "Cefaleia tensional", "Lombalgia", "Gastrite crônica",
    "COVID-19", "Neoplasia de mama", "Acidente vascular cerebral"
]

CONVENIOS = [
    ("Unimed Nacional", "Privado", 15.00),
    ("Bradesco Saúde", "Privado", 20.00),
    ("Amil Assistencial", "Privado", 10.00),
    ("SUS", "Público", 100.00),
    ("NotreDame Intermédica", "Privado", 12.00),
    ("SulAmérica", "Privado", 18.00),
    ("Hapvida", "Privado", 8.00),
    ("Particular", "Particular", 0.00),
]


def random_name():
    if random.random() < 0.5:
        return f"{random.choice(NOMES_MASC).split()[0]} {random.choice(SOBRENOMES)}"
    return f"{random.choice(NOMES_FEM).split()[0]} {random.choice(SOBRENOMES)}"


def random_cpf():
    return f"{random.randint(100,999)}.{random.randint(100,999)}.{random.randint(100,999)}-{random.randint(10,99)}"


def random_date(start_year=1950, end_year=2005):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def random_timestamp(start_year=2023, end_year=2024):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31, 23, 59)
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


# ─── Criar diretórios ─────────────────────────────────────────────────────────
for sub in ["csv", "json", "excel"]:
    (RAW_DIR / sub).mkdir(parents=True, exist_ok=True)


# ─── 1. CSV - PACIENTES ───────────────────────────────────────────────────────
print("Gerando pacientes.csv...")
with open(RAW_DIR / "csv" / "pacientes.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id_paciente", "nome", "cpf", "data_nascimento", "sexo",
                      "telefone", "email", "id_endereco", "id_convenio"])
    for i in range(1, NUM_PACIENTES + 1):
        sexo = random.choice(["M", "F"])
        nome = random_name()
        email = nome.lower().replace(" ", ".") + "@email.com"
        writer.writerow([
            i, nome, random_cpf(),
            random_date().strftime("%Y-%m-%d"),
            sexo,
            f"({random.randint(11,99)}) 9{random.randint(1000,9999)}-{random.randint(1000,9999)}",
            email,
            random.randint(1, NUM_ENDERECOS),
            random.randint(1, NUM_CONVENIOS),
        ])


# ─── 2. CSV - MÉDICOS ─────────────────────────────────────────────────────────
print("Gerando medicos.csv...")
with open(RAW_DIR / "csv" / "medicos.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id_medico", "nome", "crm", "id_especialidade", "email"])
    for i in range(1, NUM_MEDICOS + 1):
        nome = f"Dr(a). {random_name()}"
        writer.writerow([
            i, nome,
            f"CRM-{random.randint(10000,99999)}",
            random.randint(1, NUM_ESPECIALIDADES),
            nome.lower().replace(" ", ".").replace("(a).","") + "@vitalis-saude.com",
        ])


# ─── 3. CSV - CONVÊNIOS ───────────────────────────────────────────────────────
print("Gerando convenios.csv...")
with open(RAW_DIR / "csv" / "convenios.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id_convenio", "nome_convenio", "tipo", "desconto_percentual"])
    for i, (nome, tipo, desc) in enumerate(CONVENIOS, 1):
        writer.writerow([i, nome, tipo, desc])


# ─── 4. JSON - ATENDIMENTOS ───────────────────────────────────────────────────
print("Gerando atendimentos.json...")
atendimentos = []
for i in range(1, NUM_ATENDIMENTOS + 1):
    dt = random_timestamp(2023, 2024)
    tipo = random.choice(["consulta", "exame", "procedimento", "urgencia"])
    if tipo == "consulta":
        custo = round(random.uniform(80, 350), 2)
        receita = round(custo * random.uniform(1.2, 2.0), 2)
        duracao = random.randint(15, 60)
    elif tipo == "exame":
        custo = round(random.uniform(50, 800), 2)
        receita = round(custo * random.uniform(1.3, 2.5), 2)
        duracao = random.randint(10, 45)
    elif tipo == "procedimento":
        custo = round(random.uniform(200, 3000), 2)
        receita = round(custo * random.uniform(1.5, 3.0), 2)
        duracao = random.randint(30, 180)
    else:  # urgencia
        custo = round(random.uniform(150, 1500), 2)
        receita = round(custo * random.uniform(1.2, 2.5), 2)
        duracao = random.randint(20, 120)

    atendimentos.append({
        "id_atendimento": i,
        "id_paciente": random.randint(1, NUM_PACIENTES),
        "id_medico": random.randint(1, NUM_MEDICOS),
        "id_convenio": random.randint(1, NUM_CONVENIOS),
        "data_atendimento": dt.strftime("%Y-%m-%d %H:%M:%S"),
        "tipo_atendimento": tipo,
        "custo": custo,
        "receita": receita,
        "duracao_minutos": duracao,
        "satisfacao_paciente": random.randint(0, 100),
    })

with open(RAW_DIR / "json" / "atendimentos.json", "w", encoding="utf-8") as f:
    json.dump(atendimentos, f, ensure_ascii=False, indent=2)


# ─── 5. JSON - NESTED (atendimentos com detalhes) ─────────────────────────────
print("Gerando atendimentos_nested.json...")
atendimentos_nested = []
for a in atendimentos[:200]:
    atendimentos_nested.append({
        "atendimento": a,
        "paciente": {
            "id": a["id_paciente"],
            "historico": [
                {"condicao": random.choice(DIAGNOSTICOS), "cid": random.choice(CID_CODES)}
                for _ in range(random.randint(1, 3))
            ]
        },
        "procedimentos_realizados": [
            {"codigo": f"PROC-{random.randint(1000,9999)}",
             "descricao": f"Procedimento {random.choice(['A','B','C','D'])}",
             "valor": round(random.uniform(50, 500), 2)}
            for _ in range(random.randint(1, 5))
        ]
    })

with open(RAW_DIR / "json" / "atendimentos_nested.json", "w", encoding="utf-8") as f:
    json.dump(atendimentos_nested, f, ensure_ascii=False, indent=2)


# ─── 6. CSV - INTERNAÇÕES ─────────────────────────────────────────────────────
print("Gerando internacoes.csv...")
with open(RAW_DIR / "csv" / "internacoes.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id_internacao", "id_paciente", "id_medico_responsavel",
                      "data_entrada", "data_saida", "id_leito",
                      "motivo_internacao", "diagnostico_principal", "cid_principal"])
    for i in range(1, NUM_INTERNACOES + 1):
        entrada = random_timestamp(2023, 2024)
        dias = random.randint(1, 30)
        saida = entrada + timedelta(days=dias)
        writer.writerow([
            i,
            random.randint(1, NUM_PACIENTES),
            random.randint(1, NUM_MEDICOS),
            entrada.strftime("%Y-%m-%d %H:%M:%S"),
            saida.strftime("%Y-%m-%d %H:%M:%S"),
            random.randint(101, 250),
            random.choice(DIAGNOSTICOS),
            random.choice(DIAGNOSTICOS),
            random.choice(CID_CODES),
        ])


# ─── 7. CSV - ESPECIALIDADES ──────────────────────────────────────────────────
print("Gerando especialidades.csv...")
with open(RAW_DIR / "csv" / "especialidades.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id_especialidade", "nome_especialidade", "area"])
    for i, (nome, area) in enumerate(ESPECIALIDADES, 1):
        writer.writerow([i, nome, area])


# ─── 8. CSV - ENDEREÇOS ───────────────────────────────────────────────────────
print("Gerando enderecos.csv...")
cidades = [
    ("São Paulo", "SP"), ("Rio de Janeiro", "RJ"), ("Belo Horizonte", "MG"),
    ("Salvador", "BA"), ("Fortaleza", "CE"), ("Brasília", "DF"),
    ("Curitiba", "PR"), ("Recife", "PE"), ("Porto Alegre", "RS"),
    ("Manaus", "AM"), ("Goiânia", "GO"), ("Campinas", "SP"),
]
bairros = ["Centro", "Copacabana", "Savassi", "Barra", "Aldeota",
           "Asa Sul", "Batel", "Boa Viagem", "Moinhos de Vento",
           "Adrianópolis", "Setor Marista", "Cambuí"]

with open(RAW_DIR / "csv" / "enderecos.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id_endereco", "logradouro", "numero", "bairro", "cidade",
                      "estado", "cep"])
    for i in range(1, NUM_ENDERECOS + 1):
        cidade, estado = random.choice(cidades)
        writer.writerow([
            i,
            f"Rua {random.choice(['das Flores', 'dos Andradas', 'São Paulo', 'XV de Novembro', '7 de Setembro', 'da Saúde'])}",
            random.randint(1, 5000),
            random.choice(bairros),
            cidade, estado,
            f"{random.randint(10000,99999)}-{random.randint(100,999)}",
        ])


# ─── 9. DADOS FINANCEIROS (Excel-like CSV) ────────────────────────────────────
print("Gerando faturamento.csv...")
with open(RAW_DIR / "csv" / "faturamento.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id_lancamento", "id_atendimento", "data_lancamento",
                      "valor_bruto", "desconto", "valor_liquido", "status"])
    for i in range(1, NUM_ATENDIMENTOS + 1):
        a = atendimentos[i - 1]
        dt = datetime.strptime(a["data_atendimento"], "%Y-%m-%d %H:%M:%S")
        desconto = round(a["receita"] * random.uniform(0, 0.15), 2)
        writer.writerow([
            i, a["id_atendimento"],
            (dt + timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d"),
            a["receita"], desconto,
            round(a["receita"] - desconto, 2),
            random.choice(["pago", "pago", "pago", "pendente", "cancelado"]),
        ])


print("=" * 60)
print("Dados de amostra gerados com sucesso!")
print(f"  CSV: {RAW_DIR / 'csv/'}")
print(f"  JSON: {RAW_DIR / 'json/'}")
print("=" * 60)
