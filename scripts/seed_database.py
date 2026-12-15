"""
Сид PostgreSQL (Supabase) из course_index.json + scripts/uploaded_urls.json.

Не трогает Storage — только таблицы courses / materials / ubungsblatter.

Перед запуском выполни supabase/schema.sql в SQL Editor.

Пример:
  python scripts/seed_database.py
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# Нормализация ключей — та же логика, что в upload_pdfs.py
from upload_pdfs import normalize_storage_key  # noqa: E402

MATERIAL_TYPE_MAP = {
    "vorlesungen": "vorlesung",
    "ubungen": "ubung",
    "tutoriums": "tutorium",
}


# ---------------------------------------------------------------------------
# URL lookup
# ---------------------------------------------------------------------------

def build_url_lookup(uploaded: dict[str, Any]) -> dict[str, str]:
    """
    Несколько ключей → один public URL:
      - исходный относительный путь (BS/...)
      - нормализованный ключ Storage
      - вариант с префиксом base/
    """
    urls: dict[str, str] = dict(uploaded.get("urls") or {})
    keys: dict[str, str] = dict(uploaded.get("keys") or {})

    lookup: dict[str, str] = {}

    def add(path: str, url: str) -> None:
        variants = {
            path.replace("\\", "/"),
            path.replace("\\", "/").lstrip("./"),
            normalize_storage_key(path.replace("\\", "/")),
        }
        # base/ префикс
        for v in list(variants):
            variants.add(f"base/{v}")
            if v.lower().startswith("base/"):
                variants.add(v[5:])
        for v in variants:
            lookup[v] = url
            lookup[v.lower()] = url

    for rel, url in urls.items():
        add(rel, url)
        storage_key = keys.get(rel) or normalize_storage_key(rel)
        add(storage_key, url)

    return lookup


def resolve_url(lookup: dict[str, str], file_path: str | None, label: str) -> str | None:
    if file_path is None:
        return None
    raw = file_path.replace("\\", "/").strip()
    if not raw:
        return None

    candidates = [
        raw,
        raw.lstrip("./"),
        raw[5:] if raw.lower().startswith("base/") else raw,
        normalize_storage_key(raw),
        normalize_storage_key(raw[5:] if raw.lower().startswith("base/") else raw),
    ]

    for c in candidates:
        if c in lookup:
            return lookup[c]
        if c.lower() in lookup:
            return lookup[c.lower()]

    print(f"  WARNING: URL not found for {label}: {file_path}", file=sys.stderr)
    return None


def sort_order_from_local_id(local_id: str, fallback: int) -> int:
    m = re.search(r"(\d+)$", local_id)
    if m:
        return int(m.group(1))
    return fallback


# ---------------------------------------------------------------------------
# Transform index → rows
# ---------------------------------------------------------------------------

def transform(
    index: dict[str, Any],
    lookup: dict[str, str],
) -> tuple[list[dict], list[dict], list[dict]]:
    courses_rows: list[dict[str, Any]] = []
    materials_rows: list[dict[str, Any]] = []
    blaetter_rows: list[dict[str, Any]] = []

    for course in index.get("courses") or []:
        course_id = course["course_id"]
        courses_rows.append(
            {
                "id": course_id,
                "name": course["course_name"],
            }
        )

        materials = course.get("materials") or {}
        for group_key, db_type in MATERIAL_TYPE_MAP.items():
            items = materials.get(group_key) or []
            for i, item in enumerate(items):
                local_id = item["id"]
                db_id = f"{course_id}_{local_id}"
                file_url = resolve_url(
                    lookup,
                    item.get("file_path"),
                    f"material {db_id}",
                )
                if not file_url:
                    continue

                topics = item.get("topics")
                if topics is None:
                    topics = []

                materials_rows.append(
                    {
                        "id": db_id,
                        "course_id": course_id,
                        "local_id": local_id,
                        "type": db_type,
                        "title": item.get("title") or local_id,
                        "summary": item.get("summary"),
                        "file_url": file_url,
                        "topics": topics,
                        "sort_order": sort_order_from_local_id(local_id, i + 1),
                    }
                )

        for blatt in course.get("ubungsblatter") or []:
            local_blatt_id = blatt["id"]  # blatt_01
            db_id = f"{course_id}_{local_blatt_id}"
            blatt_url = resolve_url(
                lookup,
                blatt.get("blatt_file"),
                f"blatt {db_id}",
            )
            if not blatt_url:
                continue

            solution_url = resolve_url(
                lookup,
                blatt.get("solution_file"),
                f"solution {db_id}",
            )

            enriched_tasks: list[dict[str, Any]] = []
            for task in blatt.get("tasks") or []:
                readings: list[dict[str, Any]] = []
                for ref in task.get("recommended_reading") or []:
                    mid = ref.get("material_id") or ""
                    material_db_id = f"{course_id}_{mid}" if mid else None
                    file_url = resolve_url(
                        lookup,
                        ref.get("file_path"),
                        f"reading {db_id}/{mid}",
                    )
                    readings.append(
                        {
                            "material_id": mid,
                            "material_db_id": material_db_id,
                            "type": ref.get("type"),
                            "file_path": ref.get("file_path"),
                            "file_url": file_url,
                            "slides": ref.get("slides"),
                            "reason": ref.get("reason"),
                        }
                    )
                enriched_tasks.append(
                    {
                        **task,
                        "recommended_reading": readings,
                    }
                )

            blaetter_rows.append(
                {
                    "id": db_id,
                    "course_id": course_id,
                    "number": int(blatt["number"]),
                    "title": blatt.get("title") or local_blatt_id,
                    "blatt_url": blatt_url,
                    "solution_url": solution_url,
                    "overview": blatt.get("overview"),
                    "tasks": enriched_tasks,
                }
            )

    return courses_rows, materials_rows, blaetter_rows


# ---------------------------------------------------------------------------
# PostgREST upsert (работает с JWT и sb_secret_)
# ---------------------------------------------------------------------------

def upsert(
    http: httpx.Client,
    base_url: str,
    table: str,
    rows: list[dict[str, Any]],
    *,
    on_conflict: str = "id",
    chunk_size: int = 50,
) -> None:
    if not rows:
        print(f"  {table}: nothing to upsert")
        return

    endpoint = f"{base_url}/rest/v1/{table}"
    params = {"on_conflict": on_conflict}
    headers = {
        "Prefer": "resolution=merge-duplicates,return=minimal",
        "Content-Type": "application/json",
    }

    total = len(rows)
    for start in range(0, total, chunk_size):
        chunk = rows[start : start + chunk_size]
        resp = http.post(endpoint, params=params, headers=headers, json=chunk)
        if resp.status_code >= 400:
            raise RuntimeError(
                f"Upsert {table} failed HTTP {resp.status_code}: {resp.text[:500]}"
            )
        print(f"  {table}: upserted {min(start + len(chunk), total)}/{total}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed Supabase tables from course_index.json")
    parser.add_argument(
        "--index",
        default="course_index.json",
        help="Path to course_index.json (default: repo root)",
    )
    parser.add_argument(
        "--urls",
        default="scripts/uploaded_urls.json",
        help="Path to uploaded_urls.json",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Transform and print counts, do not write to DB",
    )
    args = parser.parse_args()

    load_dotenv(REPO_ROOT / ".env")
    supabase_url = (os.getenv("SUPABASE_URL") or "").strip().rstrip("/")
    service_key = (os.getenv("SUPABASE_SERVICE_ROLE_KEY") or "").strip()

    if not args.dry_run and (not supabase_url or not service_key):
        print("ERROR: Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in .env", file=sys.stderr)
        return 1

    index_path = (REPO_ROOT / args.index).resolve()
    urls_path = (REPO_ROOT / args.urls).resolve()

    if not index_path.is_file():
        print(f"ERROR: missing {index_path}", file=sys.stderr)
        return 1
    if not urls_path.is_file():
        print(f"ERROR: missing {urls_path}", file=sys.stderr)
        return 1

    index = json.loads(index_path.read_text(encoding="utf-8"))
    uploaded = json.loads(urls_path.read_text(encoding="utf-8"))
    lookup = build_url_lookup(uploaded)

    courses, materials, blaetter = transform(index, lookup)

    print(f"Prepared: {len(courses)} courses, {len(materials)} materials, {len(blaetter)} ubungsblatter")

    if args.dry_run:
        print("Dry run — nothing written.")
        return 0

    headers = {
        "Authorization": f"Bearer {service_key}",
        "apikey": service_key,
    }

    with httpx.Client(base_url=supabase_url, headers=headers, timeout=120.0) as http:
        print("Upserting courses…")
        upsert(http, supabase_url, "courses", courses)
        print("Upserting materials…")
        upsert(http, supabase_url, "materials", materials)
        print("Upserting ubungsblatter…")
        upsert(http, supabase_url, "ubungsblatter", blaetter)

    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
