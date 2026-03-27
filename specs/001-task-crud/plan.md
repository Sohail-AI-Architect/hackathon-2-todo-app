# Implementation Plan: Basic Task CRUD – Phase I

**Branch**: `001-task-crud` | **Date**: 2026-03-20 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/001-task-crud/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a minimal command-line Todo application with five CRUD operations (add, view, update, delete, toggle) using Python standard library only. Technical approach: single-file application with `TodoManager` class holding in-memory task storage, infinite while-loop menu, and string-based feedback for all operations.

## Technical Context

**Language/Version**: Python 3.11+ (UV managed)
**Primary Dependencies**: None (standard library only)
**Storage**: In-memory list of dictionaries
**Testing**: Manual testing via console (unit tests optional per constitution)
**Target Platform**: Cross-platform (Linux, macOS, Windows terminal)
**Project Type**: Single-file CLI application
**Performance Goals**: Instant response (<100ms) for all operations, single-user console app
**Constraints**: Zero external imports, no file I/O, no persistence, no colors/ANSI, no advanced UI
**Scale/Scope**: Single session, ephemeral data, one user interacting via console

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Constitution Principle | Compliance | Notes |
|------------------------|------------|-------|
| I. Spec-Driven Development | ✅ PASS | All code will map to spec requirements |
| II. Hierarchy of Authority | ✅ PASS | Plan derived from spec and constitution |
| III. Zero External Dependencies | ✅ PASS | No imports beyond standard library |
| IV. In-Memory Storage | ✅ PASS | List of dicts, no persistence |
| V. Input Validation & Error Handling | ✅ PASS | All inputs stripped, IDs validated, graceful errors |
| VI. Simple Console Interface | ✅ PASS | Numbered menu, text output, optional emojis |
| Phase I Rules: Task Structure | ✅ PASS | id, title, description, completed fields |
| Phase I Rules: Design Patterns | ✅ PASS | Single file, TodoManager class, while True loop |
| Phase I Forbidden Items | ✅ PASS | No external libs, no I/O, no web, no colors |
| Quality Gates | ✅ PASS | All 5 CRUD ops, clean code, type hints |

**Gate Result**: ✅ ALL PASS - No violations. Proceeding to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/001-task-crud/
├── plan.md              # This file
├── research.md          # Phase 0 output (below)
├── data-model.md        # Phase 1 output (below)
├── quickstart.md        # Phase 1 output (below)
├── contracts/           # Phase 1 output (N/A - no API contracts for CLI)
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
src/
└── main.py              # Single-file application with TodoManager class

tests/                   # Optional - manual testing only per Phase I constraints
└── manual-test-cases.md # Documented test scenarios (if tests requested)
```

**Structure Decision**: Single-file structure selected per constitution Phase I rules. `src/main.py` contains all code: `TodoManager` class with task storage and CRUD methods, plus main loop with menu. No separate modules needed for this scope.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations detected. All design decisions align with Phase I constraints. Complexity is minimal by design.

---

## Phase 0: Research & Technical Decisions

**Purpose**: Resolve any technical unknowns and document decisions.

### Research Findings

| Decision | Rationale | Alternatives Considered |
|----------|-----------|------------------------|
| Use `list[dict]` for storage | Dicts require no imports, simple key access, match spec exactly | Dataclasses (would need `from dataclasses import dataclass`), custom classes (unnecessary complexity) |
| Use `input().strip()` for all input | Constitution requires stripping; `.strip()` is built-in | No alternative needed |
| Use `try/except ValueError` for ID parsing | Handles non-integer input gracefully per constitution | `str.isdigit()` check (less robust, doesn't handle negative numbers) |
| Use f-strings for output formatting | Standard in Python 3.6+, clean syntax | `.format()` or `%` formatting (older, less readable) |
| Use `while True` with `break` on exit | Constitution mandates infinite loop until exit | Flag-based loop (unnecessary complexity) |
| Return strings from methods | Main loop handles all printing; separation of concerns | Print inside methods (tighter coupling, harder to test) |
| Use `_find_task_by_id()` helper | DRY principle for update/delete/toggle operations | Duplicate search logic in each method (violates DRY) |

**All NEEDS CLARIFICATION items resolved**: None existed - constitution provided all constraints.

---

## Phase 1: Design & Data Model

### Data Model (`data-model.md`)

**Task Entity**:
```python
task = {
    "id": int,          # Auto-increment, starts at 1, never reused
    "title": str,       # Required, 1-200 characters
    "description": str, # Optional, can be empty string
    "completed": bool   # Default False, toggles True/False
}
```

**TodoManager Class**:
```python
class TodoManager:
    def __init__(self):
        self.tasks: list[dict] = []
        self.next_id: int = 1
    
    def add_task(self, title: str, description: str = "") -> str
    def list_tasks(self) -> str
    def update_task(self, task_id: int, new_title: str | None, new_desc: str | None) -> str
    def delete_task(self, task_id: int) -> str
    def toggle_complete(self, task_id: int) -> str
    def _find_task_by_id(self, task_id: int) -> dict | None  # Internal helper
```

**Validation Rules** (from spec FR-003, FR-009, FR-010):
- Title: non-empty after strip, length ≤ 200
- ID: positive integer, must exist in tasks list
- All inputs: `.strip()` applied
- Invalid input: clear error message, no crash

**State Transitions**:
- Task creation: `id` assigned from `next_id`, `next_id` increments
- Toggle: `completed` flips `False ↔ True`
- Delete: task removed from list, `id` never reused

### API Contracts (`contracts/`)

**N/A for Phase I CLI**: This is a console application with no HTTP/API layer. User interaction occurs via numbered menu prompts. Contract is the menu interface:

```
1. Add Task
2. View Tasks
3. Update Task
4. Delete Task
5. Mark Complete/Incomplete
6. Exit
```

### Quickstart Guide (`quickstart.md`)

```markdown
# Quickstart: Todo App Phase I

## Prerequisites

- Python 3.11+ installed
- UV package manager (optional, for running)

## Run the Application

```bash
# Using Python directly
python src/main.py

# Or using UV (if configured)
uv run src/main.py
```

## Basic Usage

1. App starts and displays numbered menu
2. Enter number (1-6) for desired operation
3. Follow prompts for input (title, description, ID)
4. See confirmation or error message after each action
5. Select option 6 to exit

## Example Session

```
=== Todo App ===
1. Add Task
2. View Tasks
3. Update Task
4. Delete Task
5. Mark Complete/Incomplete
6. Exit

Choose option: 1
Enter title: Buy groceries
Enter description (optional): Milk, eggs, bread

Task added successfully: [1] Buy groceries

Choose option: 2

=== Your Tasks ===
[1] Buy groceries - Pending
    Description: Milk, eggs, bread

Choose option: 6
Goodbye!
```

## Exit Codes

- 0: Clean exit (user selected Exit)
- 1: Unexpected error (should never occur per constitution)
```

---

## Phase 2: Implementation Readiness

**Constitution Check Re-evaluation**: ✅ PASS (no changes since initial check)

**Artifacts Generated**:
- ✅ `research.md` - Phase 0 complete (table above)
- ✅ `data-model.md` - Phase 1 complete (class structure and validation)
- ✅ `quickstart.md` - Phase 1 complete (usage guide)
- ✅ `contracts/` - N/A (CLI app, no API layer)

**Ready for `/sp.tasks`**: All planning artifacts complete. Specification and plan provide sufficient detail for task breakdown.
