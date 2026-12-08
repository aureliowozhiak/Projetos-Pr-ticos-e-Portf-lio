# Projeto 03 — Lakehouse End-to-End (PySpark + Delta)

Pipeline medallion **Bronze → Silver → Gold** com PySpark e Delta Lake. Execução local via Docker (JDK 17) — caminho recomendado no Windows — e notas para Databricks Community Edition.

> Este projeto faz parte do portfólio do curso [Data Engineer Help](https://dataengineer.help/).

## Objetivo

- Landing zone com CSV de pedidos ecommerce
- Bronze Delta (landing + metadados de ingestão)
- Silver tipado, filtrado e com MERGE incremental
- Gold marts (daily_sales, customer_metrics)
- Camada SQL analítica sobre Delta

## Arquitetura

```mermaid
flowchart LR
  A[data/landing/*.csv] --> B[Bronze Delta orders]
  B --> C[Silver Delta orders]
  C --> D[Gold daily_sales]
  C --> E[Gold customer_metrics]
  D --> F[Spark SQL]
```

## Stack

| Tecnologia | Motivo |
|---|---|
| PySpark 3.5 | Mesma API usada em Databricks |
| Delta Lake 3.2 | ACID, schema evolution, MERGE |
| Docker + Temurin 17 | Evita Java 21+ no host Windows |
| Sample orders | Dataset determinístico offline |

## Execução (Docker)

```powershell
cd projeto-03-databricks-end-to-end
Copy-Item .env.example .env
docker compose run --rm --build lakehouse
```

## Testes (host)

```powershell
pip install -r requirements-host.txt
pytest -q
```

## Status

Implementado; E2E validado via Docker com Java 17.
