---
id: 0003
title: Create Task CRUD Implementation Tasks
stage: tasks
date: 2026-03-20
surface: agent
model: qwen-code
feature: 001-task-crud
branch: 001-task-crud
user: sohailnawaz
command: /sp.tasks
labels: ["tasks", "phase-1", "task-crud", "cli"]
links:
  spec: specs/001-task-crud/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-task-crud/tasks.md
tests:
  - N/A (manual testing per Phase I constitution)
---

## Prompt

/sp.tasks # Generate implementation tasks for Basic Task CRUD Phase I

Context: Single-file CLI Todo app with 5 CRUD operations, Python standard library only, in-memory storage.

## Task List

### T-001: Project Skeleton & TodoManager Class Setup
- Description: Create the basic file structure and define the TodoManager class with storage and ID counter.
- Preconditions: Project root exists, constitution.md and specification approved.
- Artifacts to create/modify:
  - src/main.py (new file)
- Expected output:
  - Class TodoManager with:
    - self.tasks: list[dict] = []
    - self.next_id: int = 1
  - Empty __init__ and placeholder methods (pass)
- Acceptance: File exists, class defined, no syntax errors.

### T-002: Implement add_task Method
- Description: Add logic to create a new task with validation.
- Artifacts: src/main.py
- Expected output:
  - Method: add_task(title: str, description: str = "") → str
  - Validate title: non-empty and ≤ 200 chars
  - Create dict with id, title, description, completed=False
  - Append to self.tasks
  - Increment self.next_id
  - Return success message with ID and title or error message
- Acceptance: Can add valid tasks, rejects invalid title, ID increments correctly.

### T-003: Implement list_tasks Method
- Description: Format and return string representation of all tasks.
- Artifacts: src/main.py
- Expected output:
  - Method: list_tasks() → str
  - If empty: return "No tasks yet..."
  - Else: build readable string with ID, status (Completed/Pending or ✅/⭕), title, description (if present)
- Acceptance: Clean output, shows status clearly, handles empty list.

### T-004: Implement Helper _find_task_by_id
- Description: Internal method to locate task by ID.
- Artifacts: src/main.py
- Expected output:
  - Method: _find_task_by_id(task_id: int) → dict | None
  - Return matching task dict or None
- Acceptance: Used correctly in later tasks, no side effects.

### T-005: Implement toggle_complete Method
- Description: Toggle completion status of a task.
- Artifacts: src/main.py
- Expected output:
  - Method: toggle_complete(task_id: int) → str
  - Find task using helper
  - If found: toggle completed bool, return status message
  - If not: return "Task not found"
- Acceptance: Status flips correctly, proper feedback.

### T-006: Implement delete_task Method
- Description: Remove task by ID.
- Artifacts: src/main.py
- Expected output:
  - Method: delete_task(task_id: int) → str
  - Find and remove from list
  - Return success with title/ID or error
  - ID counter not affected
- Acceptance: Task removed, list shrinks, confirmation shown.

### T-007: Implement update_task Method
- Description: Update title and/or description (optional fields).
- Artifacts: src/main.py
- Expected output:
  - Method: update_task(task_id: int, new_title: str | None = None, new_desc: str | None = None) → str
  - Find task
  - Update only provided fields (None = keep old)
  - Return success or error
- Acceptance: Partial updates work, blank input keeps old value.

### T-008: Implement Main Menu Loop
- Description: Create the console interaction loop.
- Artifacts: src/main.py
- Expected output:
  - if __name__ == "__main__":
  - manager = TodoManager()
  - Welcome print
  - while True:
    - Print menu (1-6)
    - choice = input().strip()
    - Handle each case with appropriate prompts and print(result)
    - Case 6: goodbye and break
    - Invalid: error message
  - All ID inputs: try/except ValueError
- Acceptance: Full interactive loop, no crashes on bad input.

### T-009: Polish Feedback & Error Messages
- Description: Ensure consistent, friendly messages throughout.
- Artifacts: src/main.py
- Expected output:
  - All methods return user-friendly strings
  - Use simple emojis sparingly (✅, ❌, 📋, etc.)
  - Consistent error format (e.g. "❌ Task 99 not found")
- Acceptance: App feels polished and helpful.

### T-010: Final Validation & README
- Description: Verify all features, add basic README.
- Artifacts:
  - src/main.py (final)
  - README.md
- Expected output:
  - All 5 features work as per spec
  - README: setup (uv run src/main.py), brief description
- Acceptance: Ready for submission (constitution, spec, tasks, code, README)

Execution Order Recommendation: T-001 → T-002 → T-003 → T-004 → T-005 → T-006 → T-007 → T-008 → T-009 → T-010
Each task must be implemented one at a time, tested, and committed before moving to the next.
No task may introduce features outside the specification.

## Response snapshot

Created tasks.md at `specs/001-task-crud/tasks.md` with 46 tasks organized into 9 phases. Phase 1-2: Setup and Foundational (6 tasks). Phase 3-7: Five user stories (US1-US5) with 22 implementation tasks total. Phase 8: Main program loop and polish (13 tasks). Phase 9: Final validation and README (5 tasks). All tasks follow strict checklist format with checkbox, ID, story labels where applicable, and file paths. Tests excluded per Phase I constitution (manual testing only). Parallel opportunities identified for Foundational phase and between user stories.

## Outcome

- ✅ Impact: Complete, actionable task breakdown ready for implementation. 46 tasks across 9 phases. Each task specific enough for LLM execution without additional context.
- 🧪 Tests: N/A (Phase I - manual testing per constitution)
- 📁 Files: 1 created (tasks.md), 1 PHR created
- 🔁 Next prompts: `/sp.implement` to start implementing tasks sequentially, or `/sp.green` for TDD approach (if tests requested)
- 🧠 Reflection: User-provided context gave detailed task list; translation to template format was straightforward mapping with proper story labels and phase organization

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: Proceed to `/sp.implement` starting with T001 (Project Skeleton)
