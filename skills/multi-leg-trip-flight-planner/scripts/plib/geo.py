"""Airport data and great-circle distances."""

from __future__ import annotations

import csv
import math
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "airports.csv"
EARTH_RADIUS_KM = 6371.0


class UnknownAirport(KeyError):
    """An airport code that is not in airports.csv or in the trip's extra airports."""


@lru_cache(maxsize=1)
def _base_airports() -> dict[str, dict]:
    with open(DATA, encoding="utf-8") as f:
        return {
            row["iata"]: {
                "iata": row["iata"],
                "city_code": row["city_code"],
                "name": row["name"],
                "country": row["country"],
                "lat": float(row["lat"]),
                "lon": float(row["lon"]),
            }
            for row in csv.DictReader(f)
        }


class Airports:
    """Airport lookup. `extra` holds airports that the model added for this trip."""

    def __init__(self, extra: dict[str, dict] | None = None):
        self._rows = dict(_base_airports())
        for code, row in (extra or {}).items():
            self._rows[code] = {"iata": code, "city_code": row.get("city_code", code), **row}

    def __contains__(self, code: str) -> bool:
        return code in self._rows

    def get(self, code: str) -> dict:
        try:
            return self._rows[code]
        except KeyError:
            raise UnknownAirport(code) from None

    def missing(self, codes) -> list[str]:
        return sorted({c for c in codes if c and c not in self._rows})

    def city(self, code: str) -> str:
        return self.get(code)["city_code"]

    def main_airport_for_city(self, city_code: str) -> str | None:
        """The first airport listed for a city code, or None if the code is not a city code."""
        if city_code in self._rows and self._rows[city_code]["city_code"] == city_code:
            return None  # Already an airport code.
        for row in self._rows.values():
            if row["city_code"] == city_code:
                return row["iata"]
        return None

    def distance_km(self, a: str, b: str) -> float:
        pa, pb = self.get(a), self.get(b)
        return haversine_km(pa["lat"], pa["lon"], pb["lat"], pb["lon"])


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))
