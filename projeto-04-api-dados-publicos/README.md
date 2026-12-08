# Projeto 04 — API de Dados Públicos

Ingestão de dados públicos de países (fonte primária estável [mledoze/countries](https://github.com/mledoze/countries), com fallback REST Countries + sample offline), limpeza/persistência em PostgreSQL e exposição via **FastAPI** com paginação, filtros, Swagger e healthcheck.

> Este projeto faz parte do portfólio do curso [Data Engineer Help](https://dataengineer.help/).

## Objetivo

Mostrar o padrão “API pública → warehouse operacional → API de consumo” com contratos claros, logs e Docker Compose reproduzível.

## Arquitetura

```mermaid
flowchart LR
  A[REST Countries API] --> B[Ingest + Clean]
  B --> C[(PostgreSQL)]
  C --> D[FastAPI /api/v1]
  D --> E[Swagger /docs]
```

## Stack e justificativa

| Tecnologia | Motivo |
|---|---|
| FastAPI | OpenAPI/Swagger nativo, tipagem, performance |
| PostgreSQL | Persistência relacional com upsert por `cca2` |
| httpx | Cliente HTTP moderno para ingestão |
| Docker Compose | API + DB sobem juntos |

## Estrutura

```text
projeto-04-api-dados-publicos/
├── app/{main,api,ingest,db,config}.py
├── sql/01_schema.sql
├── docker-compose.yml
├── Dockerfile
└── tests/
```

## Pré-requisitos

- Docker Desktop
- Python 3.11+ (testes / ingest local)
- Portas 5434 (Postgres) e 8000 (API)

## Executar com Docker

```powershell
cd projeto-04-api-dados-publicos
copy .env.example .env
docker compose up -d --build
```

- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health
- Countries: http://localhost:8000/api/v1/countries?page=1&page_size=10&region=Americas

O container `api` roda a ingestão na subida e sobe o Uvicorn.

## Executar ingest + API no host

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
docker compose up -d postgres
python -m app.ingest.run_ingest
uvicorn app.main:app --reload --port 8000
```

## Testes

```powershell
pytest -q
```

## Exemplos

```powershell
curl "http://localhost:8000/api/v1/countries?q=Bra&page_size=5"
curl "http://localhost:8000/api/v1/countries/BR"
```

## Fluxo de dados

1. Fetch da região configurada (`INGEST_REGION`, default `americas`) com fallback sample offline.
2. Clean: tipagem, capital, currencies/languages flatten, dedupe por `cca2`.
3. Upsert em `public_data.countries` + auditoria em `ingest_runs`.
4. API REST com filtros `region`, `q`, `min_population` e paginação.

## Melhorias futuras

- Auth (API key) para escrita / reingest
- Cache Redis
- Mais fontes (Open-Meteo por capital)
- Contratos OpenAPI versionados
