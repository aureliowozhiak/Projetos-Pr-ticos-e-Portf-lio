# Portfólio de Engenharia de Dados

Repositório com **5 projetos end-to-end** de Engenharia de Dados, focados em pipelines reproduzíveis, modelagem, qualidade, orquestração e analytics — todos executáveis localmente **sem serviços pagos**.

> Este portfólio faz parte do curso [Data Engineer Help](https://dataengineer.help/).

## Objetivo

Demonstrar, de forma prática e auditável, competências de Data Engineering exigidas em processos seletivos: ETL, orquestração, lakehouse, APIs de dados e dbt.

## Projetos

| # | Projeto | Descrição curta | Status |
|---|---------|-----------------|--------|
| 01 | [ETL Vendas de Jogos](./projeto-01-etl-vendas-jogos/) | Pandas → PostgreSQL dimensional, Docker, SQL analytics | ✅ Runnable |
| 02 | [Airflow + BigQuery (local DuckDB)](./projeto-02-airflow-bigquery/) | DAG Airflow, ingest COVID, warehouse DuckDB/BQ | ✅ Runnable (local mode) |
| 03 | [Lakehouse Spark + Delta](./projeto-03-databricks-end-to-end/) | Medallion Bronze/Silver/Gold com PySpark + Delta | ✅ Runnable (Docker) |
| 04 | [API de Dados Públicos](./projeto-04-api-dados-publicos/) | REST Countries → Postgres → FastAPI/Swagger | ✅ Runnable |
| 05 | [Data Warehouse dbt](./projeto-05-data-warehouse-dbt/) | dbt Core + DuckDB staging/intermediate/marts | ✅ Runnable |

## Stack (visão geral)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Airflow-017CEE?style=flat&logo=apacheairflow&logoColor=white)
![Apache Spark](https://img.shields.io/badge/Spark-E25A1C?style=flat&logo=apachespark&logoColor=white)
![Delta Lake](https://img.shields.io/badge/Delta%20Lake-00ADD8?style=flat)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-FF694B?style=flat&logo=dbt&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?style=flat&logo=duckdb&logoColor=black)

## Ordem de estudo recomendada

1. **Projeto 01** — fundamentos de ETL e modelo dimensional  
2. **Projeto 04** — APIs e contratos de consumo  
3. **Projeto 05** — analytics engineering com dbt  
4. **Projeto 02** — orquestração e retries  
5. **Projeto 03** — lakehouse / Spark / Delta  

## Como clonar e navegar

```powershell
git clone https://github.com/aureliowozhiak/Projetos-Pr-ticos-e-Portf-lio.git
cd Projetos-Pr-ticos-e-Portf-lio
```

Cada pasta `projeto-0X-*` é **independente** (deps, Docker, README próprios). Siga o README interno para setup, testes e queries.

## Princípios do portfólio

- Reproduzível sem cloud paga (modos local / sample / Docker)
- Separação de responsabilidades e logs estruturados
- Testes automatizados das regras críticas
- Arquitetura documentada com diagramas Mermaid
