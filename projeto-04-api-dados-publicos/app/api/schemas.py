from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class CountryOut(BaseModel):
    country_id: int
    cca2: str
    cca3: str | None = None
    name_common: str
    name_official: str | None = None
    region: str | None = None
    subregion: str | None = None
    capital: str | None = None
    population: int | None = None
    area_km2: float | None = None
    currencies: str | None = None
    languages: str | None = None
    lat: float | None = None
    lon: float | None = None
    ingested_at: datetime | None = None


class PaginatedCountries(BaseModel):
    total: int
    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)
    items: list[CountryOut]


class HealthOut(BaseModel):
    status: str
    database: str