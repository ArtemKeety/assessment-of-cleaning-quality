# Assessment of Cleaning Quality

Монорепозиторий: backend (FastAPI) + frontend (React) + PostgreSQL + Redis + Celery.

```text
.
├── backend/                 # FastAPI, Celery, Alembic
├── frontend/                # React (Create React App)
├── docker-compose.yaml      # весь стек одной командой
├── .env.example
└── README.md
```

## Quick start (Docker)

```powershell
copy .env.example .env
# заполните секреты в .env
docker compose up --build
```

После старта:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Swagger (если включён): см. backend docs route
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

Остановка:

```powershell
docker compose down
```

## Local development

### Backend

```powershell
cd backend
uv sync
# положите .env в корень репозитория или в backend/
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Миграции:

```powershell
cd backend
uv run alembic upgrade head
```

### Frontend

```powershell
cd frontend
npm install
npm start
```

`REACT_APP_BASE_URL` по умолчанию `http://localhost:8000` (файл `frontend/.env` или переменная окружения).

## Services in compose

| Service         | Role                                      |
|-----------------|-------------------------------------------|
| `migrate`       | `alembic upgrade head` при старте         |
| `backend`       | FastAPI / Uvicorn                         |
| `celery-worker` | фоновые AI/image задачи                   |
| `frontend`      | сборка React → volume (держится Up)       |
| `nginx`         | UI + proxy API на :3000                   |
| `db`            | PostgreSQL 15                             |
| `redis`         | broker/result backend Celery              |
