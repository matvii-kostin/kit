"""
Чтение курсов/материалов/блаттов из Supabase (PostgREST).

Использует SUPABASE_URL + SUPABASE_ANON_KEY (или SERVICE_ROLE как fallback).
"""

from __future__ import annotations

import os
import re
from functools import lru_cache
from typing import Any

import httpx

# Акцентные цвета UI (в таблице courses цвета нет)
COURSE_COLORS: dict[str, str] = {
    "tgi": "#2AABEE",
    "bs": "#34C759",
    "ro": "#FF9500",
    "la2": "#AF52DE",
    "gwt": "#FF2D55",
}

COURSE_CODES: dict[str, str] = {
    "tgi": "TGI",
    "bs": "Betriebssysteme",
    "ro": "Rechnerorganisation",
    "la2": "LA2",
    "gwt": "GWT",
}


def parse_first_page(slides: str | None) -> int | None:
    """
    Берёт первый номер страницы из строк вида '19-20, 27, 29-33' или '3'.
    """
    if not slides:
        return None
    m = re.search(r"\d+", slides)
    if not m:
        return None
    return int(m.group(0))


def with_page_anchor(url: str | None, slides: str | None) -> str | None:
    if not url:
        return None
    page = parse_first_page(slides)
    if page is None:
        return url
    # убрать старый #page= если есть
    base = url.split("#", 1)[0]
    return f"{base}#page={page}"


@lru_cache(maxsize=1)
def _config() -> tuple[str, str]:
    url = (os.getenv("SUPABASE_URL") or "").strip().rstrip("/")
    key = (
        (os.getenv("SUPABASE_ANON_KEY") or "").strip()
        or (os.getenv("SUPABASE_SERVICE_ROLE_KEY") or "").strip()
    )
    if not url or not key:
        raise RuntimeError(
            "Set SUPABASE_URL and SUPABASE_ANON_KEY (or SERVICE_ROLE_KEY) in env"
        )
    return url, key


def _client() -> httpx.Client:
    url, key = _config()
    return httpx.Client(
        base_url=url,
        headers={
            "Authorization": f"Bearer {key}",
            "apikey": key,
            "Accept": "application/json",
        },
        timeout=30.0,
    )


def _get(path: str, params: dict[str, str] | None = None) -> Any:
    with _client() as http:
        resp = http.get(f"/rest/v1/{path}", params=params or {})
        if resp.status_code >= 400:
            raise RuntimeError(f"Supabase {path}: HTTP {resp.status_code} {resp.text[:300]}")
        return resp.json()


def fetch_courses() -> list[dict[str, Any]]:
    rows = _get("courses", {"select": "id,name", "order": "id.asc"})
    result = []
    for row in rows:
        cid = row["id"]
        result.append(
            {
                "id": cid,
                "code": COURSE_CODES.get(cid, cid.upper()),
                "title": row["name"],
                "color": COURSE_COLORS.get(cid, "#2AABEE"),
            }
        )
    return result


def fetch_course(course_id: str) -> dict[str, Any] | None:
    rows = _get(
        "courses",
        {"select": "id,name", "id": f"eq.{course_id}", "limit": "1"},
    )
    if not rows:
        return None
    row = rows[0]
    return {
        "id": row["id"],
        "code": COURSE_CODES.get(row["id"], row["id"].upper()),
        "title": row["name"],
        "color": COURSE_COLORS.get(row["id"], "#2AABEE"),
    }


def fetch_materials_for_course(course_id: str) -> list[dict[str, Any]]:
    return _get(
        "materials",
        {
            "select": "*",
            "course_id": f"eq.{course_id}",
            "order": "sort_order.asc",
        },
    )


def fetch_blaetter_for_course(course_id: str) -> list[dict[str, Any]]:
    return _get(
        "ubungsblatter",
        {
            "select": "*",
            "course_id": f"eq.{course_id}",
            "order": "number.asc",
        },
    )


def fetch_material_row(material_id: str) -> dict[str, Any] | None:
    rows = _get(
        "materials",
        {"select": "*", "id": f"eq.{material_id}", "limit": "1"},
    )
    return rows[0] if rows else None


def fetch_blatt_row(blatt_id: str) -> dict[str, Any] | None:
    rows = _get(
        "ubungsblatter",
        {"select": "*", "id": f"eq.{blatt_id}", "limit": "1"},
    )
    return rows[0] if rows else None


def material_titles_map(course_id: str) -> dict[str, str]:
    """id → title для резолва prerequisite-карточек."""
    rows = fetch_materials_for_course(course_id)
    return {r["id"]: r["title"] for r in rows}
