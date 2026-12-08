FROM python:3.11-slim-bookworm

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["bash", "-lc", "python ingest/load_raw.py && cd dbt_project && dbt run --profiles-dir . && dbt test --profiles-dir ."]