# Projeto 02 — Airflow + BigQuery (com modo local)

Orquestração de um pipeline de ingestão COVID-19 (JHU CSSE) com Apache Airflow. O **modo padrão é local** (DuckDB como warehouse), permitindo execução completa sem GCP pago. BigQuery permanece como sink opcional.

> Este projeto faz parte do portfólio do curso [Data Engineer Help](https://dataengineer.help/).

## Objetivo

Mostrar orquestração production-like: DAG com retries, timeout, failure callback, logs, separação ingest→transform→load, e abstração de warehouse (DuckDB ↔ BigQuery).

## Arquitetura

```mermaid
flowchart TD
  A[JHU COVID CSV<br/>GitHub raw / sample] --> B[Airflow Task: ingest]
  B --> C[Airflow Task: transform + load]
  C --> D{PIPELINE_MODE}
  D -->|local| E[(DuckDB<br/>analytics.*)]
  D -->|bigquery| F[(BigQuery<br/>dataset)]
  E --> G[SQL analytics]
  F --> G
```

## Stack e justificativa

| Tecnologia | Motivo |
|---|---|
| Apache Airflow 2.9 | Orquestração, retries, scheduling, observabilidade |
| LocalExecutor + Postgres | Executor realista sem Celery/Redis |
| DuckDB | Warehouse analítico local zero-cloud |
| google-cloud-bigquery | Sink opcional compatível com o brief |
| pandas / pyarrow | Transformações tabulares e I/O |
| Docker Compose | Stack reproduzível |

## Estrutura

```text
projeto-02-airflow-bigquery/
├── dags/covid_pipeline_dag.py
├── src/{ingest,transform,warehouse,pipeline,config}.py
├── scripts/run_local_pipeline.py
├── scripts/query_local_warehouse.py
├── docker-compose.yml
├── Dockerfile
├── tests/
└── data/{raw,warehouse}/
```

## Pré-requisitos

- Docker Desktop
- Python 3.11+ (para modo local sem Airflow)
- ~4GB RAM livres para o stack Airflow

## Setup local (sem Airflow — recomendado para validar lógica)

```powershell
cd projeto-02-airflow-bigquery
copy .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install pandas numpy pyarrow duckdb python-dotenv requests pytest pytest-cov
python scripts\run_local_pipeline.py
python scripts\query_local_warehouse.py
pytest -q
```

## Setup Airflow via Docker

```powershell
cd projeto-02-airflow-bigquery
copy .env.example .env
docker compose build
docker compose up -d
```

UI: http://localhost:8080 — user `admin` / password `admin`.

Unpause a DAG `covid_confirmed_to_warehouse` e dispare um Trigger.

```powershell
docker compose exec airflow-scheduler airflow dags trigger covid_confirmed_to_warehouse
docker compose logs -f airflow-scheduler
```

## Modo BigQuery (opcional)

1. Defina `PIPELINE_MODE=bigquery`, `BQ_PROJECT_ID`, e `GOOGLE_APPLICATION_CREDENTIALS`.
2. Reexecute o pipeline / DAG.
3. Sem credenciais válidas, use sempre `PIPELINE_MODE=local`.

## Testes

```powershell
pytest -q
```

## Consultas de exemplo (DuckDB)

```sql
SELECT country, max_confirmed, total_new_cases
FROM analytics.covid_country_summary
ORDER BY max_confirmed DESC
LIMIT 10;
```

## Fluxo de dados

1. Download do CSV wide (ou sample offline).
2. Melt para formato tidy (country, date, confirmed).
3. Agregação diária por país + `new_cases`.
4. Summary por país.
5. Persistência em `analytics.*` (DuckDB ou BQ).

## Melhorias futuras

- Data quality sensors / Great Expectations
- Particionamento por data no BigQuery
- Alertas Slack/email no `on_failure_callback`
- Separar transform e load em tasks distintas com XCom
