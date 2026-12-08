# Projeto 05 — Data Warehouse com dbt

Warehouse analítico local com **dbt Core + DuckDB**: ingestão raw → staging → intermediate → marts, com testes, relacionamentos e métricas de receita.

> Este projeto faz parte do portfólio do curso [Data Engineer Help](https://dataengineer.help/).

## Objetivo

Demonstrar modelagem dimensional/analytics engineering com dbt: camadas, materializações, testes de qualidade e documentação gerada — 100% free/local.

## Arquitetura

```mermaid
flowchart TD
  I[ingest/load_raw.py] --> R[(DuckDB raw.*)]
  R --> S[staging views]
  S --> N[intermediate int_order_lines]
  N --> M1[marts.fct_orders]
  N --> M2[marts.dim_customers]
  N --> M3[marts.mart_monthly_revenue]
  M1 --> T[dbt test + docs]
  M2 --> T
  M3 --> T
```

## Stack e justificativa

| Tecnologia | Motivo |
|---|---|
| dbt Core | Transformações SQL versionadas, testes e docs |
| DuckDB | Warehouse embarcado zero-ops (alternativa free ao Postgres) |
| pandas | Bootstrap das tabelas raw |
| Docker (opcional) | Execução one-shot reproduzível |

## Estrutura

```text
projeto-05-data-warehouse-dbt/
├── ingest/load_raw.py
├── dbt_project/
│   ├── models/{staging,intermediate,marts}
│   ├── tests/
│   ├── seeds/
│   ├── dbt_project.yml
│   └── profiles.yml
├── docker-compose.yml
└── tests/
```

## Pré-requisitos

- Python 3.11+
- Docker opcional

## Setup e execução (host)

```powershell
cd projeto-05-data-warehouse-dbt
copy .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python ingest\load_raw.py
cd dbt_project
dbt seed --profiles-dir .
dbt run --profiles-dir .
dbt test --profiles-dir .
dbt docs generate --profiles-dir .
```

Consultar:

```powershell
python -c "import duckdb; c=duckdb.connect('data/warehouse.duckdb'); print(c.sql('select * from marts.mart_monthly_revenue order by month_start').df())"
```

## Docker

```powershell
docker compose run --rm dbt
```

## Testes Python

```powershell
pytest -q
```

## Métricas / exemplos

- Receita reconhecida apenas em pedidos `completed`
- Lifetime value por cliente (`dim_customers.lifetime_revenue`)
- Receita mensal por categoria e país (`mart_monthly_revenue`)

## Melhorias futuras

- Snapshots SCD2 para clientes
- Pacote `dbt_utils` / `dbt_expectations`
- CI com `dbt build`
- Migrar target para Postgres se necessário
