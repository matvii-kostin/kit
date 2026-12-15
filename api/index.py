"""
FastAPI-приложение для Telegram Mini App.

Данные курсов/материалов/блаттов читаются из Supabase (PostgREST).
Статусы выполнения блаттов пока в памяти процесса (MATERIAL_STATUS).
"""

from __future__ import annotations

import os
import sys
from collections import defaultdict
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

_API_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _API_DIR.parent
if str(_API_DIR) not in sys.path:
    sys.path.insert(0, str(_API_DIR))

# Локально подхватываем .env из корня репо; на Vercel — из env vars
load_dotenv(_REPO_ROOT / ".env")

try:
    from .models import (  # type: ignore[import-not-found]
        CourseDetail,
        CourseSummary,
        MaterialDetail,
        MaterialStatus,
        MaterialSummary,
        MaterialType,
        PrerequisiteRef,
        StatusUpdate,
        StatusUpdateResponse,
    )
    from . import supabase_repo as db  # type: ignore[import-not-found]
except ImportError:
    from models import (  # type: ignore[no-redef]
        CourseDetail,
        CourseSummary,
        MaterialDetail,
        MaterialStatus,
        MaterialSummary,
        MaterialType,
        PrerequisiteRef,
        StatusUpdate,
        StatusUpdateResponse,
    )
    import supabase_repo as db  # type: ignore[no-redef]

app = FastAPI(
    title="Study Mini App API",
    version="0.2.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Статусы блаттов (пока без таблицы в БД)
MATERIAL_STATUS: dict[str, MaterialStatus] = {}


def _type_from_db(value: str) -> MaterialType:
    return MaterialType(value)


def _summary_lines(text: str | None) -> list[str]:
    if not text:
        return []
    # overview/summary — один текст; отдаём как один или несколько абзацев
    parts = [p.strip() for p in text.replace("\r\n", "\n").split("\n") if p.strip()]
    return parts or [text.strip()]


def _blatt_prerequisites(blatt: dict, titles: dict[str, str]) -> list[PrerequisiteRef]:
    seen: set[str] = set()
    result: list[PrerequisiteRef] = []
    for task in blatt.get("tasks") or []:
        task_no = task.get("task_number")
        for ref in task.get("recommended_reading") or []:
            mid = ref.get("material_db_id") or ""
            if not mid or mid in seen:
                continue
            seen.add(mid)
            mtype_raw = ref.get("type") or "vorlesung"
            try:
                mtype = MaterialType(mtype_raw)
            except ValueError:
                mtype = MaterialType.VORLESUNG
            slides = ref.get("slides")
            pdf = db.with_page_anchor(ref.get("file_url"), slides)
            result.append(
                PrerequisiteRef(
                    material_id=mid,
                    title=titles.get(mid) or mid,
                    material_type=mtype,
                    slide_hint=slides,
                    task_hint=task_no,
                    pdf_url=pdf,
                    reason=ref.get("reason"),
                )
            )
    return result


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/api/courses", response_model=list[CourseSummary])
def list_courses() -> list[CourseSummary]:
    try:
        rows = db.fetch_courses()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=503, detail=f"Supabase error: {exc}") from exc
    return [CourseSummary(**r) for r in rows]


@app.get("/api/courses/{course_id}", response_model=CourseDetail)
def get_course(course_id: str) -> CourseDetail:
    try:
        course = db.fetch_course(course_id)
        if course is None:
            raise HTTPException(status_code=404, detail="Course not found")
        mats = db.fetch_materials_for_course(course_id)
        blaetter = db.fetch_blaetter_for_course(course_id)
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=503, detail=f"Supabase error: {exc}") from exc

    grouped: dict[MaterialType, list[MaterialSummary]] = defaultdict(list)

    for m in mats:
        mtype = _type_from_db(m["type"])
        mid = m["id"]
        grouped[mtype].append(
            MaterialSummary(
                id=mid,
                course_id=course_id,
                title=m["title"],
                material_type=mtype,
                number=int(m.get("sort_order") or 0),
                status=MATERIAL_STATUS.get(mid, MaterialStatus.TODO),
                pdf_url=m.get("file_url"),
            )
        )

    for b in blaetter:
        mid = b["id"]
        grouped[MaterialType.UBUNGSBLATT].append(
            MaterialSummary(
                id=mid,
                course_id=course_id,
                title=b["title"],
                material_type=MaterialType.UBUNGSBLATT,
                number=int(b["number"]),
                status=MATERIAL_STATUS.get(mid, MaterialStatus.TODO),
                pdf_url=b.get("blatt_url"),
            )
        )

    for key in grouped:
        grouped[key].sort(key=lambda x: x.number)

    materials = {t: grouped.get(t, []) for t in MaterialType}
    return CourseDetail(
        id=course["id"],
        code=course["code"],
        title=course["title"],
        color=course["color"],
        materials=materials,
    )


@app.get("/api/materials/{material_id}", response_model=MaterialDetail)
def get_material(material_id: str) -> MaterialDetail:
    try:
        row = db.fetch_material_row(material_id)
        if row is not None:
            topics = row.get("topics") or []
            summary = _summary_lines(row.get("summary"))
            if isinstance(topics, list) and topics:
                # topics как доп. буллеты, если summary пуст
                if not summary:
                    summary = [str(t) for t in topics]
            return MaterialDetail(
                id=row["id"],
                course_id=row["course_id"],
                title=row["title"],
                material_type=_type_from_db(row["type"]),
                number=int(row.get("sort_order") or 0),
                status=MATERIAL_STATUS.get(row["id"], MaterialStatus.TODO),
                pdf_url=row.get("file_url"),
                summary=summary,
                prerequisites=[],
                pages=1,
            )

        blatt = db.fetch_blatt_row(material_id)
        if blatt is None:
            raise HTTPException(status_code=404, detail="Material not found")

        titles = db.material_titles_map(blatt["course_id"])
        prereqs = _blatt_prerequisites(blatt, titles)
        overview = _summary_lines(blatt.get("overview"))

        return MaterialDetail(
            id=blatt["id"],
            course_id=blatt["course_id"],
            title=blatt["title"],
            material_type=MaterialType.UBUNGSBLATT,
            number=int(blatt["number"]),
            status=MATERIAL_STATUS.get(blatt["id"], MaterialStatus.TODO),
            pdf_url=blatt.get("blatt_url"),
            summary=overview,
            prerequisites=prereqs,
            pages=1,
        )
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=503, detail=f"Supabase error: {exc}") from exc


@app.patch(
    "/api/materials/{material_id}/status",
    response_model=StatusUpdateResponse,
)
def update_material_status(
    material_id: str,
    body: StatusUpdate,
) -> StatusUpdateResponse:
    """Статус пока в памяти; проверка существования — через Supabase."""
    try:
        exists = db.fetch_material_row(material_id) or db.fetch_blatt_row(material_id)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=503, detail=f"Supabase error: {exc}") from exc
    if exists is None:
        raise HTTPException(status_code=404, detail="Material not found")

    MATERIAL_STATUS[material_id] = body.status
    return StatusUpdateResponse(id=material_id, status=body.status)


@app.get("/api/health")
def health() -> dict[str, str]:
    configured = bool(os.getenv("SUPABASE_URL")) and bool(
        os.getenv("SUPABASE_ANON_KEY") or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    )
    return {"status": "ok", "supabase": "configured" if configured else "missing"}


# ---------------------------------------------------------------------------
# Локальная раздача frontend/dist
# ---------------------------------------------------------------------------

_FRONTEND_DIST = _REPO_ROOT / "frontend" / "dist"
_ASSETS_DIR = _FRONTEND_DIST / "assets"

if _ASSETS_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=_ASSETS_DIR), name="assets")


@app.get("/")
def spa_index():
    index = _FRONTEND_DIST / "index.html"
    if index.is_file():
        return FileResponse(index)
    return {"message": "Frontend dist not built. Run: cd frontend && npm run build"}


@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    if full_path.startswith("api/") or full_path == "api":
        raise HTTPException(status_code=404, detail="Not found")

    candidate = _FRONTEND_DIST / full_path
    if candidate.is_file():
        return FileResponse(candidate)

    index = _FRONTEND_DIST / "index.html"
    if index.is_file():
        return FileResponse(index)

    raise HTTPException(status_code=404, detail="Not found")
