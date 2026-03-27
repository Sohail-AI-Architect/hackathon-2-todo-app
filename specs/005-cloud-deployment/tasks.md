# speckit.tasks - Phase V: Event-Driven Cloud Deployment

**Input**: Design documents from `/specs/005-cloud-deployment/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, quickstart.md

**Tests**: Manual verification only - no automated tests for Phase V (infrastructure deployment)

**Organization**: Tasks organized by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., [US1], [US2], [US3])
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and directory structure

**⚠️ CRITICAL**: No Phase V work can begin until setup is complete

- [ ] T-501 Create services/ directory at repository root
- [ ] T-502 Create services/notification/ directory structure
- [ ] T-503 Create services/reminder/ directory structure
- [ ] T-504 Create services/audit/ directory structure
- [ ] T-505 Create services/websocket/ directory structure
- [ ] T-506 Create k8s/helm/todo-chatbot/templates/dapr-components/ directory
- [ ] T-507 Create .github/workflows/ directory for CI/CD
- [ ] T-508 [P] Verify Dapr CLI installed: `dapr --version` (required: v1.10+)
- [ ] T-509 [P] Verify Minikube installed: `minikube version` (required: v1.30+)
- [ ] T-510 [P] Verify Helm installed: `helm version` (required: v3.7+)
- [ ] T-511 [P] Verify kubectl installed: `kubectl version --client` (required: v1.20+)
- [ ] T-512 [P] Verify Docker installed: `docker --version` (required: v20.10+)

**Checkpoint**: ✅ Setup complete - directory structure ready, all tools verified

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Dapr infrastructure setup - MUST be complete before ANY user story

**⚠️ CRITICAL**: No user story work can begin until Dapr infrastructure is running

- [ ] T-520 Start Minikube cluster: `minikube start --cpus=4 --memory=8192 --driver=docker`
- [ ] T-521 Initialize Dapr in Kubernetes: `dapr init -k`
- [ ] T-522 Verify Dapr pods running: `kubectl get pods -n dapr-system` (all 1/1 Running)
- [ ] T-523 Deploy Redpanda via Helm: `helm install redpanda redpanda/redpanda -n redpanda --create-namespace`
- [ ] T-524 Verify Redpanda running: `kubectl get pods -n redpanda`
- [ ] T-525 Create todo-app namespace: `kubectl create namespace todo-app`
- [ ] T-526 Create Dapr Pub/Sub component: `k8s/helm/todo-chatbot/templates/dapr-components/kafka-pubsub.yaml`
- [ ] T-527 Create Dapr Jobs component: `k8s/helm/todo-chatbot/templates/dapr-components/jobs.yaml`
- [ ] T-528 Verify Dapr components: `kubectl get components -n todo-app`
- [ ] T-529 Create event schema contracts: `specs/005-cloud-deployment/contracts/event-schemas.json`
- [ ] T-530 Document Dapr configuration in quickstart.md

**Checkpoint**: ✅ Dapr infrastructure ready - all user stories can now proceed

---

## Phase 3: User Story 1 - Event-Driven Task Processing (Priority: P1) 🎯 MVP

**Goal**: Extend backend to publish events for all task actions via Dapr Pub/Sub

**Independent Test**: Create a task via API and verify event is published to `task-events` topic with correct schema

### Implementation for User Story 1

#### Event Publisher Setup

- [ ] T-501 [P] [US1] Create event publisher service in backend/src/services/event_publisher.py
- [ ] T-502 [P] [US1] Create event schema models in backend/src/models/events.py (from data-model.md)
- [ ] T-503 [P] [US1] Create Dapr client configuration in backend/src/utils/dapr_client.py
- [ ] T-504 [US1] Implement publish_event() function with schema validation
- [ ] T-505 [US1] Add DAPR_HTTP_PORT environment variable to backend configuration

#### Task Events Integration

- [ ] T-510 [US1] Integrate event publishing into task creation endpoint (POST /api/{user_id}/tasks)
- [ ] T-511 [US1] Integrate event publishing into task update endpoint (PUT /api/{user_id}/tasks/{id})
- [ ] T-512 [US1] Integrate event publishing into task delete endpoint (DELETE /api/{user_id}/tasks/{id})
- [ ] T-513 [US1] Add event metadata (correlation_id, schema_version, source_service)
- [ ] T-514 [US1] Implement event schema validation before publishing

#### Testing & Verification

- [ ] T-520 [US1] Test task.created event: Create task, verify event in Kafka topic
- [ ] T-521 [US1] Test task.updated event: Update task, verify event in Kafka topic
- [ ] T-522 [US1] Test task.deleted event: Delete task, verify event in Kafka topic
- [ ] T-523 [US1] Verify event schema compliance (event_type, task_id, user_id, timestamp, data)
- [ ] T-524 [US1] Add logging for event publishing (success/failure)
- [ ] T-525 [US1] Document event publishing in backend README

**Checkpoint**: ✅ User Story 1 complete - Events published for all task actions with correct schema

---

## Phase 4: User Story 2 - Reminder & Scheduling System (Priority: P2)

**Goal**: Implement reminder scheduling using Dapr Jobs API

**Independent Test**: Schedule a reminder and verify it triggers at the scheduled time

### Implementation for User Story 2

#### Reminder Service Setup

- [ ] T-601 [P] [US2] Create reminder service in services/reminder/src/main.py
- [ ] T-602 [P] [US2] Create reminder data model in services/reminder/src/models/reminder.py
- [ ] T-603 [P] [US2] Create Dockerfile for reminder service
- [ ] T-604 [US2] Implement Dapr Jobs API client for scheduling
- [ ] T-605 [US2] Implement schedule_reminder() endpoint (POST /reminders)

#### Dapr Jobs Integration

- [ ] T-610 [US2] Create Dapr Job on reminder creation with scheduled_time
- [ ] T-611 [US2] Implement job callback handler for triggered reminders
- [ ] T-612 [US2] Publish reminder.triggered event to reminders topic
- [ ] T-613 [US2] Implement cancel_reminder() endpoint (DELETE /reminders/{id})
- [ ] T-614 [US2] Cancel Dapr Job on reminder cancellation

#### Recurring Reminders

- [ ] T-620 [US2] Support cron expressions for recurring reminders
- [ ] T-621 [US2] Create recurring Dapr Jobs with cron schedule
- [ ] T-622 [US2] Test daily recurring reminders
- [ ] T-623 [US2] Test weekly recurring reminders

#### Testing & Verification

- [ ] T-630 [US2] Test reminder scheduling: Create reminder, verify Dapr Job created
- [ ] T-631 [US2] Test reminder trigger: Wait for scheduled time, verify event published
- [ ] T-632 [US2] Test reminder cancellation: Cancel reminder, verify Dapr Job cancelled
- [ ] T-633 [US2] Test recurring reminders: Verify multiple triggers
- [ ] T-634 [US2] Document reminder API in services/reminder/README.md

**Checkpoint**: ✅ User Story 2 complete - Reminders scheduled and triggered via Dapr Jobs API

---

## Phase 5: User Story 3 - Notification Service (Priority: P3)

**Goal**: Consume events and send notifications to users via multiple channels

**Independent Test**: Subscribe to events and verify notifications are sent

### Implementation for User Story 3

#### Notification Service Setup

- [ ] T-701 [P] [US3] Create notification service in services/notification/src/main.py
- [ ] T-702 [P] [US3] Create notification data model in services/notification/src/models/notification.py
- [ ] T-703 [P] [US3] Create Dockerfile for notification service
- [ ] T-704 [US3] Implement Dapr subscription for task-events topic
- [ ] T-705 [US3] Implement Dapr subscription for reminders topic

#### Event Consumption

- [ ] T-710 [US3] Create Dapr subscription YAML: notification-subscription.yaml
- [ ] T-711 [US3] Implement handle_task_event() consumer function
- [ ] T-712 [US3] Implement handle_reminder_event() consumer function
- [ ] T-713 [US3] Parse event schema and extract user_id, task_id, event_type
- [ ] T-714 [US3] Store notification in database (notifications table)

#### Notification Delivery

- [ ] T-720 [US3] Implement log channel (initial implementation)
- [ ] T-721 [US3] Implement API channel (POST to notification endpoint)
- [ ] T-722 [US3] Implement retry logic via Dapr retry policies
- [ ] T-723 [US3] Add notification status tracking (pending, sent, failed)
- [ ] T-724 [US3] Implement notification preferences (future enhancement)

#### Testing & Verification

- [ ] T-730 [US3] Test event consumption: Publish event, verify received by service
- [ ] T-731 [US3] Test notification delivery: Verify notification sent to user
- [ ] T-732 [US3] Test retry logic: Simulate failure, verify retry attempted
- [ ] T-733 [US3] Test multiple channels: Verify channel selection working
- [ ] T-734 [US3] Document notification service in services/notification/README.md

**Checkpoint**: ✅ User Story 3 complete - Notifications sent via configured channels

---

## Phase 6: User Story 4 - Real-Time Updates (Priority: P4)

**Goal**: Provide real-time updates to connected users via WebSocket

**Independent Test**: Connect via WebSocket and verify updates pushed in real-time

### Implementation for User Story 4

#### WebSocket Service Setup

- [ ] T-801 [P] [US4] Create WebSocket service in services/websocket/src/main.py
- [ ] T-802 [P] [US4] Create WebSocket connection handler in services/websocket/src/websocket_handler.py
- [ ] T-803 [P] [US4] Create Dockerfile for WebSocket service
- [ ] T-804 [US4] Implement WebSocket server (Node.js with ws or Python with websockets)
- [ ] T-805 [US4] Implement JWT authentication for WebSocket connections

#### Event Subscription

- [ ] T-810 [US4] Subscribe to task-events topic via Dapr
- [ ] T-811 [US4] Subscribe to task-updates topic via Dapr
- [ ] T-812 [US4] Implement user isolation (users only receive their own events)
- [ ] T-813 [US4] Implement connection management (track connected users)
- [ ] T-814 [US4] Implement reconnection logic for dropped connections

#### Real-Time Push

- [ ] T-820 [US4] Implement push_to_user() function for WebSocket messages
- [ ] T-821 [US4] Format WebSocket messages (event_type, data, timestamp)
- [ ] T-822 [US4] Handle high event volume (message queuing if needed)
- [ ] T-823 [US4] Implement horizontal scaling for WebSocket service
- [ ] T-824 [US4] Add connection health checks (ping/pong)

#### Testing & Verification

- [ ] T-830 [US4] Test WebSocket connection: Connect, verify authenticated
- [ ] T-831 [US4] Test real-time updates: Trigger event, verify pushed to client
- [ ] T-832 [US4] Test user isolation: User A only receives User A's events
- [ ] T-833 [US4] Test reconnection: Disconnect, reconnect, verify missed events (if supported)
- [ ] T-834 [US4] Document WebSocket service in services/websocket/README.md

**Checkpoint**: ✅ User Story 4 complete - Real-time updates pushed to connected clients

---

## Phase 7: User Story 5 - Audit Logging (Priority: P5)

**Goal**: Track all events for compliance and debugging

**Independent Test**: Verify all events are logged with complete audit trail

### Implementation for User Story 5

#### Audit Service Setup

- [ ] T-901 [P] [US5] Create audit service in services/audit/src/main.py
- [ ] T-902 [P] [US5] Create audit log data model in services/audit/src/models/audit_log.py
- [ ] T-903 [P] [US5] Create Dockerfile for audit service
- [ ] T-904 [US5] Implement Dapr subscriptions for all topics
- [ ] T-905 [US5] Create audit_logs table in Neon PostgreSQL (from data-model.md)

#### Event Logging

- [ ] T-910 [US5] Subscribe to task-events topic
- [ ] T-911 [US5] Subscribe to task-updates topic
- [ ] T-912 [US5] Subscribe to reminders topic
- [ ] T-913 [US5] Implement store_audit_log() function
- [ ] T-914 [US5] Store full event payload in event_data JSONB column

#### Query API

- [ ] T-920 [US5] Implement GET /audit-logs endpoint
- [ ] T-921 [US5] Implement filtering by user_id
- [ ] T-922 [US5] Implement filtering by task_id
- [ ] T-923 [US5] Implement filtering by event_type
- [ ] T-924 [US5] Implement date range filtering (from, to)
- [ ] T-925 [US5] Add pagination support (limit, offset)

#### Immutability & Compliance

- [ ] T-930 [US5] Ensure audit records are immutable (no UPDATE/DELETE)
- [ ] T-931 [US5] Add received_at timestamp for audit trail
- [ ] T-932 [US5] Implement audit log retention policy (optional)
- [ ] T-933 [US5] Add indexes for fast querying (user_id, task_id, timestamp)

#### Testing & Verification

- [ ] T-940 [US5] Test event logging: Publish event, verify stored in audit_logs
- [ ] T-941 [US5] Test query API: Query by user_id, verify results
- [ ] T-942 [US5] Test query API: Query by date range, verify results
- [ ] T-943 [US5] Test immutability: Verify audit records cannot be modified
- [ ] T-944 [US5] Document audit service in services/audit/README.md

**Checkpoint**: ✅ User Story 5 complete - All events logged with queryable audit trail

---

## Phase 8: User Story 6 - CI/CD Deployment (Priority: P6)

**Goal**: Automate build, test, and deployment via GitHub Actions

**Independent Test**: Push code change and verify automated deployment

### Implementation for User Story 6

#### GitHub Actions Workflow

- [ ] T-1001 [P] [US6] Create .github/workflows/build.yml
- [ ] T-1002 [P] [US6] Create .github/workflows/deploy.yml
- [ ] T-1003 [US6] Implement build job: Install dependencies, run tests
- [ ] T-1004 [US6] Implement Docker build step for backend
- [ ] T-1005 [US6] Implement Docker build step for microservices

#### Container Registry

- [ ] T-1010 [US6] Configure Docker Hub authentication (secrets)
- [ ] T-1011 [US6] Implement image push step with git SHA tag
- [ ] T-1012 [US6] Implement latest tag update
- [ ] T-1013 [US6] Verify images in registry after build

#### Kubernetes Deployment

- [ ] T-1020 [US6] Configure kubectl authentication (kubeconfig secret)
- [ ] T-1021 [US6] Implement Helm deploy step
- [ ] T-1022 [US6] Pass image tags to Helm chart
- [ ] T-1023 [US6] Implement rollback on failure
- [ ] T-1024 [US6] Add deployment verification step

#### Testing & Verification

- [ ] T-1030 [US6] Test build workflow: Push code, verify images built
- [ ] T-1031 [US6] Test deploy workflow: Verify deployment to cluster
- [ ] T-1032 [US6] Test rollback: Simulate failure, verify rollback executed
- [ ] T-1033 [US6] Document CI/CD in .github/workflows/README.md
- [ ] T-1034 [US6] Add workflow badges to main README (optional)

**Checkpoint**: ✅ User Story 6 complete - CI/CD pipeline functional

---

## Phase 9: User Story 7 - Cloud Deployment (Priority: P7)

**Goal**: Deploy same application to cloud Kubernetes (AKS/GKE/OKE)

**Independent Test**: Deploy Helm chart to cloud and verify functionality

### Implementation for User Story 7

#### Cloud Provider Setup

- [ ] T-1101 [P] [US7] Create cloud provider selection guide (docs/cloud-providers.md)
- [ ] T-1102 [P] [US7] Create GKE setup guide (docs/gke-setup.md)
- [ ] T-1103 [P] [US7] Create AKS setup guide (docs/aks-setup.md)
- [ ] T-1104 [P] [US7] Create OKE setup guide (docs/oke-setup.md)
- [ ] T-1105 [US7] Create values.gke.yaml, values.aks.yaml, values.oke.yaml

#### Cloud Deployment

- [ ] T-1110 [US7] Create cloud Kubernetes cluster (GKE/AKS/OKE)
- [ ] T-1111 [US7] Install Dapr in cloud cluster: `dapr init -k`
- [ ] T-1112 [US7] Deploy Kafka/Redpanda to cloud (or use managed service)
- [ ] T-1113 [US7] Configure Helm values for cloud environment
- [ ] T-1114 [US7] Deploy Helm chart to cloud: `helm install todo-chatbot ...`

#### Environment Parity

- [ ] T-1120 [US7] Verify same Helm charts work for local and cloud
- [ ] T-1121 [US7] Configure cloud-specific secrets (managed identity, etc.)
- [ ] T-1122 [US7] Configure ingress/load balancer for external access
- [ ] T-1123 [US7] Configure cloud monitoring (optional)
- [ ] T-1124 [US7] Test horizontal scaling in cloud

#### Testing & Verification

- [ ] T-1130 [US7] Test cloud deployment: Verify all pods running
- [ ] T-1131 [US7] Test event flow in cloud: Publish event, verify consumed
- [ ] T-1132 [US7] Test external access: Access application via ingress/load balancer
- [ ] T-1133 [US7] Test cloud scaling: Increase load, verify auto-scaling
- [ ] T-1134 [US7] Document cloud deployment in docs/cloud-deployment.md

**Checkpoint**: ✅ User Story 7 complete - Application deployed to cloud Kubernetes

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Final improvements, documentation, and validation

### Documentation

- [ ] T-1201 [P] Create comprehensive README.md for Phase V
- [ ] T-1202 [P] Create architecture diagram (docs/architecture.md)
- [ ] T-1203 [P] Update main README with Phase V features
- [ ] T-1204 [P] Create troubleshooting guide (docs/troubleshooting.md)
- [ ] T-1205 [P] Create event catalog (docs/events.md) - all event types documented

### Observability

- [ ] T-1210 [P] Configure Dapr dashboard: `dapr dashboard -p 8080`
- [ ] T-1211 [P] Configure structured logging (JSON format)
- [ ] T-1212 [P] Expose metrics endpoints for all services
- [ ] T-1213 [P] Add health check endpoints (/health, /ready)
- [ ] T-1214 [P] Configure Prometheus scraping (optional)

### Security

- [ ] T-1220 [P] Move all secrets to Kubernetes Secrets or Dapr Secrets
- [ ] T-1221 [P] Configure network policies (optional, advanced)
- [ ] T-1222 [P] Enable Dapr mTLS (optional, advanced)
- [ ] T-1223 [P] Configure resource quotas and limits
- [ ] T-1224 [P] Run security scan on Docker images

### Final Validation

- [ ] T-1230 Verify all pods running (2/2 with Dapr sidecars)
- [ ] T-1231 Verify all Dapr components configured
- [ ] T-1232 Verify all Dapr subscriptions active
- [ ] T-1233 Verify end-to-end event flow working
- [ ] T-1234 Verify zero modifications to Phase I/II/III code
- [ ] T-1235 Create Phase V completion report

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: No dependencies - BLOCKS all user stories
- **User Stories (Phase 3-9)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3 → ...)
- **Polish (Phase 10)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Depends on US1 events being published
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Depends on US1 events being published
- **User Story 5 (P5)**: Can start after Foundational (Phase 2) - Depends on all events being published
- **User Story 6 (P6)**: Can start after any user story complete - Independent
- **User Story 7 (P7)**: Can start after all services deployed locally - Depends on US1-US5

### Within Each User Story

- Setup tasks [P] can run in parallel
- Service implementation before integration
- Core functionality before testing
- Testing before documentation

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All documentation tasks in Phase 10 can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all setup tasks for User Story 1 together:
Task: "T-501 [P] [US1] Create event publisher service"
Task: "T-502 [P] [US1] Create event schema models"
Task: "T-503 [P] [US1] Create Dapr client configuration"

# Then sequential tasks:
Task: "T-504 [US1] Implement publish_event() function"
Task: "T-510 [US1] Integrate event publishing into task creation"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Event Publishing)
4. **STOP and VALIDATE**: Test event publishing end-to-end
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Dapr infrastructure ready
2. Add User Story 1 → Event publishing working → **MVP DELIVERED**
3. Add User Story 2 → Reminders working → **SCHEDULING DELIVERED**
4. Add User Story 3 → Notifications working → **NOTIFICATIONS DELIVERED**
5. Add User Story 4 → Real-time updates working → **REAL-TIME DELIVERED**
6. Add User Story 5 → Audit logging working → **COMPLIANCE DELIVERED**
7. Add User Story 6 → CI/CD working → **AUTOMATION DELIVERED**
8. Add User Story 7 → Cloud deployment working → **PRODUCTION READY**

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Event Publishing)
   - Developer B: User Story 2 (Reminders)
   - Developer C: User Story 3 (Notifications)
3. After US1-US3 complete:
   - Developer A: User Story 4 (WebSocket)
   - Developer B: User Story 5 (Audit)
   - Developer C: User Story 6 (CI/CD)
4. Team together: User Story 7 (Cloud Deployment) + Phase 10 (Polish)

---

## Task Summary

**Total Tasks**: 137 tasks

**By Phase:**
- Phase 1 (Setup): 12 tasks
- Phase 2 (Foundational): 11 tasks
- Phase 3 (US1 - Events): 15 tasks
- Phase 4 (US2 - Reminders): 17 tasks
- Phase 5 (US3 - Notifications): 17 tasks
- Phase 6 (US4 - WebSocket): 17 tasks
- Phase 7 (US5 - Audit): 18 tasks
- Phase 8 (US6 - CI/CD): 14 tasks
- Phase 9 (US7 - Cloud): 17 tasks
- Phase 10 (Polish): 19 tasks

**By User Story:**
- US1 (Event Publishing): 15 tasks
- US2 (Reminders): 17 tasks
- US3 (Notifications): 17 tasks
- US4 (WebSocket): 17 tasks
- US5 (Audit): 18 tasks
- US6 (CI/CD): 14 tasks
- US7 (Cloud): 17 tasks
- Cross-cutting: 42 tasks (Setup, Foundational, Polish)

**Parallel Opportunities:**
- 31 tasks marked [P] can run in parallel
- High parallelization in Setup, Foundational, and Polish phases
- User stories can run in parallel after Foundational phase

**Independent Test Criteria:**
- US1: Events published to Kafka with correct schema
- US2: Reminders scheduled and triggered via Dapr Jobs
- US3: Notifications sent via configured channels
- US4: Real-time updates pushed to WebSocket clients
- US5: All events logged with queryable audit trail
- US6: CI/CD pipeline builds and deploys automatically
- US7: Application deployed to cloud Kubernetes

---

## Completion Criteria for Phase V

- [ ] All tasks marked [✓]
- [ ] Dapr infrastructure running (Pub/Sub, Jobs)
- [ ] Event publishing working for all task actions
- [ ] Reminders scheduled and triggered correctly
- [ ] Notifications sent via configured channels
- [ ] Real-time updates pushed to WebSocket clients
- [ ] Audit logging captures all events
- [ ] CI/CD pipeline functional (GitHub Actions)
- [ ] Cloud deployment successful (AKS/GKE/OKE)
- [ ] Zero modifications to Phase I/II/III source code
- [ ] Constitution compliance verified (all 15 Phase V principles)

**This task list is exhaustive and sequential. Start implementation from T-501 onward.**

**CRITICAL REMINDER**: Zero modifications to Phase I/II/III source code — only additive microservices and infrastructure.
