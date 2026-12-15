"""
Загрузка PDF из локальной папки base/ в Supabase Storage (бакет materials).

Сохраняет структуру подпапок. Базу и course_index.json не трогает.

Пример:
  python scripts/upload_pdfs.py
  python scripts/upload_pdfs.py --source-dir base
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

from dotenv import load_dotenv
import os

# ---------------------------------------------------------------------------
# Нормализация ключей Storage
# ---------------------------------------------------------------------------

# Supabase Storage отклоняет ключи с пробелами, кириллицей, умлаутами и т.п.
_SAFE_SEGMENT = re.compile(r"[^A-Za-z0-9._\-]+")


def normalize_storage_key(relative_path: str) -> str:
    """
    Преобразует относительный путь (от base/) в безопасный ключ Storage.
    Пример: 'BS/Übungen/blatt 1.pdf' → 'BS/Ubungen/blatt_1.pdf'
    """
    posix = relative_path.replace("\\", "/")
    parts: list[str] = []
    for segment in posix.split("/"):
        if not segment or segment in (".", ".."):
            continue
        # ä → a, ö → o, ü → u, ß → ss (через NFKD + исключения)
        seg = segment.replace("ß", "ss").replace("ẞ", "SS")
        seg = unicodedata.normalize("NFKD", seg)
        seg = "".join(c for c in seg if not unicodedata.combining(c))
        seg = seg.replace(" ", "_")
        seg = _SAFE_SEGMENT.sub("_", seg)
        seg = re.sub(r"_+", "_", seg).strip("._")
        if not seg:
            seg = "file"
        parts.append(seg)
    if not parts:
        raise ValueError(f"Empty storage key for path: {relative_path!r}")
    return "/".join(parts)


def unique_keys(rel_paths: list[str]) -> dict[str, str]:
    """
    Исходный относительный путь → нормализованный ключ.
    При коллизиях добавляет суффикс _2, _3, …
    """
    mapping: dict[str, str] = {}
    used: dict[str, str] = {}  # normalized → first original

    for rel in rel_paths:
        key = normalize_storage_key(rel)
        if key not in used:
            used[key] = rel
            mapping[rel] = key
            continue

        stem, dot, ext = key.rpartition("/")
        name = ext if stem else key
        if name.lower().endswith(".pdf"):
            base_name, suffix = name[:-4], ".pdf"
        else:
            base_name, suffix = name, ""

        n = 2
        while True:
            candidate_name = f"{base_name}_{n}{suffix}"
            candidate = f"{stem}/{candidate_name}" if stem else candidate_name
            if candidate not in used:
                used[candidate] = rel
                mapping[rel] = candidate
                break
            n += 1

    return mapping


def format_size(num_bytes: int) -> str:
    mb = num_bytes / (1024 * 1024)
    if mb >= 0.1:
        return f"{mb:.1f} MB"
    kb = num_bytes / 1024
    return f"{kb:.1f} KB"


# ---------------------------------------------------------------------------
# Upload
# ---------------------------------------------------------------------------

def collect_pdfs(source_dir: Path) -> list[Path]:
    if not source_dir.is_dir():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")
    files = sorted(source_dir.rglob("*.pdf"), key=lambda p: str(p).lower())
    # также подхватим .PDF
    files += sorted(
        (p for p in source_dir.rglob("*.PDF") if p not in files),
        key=lambda p: str(p).lower(),
    )
    return files


def public_url(supabase_url: str, bucket: str, key: str) -> str:
    base = supabase_url.rstrip("/")
    return f"{base}/storage/v1/object/public/{bucket}/{key}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Upload PDFs from base/ to Supabase Storage bucket 'materials'."
    )
    parser.add_argument(
        "--source-dir",
        default="base",
        help="Local folder with PDFs (default: base)",
    )
    parser.add_argument(
        "--bucket",
        default="materials",
        help="Supabase Storage bucket name (default: materials)",
    )
    parser.add_argument(
        "--mapping-out",
        default="scripts/uploaded_urls.json",
        help="Where to write original path → public URL map",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only list files and normalized keys, do not upload",
    )
    args = parser.parse_args()

    # .env из корня репозитория
    repo_root = Path(__file__).resolve().parent.parent
    load_dotenv(repo_root / ".env")

    source_dir = (repo_root / args.source_dir).resolve()
    mapping_out = (repo_root / args.mapping_out).resolve()
    bucket = args.bucket

    supabase_url = os.getenv("SUPABASE_URL", "").strip()
    service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()

    if not args.dry_run and (not supabase_url or not service_key):
        print(
            "ERROR: Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in .env",
            file=sys.stderr,
        )
        return 1

    pdfs = collect_pdfs(source_dir)
    if not pdfs:
        print(f"No PDF files found under {source_dir}")
        return 1

    rel_paths = [p.relative_to(source_dir).as_posix() for p in pdfs]
    key_map = unique_keys(rel_paths)

    print(f"Found {len(pdfs)} PDF(s) in {source_dir}")
    print(f"Bucket: {bucket}")
    if args.dry_run:
        for i, rel in enumerate(rel_paths, 1):
            size = pdfs[i - 1].stat().st_size
            print(f"[{i}/{len(pdfs)}] {rel} → {key_map[rel]} ({format_size(size)})")
        print("Dry run complete — nothing uploaded.")
        return 0

    # Прямой Storage REST API — поддерживает и JWT service_role, и новые sb_secret_ ключи.
    # (supabase-py create_client() отклоняет sb_secret_ как "Invalid API key")
    import httpx

    base = supabase_url.rstrip("/")
    headers_common = {
        "Authorization": f"Bearer {service_key}",
        "apikey": service_key,
        "x-upsert": "true",
    }

    url_map: dict[str, str] = {}
    ok = 0
    failed = 0

    with httpx.Client(timeout=120.0) as http:
        for i, pdf_path in enumerate(pdfs, 1):
            rel = pdf_path.relative_to(source_dir).as_posix()
            key = key_map[rel]
            size = pdf_path.stat().st_size
            endpoint = f"{base}/storage/v1/object/{bucket}/{key}"

            try:
                data = pdf_path.read_bytes()
                response = http.post(
                    endpoint,
                    content=data,
                    headers={
                        **headers_common,
                        "Content-Type": "application/pdf",
                    },
                )
                if response.status_code >= 400:
                    raise RuntimeError(
                        f"HTTP {response.status_code}: {response.text[:300]}"
                    )
                url = public_url(supabase_url, bucket, key)
                url_map[rel] = url
                ok += 1
                print(f"[{i}/{len(pdfs)}] Uploaded: {key} ({format_size(size)})")
            except Exception as exc:  # noqa: BLE001 — пофайловая устойчивость
                failed += 1
                print(
                    f"[{i}/{len(pdfs)}] FAILED: {rel} → {key}: {exc}",
                    file=sys.stderr,
                )

    mapping_out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "bucket": bucket,
        "source_dir": str(source_dir),
        "uploaded": ok,
        "failed": failed,
        # исходный относительный путь от base/ → публичный URL
        "urls": url_map,
        # для отладки: исходный путь → ключ в бакете
        "keys": {rel: key_map[rel] for rel in url_map},
    }
    mapping_out.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"\nDone: {ok} uploaded, {failed} failed.")
    print(f"URL map written to {mapping_out}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
