# Tasks: Basic Task CRUD – Phase I

**Input**: Design documents from `specs/001-task-crud/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are OPTIONAL for Phase I - manual testing only per constitution. No test tasks included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- Paths shown below assume single project structure per plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create `src/` directory structure per implementation plan
- [x] T002 Create empty `src/main.py` file with Python shebang and module docstring

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T003 [P] Create `TodoManager` class in `src/main.py` with `__init__` method
- [x] T004 [P] Initialize `self.tasks: list[dict] = []` in `TodoManager.__init__`
- [x] T005 [P] Initialize `self.next_id: int = 1` in `TodoManager.__init__`
- [x] T006 Create `_find_task_by_id(task_id: int) -> dict | None` helper method in `TodoManager`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Add New Task (Priority: P1) 🎯 MVP

**Goal**: Users can add tasks with title and optional description, receiving auto-incremented IDs

**Independent Test**: Launch app, select "Add Task", enter title and description, verify task created with ID and confirmation message

### Implementation for User Story 1

- [x] T007 [P] [US1] Create `add_task(title: str, description: str = "") -> str` method signature in `src/main.py`
- [x] T008 [US1] Implement title validation in `add_task`: check non-empty after strip and length ≤ 200
- [x] T009 [US1] Implement task dict creation with id, title, description, completed=False in `add_task`
- [x] T010 [US1] Implement task append to `self.tasks` and `self.next_id` increment in `add_task`
- [x] T011 [US1] Implement success/error message return in `add_task` method

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - View All Tasks (Priority: P2)

**Goal**: Users can view all tasks with ID, title, status, and description in readable format

**Independent Test**: Add tasks, select "View Tasks", verify all tasks display correctly with status indicators

### Implementation for User Story 2

- [x] T012 [P] [US2] Create `list_tasks() -> str` method signature in `src/main.py`
- [x] T013 [US2] Implement empty tasks check: return "No tasks yet. Add some!" message
- [x] T014 [US2] Implement task formatting loop with ID, title, status (Completed/Pending), description
- [x] T015 [US2] Add conditional description display (only if non-empty) in `list_tasks`

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Update Task (Priority: P3)

**Goal**: Users can update title and/or description of existing tasks by ID

**Independent Test**: Add a task, select "Update Task", enter ID and new values, verify changes reflected

### Implementation for User Story 3

- [x] T016 [P] [US3] Create `update_task(task_id: int, new_title: str | None, new_desc: str | None) -> str` method signature
- [x] T017 [US3] Implement task lookup using `_find_task_by_id` helper with "not found" error
- [x] T018 [US3] Implement conditional title update (only if new_title provided and non-empty)
- [x] T019 [US3] Implement conditional description update (None = keep, empty string = clear)
- [x] T020 [US3] Implement success message return in `update_task` method

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently

---

## Phase 6: User Story 4 - Delete Task (Priority: P4)

**Goal**: Users can delete tasks by ID, with IDs never being reused

**Independent Test**: Add tasks, select "Delete Task", enter ID, verify task removed and ID not reused

### Implementation for User Story 4

- [x] T021 [P] [US4] Create `delete_task(task_id: int) -> str` method signature in `src/main.py`
- [x] T022 [US4] Implement task lookup using `_find_task_by_id` with "not found" error
- [x] T023 [US4] Implement task removal from `self.tasks` list
- [x] T024 [US4] Implement success message with deleted task title/ID

**Checkpoint**: At this point, User Stories 1-4 should all work independently

---

## Phase 7: User Story 5 - Toggle Task Status (Priority: P5)

**Goal**: Users can toggle task completion status between Pending and Completed

**Independent Test**: Add a task, select "Toggle Status", enter ID, verify status flips with confirmation

### Implementation for User Story 5

- [x] T025 [P] [US5] Create `toggle_complete(task_id: int) -> str` method signature in `src/main.py`
- [x] T026 [US5] Implement task lookup using `_find_task_by_id` with "not found" error
- [x] T027 [US5] Implement boolean toggle: `task["completed"] = not task["completed"]`
- [x] T028 [US5] Implement status message showing new state (Completed/Pending)

**Checkpoint**: All five user stories should now be independently functional

---

## Phase 8: Main Program Loop & Polish

**Purpose**: Wire everything together with the console menu interface and polish messages

- [x] T029 Create `if __name__ == "__main__":` block in `src/main.py`
- [x] T030 Instantiate `TodoManager()` and print welcome header
- [x] T031 Implement `while True:` infinite loop with numbered menu (options 1-6)
- [x] T032 Implement menu choice reading with `input().strip()`
- [x] T033 Implement case 1: Add Task flow (prompt title, prompt description, print result)
- [x] T034 Implement case 2: View Tasks flow (print `list_tasks()` result)
- [x] T035 Implement case 3: Update Task flow (prompt ID with validation, prompt new title/desc, print result)
- [x] T036 Implement case 4: Delete Task flow (prompt ID with validation, print result)
- [x] T037 Implement case 5: Toggle Status flow (prompt ID with validation, print result)
- [x] T038 Implement case 6: Exit flow (goodbye message and break loop)
- [x] T039 Implement invalid choice handling with error message
- [x] T040 Add `try/except ValueError` for all ID inputs with graceful error messages
- [x] T041 Polish all feedback messages with consistent formatting and optional emojis (✅, ❌, 📋)

**Checkpoint**: Full application is now functional with all 5 CRUD operations

---

## Phase 9: Final Validation & README

**Purpose**: Verify all features work and provide usage documentation

- [x] T042 Test all 5 CRUD operations manually against spec acceptance criteria
- [x] T043 Verify no unhandled exceptions on invalid inputs (empty title, bad IDs, non-integers)
- [x] T044 Create `README.md` with setup instructions (`python src/main.py` or `uv run src/main.py`)
- [x] T045 Add brief demo/example session to `README.md`
- [x] T046 Final constitution compliance check (no external imports, no I/O, no colors)

**Checkpoint**: Phase I implementation complete and ready for submission

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User stories can proceed in parallel (if staffed) or sequentially (P1 → P2 → P3 → P4 → P5)
- **Main Loop & Polish (Phase 8)**: Depends on all user story methods being complete
- **Final Validation (Phase 9)**: Depends on complete implementation

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent of US1
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Independent of US1/US2
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Independent of US1/US2/US3
- **User Story 5 (P5)**: Can start after Foundational (Phase 2) - Independent of all previous stories

### Within Each User Story

- Method signature before implementation
- Validation before core logic
- Core logic before message formatting
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks (T001-T002) can run in parallel
- All Foundational tasks (T003-T006) marked [P] can run in parallel
- Once Foundational completes, all user stories can start in parallel
- Within each user story, method signature tasks [P] can run in parallel with other stories

---

## Parallel Example: Foundational Phase

```bash
# Launch all Foundational tasks together:
Task: "T003 [P] Create TodoManager class in src/main.py with __init__ method"
Task: "T004 [P] Initialize self.tasks: list[dict] = [] in TodoManager.__init__"
Task: "T005 [P] Initialize self.next_id: int = 1 in TodoManager.__init__"
# Then sequentially:
Task: "T006 Create _find_task_by_id helper method"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T002)
2. Complete Phase 2: Foundational (T003-T006)
3. Complete Phase 3: User Story 1 (T007-T011)
4. **STOP and VALIDATE**: Test Add Task functionality manually
5. Demo if ready (can add tasks, but can't view them yet - limited MVP)

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (Add Task) → Test independently → Can add tasks
3. Add User Story 2 (View Tasks) → Test independently → Can add and view tasks (usable MVP!)
4. Add User Story 3 (Update) → Test independently → Can add, view, update
5. Add User Story 4 (Delete) → Test independently → Full CRUD available
6. Add User Story 5 (Toggle) → Test independently → All features complete
7. Complete Phase 8: Main Loop integration
8. Complete Phase 9: README and final validation

### Sequential Implementation (Recommended for Phase I)

With single developer:

1. Complete phases sequentially: Setup → Foundational → US1 → US2 → US3 → US4 → US5 → Main Loop → Validation
2. Commit after each task or logical group
3. Test each story independently at checkpoint before proceeding

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [Story] label maps task to specific user story for traceability (US1-US5)
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Phase I constraint: Single file (`src/main.py`), no external imports, no persistence
