# Projeto 01 — ETL de Vendas de Jogos

Pipeline ETL end-to-end que ingere dados públicos de vendas de videogames, aplica qualidade/transformação e carrega um modelo dimensional (estrela) em PostgreSQL.

> Este projeto faz parte do portfólio do curso [Data Engineer Help](https://dataengineer.help/).

## Objetivo

Demonstrar práticas de engenharia de dados em um fluxo clássico **Extract → Validate → Transform → Load**:

- ingestão reprodutível (sample offline ou download público)
- validação com gates de qualidade (hard/soft)
- limpeza e padronização tipada
- modelagem dimensional (dims + fact)
- carga idempotente em PostgreSQL
- consultas analíticas SQL

## Arquitetura

```mermaid
flowchart LR
  A[Raw CSV<br/>vgsales] --> B[Extract]
  B --> C[Validate]
  C --> D[Transform]
  D --> E[Processed Parquet/CSV]
  D --> F[PostgreSQL<br/>analytics schema]
  F --> G[SQL Views / Analysis]
```

```mermaid
erDiagram
  DIM_GAME ||--o{ FACT_SALES : has
  DIM_PLATFORM ||--o{ FACT_SALES : sold_on
  DIM_PUBLISHER ||--o{ FACT_SALES : published_by
  DIM_YEAR ||--o{ FACT_SALES : released_in
  DIM_GENRE ||--o{ DIM_GAME : categorizes
```

## Stack e justificativa

| Tecnologia | Papel |
|---|---|
| Python + Pandas | Transformações tabulares e validação |
| PostgreSQL 16 | Warehouse relacional local |
| SQLAlchemy + psycopg2 | Conexão e carga tipada |
| Docker Compose | Postgres reproduzível sem instalação manual |
| pytest | Testes de transformações críticas |

## Estrutura de pastas

```text
projeto-01-etl-vendas-jogos/
├── data/raw|processed/
├── logs/
├── scripts/download_data.py
├── sql/01_schema.sql
├── sql/02_analysis.sql
├── src/
│   ├── config.py
│   ├── logging_setup.py
│   ├── run_pipeline.py
│   ├── db/connection.py
│   └── etl/{extract,validate,transform,load,sample_data}.py
├── tests/
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── run_pipeline.py
```

## Pré-requisitos

- Python 3.11+
- Docker Desktop (para PostgreSQL)

## Setup

```powershell
cd projeto-01-etl-vendas-jogos
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Dados

```powershell
# Offline (recomendado)
python scripts/download_data.py --sample-only --force

# Tenta mirrors públicos; fallback para sample
python scripts/download_data.py --force
```

Schema compatível com o dataset clássico Kaggle *Video Game Sales*. Não exige conta Kaggle.

Se nenhum CSV existir, o próprio `extract` gera o sample automaticamente.

## Execução

```powershell
docker compose up -d
python run_pipeline.py
```

Somente transform:

```powershell
python run_pipeline.py --skip-load
```

## Testes

```powershell
pytest -q
```

## Fluxo de dados

1. **Extract** — lê/gera `data/raw/vgsales.csv`
2. **Validate** — bloqueia Name/Platform nulos ou dataset vazio; avisa sobre anos inválidos, vendas negativas e duplicatas
3. **Transform** — normaliza texto, tipa vendas, corrige `Global_Sales`, deduplica no grain negócio
4. **Load** — upsert dims + truncate/insert fact em `analytics.*`
5. **Analyze** — views e queries em `sql/02_analysis.sql`

## Consultas de exemplo

```sql
SELECT * FROM analytics.v_sales_by_platform LIMIT 5;
SELECT * FROM analytics.v_sales_by_genre;
SELECT * FROM analytics.v_top_publishers;
```

## Observabilidade

- Logs JSON em stdout e `logs/etl.log`
- Summary impresso ao final do pipeline (`raw_rows`, `clean_rows`, `loaded_fact_rows`)

## Melhorias futuras

- Carga incremental (CDC / hash de linha)
- Data contracts (Pandera / Great Expectations)
- Orquestração via Airflow (Projeto 02)
- Quarantine table para rejeitados

## Status

Implementado para execução local com Docker + sample offline.
