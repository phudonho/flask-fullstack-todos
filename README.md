# Flask Full‑Stack Todos (API + DB + Frontend)

Minimal, production‑ready structure: **Flask** (API) + **SQLite** (database) + **Vanilla JS** (frontend).

## Quick start

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## API endpoints

- `GET /api/health` — healthcheck  
- `GET /api/todos` — list todos  
- `POST /api/todos` — create todo `{ "title": "Buy milk" }`  
- `PUT /api/todos/:id` — update (e.g., `{ "done": true }` or `{ "title": "..." }`)  
- `DELETE /api/todos/:id` — remove

## Notes

- Database: SQLite file `backend/app.db` auto‑created on first run.  
- Frontend is served directly by Flask from `frontend/`.  
- For production, consider running with `gunicorn` or containerize with Docker.


project-root/
  backend/            # Flask app
    app.py
    requirements.txt
  frontend/           # FE (React/Vite/Next/Astro...)
    package.json
  .gitignore
  README.md
