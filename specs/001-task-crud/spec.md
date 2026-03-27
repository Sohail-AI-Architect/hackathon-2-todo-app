# Feature Specification: Basic Task CRUD – Phase I

**Feature Branch**: `001-task-crud`
**Created**: 2026-03-20
**Status**: Draft
**Input**: Build a minimal command-line Todo application with in-memory storage supporting five CRUD operations using Python standard library only

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add New Task (Priority: P1)

As a user, I can add a new task by providing a title and an optional description. The system automatically assigns a unique ID to the task.

**Why this priority**: This is the foundational operation that enables all other functionality. Without the ability to add tasks, the application has no value.

**Independent Test**: Can be fully tested by launching the app, selecting "Add Task", entering a title and optional description, and verifying the task is created with an ID and confirmation message.

**Acceptance Scenarios**:

1. **Given** the application is running, **When** I select "Add Task" and provide a valid title (non-empty, ≤200 characters) with optional description, **Then** the task is created with an auto-incremented ID and a confirmation message displays the ID and title.
2. **Given** I enter an empty title, **When** I attempt to add a task, **Then** I see a clear error message and can retry.
3. **Given** I enter a title longer than 200 characters, **When** I attempt to add a task, **Then** I see a clear error message and can retry.

---

### User Story 2 - View All Tasks (Priority: P2)

As a user, I can view a list of all my current tasks showing their IDs, titles, descriptions (if any), and completion status in a clean, readable format.

**Why this priority**: Users need to see their tasks to understand what they have. This is essential for the app to provide value, but requires tasks to exist first.

**Independent Test**: Can be fully tested by adding tasks, selecting "View Tasks", and verifying all tasks display with ID, title, status indicator, and description (when present).

**Acceptance Scenarios**:

1. **Given** I have multiple tasks, **When** I select "View Tasks", **Then** all tasks display with ID, title, status (Completed/Pending), and description (if non-empty).
2. **Given** I have no tasks, **When** I select "View Tasks", **Then** I see a friendly message like "No tasks yet. Add some!"
3. **Given** I have tasks with and without descriptions, **When** I view tasks, **Then** descriptions are shown only for tasks that have them.

---

### User Story 3 - Update Task (Priority: P3)

As a user, I can update the title and/or description of an existing task by specifying its ID. I can choose to update only one field while keeping the other unchanged.

**Why this priority**: Allows correction of mistakes and refinement of task details. Important but not essential for basic MVP functionality.

**Independent Test**: Can be fully tested by adding a task, selecting "Update Task", entering the task ID, providing new title/description values, and verifying the changes are reflected when viewing tasks.

**Acceptance Scenarios**:

1. **Given** I have a task with ID 3, **When** I select "Update Task", enter ID 3, and provide a new title, **Then** the task title updates and a confirmation message displays.
2. **Given** I have a task, **When** I update it but leave the title blank, **Then** the existing title is preserved.
3. **Given** I enter a non-existent task ID, **When** I try to update, **Then** I see an error "Task ID X not found".

---

### User Story 4 - Delete Task (Priority: P4)

As a user, I can delete any task by providing its ID. Deleted tasks are permanently removed and their IDs are never reused.

**Why this priority**: Enables task management and cleanup. Important for usability but can be deferred until after core create/read operations work.

**Independent Test**: Can be fully tested by adding tasks, selecting "Delete Task", entering an ID, and verifying the task no longer appears in the list and the ID is not reused for new tasks.

**Acceptance Scenarios**:

1. **Given** I have a task with ID 4, **When** I select "Delete Task" and enter ID 4, **Then** the task is removed and a confirmation message displays.
2. **Given** I enter a non-existent task ID, **When** I try to delete, **Then** I see an error "Task ID X not found".
3. **Given** I delete task ID 3, **When** I add a new task, **Then** the new task receives ID 5 (continuing the sequence, not reusing 3).

---

### User Story 5 - Toggle Task Status (Priority: P5)

As a user, I can toggle (mark as complete or incomplete) the status of any task by providing its ID.

**Why this priority**: Enables tracking task completion. Valuable feature but can be deferred until basic CRUD operations are functional.

**Independent Test**: Can be fully tested by adding a task, selecting "Toggle Status", entering the ID, and verifying the status changes from Pending to Completed (or vice versa) with a confirmation message.

**Acceptance Scenarios**:

1. **Given** I have a pending task with ID 2, **When** I select "Toggle Status" and enter ID 2, **Then** the task status changes to completed with a confirmation message.
2. **Given** I have a completed task, **When** I toggle its status, **Then** it changes back to pending.
3. **Given** I enter a non-existent task ID, **When** I try to toggle, **Then** I see an error message.

---

### Edge Cases

- **Invalid ID input**: When user enters non-integer ID (e.g., "abc"), the system displays a clear error and prompts again without crashing.
- **Empty task list operations**: When user tries to update/delete/toggle with no tasks existing, the system shows a helpful message.
- **Whitespace-only title**: When user enters only spaces as title, the system treats it as empty and shows validation error.
- **Very long description**: Descriptions over 200 characters are accepted (no hard limit specified, but title has 200-char limit).
- **Rapid sequential operations**: User can perform multiple operations in sequence without issues (infinite loop handles this).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a numbered menu interface with options for: Add Task, View Tasks, Update Task, Delete Task, Toggle Status, and Exit.
- **FR-002**: System MUST automatically assign sequential integer IDs starting from 1, never reusing IDs from deleted tasks.
- **FR-003**: System MUST validate task titles are non-empty and ≤200 characters before creating a task.
- **FR-004**: System MUST allow optional descriptions that can be empty strings.
- **FR-005**: System MUST display all tasks with ID, title, status indicator (Completed/Pending), and description (if non-empty).
- **FR-006**: System MUST allow updating title and/or description independently (leaving a field blank preserves existing value).
- **FR-007**: System MUST validate task IDs exist before update, delete, or toggle operations and show clear error if not found.
- **FR-008**: System MUST toggle task completion status between true (Completed) and false (Pending).
- **FR-009**: System MUST strip whitespace from all user inputs.
- **FR-010**: System MUST handle invalid input (non-integer IDs, empty titles) gracefully with clear error messages and never crash.
- **FR-011**: System MUST provide immediate feedback (success or error) after every operation.
- **FR-012**: System MUST run in an infinite loop until user selects Exit option.

### Key Entities

- **Task**: A single todo item with four attributes: unique integer ID, title (required string), description (optional string), and completion status (boolean).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can complete all five CRUD operations (add, view, update, delete, toggle) without encountering unhandled exceptions.
- **SC-002**: Every user action receives feedback within 1 second (instant console response).
- **SC-003**: 100% of invalid inputs (bad IDs, empty titles) are handled with clear error messages rather than crashes.
- **SC-004**: Users can successfully add a task and see it in the list on the first attempt when following the menu prompts.
- **SC-005**: Task IDs remain unique and sequential throughout the session, with deleted IDs never reused.
