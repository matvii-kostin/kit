"""
Pydantic-модели API.

Типы намеренно простые и явные, чтобы позже без боли
перенести хранение в Supabase (таблицы courses / materials / material_status).
"""

from __future__ import annotations

from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class MaterialType(str, Enum):
    """Тип учебного материала."""

    UBUNGSBLATT = "ubungsblatt"
    VORLESUNG = "vorlesung"
    UBUNG = "ubung"
    TUTORIUM = "tutorium"


class MaterialStatus(str, Enum):
    """Статус выполнения (в основном для Übungsblatt)."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


# ---------------------------------------------------------------------------
# Вложенные структуры
# ---------------------------------------------------------------------------

class PrerequisiteRef(BaseModel):
    """
    Ссылка на материал, который нужно изучить перед решением блата.

    slide_hint / task_hint — человекочитаемые подсказки
    («слайды 12–18», «задача 3»).
    pdf_url — публичная ссылка на PDF, часто с якорем #page=N.
    """

    material_id: str
    title: str
    material_type: MaterialType
    slide_hint: Optional[str] = None
    task_hint: Optional[str] = None
    pdf_url: Optional[str] = None
    reason: Optional[str] = None


class MaterialSummary(BaseModel):
    """Краткая карточка материала в списке курса."""

    id: str
    course_id: str
    title: str
    material_type: MaterialType
    number: int = Field(description="Порядковый номер внутри типа (Blatt 1, VL 3…)")
    status: MaterialStatus = MaterialStatus.TODO
    pdf_url: Optional[str] = None


class MaterialDetail(MaterialSummary):
    """Полная карточка: выжимка + prerequisites (для Übungsblatt)."""

    summary: list[str] = Field(
        default_factory=list,
        description="Ключевые темы / теоремы / понятия",
    )
    prerequisites: list[PrerequisiteRef] = Field(default_factory=list)
    pages: int = Field(default=1, description="Число страниц PDF (для заглушки превью)")


class CourseSummary(BaseModel):
    """Карточка предмета на главном экране."""

    id: str
    code: str
    title: str
    color: str = Field(description="Акцентный цвет UI, hex")


class CourseDetail(BaseModel):
    """Материалы курса, сгруппированные по типу."""

    id: str
    code: str
    title: str
    color: str
    materials: dict[MaterialType, list[MaterialSummary]]


class StatusUpdate(BaseModel):
    """Тело PATCH /api/materials/{id}/status."""

    status: MaterialStatus


class StatusUpdateResponse(BaseModel):
    """Ответ после обновления статуса."""

    id: str
    status: MaterialStatus


# Удобный алиас для аннотаций
MaterialTypeLiteral = Literal[
    "ubungsblatt", "vorlesung", "ubung", "tutorium"
]
