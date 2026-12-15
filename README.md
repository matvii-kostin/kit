# Study Telegram Mini App

Монорепозиторий: **React + TypeScript + Tailwind** фронтенд и **FastAPI** бэкенд для деплоя на **Vercel**.

## Структура

```
api/                 # Python FastAPI
  index.py           # эндпоинты
  models.py          # Pydantic-модели
  mock_data.py       # демо-данные (TGI, BS, RO, LA2)
frontend/            # Vite + React + TS + Tailwind
vercel.json
requirements.txt
```

## API

| Метод | Путь | Описание |
|-------|------|----------|
| `GET` | `/api/courses` | Список курсов + прогресс по Übungsblatt |
| `GET` | `/api/courses/{id}` | Материалы курса по типам |
| `GET` | `/api/materials/{id}` | Детали + summary + prerequisites |
| `PATCH` | `/api/materials/{id}/status` | `{ "status": "todo" \| "in_progress" \| "done" }` |
| `GET` | `/api/docs` | Swagger UI |

## Локальный запуск

### Бэкенд

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn api.index:app --reload --port 8000
```

### Фронтенд

```bash
cd frontend
npm install
npm run dev
```

Vite проксирует `/api/*` на `http://127.0.0.1:8000`.

## Telegram Mini App

1. Задеплойте на Vercel.
2. В [@BotFather](https://t.me/BotFather) → Bot Settings → Menu Button / Mini App укажите URL деплоя.
3. Откройте бота — WebApp вызовет `ready()`, `expand()`, подтянет тему и покажет `BackButton` на экране курса.

## Vercel

- `requirements.txt` в корне → Python runtime для `api/index.py`
- `vercel.json` отдаёт собранный `frontend/dist` и маршрутизирует `/api/*` на FastAPI
- Статусы материалов в моке живут в памяти процесса (на serverless могут сбрасываться между cold starts). Для продакшена — Supabase.

## Следующий шаг: Supabase

Модели в `api/models.py` уже отражают будущие таблицы `courses`, `materials`, `material_status`. Достаточно заменить чтение/запись в `api/index.py`, не меняя контракт ответов.
"# kit" 
