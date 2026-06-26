@echo off
title Big Data Analytics Lakehouse - Setup
chcp 65001 >nul
setlocal enabledelayedexpansion

:: ============================================================================
:: SETUP.BAT - Inicialização completa do Big Data Analytics Lakehouse
:: ============================================================================
:: Uso:   setup.bat [--docker] [--reset]
::        setup.bat --docker   -> Sobe tudo via Docker Compose
::        setup.bat --reset    -> Remove dados existentes e recria
::        setup.bat (sem args) -> Execução local com Python/PySpark
:: ============================================================================

set BASE_DIR=%~dp0
set MODE=local
set RESET=false

:: ─── Parse arguments ────────────────────────────────────────────────────────
:parse
if not "%1"=="" (
    if "%1"=="--docker" set MODE=docker
    if "%1"=="--reset" set RESET=true
    shift
    goto parse
)

echo ╔══════════════════════════════════════════════════════╗
echo ║  Big Data Analytics Lakehouse - Setup               ║
echo ║  %BASE_DIR%                                         ║
echo ║  Modo: %MODE%                                            ║
echo ╚══════════════════════════════════════════════════════╝
echo.

:: ─── Reset (opcional) ──────────────────────────────────────────────────────
if "%RESET%"=="true" (
    echo [*] Removendo dados existentes...
    if exist "%BASE_DIR%data\bronze" rmdir /s /q "%BASE_DIR%data\bronze"
    if exist "%BASE_DIR%data\silver" rmdir /s /q "%BASE_DIR%data\silver"
    if exist "%BASE_DIR%data\gold"   rmdir /s /q "%BASE_DIR%data\gold"
    if exist "%BASE_DIR%data\raw\csv" rmdir /s /q "%BASE_DIR%data\raw\csv"
    if exist "%BASE_DIR%data\raw\json" rmdir /s /q "%BASE_DIR%data\raw\json"
    echo [OK] Dados removidos.
)

:: ─── Verificar Python ──────────────────────────────────────────────────────
echo [*] Verificando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python não encontrado. Instale Python 3.12+ em https://python.org
    pause
    exit /b 1
)
for /f "delims=" %%v in ('python --version') do echo [OK] %%v

:: ─── Verificar Java (necessário para PySpark local) ────────────────────────
if "%MODE%"=="local" (
    echo [*] Verificando Java...
    java -version 2>&1 | findstr /i version >nul
    if !errorlevel! neq 0 (
        echo [ERRO] Java não encontrado. Instale Java JDK 11+.
        echo        Baixe em: https://adoptium.net/
        pause
        exit /b 1
    )
    java -version 2>&1 | findstr /i version
    echo [OK] Java encontrado
)

:: ─── Modo: Docker ───────────────────────────────────────────────────────────
if "%MODE%"=="docker" (
    echo [*] Verificando Docker...
    docker --version >nul 2>&1
    if !errorlevel! neq 0 (
        echo [ERRO] Docker não encontrado. Instale Docker Desktop em https://docker.com
        pause
        exit /b 1
    )
    docker --version

    echo.
    echo [*] Gerando dados de exemplo...
    cd /d "%BASE_DIR%"
    python samples\generate_sample_data.py

    if !errorlevel! neq 0 (
        echo [ERRO] Falha ao gerar dados de exemplo.
        pause
        exit /b 1
    )

    echo.
    echo [*] Subindo ambiente Docker...
    docker-compose -f "%BASE_DIR%docker\docker-compose.yml" up -d

    echo.
    echo ┌─────────────────────────────────────────────────────────────────┐
    echo │  AMBIENTE DOCKER INICIADO!                                      │
    echo │                                                                  │
    echo │  Jupyter:  http://localhost:8888  (token: opencode)              │
    echo │  Spark UI: http://localhost:8080                                │
    echo │  Airflow:  http://localhost:8081  (admin/admin)                 │
    echo │  Kafka:    localhost:9092                                       │
    echo │                                                                  │
    echo │  Para executar o pipeline:                                      │
    echo │    docker exec lakehouse-spark-master spark-submit               │
    echo │      --packages io.delta:delta-spark_2.12:3.2.0                  │
    echo │      /opt/scripts/silver/silver_transform.py                     │
    echo │                                                                  │
    echo │  Para parar tudo: docker-compose -f docker/docker-compose.yml down │
    echo └─────────────────────────────────────────────────────────────────┘

    goto :fim
)

:: ─── Modo: Local ───────────────────────────────────────────────────────────
if "%MODE%"=="local" (
    echo.
    echo [*] Instalando dependências Python...
    cd /d "%BASE_DIR%"
    pip install -r requirements.txt
    if !errorlevel! neq 0 (
        echo [AVISO] Algumas dependências podem falhar. Verifique Java e Spark.
    )

    echo.
    echo [*] Gerando dados de exemplo...
    python samples\generate_sample_data.py
    if !errorlevel! neq 0 (
        echo [ERRO] Falha ao gerar dados.
        pause
        exit /b 1
    )

    echo.
    echo [*] Executando pipeline completo de dados...
    echo.
    echo Passo 1/4: Ingestao CSV para Bronze...
    python -c "import sys; sys.path.insert(0,'.'); exec(open('scripts/ingestion/ingest_csv.py').read())" 2>nul
    if !errorlevel! neq 0 (
        echo [AVISO] Ingestao CSV depende de PySpark - verificando alternativa...
    )

    echo.
    echo ┌─────────────────────────────────────────────────────────────────┐
    echo │  SETUP CONCLUIDO!                                              │
    echo │                                                                  │
    echo │  Dados brutos gerados em:  data\raw\                           │
    echo │  Pipeline PySpark requer:  Java + PySpark + Delta Lake         │
    echo │                                                                  │
    echo │  Para executar o pipeline completo com PySpark:                 │
    echo │    1. python scripts\ingestion\ingest_csv.py                    │
    echo │    2. python scripts\ingestion\ingest_json.py                   │
    echo │    3. python scripts\silver\silver_transform.py                 │
    echo │    4. python scripts\gold\gold_dimensional.py                  │
    echo │                                                                  │
    echo │  Para explorar os dados no Jupyter:                             │
    echo │    jupyter notebook notebooks\01_exploracao_dados.ipynb        │
    echo │                                                                  │
    echo │  Para executar com Docker (recomendado):                        │
    echo │    setup.bat --docker                                           │
    echo └─────────────────────────────────────────────────────────────────┘

    goto :fim
)

:: ─── Modo: Local com Spark (tenta executar o pipeline) ─────────────────────
if "%MODE%"=="local" (
    echo.
    echo [*] Tentando executar pipeline PySpark...
    echo.
    echo Os scripts PySpark serao executados sequencialmente.
    echo Para execucao completa, verifique se JAVA_HOME esta configurado.
    echo.
    echo Comando completo (execute manualmente se necessario):
    echo.
    echo   set PYSPARK_PYTHON=python
    echo   python scripts/ingestion/ingest_csv.py
    echo   python scripts/ingestion/ingest_json.py
    echo   python scripts/silver/silver_transform.py
    echo   python scripts/gold/gold_dimensional.py
    echo   python scripts/quality/run_quality_checks.py
)

:fim
echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║  Setup concluido!                                   ║
echo ║  Documentacao em: docs\                             ║
echo ║  Configure o dominio em: config\domain_config.yaml  ║
echo ╚══════════════════════════════════════════════════════╝
echo.
pause
