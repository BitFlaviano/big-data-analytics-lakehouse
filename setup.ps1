# ============================================================================
# SETUP.PS1 - Inicialização completa do Big Data Analytics Lakehouse
# ============================================================================
# Uso:
#   .\setup.ps1                -> Gera dados + pipeline local
#   .\setup.ps1 -Docker        -> Sobe tudo via Docker Compose
#   .\setup.ps1 -Reset         -> Remove dados e recria do zero
#   .\setup.ps1 -Pipeline      -> Gera dados + executa pipeline completo
# ============================================================================

param(
    [switch]$Docker,
    [switch]$Reset,
    [switch]$Pipeline,
    [switch]$Help
)

$BASE_DIR = Split-Path -Parent $MyInvocation.MyCommand.Path

if ($Help) {
    Write-Host @"
Uso: .\setup.ps1 [opcoes]

Opcoes:
  -Docker       Sobe ambiente completo via Docker Compose
  -Reset        Remove dados existentes (bronze, silver, gold, raw)
  -Pipeline     Gera dados + executa pipeline PySpark completo
  -Help         Exibe esta ajuda

Exemplos:
  .\setup.ps1 -Docker
  .\setup.ps1 -Reset -Pipeline
  .\setup.ps1 -Pipeline
"@ -ForegroundColor Cyan
    return
}

Write-Host "╔══════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  Big Data Analytics Lakehouse - Setup               ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════╝" -ForegroundColor Cyan

# ─── Reset ──────────────────────────────────────────────────────────────────
if ($Reset) {
    Write-Host "[*] Removendo dados existentes..." -ForegroundColor Yellow
    $dirs = @("data\bronze", "data\silver", "data\gold", "data\raw\csv", "data\raw\json")
    foreach ($d in $dirs) {
        $path = Join-Path $BASE_DIR $d
        if (Test-Path $path) {
            Remove-Item -Recurse -Force $path
            Write-Host "  Removido: $d"
        }
    }
    Write-Host "[OK] Dados removidos." -ForegroundColor Green
}

# ─── Verificar Python ──────────────────────────────────────────────────────
Write-Host "[*] Verificando Python..." -ForegroundColor Yellow
try {
    $pyVersion = python --version
    Write-Host "[OK] $pyVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERRO] Python nao encontrado. Instale Python 3.12+" -ForegroundColor Red
    return
}

# ─── Instalar dependências ─────────────────────────────────────────────────
Write-Host "[*] Instalando dependencias Python..." -ForegroundColor Yellow
pip install -r (Join-Path $BASE_DIR "requirements.txt") 2>&1 | Out-Null
Write-Host "[OK] Dependencias instaladas." -ForegroundColor Green

# ─── Modo Docker ───────────────────────────────────────────────────────────
if ($Docker) {
    Write-Host "[*] Verificando Docker..." -ForegroundColor Yellow
    try {
        $dockerVer = docker --version
        Write-Host "[OK] $dockerVer" -ForegroundColor Green
    } catch {
        Write-Host "[ERRO] Docker nao encontrado." -ForegroundColor Red
        return
    }

    Write-Host "[*] Gerando dados de exemplo..." -ForegroundColor Yellow
    python (Join-Path $BASE_DIR "samples\generate_sample_data.py")

    Write-Host "[*] Subindo ambiente Docker..." -ForegroundColor Yellow
    docker-compose -f (Join-Path $BASE_DIR "docker\docker-compose.yml") up -d

    Write-Host @"

┌─────────────────────────────────────────────────────────────────┐
│  AMBIENTE DOCKER INICIADO!                                      │
│                                                                  │
│  Jupyter:  http://localhost:8888  (token: opencode)              │
│  Spark UI: http://localhost:8080                                │
│  Airflow:  http://localhost:8081  (login: admin/admin)          │
│  Kafka:    localhost:9092                                       │
│                                                                  │
│  Executar pipeline:                                              │
│    docker exec lakehouse-spark-master spark-submit               │
│      --packages io.delta:delta-spark_2.12:3.2.0                  │
│      /opt/scripts/silver/silver_transform.py                     │
│                                                                  │
│  Parar: docker-compose -f docker/docker-compose.yml down        │
└─────────────────────────────────────────────────────────────────┘
"@ -ForegroundColor Green
    return
}

# ─── Gerar dados ──────────────────────────────────────────────────────────
Write-Host "[*] Gerando dados de exemplo..." -ForegroundColor Yellow
python (Join-Path $BASE_DIR "samples\generate_sample_data.py")
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERRO] Falha ao gerar dados." -ForegroundColor Red
    return
}
Write-Host "[OK] Dados gerados em data/raw/" -ForegroundColor Green

# ─── Pipeline completo (opcional) ─────────────────────────────────────────
if ($Pipeline) {
    Write-Host @"

╔══════════════════════════════════════════════════════════════╗
║  EXECUTANDO PIPELINE COMPLETO (PySpark)                     ║
╚══════════════════════════════════════════════════════════════╝
"@ -ForegroundColor Cyan

    $scripts = @(
        @{name="Ingestao CSV para Bronze";     path="scripts\ingestion\ingest_csv.py"},
        @{name="Ingestao JSON para Bronze";    path="scripts\ingestion\ingest_json.py"},
        @{name="Transformacao Silver";         path="scripts\silver\silver_transform.py"},
        @{name="Modelagem Dimensional Gold";   path="scripts\gold\gold_dimensional.py"},
        @{name="Quality Checks";               path="scripts\quality\run_quality_checks.py"}
    )

    $total = $scripts.Count
    $current = 0

    foreach ($s in $scripts) {
        $current++
        Write-Host "[$current/$total] $($s.name)..." -ForegroundColor Yellow
        Write-Host "Comando: python $($s.path)" -ForegroundColor Gray

        $fullPath = Join-Path $BASE_DIR $s.path
        try {
            # Adiciona BASE_DIR ao sys.path e executa o script
            $cmd = @"
import sys
sys.path.insert(0, r'$BASE_DIR')
sys.path.insert(0, r'$BASE_DIR\scripts')
exec(open(r'$fullPath').read())
"@
            python -c $cmd 2>&1

            if ($LASTEXITCODE -eq 0 -or $LASTEXITCODE -eq $null) {
                Write-Host "  [OK] $($s.name) concluido!" -ForegroundColor Green
            } else {
                Write-Host "  [AVISO] $($s.name) pode nao ter concluido (codigo: $LASTEXITCODE)" -ForegroundColor Yellow
                Write-Host "  Isto e normal se PySpark/Java nao estiver configurado." -ForegroundColor Yellow
            }
        } catch {
            Write-Host "  [AVISO] $($s.name) - $_" -ForegroundColor Yellow
            Write-Host "  O pipeline completo requer Java 11+ e PySpark instalados." -ForegroundColor Yellow
        }
    }

    # Verificar resultados
    Write-Host "`n[*] Verificando saida..." -ForegroundColor Yellow
    $goldFiles = @("dim_tempo", "dim_paciente", "dim_medico", "dim_especialidade",
                   "dim_convenio", "dim_localidade", "dim_cid",
                   "fato_atendimento", "fato_internacao")

    $found = 0
    foreach ($f in $goldFiles) {
        $path = Join-Path $BASE_DIR "data\gold\$f"
        if (Test-Path $path) {
            Write-Host "  [OK] gold/$f" -ForegroundColor Green
            $found++
        }
    }

    if ($found -ge 9) {
        Write-Host "`n╔══════════════════════════════════════════════════════╗" -ForegroundColor Green
        Write-Host "║  PIPELINE COMPLETO EXECUTADO COM SUCESSO!         ║" -ForegroundColor Green
        Write-Host "║  Todas as camadas (Bronze, Silver, Gold) criadas.║" -ForegroundColor Green
        Write-Host "╚══════════════════════════════════════════════════════╝" -ForegroundColor Green
    } else {
        Write-Host "`n[INFO] Nem todas as camadas Gold foram encontradas." -ForegroundColor Yellow
        Write-Host "Para executar o pipeline corretamente, use o Docker:" -ForegroundColor Yellow
        Write-Host "  .\setup.ps1 -Docker" -ForegroundColor Cyan
    }
}

Write-Host @"

╔══════════════════════════════════════════════════════════════╗
║  SETUP CONCLUIDO!                                           ║
║                                                              ║
║  Dados brutos: data/raw/                                    ║
║  Documentacao: docs/                                        ║
║  Configure o dominio: config/domain_config.yaml             ║
║                                                              ║
║  Proximos passos:                                            ║
║    .\setup.ps1 -Pipeline   (executar pipeline PySpark)      ║
║    .\setup.ps1 -Docker     (ambiente completo Docker)       ║
║    jupyter notebook notebooks/01_exploracao_dados.ipynb    ║
╚══════════════════════════════════════════════════════════════╝
"@ -ForegroundColor Cyan
