---
id: 0002
title: Create Task CRUD Implementation Plan
stage: plan
date: 2026-03-20
surface: agent
model: qwen-code
feature: 001-task-crud
branch: 001-task-crud
user: sohailnawaz
command: /sp.plan
labels: ["plan", "phase-1", "task-crud", "cli"]
links:
  spec: specs/001-task-crud/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-task-crud/plan.md
tests:
  - N/A
---

## Prompt

/sp.plan # Plan: Implementation Approach for Basic Task CRUD – Phase I (Console In-Memory Todo App)

Phase: I  
Status: Active  
Version: 1.0  
Linked Specification: specs/task-crud.md  
Linked Constitution: constitution.md  
Date: 2025

## High-Level Architecture
- Single-file application (src/main.py)
- One central class: TodoManager
  - Holds in-memory task storage
  - Manages ID counter
  - Implements all five CRUD operations as methods
- Main program loop:
  - Infinite while True
  - Displays numbered menu
  - Reads user choice
  - Calls appropriate TodoManager method
  - Shows result/feedback
- Exit condition: user selects option 6 (or equivalent)

## Component Breakdown

### 1. TodoManager Class
- Attributes:
  - tasks: list[dict] = []           # storage
  - next_id: int = 1                 # auto-increment counter
- Methods (one per feature + helpers):
  - add_task(title: str, description: str = "") → str (confirmation or error)
  - list_tasks() → str (formatted output or "no tasks" message)
  - update_task(task_id: int, new_title: str | None, new_desc: str | None) → str
  - delete_task(task_id: int) → str
  - toggle_complete(task_id: int) → str
  - _find_task_by_id(task_id: int) → dict | None (internal helper)

### 2. Task Data Structure
- Each task: dict with exactly these keys:
  - "id": int
  - "title": str
  - "description": str
  - "completed": bool

### 3. Main Program Flow
- Initialize TodoManager instance
- Print welcome header
- While loop:
  - Print menu (6 options)
  - Read choice (input().strip())
  - Handle each case:
    1 → add_task flow (prompt title + desc)
    2 → print list_tasks()
    3 → update flow (prompt ID + optional title/desc)
    4 → delete flow (prompt ID)
    5 → toggle flow (prompt ID)
    6 → break loop + goodbye message
  - Invalid choice → error message
- All inputs: .strip() + validation
- ID inputs: try int() → except ValueError → error message

## Key Implementation Decisions
- Use dicts instead of dataclasses (no imports needed)
- Return strings from all methods → main loop just prints them
- Keep prompts and messages inside main() for simplicity
- No separate files or modules (Phase I constraint)
- Error handling:
  - Empty title → error
  - Invalid ID → "not found"
  - Non-integer ID → "invalid input"
- Formatting:
  - Simple print lines
  - Status: "Completed" / "Pending" or ✅ / ⭕
  - Description shown only if non-empty

## Constraints to Respect
- No external imports whatsoever
- No file I/O or persistence
- Follow constitution strictly (no colors, no rich UI, no extras)
- All output via print()
- Keep code readable with type hints and short docstrings

This plan is derived directly from constitution.md and specs/task-crud.md.  
No deviation allowed without updating constitution or specification first.

## Response snapshot

Completed implementation plan at `specs/001-task-crud/plan.md`. Constitution Check passed all 10 gates (zero violations). Technical context documented: Python 3.11+, zero dependencies, in-memory list[dict] storage, single-file CLI. Project structure: src/main.py with TodoManager class. Phase 0 research completed with 7 technical decisions documented (list[dict] over dataclasses, f-strings, try/except for ID parsing, etc.). Phase 1 design complete: data-model.md (Task entity structure, TodoManager class with 6 methods, validation rules), quickstart.md (usage guide with example session). Contracts N/A (CLI has no API layer). Ready for /sp.tasks command.

## Outcome

- ✅ Impact: Complete implementation plan with all Phase 0/Phase 1 artifacts. Constitution Check passed. Technical decisions documented. Ready for task breakdown.
- 🧪 Tests: N/A (planning phase - no code changes)
- 📁 Files: 1 updated (plan.md with research.md, data-model.md, quickstart.md content embedded)
- 🔁 Next prompts: `/sp.tasks` to create implementation task breakdown, then `/sp.implement` or `/sp.green` for coding
- 🧠 Reflection: Constitution provided all constraints upfront; planning was straightforward translation of user-provided architecture into template structure

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: Proceed to `/sp.tasks` for task breakdown by user story
