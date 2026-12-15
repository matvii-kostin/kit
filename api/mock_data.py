"""
Мок-данные для 5 предметов.

Структура готова к миграции в Supabase:
  - COURSES  → таблица courses
  - MATERIALS → таблица materials (+ material_status для per-user статусов)

Статусы хранятся в MATERIAL_STATUS и мутируются PATCH-эндпоинтом
(в памяти процесса; на Vercel serverless сбрасываются между cold starts —
для продакшена заменить на Supabase).
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any

try:
    from .models import MaterialStatus, MaterialType
except ImportError:  # Vercel: api/ не всегда пакет
    from models import MaterialStatus, MaterialType


# ---------------------------------------------------------------------------
# Курсы
# ---------------------------------------------------------------------------

COURSES: list[dict[str, Any]] = [
    {
        "id": "tgi",
        "code": "TGI",
        "title": "Theoretische Grundlagen der Informatik",
        "color": "#2AABEE",
    },
    {
        "id": "bs",
        "code": "Betriebssysteme",
        "title": "Betriebssysteme",
        "color": "#34C759",
    },
    {
        "id": "ro",
        "code": "Rechnerorganisation",
        "title": "Rechnerorganisation",
        "color": "#FF9500",
    },
    {
        "id": "la2",
        "code": "LA2",
        "title": "Lineare Algebra 2",
        "color": "#AF52DE",
    },
    {
        "id": "gwt",
        "code": "GWT",
        "title": "Grundlagen der Wahrscheinlichkeitstheorie",
        "color": "#FF2D55",
    },
]


# ---------------------------------------------------------------------------
# Материалы
# ---------------------------------------------------------------------------
# pdf_url — заглушки; позже можно указать реальные URL / Supabase Storage.

MATERIALS: list[dict[str, Any]] = [
    # ===================== TGI =====================
    # --- Vorlesungen ---
    {
        "id": "tgi-vl-1",
        "course_id": "tgi",
        "title": "Einführung & Alphabete",
        "material_type": MaterialType.VORLESUNG,
        "number": 1,
        "pdf_url": "/pdfs/tgi/vl01.pdf",
        "pages": 24,
        "summary": [
            "Alphabete, Wörter, Sprachen",
            "Konkatenation und Kleene-Stern",
            "Entscheidungsprobleme vs. Suchprobleme",
        ],
        "prerequisites": [],
    },
    {
        "id": "tgi-vl-2",
        "course_id": "tgi",
        "title": "Reguläre Sprachen & DFA",
        "material_type": MaterialType.VORLESUNG,
        "number": 2,
        "pdf_url": "/pdfs/tgi/vl02.pdf",
        "pages": 32,
        "summary": [
            "Deterministische endliche Automaten (DFA)",
            "Akzeptierte Sprache L(A)",
            "Produktkonstruktion für Schnitt/Vereinigung",
        ],
        "prerequisites": [],
    },
    {
        "id": "tgi-vl-3",
        "course_id": "tgi",
        "title": "NFA & Regex",
        "material_type": MaterialType.VORLESUNG,
        "number": 3,
        "pdf_url": "/pdfs/tgi/vl03.pdf",
        "pages": 28,
        "summary": [
            "Nichtdeterministische Automaten (NFA)",
            "Äquivalenz NFA ↔ DFA (Potenzmengenkonstruktion)",
            "Reguläre Ausdrücke und Thompson-Konstruktion",
        ],
        "prerequisites": [],
    },
    {
        "id": "tgi-vl-4",
        "course_id": "tgi",
        "title": "Pumping Lemma & Minimierung",
        "material_type": MaterialType.VORLESUNG,
        "number": 4,
        "pdf_url": "/pdfs/tgi/vl04.pdf",
        "pages": 30,
        "summary": [
            "Pumping Lemma für reguläre Sprachen",
            "Myhill-Nerode und Äquivalenzklassen",
            "Minimierung von DFA",
        ],
        "prerequisites": [],
    },
    # --- Übungen ---
    {
        "id": "tgi-ue-1",
        "course_id": "tgi",
        "title": "Übung 1: DFA konstruieren",
        "material_type": MaterialType.UBUNG,
        "number": 1,
        "pdf_url": "/pdfs/tgi/ue01.pdf",
        "pages": 6,
        "summary": [
            "DFA für Mustererkennung",
            "Abschluss unter Komplement",
        ],
        "prerequisites": [],
    },
    {
        "id": "tgi-ue-2",
        "course_id": "tgi",
        "title": "Übung 2: NFA → DFA",
        "material_type": MaterialType.UBUNG,
        "number": 2,
        "pdf_url": "/pdfs/tgi/ue02.pdf",
        "pages": 8,
        "summary": [
            "Potenzmengenkonstruktion Schritt für Schritt",
            "Regex → NFA",
        ],
        "prerequisites": [],
    },
    {
        "id": "tgi-ue-3",
        "course_id": "tgi",
        "title": "Übung 3: Pumping Lemma",
        "material_type": MaterialType.UBUNG,
        "number": 3,
        "pdf_url": "/pdfs/tgi/ue03.pdf",
        "pages": 7,
        "summary": [
            "Nicht-Regularität beweisen",
            "Typische Fallstricke beim Pumping",
        ],
        "prerequisites": [],
    },
    # --- Tutorien ---
    {
        "id": "tgi-tut-1",
        "course_id": "tgi",
        "title": "Tutorium 1: Automaten-Basics",
        "material_type": MaterialType.TUTORIUM,
        "number": 1,
        "pdf_url": "/pdfs/tgi/tut01.pdf",
        "pages": 10,
        "summary": [
            "Zustandsdiagramme zeichnen",
            "Formale Definition vs. Bild",
        ],
        "prerequisites": [],
    },
    {
        "id": "tgi-tut-2",
        "course_id": "tgi",
        "title": "Tutorium 2: Pumping & Min",
        "material_type": MaterialType.TUTORIUM,
        "number": 2,
        "pdf_url": "/pdfs/tgi/tut02.pdf",
        "pages": 12,
        "summary": [
            "Gemeinsames Lösen von Pumping-Aufgaben",
            "Äquivalenzklassen finden",
        ],
        "prerequisites": [],
    },
    # --- Übungsblätter ---
    {
        "id": "tgi-blatt-1",
        "course_id": "tgi",
        "title": "Übungsblatt 1",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 1,
        "pdf_url": "/pdfs/tgi/blatt01.pdf",
        "pages": 4,
        "summary": [
            "Alphabete und Wortlängen",
            "Einfache DFA für {0,1}*",
            "Sprachen als Mengen beschreiben",
        ],
        "prerequisites": [
            {
                "material_id": "tgi-vl-1",
                "title": "Einführung & Alphabete",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 4–18",
                "task_hint": None,
            },
            {
                "material_id": "tgi-vl-2",
                "title": "Reguläre Sprachen & DFA",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–14",
                "task_hint": None,
            },
            {
                "material_id": "tgi-ue-1",
                "title": "Übung 1: DFA konstruieren",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–2",
            },
            {
                "material_id": "tgi-tut-1",
                "title": "Tutorium 1: Automaten-Basics",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 2–6",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "tgi-blatt-2",
        "course_id": "tgi",
        "title": "Übungsblatt 2",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 2,
        "pdf_url": "/pdfs/tgi/blatt02.pdf",
        "pages": 5,
        "summary": [
            "NFA entwerfen und determinisieren",
            "Regex ↔ Automat",
            "Produktkonstruktion anwenden",
        ],
        "prerequisites": [
            {
                "material_id": "tgi-vl-3",
                "title": "NFA & Regex",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–22",
                "task_hint": None,
            },
            {
                "material_id": "tgi-ue-2",
                "title": "Übung 2: NFA → DFA",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–3",
            },
        ],
    },
    {
        "id": "tgi-blatt-3",
        "course_id": "tgi",
        "title": "Übungsblatt 3",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 3,
        "pdf_url": "/pdfs/tgi/blatt03.pdf",
        "pages": 4,
        "summary": [
            "Pumping Lemma anwenden",
            "Nicht-Regularität von Sprachen zeigen",
            "DFA-Minimierung",
        ],
        "prerequisites": [
            {
                "material_id": "tgi-vl-4",
                "title": "Pumping Lemma & Minimierung",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 3–20",
                "task_hint": None,
            },
            {
                "material_id": "tgi-ue-3",
                "title": "Übung 3: Pumping Lemma",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–2",
            },
            {
                "material_id": "tgi-tut-2",
                "title": "Tutorium 2: Pumping & Min",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 1–8",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "tgi-blatt-4",
        "course_id": "tgi",
        "title": "Übungsblatt 4",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 4,
        "pdf_url": "/pdfs/tgi/blatt04.pdf",
        "pages": 5,
        "summary": [
            "Gemischte Aufgaben zu regulären Sprachen",
            "Beweise mit Myhill-Nerode",
        ],
        "prerequisites": [
            {
                "material_id": "tgi-vl-4",
                "title": "Pumping Lemma & Minimierung",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 21–30",
                "task_hint": None,
            },
            {
                "material_id": "tgi-tut-2",
                "title": "Tutorium 2: Pumping & Min",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 9–12",
                "task_hint": None,
            },
        ],
    },
    # ===================== Betriebssysteme =====================
    {
        "id": "bs-vl-1",
        "course_id": "bs",
        "title": "Einführung & Prozesse",
        "material_type": MaterialType.VORLESUNG,
        "number": 1,
        "pdf_url": "/pdfs/bs/vl01.pdf",
        "pages": 36,
        "summary": [
            "Was ist ein Betriebssystem?",
            "Prozesszustände und PCB",
            "fork(), exec(), wait()",
        ],
        "prerequisites": [],
    },
    {
        "id": "bs-vl-2",
        "course_id": "bs",
        "title": "Scheduling",
        "material_type": MaterialType.VORLESUNG,
        "number": 2,
        "pdf_url": "/pdfs/bs/vl02.pdf",
        "pages": 40,
        "summary": [
            "FCFS, SJF, Round Robin",
            "Priority Scheduling & Aging",
            "Multilevel Feedback Queues",
        ],
        "prerequisites": [],
    },
    {
        "id": "bs-vl-3",
        "course_id": "bs",
        "title": "Synchronisation",
        "material_type": MaterialType.VORLESUNG,
        "number": 3,
        "pdf_url": "/pdfs/bs/vl03.pdf",
        "pages": 38,
        "summary": [
            "Race Conditions & Critical Section",
            "Mutex, Semaphore, Monitor",
            "Producer-Consumer, Readers-Writers",
        ],
        "prerequisites": [],
    },
    {
        "id": "bs-vl-4",
        "course_id": "bs",
        "title": "Speicherverwaltung",
        "material_type": MaterialType.VORLESUNG,
        "number": 4,
        "pdf_url": "/pdfs/bs/vl04.pdf",
        "pages": 42,
        "summary": [
            "Paging und Segmentierung",
            "Page Replacement (LRU, Clock)",
            "Virtueller Speicher",
        ],
        "prerequisites": [],
    },
    {
        "id": "bs-ue-1",
        "course_id": "bs",
        "title": "Übung 1: Prozesse & Shell",
        "material_type": MaterialType.UBUNG,
        "number": 1,
        "pdf_url": "/pdfs/bs/ue01.pdf",
        "pages": 5,
        "summary": ["fork/exec Praxis", "Zombie-Prozesse vermeiden"],
        "prerequisites": [],
    },
    {
        "id": "bs-ue-2",
        "course_id": "bs",
        "title": "Übung 2: Scheduling rechnen",
        "material_type": MaterialType.UBUNG,
        "number": 2,
        "pdf_url": "/pdfs/bs/ue02.pdf",
        "pages": 6,
        "summary": ["Gantt-Charts zeichnen", "Turnaround / Waiting Time"],
        "prerequisites": [],
    },
    {
        "id": "bs-ue-3",
        "course_id": "bs",
        "title": "Übung 3: Semaphoren",
        "material_type": MaterialType.UBUNG,
        "number": 3,
        "pdf_url": "/pdfs/bs/ue03.pdf",
        "pages": 7,
        "summary": ["Klassische Sync-Probleme", "Deadlock-Bedingungen"],
        "prerequisites": [],
    },
    {
        "id": "bs-tut-1",
        "course_id": "bs",
        "title": "Tutorium 1: Prozessmodell",
        "material_type": MaterialType.TUTORIUM,
        "number": 1,
        "pdf_url": "/pdfs/bs/tut01.pdf",
        "pages": 9,
        "summary": ["Zustandsmaschine üben", "Systemaufrufe nachvollziehen"],
        "prerequisites": [],
    },
    {
        "id": "bs-tut-2",
        "course_id": "bs",
        "title": "Tutorium 2: Sync & Speicher",
        "material_type": MaterialType.TUTORIUM,
        "number": 2,
        "pdf_url": "/pdfs/bs/tut02.pdf",
        "pages": 11,
        "summary": ["Semaphore gemeinsam lösen", "Page-Fault-Szenarien"],
        "prerequisites": [],
    },
    {
        "id": "bs-blatt-1",
        "course_id": "bs",
        "title": "Übungsblatt 1",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 1,
        "pdf_url": "/pdfs/bs/blatt01.pdf",
        "pages": 3,
        "summary": [
            "Prozesszustände skizzieren",
            "fork()-Bäume zeichnen",
            "Einfache Shell-Pipeline erklären",
        ],
        "prerequisites": [
            {
                "material_id": "bs-vl-1",
                "title": "Einführung & Prozesse",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 10–28",
                "task_hint": None,
            },
            {
                "material_id": "bs-ue-1",
                "title": "Übung 1: Prozesse & Shell",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–2",
            },
            {
                "material_id": "bs-tut-1",
                "title": "Tutorium 1: Prozessmodell",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 3–7",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "bs-blatt-2",
        "course_id": "bs",
        "title": "Übungsblatt 2",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 2,
        "pdf_url": "/pdfs/bs/blatt02.pdf",
        "pages": 4,
        "summary": [
            "Scheduling-Algorithmen vergleichen",
            "Average Waiting Time berechnen",
            "RR mit verschiedenen Quanten",
        ],
        "prerequisites": [
            {
                "material_id": "bs-vl-2",
                "title": "Scheduling",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 5–30",
                "task_hint": None,
            },
            {
                "material_id": "bs-ue-2",
                "title": "Übung 2: Scheduling rechnen",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–3",
            },
        ],
    },
    {
        "id": "bs-blatt-3",
        "course_id": "bs",
        "title": "Übungsblatt 3",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 3,
        "pdf_url": "/pdfs/bs/blatt03.pdf",
        "pages": 4,
        "summary": [
            "Semaphore korrekt einsetzen",
            "Deadlock erkennen und vermeiden",
            "Monitor vs. Semaphore",
        ],
        "prerequisites": [
            {
                "material_id": "bs-vl-3",
                "title": "Synchronisation",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–25",
                "task_hint": None,
            },
            {
                "material_id": "bs-ue-3",
                "title": "Übung 3: Semaphoren",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–2",
            },
            {
                "material_id": "bs-tut-2",
                "title": "Tutorium 2: Sync & Speicher",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 1–6",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "bs-blatt-4",
        "course_id": "bs",
        "title": "Übungsblatt 4",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 4,
        "pdf_url": "/pdfs/bs/blatt04.pdf",
        "pages": 5,
        "summary": [
            "Page Replacement simulieren",
            "TLB und Page-Table Walk",
            "Working-Set Modell",
        ],
        "prerequisites": [
            {
                "material_id": "bs-vl-4",
                "title": "Speicherverwaltung",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 8–35",
                "task_hint": None,
            },
            {
                "material_id": "bs-tut-2",
                "title": "Tutorium 2: Sync & Speicher",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 7–11",
                "task_hint": None,
            },
        ],
    },
    # ===================== Rechnerorganisation =====================
    {
        "id": "ro-vl-1",
        "course_id": "ro",
        "title": "Zahlensysteme & Boolesche Algebra",
        "material_type": MaterialType.VORLESUNG,
        "number": 1,
        "pdf_url": "/pdfs/ro/vl01.pdf",
        "pages": 34,
        "summary": [
            "Binär, Hex, Zweierkomplement",
            "Boolesche Funktionen und KV-Diagramme",
            "Gatter und Schaltnetze",
        ],
        "prerequisites": [],
    },
    {
        "id": "ro-vl-2",
        "course_id": "ro",
        "title": "Schaltwerke & FSM",
        "material_type": MaterialType.VORLESUNG,
        "number": 2,
        "pdf_url": "/pdfs/ro/vl02.pdf",
        "pages": 36,
        "summary": [
            "Flip-Flops (D, JK, T)",
            "Mealy- und Moore-Automaten",
            "Zustandsminimierung",
        ],
        "prerequisites": [],
    },
    {
        "id": "ro-vl-3",
        "course_id": "ro",
        "title": "CPU-Pipeline",
        "material_type": MaterialType.VORLESUNG,
        "number": 3,
        "pdf_url": "/pdfs/ro/vl03.pdf",
        "pages": 44,
        "summary": [
            "Fetch–Decode–Execute",
            "Hazards: Data, Control, Structural",
            "Forwarding und Stalling",
        ],
        "prerequisites": [],
    },
    {
        "id": "ro-vl-4",
        "course_id": "ro",
        "title": "Caches & Speicherhierarchie",
        "material_type": MaterialType.VORLESUNG,
        "number": 4,
        "pdf_url": "/pdfs/ro/vl04.pdf",
        "pages": 40,
        "summary": [
            "Direct-mapped vs. Set-associative",
            "Write-through / Write-back",
            "AMAT berechnen",
        ],
        "prerequisites": [],
    },
    {
        "id": "ro-ue-1",
        "course_id": "ro",
        "title": "Übung 1: Zahlen & Gatter",
        "material_type": MaterialType.UBUNG,
        "number": 1,
        "pdf_url": "/pdfs/ro/ue01.pdf",
        "pages": 6,
        "summary": ["Umwandlungen üben", "Schaltnetze minimieren"],
        "prerequisites": [],
    },
    {
        "id": "ro-ue-2",
        "course_id": "ro",
        "title": "Übung 2: FSM entwerfen",
        "material_type": MaterialType.UBUNG,
        "number": 2,
        "pdf_url": "/pdfs/ro/ue02.pdf",
        "pages": 7,
        "summary": ["Zustandsdiagramme", "Übergangstabelle → Schaltung"],
        "prerequisites": [],
    },
    {
        "id": "ro-ue-3",
        "course_id": "ro",
        "title": "Übung 3: Pipeline-Hazards",
        "material_type": MaterialType.UBUNG,
        "number": 3,
        "pdf_url": "/pdfs/ro/ue03.pdf",
        "pages": 8,
        "summary": ["Pipeline-Diagramme", "Forwarding-Pfade einzeichnen"],
        "prerequisites": [],
    },
    {
        "id": "ro-tut-1",
        "course_id": "ro",
        "title": "Tutorium 1: Grundlagen",
        "material_type": MaterialType.TUTORIUM,
        "number": 1,
        "pdf_url": "/pdfs/ro/tut01.pdf",
        "pages": 10,
        "summary": ["Zweierkomplement-Fallstricke", "KV-Diagramme gemeinsam"],
        "prerequisites": [],
    },
    {
        "id": "ro-tut-2",
        "course_id": "ro",
        "title": "Tutorium 2: Pipeline & Cache",
        "material_type": MaterialType.TUTORIUM,
        "number": 2,
        "pdf_url": "/pdfs/ro/tut02.pdf",
        "pages": 12,
        "summary": ["Hazard-Szenarien", "Cache-Miss-Berechnungen"],
        "prerequisites": [],
    },
    {
        "id": "ro-blatt-1",
        "course_id": "ro",
        "title": "Übungsblatt 1",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 1,
        "pdf_url": "/pdfs/ro/blatt01.pdf",
        "pages": 4,
        "summary": [
            "Zahlensysteme und Overflow",
            "Boolesche Minimierung",
            "Einfache Schaltnetze",
        ],
        "prerequisites": [
            {
                "material_id": "ro-vl-1",
                "title": "Zahlensysteme & Boolesche Algebra",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–24",
                "task_hint": None,
            },
            {
                "material_id": "ro-ue-1",
                "title": "Übung 1: Zahlen & Gatter",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–3",
            },
            {
                "material_id": "ro-tut-1",
                "title": "Tutorium 1: Grundlagen",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 1–8",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "ro-blatt-2",
        "course_id": "ro",
        "title": "Übungsblatt 2",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 2,
        "pdf_url": "/pdfs/ro/blatt02.pdf",
        "pages": 4,
        "summary": [
            "Mealy/Moore entwerfen",
            "Zustandsminimierung",
            "Flip-Flop-Ansteuerung",
        ],
        "prerequisites": [
            {
                "material_id": "ro-vl-2",
                "title": "Schaltwerke & FSM",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 5–28",
                "task_hint": None,
            },
            {
                "material_id": "ro-ue-2",
                "title": "Übung 2: FSM entwerfen",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–2",
            },
        ],
    },
    {
        "id": "ro-blatt-3",
        "course_id": "ro",
        "title": "Übungsblatt 3",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 3,
        "pdf_url": "/pdfs/ro/blatt03.pdf",
        "pages": 5,
        "summary": [
            "5-stufige Pipeline analysieren",
            "Data Hazards mit Forwarding lösen",
            "Branch Penalties schätzen",
        ],
        "prerequisites": [
            {
                "material_id": "ro-vl-3",
                "title": "CPU-Pipeline",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 10–36",
                "task_hint": None,
            },
            {
                "material_id": "ro-ue-3",
                "title": "Übung 3: Pipeline-Hazards",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–3",
            },
            {
                "material_id": "ro-tut-2",
                "title": "Tutorium 2: Pipeline & Cache",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 1–7",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "ro-blatt-4",
        "course_id": "ro",
        "title": "Übungsblatt 4",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 4,
        "pdf_url": "/pdfs/ro/blatt04.pdf",
        "pages": 4,
        "summary": [
            "Cache-Organisation berechnen",
            "Hit/Miss-Sequenzen",
            "AMAT und Speedup",
        ],
        "prerequisites": [
            {
                "material_id": "ro-vl-4",
                "title": "Caches & Speicherhierarchie",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–30",
                "task_hint": None,
            },
            {
                "material_id": "ro-tut-2",
                "title": "Tutorium 2: Pipeline & Cache",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 8–12",
                "task_hint": None,
            },
        ],
    },
    # ===================== LA2 =====================
    {
        "id": "la2-vl-1",
        "course_id": "la2",
        "title": "Vektorräume & Basen",
        "material_type": MaterialType.VORLESUNG,
        "number": 1,
        "pdf_url": "/pdfs/la2/vl01.pdf",
        "pages": 30,
        "summary": [
            "Unterräume und Erzeugendensysteme",
            "Lineare Unabhängigkeit",
            "Basis und Dimension",
        ],
        "prerequisites": [],
    },
    {
        "id": "la2-vl-2",
        "course_id": "la2",
        "title": "Lineare Abbildungen & Matrizen",
        "material_type": MaterialType.VORLESUNG,
        "number": 2,
        "pdf_url": "/pdfs/la2/vl02.pdf",
        "pages": 34,
        "summary": [
            "Kern und Bild",
            "Darstellungsmatrizen",
            "Basiswechsel",
        ],
        "prerequisites": [],
    },
    {
        "id": "la2-vl-3",
        "course_id": "la2",
        "title": "Eigenwerte & Diagonalisierbarkeit",
        "material_type": MaterialType.VORLESUNG,
        "number": 3,
        "pdf_url": "/pdfs/la2/vl03.pdf",
        "pages": 38,
        "summary": [
            "Charakteristisches Polynom",
            "Eigenräume",
            "Diagonalisierbarkeitskriterium",
        ],
        "prerequisites": [],
    },
    {
        "id": "la2-vl-4",
        "course_id": "la2",
        "title": "Skalarprodukte & Orthogonalität",
        "material_type": MaterialType.VORLESUNG,
        "number": 4,
        "pdf_url": "/pdfs/la2/vl04.pdf",
        "pages": 36,
        "summary": [
            "Skalarprodukt und Normen",
            "Gram-Schmidt",
            "Orthogonale Projektionen",
        ],
        "prerequisites": [],
    },
    {
        "id": "la2-ue-1",
        "course_id": "la2",
        "title": "Übung 1: Basen finden",
        "material_type": MaterialType.UBUNG,
        "number": 1,
        "pdf_url": "/pdfs/la2/ue01.pdf",
        "pages": 5,
        "summary": ["Dimensionssätze", "Koordinaten bzgl. Basis"],
        "prerequisites": [],
    },
    {
        "id": "la2-ue-2",
        "course_id": "la2",
        "title": "Übung 2: Abbildungen",
        "material_type": MaterialType.UBUNG,
        "number": 2,
        "pdf_url": "/pdfs/la2/ue02.pdf",
        "pages": 6,
        "summary": ["Rang-Nullität", "Matrixdarstellungen wechseln"],
        "prerequisites": [],
    },
    {
        "id": "la2-ue-3",
        "course_id": "la2",
        "title": "Übung 3: Eigenwerte rechnen",
        "material_type": MaterialType.UBUNG,
        "number": 3,
        "pdf_url": "/pdfs/la2/ue03.pdf",
        "pages": 7,
        "summary": ["char. Polynom", "Diagonalisieren Schritt für Schritt"],
        "prerequisites": [],
    },
    {
        "id": "la2-tut-1",
        "course_id": "la2",
        "title": "Tutorium 1: Lineare Unabhängigkeit",
        "material_type": MaterialType.TUTORIUM,
        "number": 1,
        "pdf_url": "/pdfs/la2/tut01.pdf",
        "pages": 9,
        "summary": ["Beweise strukturieren", "Typische Klausurfallen"],
        "prerequisites": [],
    },
    {
        "id": "la2-tut-2",
        "course_id": "la2",
        "title": "Tutorium 2: Eigen & Ortho",
        "material_type": MaterialType.TUTORIUM,
        "number": 2,
        "pdf_url": "/pdfs/la2/tut02.pdf",
        "pages": 11,
        "summary": ["Eigenräume gemeinsam", "Gram-Schmidt üben"],
        "prerequisites": [],
    },
    {
        "id": "la2-blatt-1",
        "course_id": "la2",
        "title": "Übungsblatt 1",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 1,
        "pdf_url": "/pdfs/la2/blatt01.pdf",
        "pages": 3,
        "summary": [
            "Unterräume nachweisen",
            "Basen ergänzen / austauschen",
            "Dimensionsformel anwenden",
        ],
        "prerequisites": [
            {
                "material_id": "la2-vl-1",
                "title": "Vektorräume & Basen",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 5–22",
                "task_hint": None,
            },
            {
                "material_id": "la2-ue-1",
                "title": "Übung 1: Basen finden",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–2",
            },
            {
                "material_id": "la2-tut-1",
                "title": "Tutorium 1: Lineare Unabhängigkeit",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 2–7",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "la2-blatt-2",
        "course_id": "la2",
        "title": "Übungsblatt 2",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 2,
        "pdf_url": "/pdfs/la2/blatt02.pdf",
        "pages": 4,
        "summary": [
            "Kern und Bild bestimmen",
            "Darstellungsmatrix bzgl. Basen",
            "Basiswechselmatrix berechnen",
        ],
        "prerequisites": [
            {
                "material_id": "la2-vl-2",
                "title": "Lineare Abbildungen & Matrizen",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–26",
                "task_hint": None,
            },
            {
                "material_id": "la2-ue-2",
                "title": "Übung 2: Abbildungen",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–3",
            },
        ],
    },
    {
        "id": "la2-blatt-3",
        "course_id": "la2",
        "title": "Übungsblatt 3",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 3,
        "pdf_url": "/pdfs/la2/blatt03.pdf",
        "pages": 4,
        "summary": [
            "Eigenwerte und Eigenvektoren",
            "Diagonalisierbarkeit prüfen",
            "Potenzen Aⁿ über Diagonalisierung",
        ],
        "prerequisites": [
            {
                "material_id": "la2-vl-3",
                "title": "Eigenwerte & Diagonalisierbarkeit",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 4–30",
                "task_hint": None,
            },
            {
                "material_id": "la2-ue-3",
                "title": "Übung 3: Eigenwerte rechnen",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–2",
            },
            {
                "material_id": "la2-tut-2",
                "title": "Tutorium 2: Eigen & Ortho",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 1–6",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "la2-blatt-4",
        "course_id": "la2",
        "title": "Übungsblatt 4",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 4,
        "pdf_url": "/pdfs/la2/blatt04.pdf",
        "pages": 5,
        "summary": [
            "Gram-Schmidt orthonormalisieren",
            "Orthogonale Projektion berechnen",
            "Beste Approximation (Least Squares)",
        ],
        "prerequisites": [
            {
                "material_id": "la2-vl-4",
                "title": "Skalarprodukte & Orthogonalität",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–28",
                "task_hint": None,
            },
            {
                "material_id": "la2-tut-2",
                "title": "Tutorium 2: Eigen & Ortho",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 7–11",
                "task_hint": None,
            },
        ],
    },
    # ===================== GWT =====================
    {
        "id": "gwt-vl-1",
        "course_id": "gwt",
        "title": "Wahrscheinlichkeitsräume",
        "material_type": MaterialType.VORLESUNG,
        "number": 1,
        "pdf_url": "/pdfs/gwt/vl01.pdf",
        "pages": 32,
        "summary": [
            "Ergebnisraum und Ereignisse",
            "Axiome von Kolmogorov",
            "Laplace-Räume",
        ],
        "prerequisites": [],
    },
    {
        "id": "gwt-vl-2",
        "course_id": "gwt",
        "title": "Bedingte Wahrscheinlichkeit",
        "material_type": MaterialType.VORLESUNG,
        "number": 2,
        "pdf_url": "/pdfs/gwt/vl02.pdf",
        "pages": 34,
        "summary": [
            "Bedingte Wahrscheinlichkeit",
            "Satz von Bayes",
            "Unabhängigkeit von Ereignissen",
        ],
        "prerequisites": [],
    },
    {
        "id": "gwt-vl-3",
        "course_id": "gwt",
        "title": "Zufallsvariablen",
        "material_type": MaterialType.VORLESUNG,
        "number": 3,
        "pdf_url": "/pdfs/gwt/vl03.pdf",
        "pages": 38,
        "summary": [
            "Diskrete Zufallsvariablen",
            "Erwartungswert und Varianz",
            "Wichtige Verteilungen (Binomi, Poisson, Geom.)",
        ],
        "prerequisites": [],
    },
    {
        "id": "gwt-vl-4",
        "course_id": "gwt",
        "title": "Stetige Verteilungen & Grenzwertsätze",
        "material_type": MaterialType.VORLESUNG,
        "number": 4,
        "pdf_url": "/pdfs/gwt/vl04.pdf",
        "pages": 40,
        "summary": [
            "Dichte und Verteilungsfunktion",
            "Normalverteilung",
            "GGZ und zentraler Grenzwertsatz",
        ],
        "prerequisites": [],
    },
    {
        "id": "gwt-ue-1",
        "course_id": "gwt",
        "title": "Übung 1: W-Räume rechnen",
        "material_type": MaterialType.UBUNG,
        "number": 1,
        "pdf_url": "/pdfs/gwt/ue01.pdf",
        "pages": 5,
        "summary": ["Laplace-Modelle", "Mengenalgebra der Ereignisse"],
        "prerequisites": [],
    },
    {
        "id": "gwt-ue-2",
        "course_id": "gwt",
        "title": "Übung 2: Bayes & Unabhängigkeit",
        "material_type": MaterialType.UBUNG,
        "number": 2,
        "pdf_url": "/pdfs/gwt/ue02.pdf",
        "pages": 6,
        "summary": ["Bayes-Aufgaben", "Unabhängigkeit prüfen"],
        "prerequisites": [],
    },
    {
        "id": "gwt-ue-3",
        "course_id": "gwt",
        "title": "Übung 3: Erwartung & Varianz",
        "material_type": MaterialType.UBUNG,
        "number": 3,
        "pdf_url": "/pdfs/gwt/ue03.pdf",
        "pages": 7,
        "summary": ["E[X] und Var(X) berechnen", "Verteilungen erkennen"],
        "prerequisites": [],
    },
    {
        "id": "gwt-tut-1",
        "course_id": "gwt",
        "title": "Tutorium 1: Grundlagen",
        "material_type": MaterialType.TUTORIUM,
        "number": 1,
        "pdf_url": "/pdfs/gwt/tut01.pdf",
        "pages": 9,
        "summary": ["Typische Zählargumente", "Fehlerschwerpunkte Laplace"],
        "prerequisites": [],
    },
    {
        "id": "gwt-tut-2",
        "course_id": "gwt",
        "title": "Tutorium 2: ZV & Grenzwerte",
        "material_type": MaterialType.TUTORIUM,
        "number": 2,
        "pdf_url": "/pdfs/gwt/tut02.pdf",
        "pages": 11,
        "summary": ["Rechnen mit Verteilungen", "ZGS-Skizzen"],
        "prerequisites": [],
    },
    {
        "id": "gwt-blatt-1",
        "course_id": "gwt",
        "title": "Übungsblatt 1",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 1,
        "pdf_url": "/pdfs/gwt/blatt01.pdf",
        "pages": 3,
        "summary": [
            "Ereignisse und Wahrscheinlichkeiten",
            "Laplace-Experimente",
            "Gegenereignisse und Vereinigungen",
        ],
        "prerequisites": [
            {
                "material_id": "gwt-vl-1",
                "title": "Wahrscheinlichkeitsräume",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–22",
                "task_hint": None,
            },
            {
                "material_id": "gwt-ue-1",
                "title": "Übung 1: W-Räume rechnen",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–2",
            },
            {
                "material_id": "gwt-tut-1",
                "title": "Tutorium 1: Grundlagen",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 1–6",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "gwt-blatt-2",
        "course_id": "gwt",
        "title": "Übungsblatt 2",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 2,
        "pdf_url": "/pdfs/gwt/blatt02.pdf",
        "pages": 4,
        "summary": [
            "Bedingte Wahrscheinlichkeit",
            "Satz von Bayes anwenden",
            "Unabhängigkeit von Ereignissen",
        ],
        "prerequisites": [
            {
                "material_id": "gwt-vl-2",
                "title": "Bedingte Wahrscheinlichkeit",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–26",
                "task_hint": None,
            },
            {
                "material_id": "gwt-ue-2",
                "title": "Übung 2: Bayes & Unabhängigkeit",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–3",
            },
        ],
    },
    {
        "id": "gwt-blatt-3",
        "course_id": "gwt",
        "title": "Übungsblatt 3",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 3,
        "pdf_url": "/pdfs/gwt/blatt03.pdf",
        "pages": 4,
        "summary": [
            "Diskrete Zufallsvariablen",
            "Erwartungswert und Varianz",
            "Binomial- und Poisson-Modelle",
        ],
        "prerequisites": [
            {
                "material_id": "gwt-vl-3",
                "title": "Zufallsvariablen",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 4–30",
                "task_hint": None,
            },
            {
                "material_id": "gwt-ue-3",
                "title": "Übung 3: Erwartung & Varianz",
                "material_type": MaterialType.UBUNG,
                "slide_hint": None,
                "task_hint": "Aufgaben 1–2",
            },
            {
                "material_id": "gwt-tut-2",
                "title": "Tutorium 2: ZV & Grenzwerte",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 1–6",
                "task_hint": None,
            },
        ],
    },
    {
        "id": "gwt-blatt-4",
        "course_id": "gwt",
        "title": "Übungsblatt 4",
        "material_type": MaterialType.UBUNGSBLATT,
        "number": 4,
        "pdf_url": "/pdfs/gwt/blatt04.pdf",
        "pages": 5,
        "summary": [
            "Stetige Dichten",
            "Normalverteilung",
            "Anwendung des zentralen Grenzwertsatzes",
        ],
        "prerequisites": [
            {
                "material_id": "gwt-vl-4",
                "title": "Stetige Verteilungen & Grenzwertsätze",
                "material_type": MaterialType.VORLESUNG,
                "slide_hint": "Slides 1–32",
                "task_hint": None,
            },
            {
                "material_id": "gwt-tut-2",
                "title": "Tutorium 2: ZV & Grenzwerte",
                "material_type": MaterialType.TUTORIUM,
                "slide_hint": "Seiten 7–11",
                "task_hint": None,
            },
        ],
    },
]


# ---------------------------------------------------------------------------
# Статусы выполнения (мутабельный словарь id → status)
# ---------------------------------------------------------------------------

def _default_statuses() -> dict[str, MaterialStatus]:
    """Начальные статусы: часть блат уже в работе / закрыта — для демо."""
    statuses: dict[str, MaterialStatus] = {
        m["id"]: MaterialStatus.TODO for m in MATERIALS
    }
    # TGI
    statuses["tgi-blatt-1"] = MaterialStatus.DONE
    statuses["tgi-blatt-2"] = MaterialStatus.IN_PROGRESS
    # BS
    statuses["bs-blatt-1"] = MaterialStatus.DONE
    statuses["bs-blatt-2"] = MaterialStatus.DONE
    statuses["bs-blatt-3"] = MaterialStatus.IN_PROGRESS
    # RO
    statuses["ro-blatt-1"] = MaterialStatus.DONE
    # LA2
    statuses["la2-blatt-1"] = MaterialStatus.DONE
    statuses["la2-blatt-2"] = MaterialStatus.IN_PROGRESS
    # GWT
    statuses["gwt-blatt-1"] = MaterialStatus.IN_PROGRESS
    return statuses


MATERIAL_STATUS: dict[str, MaterialStatus] = _default_statuses()


def reset_statuses() -> None:
    """Сброс к демо-состоянию (удобно для тестов)."""
    MATERIAL_STATUS.clear()
    MATERIAL_STATUS.update(_default_statuses())


def get_material_raw(material_id: str) -> dict[str, Any] | None:
    """Сырой dict материала или None."""
    for m in MATERIALS:
        if m["id"] == material_id:
            return deepcopy(m)
    return None


def get_course_raw(course_id: str) -> dict[str, Any] | None:
    for c in COURSES:
        if c["id"] == course_id:
            return deepcopy(c)
    return None
