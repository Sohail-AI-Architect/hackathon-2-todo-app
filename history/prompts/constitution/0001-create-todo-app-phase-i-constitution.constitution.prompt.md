---
id: 0001
title: Create Todo App Phase I Constitution
stage: constitution
date: 2026-03-20
surface: agent
model: qwen-code
feature: none
branch: main
user: sohailnawaz
command: /sp.constitution
labels: ["constitution", "phase-1", "cli", "python"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A
---

## Prompt

/sp.constitution # Todo App Constitution – Phase I (CLI / Console In-Memory Version)

## Core Principles
- Strict **Spec-Driven Development** only  
  → No code is allowed to be written, changed, or suggested unless it directly implements a clearly defined, approved task from the current specification.
- All code generation must be driven by Claude Code (or equivalent agent) reading the spec files.
- Constitution is the highest authority → Specification → Plan → Tasks → Implementation (strict hierarchy)
- Human writes/refines specs → AI implements from specs (no freestyle/vibe coding)

## Phase I Non-Negotiable Rules
- Language & Runtime: Python 3.11+ (preferably 3.13), managed with UV
- Dependencies: **ZERO external packages** – only Python standard library allowed
- Storage: **In-memory only** (list of dictionaries or similar structure)
- No persistence of any kind (no files, no json, no pickle, no database)
- Task structure (mandatory fields):
  - id: integer (auto-increment, starts at 1, never reused after delete)
  - title: string (required, 1–200 characters)
  - description: string (optional, can be empty)
  - completed: boolean (default: False)
- User interface: Simple numbered menu in an infinite console loop
- Input handling:
  - Strip all inputs
  - Validate IDs (must be positive integer)
  - Graceful error messages on invalid input (never crash)
- Output:
  - Clear, readable formatting
  - Use simple text + occasional emojis for feedback only
  - No ANSI colors, no rich library, no fancy tables

## Allowed Design Patterns
- Single main file recommended (src/main.py)
- One central class (strongly recommended: TodoManager or similar)
- While True main loop with numbered choices
- Helper methods for each operation (add, list, update, delete, toggle)

## Explicitly Forbidden in Phase I
- Any external library import (fastapi, pydantic, rich, click, typer, etc.)
- File I/O or serialization
- Database connections
- Web/server/HTTP features
- Authentication or users
- Colors or advanced terminal UI
- Recurring tasks, due dates, priorities, tags (save for later phases)
- Any feature not explicitly listed in the Phase I specification

## Quality & Acceptance Gates
- Application must never raise unhandled exceptions
- Every operation must return clear success/failure feedback to user
- List view must show ID + title + status (completed/pending) + description (if present)
- All five basic CRUD features must be fully functional:
  1. Add new task
  2. List/view all tasks
  3. Update title and/or description of existing task
  4. Delete task by ID
  5. Toggle complete/incomplete status
- Clean code: meaningful names, type hints where helpful, docstrings on methods

This constitution is the supreme rule for Phase I decisions.  
Any violation must first result in updating this file before proceeding.

## Response snapshot

Created initial constitution (v1.0.0) for Todo App Phase I at `.specify/memory/constitution.md`. Filled all template placeholders with user-provided principles and rules. Six core principles established: Spec-Driven Development, Hierarchy of Authority, Zero External Dependencies, In-Memory Storage, Input Validation & Error Handling, Simple Console Interface. Added governance section with amendment procedure and semantic versioning policy. Validated compatibility with existing templates (plan-template.md, spec-template.md, tasks-template.md).

## Outcome

- ✅ Impact: Constitution v1.0.0 established as supreme authority for Phase I development. All template placeholders resolved. Templates verified compatible.
- 🧪 Tests: N/A (constitution creation - no code changes)
- 📁 Files: 1 created (`.specify/memory/constitution.md`), 1 PHR created
- 🔁 Next prompts: `/sp.specify` to create Phase I feature specification, `/sp.plan` for architecture planning
- 🧠 Reflection: User input provided complete constitution content; task was straightforward template filling with validation

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: Proceed to `/sp.specify` for Phase I CRUD feature specification
