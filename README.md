---
title: Todo Backend
emoji: 🚀
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# Todo Backend

A full-stack todo application backend deployed on Hugging Face Spaces.

## Features

- ✅ Task CRUD operations
- 🔐 JWT Authentication
- 💬 AI Chatbot integration
- 📊 Analytics dashboard
- 🚀 Cloud-native deployment

## Tech Stack

- **Frontend:** Next.js 16, React 19, Tailwind CSS
- **Backend:** FastAPI (Python 3.13)
- **Database:** Neon PostgreSQL
- **Deployment:** Docker on Hugging Face Spaces

## Getting Started

### Local Development

```bash
# Install dependencies
npm install

# Run development server
npm run dev
```

### Environment Variables

Create a `.env.local` file with:

```
DATABASE_URL=your_database_url
NEXT_PUBLIC_API_URL=http://localhost:7860
```

## API Endpoints

- `GET /` - Health check
- `POST /api/tasks` - Create task
- `GET /api/tasks` - List tasks
- `PUT /api/tasks/:id` - Update task
- `DELETE /api/tasks/:id` - Delete task

## License

MIT

<!-- Build trigger: Node.js v20 upgrade -->
# hackathon-2-todo-app
