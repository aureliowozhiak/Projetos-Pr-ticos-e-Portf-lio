from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import text

from app.api.schemas import CountryOut, HealthOut, PaginatedCountries
from app.db.session import get_engine

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health", response_model=HealthOut, tags=["ops"])
def health() -> HealthOut:
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return HealthOut(status="ok", database="up")
    except Exception as exc:  # noqa: BLE001
        logger.exception("health_check_failed")
        raise HTTPException(status_code=503, detail=f"database down: {exc}") from exc


@router.get("/countries", response_model=PaginatedCountries, tags=["countries"])
def list_countries(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    region: str | None = Query(None, description="Filter by region (e.g. Americas)"),
    q: str | None = Query(None, description="Search in common name"),
    min_population: int | None = Query(None, ge=0),
) -> PaginatedCountries:
    filters = ["1=1"]
    params: dict = {"limit": page_size, "offset": (page - 1) * page_size}
    if region:
        filters.append("region ILIKE :region")
        params["region"] = region
    if q:
        filters.append("name_common ILIKE :q")
        params["q"] = f"%{q}%"
    if min_population is not None:
        filters.append("population >= :min_population")
        params["min_population"] = min_population

    where = " AND ".join(filters)
    sql_count = text(f"SELECT COUNT(*) FROM public_data.countries WHERE {where}")
    sql_items = text(
        f"""
        SELECT * FROM public_data.countries
        WHERE {where}
        ORDER BY population DESC NULLS LAST, name_common
        LIMIT :limit OFFSET :offset
        """
    )

    try:
        with get_engine().connect() as conn:
            total = int(conn.execute(sql_count, params).scalar_one())
            rows = conn.execute(sql_items, params).mappings().all()
    except Exception as exc:  # noqa: BLE001
        logger.exception("list_countries_failed")
        raise HTTPException(status_code=500, detail="Failed to query countries") from exc

    items = [CountryOut(**dict(r)) for r in rows]
    return PaginatedCountries(total=total, page=page, page_size=page_size, items=items)


@router.get("/countries/{cca2}", response_model=CountryOut, tags=["countries"])
def get_country(cca2: str) -> CountryOut:
    code = cca2.strip().upper()
    try:
        with get_engine().connect() as conn:
            row = (
                conn.execute(
                    text("SELECT * FROM public_data.countries WHERE cca2 = :cca2"),
                    {"cca2": code},
                )
                .mappings()
                .first()
            )
    except Exception as exc:  # noqa: BLE001
        logger.exception("get_country_failed")
        raise HTTPException(status_code=500, detail="Failed to query country") from exc

    if not row:
        raise HTTPException(status_code=404, detail=f"Country {code} not found")
    return CountryOut(**dict(row))