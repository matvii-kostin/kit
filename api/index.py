"""
FastAPI-приложение для Telegram Mini App.

Точка входа для Vercel: `api/index.py` → ASGI handler.

Эндпоинты:
  GET  /api/courses
  GET  /api/courses/{course_id}
  GET  /api/materials/{material_id}
  PATCH /api/materials/{material_id}/status

Позже: заменить mock_data на клиент Supabase, не меняя сигнатуры ответов.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# Vercel импортирует api/index.py как одиночный модуль — добавляем api/ в path.
_API_DIR = Path(__file__).resolve().parent
if str(_API_DIR) not in sys.path:
    sys.path.insert(0, str(_API_DIR))

try:
    from .mock_data import (  # type: ignore[import-not-found]
        COURSES,
        MATERIALS,
        MATERIAL_STATUS,
        get_course_raw,
        get_material_raw,
    )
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
except ImportError:
    from mock_data import (  # type: ignore[no-redef]
        COURSES,
        MATERIALS,
        MATERIAL_STATUS,
        get_course_raw,
        get_material_raw,
    )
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

app = FastAPI(
    title="Study Mini App API",
    version="0.1.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

# Telegram WebApp и локальный Vite-dev ходят с другого origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _progress_for_course(course_id: str) -> tuple[int, int, float]:
    """(total_blaetter, done_blaetter, progress 0..1)."""
    blaetter = [
        m
        for m in MATERIALS
        if m["course_id"] == course_id
        and m["material_type"] == MaterialType.UBUNGSBLATT
    ]
    total = len(blaetter)
    done = sum(
        1
        for m in blaetter
        if MATERIAL_STATUS.get(m["id"]) == MaterialStatus.DONE
    )
    progress = (done / total) if total else 0.0
    return total, done, progress


def _to_summary(raw: dict) -> MaterialSummary:
    mid = raw["id"]
    return MaterialSummary(
        id=mid,
        course_id=raw["course_id"],
        title=raw["title"],
        material_type=raw["material_type"],
        number=raw["number"],
        status=MATERIAL_STATUS.get(mid, MaterialStatus.TODO),
        pdf_url=raw.get("pdf_url"),
    )


def _to_detail(raw: dict) -> MaterialDetail:
    mid = raw["id"]
    prereqs = [
        PrerequisiteRef(**p) for p in raw.get("prerequisites", [])
    ]
    return MaterialDetail(
        id=mid,
        course_id=raw["course_id"],
        title=raw["title"],
        material_type=raw["material_type"],
        number=raw["number"],
        status=MATERIAL_STATUS.get(mid, MaterialStatus.TODO),
        pdf_url=raw.get("pdf_url"),
        summary=list(raw.get("summary", [])),
        prerequisites=prereqs,
        pages=int(raw.get("pages", 1)),
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/api/courses", response_model=list[CourseSummary])
def list_courses() -> list[CourseSummary]:
    """Список предметов с прогрессом по Übungsblatt."""
    result: list[CourseSummary] = []
    for c in COURSES:
        total, done, progress = _progress_for_course(c["id"])
        result.append(
            CourseSummary(
                id=c["id"],
                code=c["code"],
                title=c["title"],
                color=c["color"],
                total_ubungsblaetter=total,
                done_ubungsblaetter=done,
                progress=progress,
            )
        )
    return result


@app.get("/api/courses/{course_id}", response_model=CourseDetail)
def get_course(course_id: str) -> CourseDetail:
    """Все материалы курса, сгруппированные по типу."""
    course = get_course_raw(course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    grouped: dict[MaterialType, list[MaterialSummary]] = defaultdict(list)
    for m in MATERIALS:
        if m["course_id"] != course_id:
            continue
        grouped[m["material_type"]].append(_to_summary(m))

    # Стабильный порядок внутри вкладки
    for key in grouped:
        grouped[key].sort(key=lambda x: x.number)

    # Гарантируем наличие всех четырёх ключей (даже если список пуст)
    materials = {
        t: grouped.get(t, [])
        for t in MaterialType
    }

    return CourseDetail(
        id=course["id"],
        code=course["code"],
        title=course["title"],
        color=course["color"],
        materials=materials,
    )


@app.get("/api/materials/{material_id}", response_model=MaterialDetail)
def get_material(material_id: str) -> MaterialDetail:
    """Детальная карточка материала."""
    raw = get_material_raw(material_id)
    if raw is None:
        raise HTTPException(status_code=404, detail="Material not found")
    return _to_detail(raw)


@app.patch(
    "/api/materials/{material_id}/status",
    response_model=StatusUpdateResponse,
)
def update_material_status(
    material_id: str,
    body: StatusUpdate,
) -> StatusUpdateResponse:
    """Обновить статус выполнения (todo / in_progress / done)."""
    if get_material_raw(material_id) is None:
        raise HTTPException(status_code=404, detail="Material not found")

    MATERIAL_STATUS[material_id] = body.status
    return StatusUpdateResponse(id=material_id, status=body.status)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# Локальный/туннельный режим: отдаём собранный frontend/dist с того же порта.
# На Vercel статика идёт из outputDirectory, этот блок просто не найдёт dist.
# ---------------------------------------------------------------------------

_FRONTEND_DIST = _API_DIR.parent / "frontend" / "dist"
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
    """SPA fallback — не перехватывает /api/*, т.к. те маршруты объявлены выше."""
    if full_path.startswith("api/") or full_path == "api":
        raise HTTPException(status_code=404, detail="Not found")

    candidate = _FRONTEND_DIST / full_path
    if candidate.is_file():
        return FileResponse(candidate)

    index = _FRONTEND_DIST / "index.html"
    if index.is_file():
        return FileResponse(index)

    raise HTTPException(status_code=404, detail="Not found")


# Vercel Python runtime ожидает ASGI-приложение с именем `app`.
# Локальный запуск: uvicorn api.index:app --reload --port 8000
