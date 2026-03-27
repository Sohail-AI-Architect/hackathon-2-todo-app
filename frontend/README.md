# Todo App Frontend

Next.js 16+ frontend for the Todo App with Better Auth authentication.

## Tech Stack

- **Framework**: Next.js 16 (App Router)
- **Language**: TypeScript 5.7+
- **Styling**: Tailwind CSS 4+
- **Authentication**: Better Auth with JWT

## Setup

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Copy environment variables (already configured)
# .env.local contains:
# - BETTER_AUTH_SECRET
# - BETTER_AUTH_URL
# - NEXT_PUBLIC_API_URL
```

### Development

```bash
# Run development server
npm run dev

# Access at http://localhost:3000
```

### Build

```bash
# Production build
npm run build

# Start production server
npm start
```

## Project Structure

```
frontend/
├── app/                    # Next.js App Router
│   ├── globals.css        # Global styles with Tailwind
│   ├── layout.tsx         # Root layout
│   ├── page.tsx           # Home page
│   ├── login/             # Login page (Phase 3)
│   ├── signup/            # Signup page (Phase 3)
│   └── dashboard/         # Protected dashboard (Phase 3)
├── components/
│   ├── todo/              # Task-related components
│   │   ├── TaskForm.tsx   # Add/edit task form
│   │   ├── TaskList.tsx   # Task list container
│   │   └── TaskCard.tsx   # Individual task display
│   └── ui/                # Reusable UI components
├── lib/
│   ├── auth.ts            # Better Auth client & hooks
│   └── api.ts             # API client with JWT auth
├── package.json
├── next.config.js
├── tailwind.config.js
├── tsconfig.json
└── .env.local
```

## Key Modules

### `lib/auth.ts`

Better Auth client configuration with exported hooks:

- `signIn(email, password)` - User login
- `signUp(email, password)` - User registration
- `signOut()` - User logout
- `useSession()` - Get current session
- `getCurrentUser()` - Get current user data

### `lib/api.ts`

API client with automatic JWT token attachment:

- `fetchWithAuth()` - Internal wrapper that adds Bearer token
- `getTasks()` - Fetch all user tasks
- `createTask(task)` - Create new task
- `updateTask(id, task)` - Update existing task
- `deleteTask(id)` - Delete task
- `toggleComplete(id)` - Toggle task completion
- `getTask(id)` - Get single task

**Auto-Authentication**: All API calls automatically include the JWT token from the current Better Auth session. If a 401 Unauthorized response is received, the user is automatically signed out and redirected to login.

## Environment Variables

```env
# Better Auth Configuration
BETTER_AUTH_SECRET=zUbHH0fuh2m7hK7AbMzblkaQzo26f7w3
BETTER_AUTH_URL=http://localhost:3000

# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## API Integration

The frontend expects the backend to be running at `http://localhost:8000` with the following endpoints:

- `GET /api/tasks` - List tasks
- `POST /api/tasks` - Create task
- `GET /api/tasks/{id}` - Get task
- `PUT /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task
- `PATCH /api/tasks/{id}/complete` - Toggle completion

All endpoints require JWT authentication via `Authorization: Bearer <token>` header.

## Responsive Design

The UI is built mobile-first using Tailwind CSS responsive breakpoints:

- `sm:` - 640px (small tablets)
- `md:` - 768px (tablets)
- `lg:` - 1024px (laptops)
- `xl:` - 1280px (desktops)

## Development Status

### Phase 2: Foundational ✅

- [x] Package configuration (package.json)
- [x] Environment variables (.env.local)
- [x] Next.js config (next.config.js)
- [x] Tailwind config (tailwind.config.js)
- [x] Auth module (lib/auth.ts)
- [x] API client (lib/api.ts)
- [x] Root layout and home page

### Phase 3: Authentication (Pending)

- [ ] Login page
- [ ] Signup page
- [ ] Dashboard layout with protection
- [ ] Session management

### Phase 4-5: Task CRUD (Pending)

- [ ] Task form component
- [ ] Task list component
- [ ] Task card component
- [ ] Dashboard integration

## Deployment

### Vercel

1. Push code to GitHub
2. Import project in Vercel
3. Set environment variables:
   - `BETTER_AUTH_SECRET`
   - `BETTER_AUTH_URL` (production URL)
   - `NEXT_PUBLIC_API_URL` (backend URL)
4. Deploy

## Testing

```bash
# Lint code
npm run lint

# Type check
npx tsc --noEmit
```

## License

MIT
