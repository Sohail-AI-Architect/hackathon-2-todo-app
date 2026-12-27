# TaskFlow — AI Todo Workspace (Hackathon 2)

[![CI](https://github.com/Sohail-AI-Architect/hackathon-2-todo-app/actions/workflows/ci.yml/badge.svg)](https://github.com/Sohail-AI-Architect/hackathon-2-todo-app/actions/workflows/ci.yml)
[![Next.js](https://img.shields.io/badge/Next.js-16-black?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19-149ECA?style=for-the-badge&logo=react&logoColor=white)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](./LICENSE)

TaskFlow is a full-stack AI-powered todo workspace built for Hackathon 2. It combines task CRUD, progress tracking, and a natural-language AI chat assistant in a premium, responsive dark/light interface.

**Live demo:** https://hackathon-2-todo-app-six.vercel.app

## API browser access

The backend allows the live frontend at `https://hackathon-2-todo-app-six.vercel.app`. Development (the default) also allows `http://localhost:3000` and `http://127.0.0.1:3000`. Set `ENVIRONMENT=production` on the deployed API to exclude local origins. To replace the list, set `CORS_ORIGINS` to comma-separated frontend origins including the scheme and port, without paths or wildcards. An empty value disables cross-origin access.

Run `python -m unittest test_cors` from `backend/` to check preflight behavior without connecting to the database.

## Screenshots

| Home (Dark) | Home (Light) |
|---|---|
| ![TaskFlow home dark](docs/screenshots/home-dark.png) | ![TaskFlow home light](docs/screenshots/home-light.png) |

| Dashboard | AI Chat |
|---|---|
| ![TaskFlow dashboard](docs/screenshots/dashboard.png) | ![TaskFlow chat](docs/screenshots/chat.png) |

## Case Study

**Problem:** Todo apps often feel either too basic (no intelligence) or too cluttered (hard to trust daily).  
**Solution:** TaskFlow provides a calm, premium workspace for managing tasks with real CRUD flows, quick progress visibility, and an AI assistant for natural-language task actions.

## Key Features

- **Task workspace** — create, edit, complete, and delete tasks.
- **Progress dashboard** — quick stats and organized task list.
- **AI chat assistant** — manage tasks through natural language (`/chat`).
- **Authentication flows** — sign up / sign in UI integrated with backend auth APIs.
- **Premium UI** — SmartBook-inspired navy/gold dark mode + crisp warm light mode (no-flash theme toggle).
- **Responsive** — polished layouts for desktop and mobile.
- **SEO-ready frontend** — metadata, OpenGraph image, robots, sitemap.

## Architecture

```mermaid
flowchart LR
  U[User] --> FE[Next.js Frontend]
  FE --> AUTH[Auth Provider / Session]
  FE --> TASKS[Task Dashboard]
  FE --> CHAT[AI Chat UI]
  TASKS --> API[FastAPI Backend API]
  CHAT --> API
  API --> DB[(PostgreSQL / Neon)]
  API --> AI[AI Agent / Chat Logic]
```

## Tech Stack

- **Frontend:** Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4, next-themes, lucide-react
- **Backend:** FastAPI (Python), SQLModel/Postgres (Neon)
- **Deployment:** Vercel (frontend), Hugging Face / containerized backend (project setup)

## Project Structure

```text
frontend/    # Next.js app (UI, auth, dashboard, chat)
backend/     # FastAPI backend
specs/       # Hackathon specs/history artifacts
docs/        # Screenshots
```

## Local Setup (Frontend)

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Open http://localhost:3000.

## Environment Variables

See [`.env.example`](./.env.example) and `frontend/.env.local.example`. No secrets are committed.

## Quality Checks

```bash
cd frontend
npm run lint
npm run build
```

## License

MIT — see [LICENSE](./LICENSE).
