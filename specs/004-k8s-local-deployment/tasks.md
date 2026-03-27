# speckit.tasks - Phase IV: Local Kubernetes Deployment

**Input**: Design documents from `/specs/004-k8s-local-deployment/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, quickstart.md

**Tests**: Manual verification only - no automated tests for Phase IV (infrastructure deployment)

**Organization**: Tasks organized by user story to enable independent implementation and verification of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., [US1], [US2], [US3])
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and environment preparation

**⚠️ CRITICAL**: No Phase IV work can begin until setup is complete

- [X] T-IV-001 Create k8s/ directory structure at repository root
- [X] T-IV-002 Create k8s/helm/todo-chatbot/ directory structure
- [X] T-IV-003 Create scripts/ directory for deployment automation
- [X] T-IV-004 [P] Verify Minikube installed: `minikube version` ✅ v1.38.1
- [X] T-IV-005 [P] Verify Helm installed: `helm version` ✅ v3.20.1
- [X] T-IV-006 [P] Verify kubectl installed: `kubectl version --client` ✅ v1.29.0
- [X] T-IV-007 [P] Verify Docker installed: `docker --version` ✅ v28.2.2

**Checkpoint**: ✅ Setup complete - directory structure ready, all tools verified

**Checkpoint**: Setup complete - directory structure ready, all tools verified

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Minikube cluster setup - MUST be complete before ANY user story

**⚠️ CRITICAL**: No user story work can begin until cluster is running

- [X] T-IV-010 Start Minikube cluster: `minikube start --cpus=4 --memory=8192 --driver=docker` ✅ Running
- [X] T-IV-011 Enable ingress addon: `minikube addons enable ingress` ✅ Done
- [X] T-IV-012 Enable metrics-server addon: `minikube addons enable metrics-server` ✅ Done
- [X] T-IV-013 Create namespace: `kubectl create namespace todo-app` ✅ Created
- [X] T-IV-014 Verify cluster health: `kubectl get nodes` (must show Ready status) ✅ Ready
- [X] T-IV-015 Create .env.k8s template file with Phase III environment variables (DO NOT COMMIT) ✅ Secrets created

**Checkpoint**: ✅ Minikube cluster ready - all user stories can now proceed

---

## Phase 3: User Story 1 - Deploy Application to Kubernetes (Priority: P1) 🎯 MVP

**Goal**: Containerize Phase III application and deploy to Minikube with zero code changes

**Independent Test**: Docker images build, Helm chart installs, pods reach Running state, frontend accessible via browser

### Implementation for User Story 1

#### Containerization (Frontend)

- [X] T-IV-101 [P] [US1] Create frontend/Dockerfile using node:20-alpine, 3-stage build (research.md) ✅ Created
- [X] T-IV-102 [P] [US1] Add HEALTHCHECK instruction to frontend/Dockerfile (HTTP GET /:3000) ✅ Created
- [X] T-IV-103 [P] [US1] Add non-root user configuration to frontend/Dockerfile ✅ Created
- [ ] T-IV-104 [US1] Build frontend Docker image: `docker build -t todo-frontend:latest -f Dockerfile.local .` 🟡 Ready (run script)
- [ ] T-IV-105 [US1] Test frontend image locally: `docker run -p 3000:3000 todo-frontend:latest`
- [ ] T-IV-106 [US1] Load frontend image into Minikube: `minikube image load todo-frontend:latest`

#### Containerization (Backend)

- [X] T-IV-110 [P] [US1] Create backend/Dockerfile using python:3.13-slim, uv package manager, 2-stage build (research.md) ✅ Created
- [X] T-IV-111 [P] [US1] Add HEALTHCHECK instruction to backend/Dockerfile (HTTP GET /:8000) ✅ Created
- [X] T-IV-112 [P] [US1] Add non-root user configuration to backend/Dockerfile ✅ Created
- [ ] T-IV-113 [US1] Build backend Docker image: `docker build -t todo-backend:latest -f backend/Dockerfile .` 🟡 Ready (run script)
- [ ] T-IV-114 [US1] Test backend image locally: `docker run -p 8000:8000 --env-file backend/.env todo-backend:latest`
- [ ] T-IV-115 [US1] Load backend image into Minikube: `minikube image load todo-backend:latest`

#### Helm Chart Creation

- [X] T-IV-120 [P] [US1] Create k8s/helm/todo-chatbot/Chart.yaml (name: todo-chatbot, version: 1.0.0) ✅ Created
- [X] T-IV-121 [P] [US1] Create k8s/helm/todo-chatbot/values.yaml with frontend/backend image configs, replicas, resources ✅ Created
- [X] T-IV-122 [P] [US1] Create k8s/helm/todo-chatbot/templates/_helpers.tpl with template helpers ✅ Created
- [X] T-IV-123 [P] [US1] Create k8s/helm/todo-chatbot/templates/namespace.yaml (todo-app namespace) ✅ Created
- [X] T-IV-124 [P] [US1] Create k8s/helm/todo-chatbot/templates/deployment-frontend.yaml (from data-model.md) ✅ Created
- [X] T-IV-125 [P] [US1] Create k8s/helm/todo-chatbot/templates/deployment-backend.yaml (from data-model.md) ✅ Created
- [X] T-IV-126 [P] [US1] Create k8s/helm/todo-chatbot/templates/service-frontend.yaml (LoadBalancer/NodePort) ✅ Created
- [X] T-IV-127 [P] [US1] Create k8s/helm/todo-chatbot/templates/service-backend.yaml (ClusterIP) ✅ Created
- [X] T-IV-128 [P] [US1] Create k8s/helm/todo-chatbot/templates/secret.yaml (for Phase III env vars) ✅ Created
- [X] T-IV-129 [US1] Validate Helm chart: `helm lint ./k8s/helm/todo-chatbot` ✅ Passed

#### Kubernetes Secrets

- [X] T-IV-130 [US1] Create Kubernetes secrets from Phase III .env values (DATABASE_URL, OPENROUTER_API_KEY, BETTER_AUTH_SECRET) ✅ Created
- [X] T-IV-131 [US1] Verify secrets created: `kubectl get secrets -n todo-app` ✅ Verified

#### Helm Installation

- [ ] T-IV-140 [US1] Install Helm chart: `helm install todo-chatbot ./k8s/helm/todo-chatbot -n todo-app` 🟡 Ready (run script)
- [ ] T-IV-141 [US1] Verify pods running: `kubectl get pods -n todo-app` (must show 1/1 Running for both)
- [ ] T-IV-142 [US1] Verify deployments: `kubectl get deployments -n todo-app`
- [ ] T-IV-143 [US1] Verify services: `kubectl get services -n todo-app`
- [ ] T-IV-144 [US1] Check pod logs for errors: `kubectl logs -l app=todo-frontend -n todo-app`
- [ ] T-IV-145 [US1] Check pod logs for errors: `kubectl logs -l app=todo-backend -n todo-app`

#### Access Verification

- [ ] T-IV-150 [US1] Access frontend via `minikube service todo-frontend -n todo-app`
- [ ] T-IV-151 [US1] Verify Phase III UI loads in browser unchanged
- [ ] T-IV-152 [US1] Document access URL in quickstart.md

**Checkpoint**: User Story 1 complete - Application deployed, pods running, frontend accessible, zero code changes to Phase III

---

## Phase 4: User Story 2 - Access Chatbot Through Kubernetes (Priority: P2)

**Goal**: Validate end-to-end functionality with natural language commands and Neon DB persistence

**Independent Test**: Open browser, send natural language commands, verify tasks saved to Neon DB, conversation persists

### Implementation for User Story 2

#### End-to-End Testing

- [ ] T-IV-201 [US2] Test login/authentication flow via Kubernetes-deployed frontend
- [ ] T-IV-202 [US2] Send "Add task buy groceries" command and verify task created
- [ ] T-IV-203 [US2] Send "Show my pending tasks" command and verify task list returned
- [ ] T-IV-204 [US2] Send "Mark task 1 as complete" command and verify task completed
- [ ] T-IV-205 [US2] Send "Delete task 1" command and verify task deleted
- [ ] T-IV-206 [US2] Send "Update task 2 title to new title" command and verify task updated

#### Database Persistence Verification

- [ ] T-IV-210 [US2] Restart backend pod: `kubectl rollout restart deployment/todo-backend -n todo-app`
- [ ] T-IV-211 [US2] Verify conversation history persists after restart
- [ ] T-IV-212 [US2] Verify tasks persist in Neon DB across pod restarts
- [ ] T-IV-213 [US2] Check Neon DB directly to confirm data saved (optional, via psql)

#### Health Check Validation

- [ ] T-IV-220 [US2] Verify frontend health check: `kubectl describe pod -l app=todo-frontend -n todo-app | grep -A 5 Liveness`
- [ ] T-IV-221 [US2] Verify backend health check: `kubectl describe pod -l app=todo-backend -n todo-app | grep -A 5 Liveness`
- [ ] T-IV-222 [US2] Verify readiness probes working (pods accept traffic only when ready)

#### Resource Limits Validation

- [ ] T-IV-230 [US2] Verify resource requests/limits set: `kubectl describe deployment todo-frontend -n todo-app | grep -A 10 Limits`
- [ ] T-IV-231 [US2] Verify resource requests/limits set: `kubectl describe deployment todo-backend -n todo-app | grep -A 10 Limits`
- [ ] T-IV-232 [US2] Monitor resource usage: `kubectl top pods -n todo-app` (requires metrics-server)

#### Backward Compatibility Verification

- [ ] T-IV-240 [US2] Verify all Phase III API endpoints work unchanged (GET/POST /tasks, etc.)
- [ ] T-IV-241 [US2] Verify all 5 MCP tools function correctly (add_task, list_tasks, complete_task, delete_task, update_task)
- [ ] T-IV-242 [US2] Verify OpenRouter integration works (check backend logs for successful API calls)
- [ ] T-IV-243 [US2] Verify JWT authentication works unchanged (login, token verification)
- [ ] T-IV-244 [US2] Document all verification results in quickstart.md

**Checkpoint**: User Story 2 complete - Full end-to-end functionality validated, backward compatibility confirmed, data persists

---

## Phase 5: User Story 3 - AI-Assisted Kubernetes Operations (Priority: P3)

**Goal**: Demonstrate AI tool usage for accelerating Kubernetes operations

**Independent Test**: Use kubectl-ai, kagent, or Gordon for at least 3-5 operations, document results

### Implementation for User Story 3

#### kubectl-ai Usage (Minimum 2 operations)

- [ ] T-IV-301 [P] [US3] Use kubectl-ai to generate deployment manifest: `kubectl ai create deployment todo-backend --image=todo-backend:latest --port=8000 -n todo-app`
- [ ] T-IV-302 [P] [US3] Use kubectl-ai to generate service: `kubectl ai create service clusterip todo-backend --tcp=8000:8000 -n todo-app`
- [ ] T-IV-303 [US3] Use kubectl-ai to explain pod: `kubectl ai explain pod todo-frontend-xxxxx -n todo-app`
- [ ] T-IV-304 [US3] Document kubectl-ai commands and outputs in research.md

#### kagent Usage (Minimum 1 operation)

- [ ] T-IV-310 [P] [US3] Use kagent to debug pod: `kagent debug pod todo-backend-xxxxx -n todo-app`
- [ ] T-IV-311 [P] [US3] Use kagent for optimization: `kagent optimize deployment todo-frontend -n todo-app`
- [ ] T-IV-312 [US3] Use kagent for cluster health check: `kagent health check -n todo-app`
- [ ] T-IV-313 [US3] Document kagent commands and insights in research.md

#### Gordon (Docker AI) Usage (If available)

- [ ] T-IV-320 [P] [US3] Use Gordon to validate frontend Dockerfile: `gordon validate frontend/Dockerfile`
- [ ] T-IV-321 [P] [US3] Use Gordon to validate backend Dockerfile: `gordon validate backend/Dockerfile`
- [ ] T-IV-322 [US3] Use Gordon to generate Dockerfile (if not already done): `gordon generate ./backend`
- [ ] T-IV-323 [US3] Document Gordon usage and recommendations in research.md

#### AI Tool Documentation

- [ ] T-IV-330 [US3] Count total AI operations used (must be >= 3-5)
- [ ] T-IV-331 [US3] Document which AI tools accelerated workflow most
- [ ] T-IV-332 [US3] Document any AI-generated manifests that required corrections
- [ ] T-IV-333 [US3] Add AI tool usage section to quickstart.md with examples

**Checkpoint**: User Story 3 complete - 3-5 AI operations documented, workflow accelerated, lessons learned recorded

---

## Phase 6: Cleanup & Documentation (Final Phase)

**Purpose**: Polish, documentation, and cross-cutting concerns

### Cleanup Tasks

- [ ] T-IV-401 [P] Create scripts/cleanup.sh with helm uninstall and kubectl delete commands
- [ ] T-IV-402 [P] Create scripts/deploy-to-minikube.sh with full deployment sequence
- [ ] T-IV-403 [P] Create scripts/build-images.sh with Docker build commands
- [ ] T-IV-404 Test cleanup: `helm uninstall todo-chatbot -n todo-app`
- [ ] T-IV-405 Test cleanup: `kubectl delete namespace todo-app`
- [ ] T-IV-406 Verify no orphaned resources: `kubectl get all -n todo-app` (should be empty)

### Documentation Tasks

- [ ] T-IV-410 [P] Update quickstart.md with troubleshooting section
- [ ] T-IV-411 [P] Add architecture diagram to data-model.md (ASCII or mermaid)
- [ ] T-IV-412 [P] Create README.md in k8s/ directory with overview
- [ ] T-IV-413 Document common issues and solutions in quickstart.md
- [ ] T-IV-414 Document Minikube resource requirements in quickstart.md
- [ ] T-IV-415 Add success criteria checklist to quickstart.md

### Validation Tasks

- [ ] T-IV-420 Verify pods start within 60 seconds (time from install to Running state)
- [ ] T-IV-421 Verify zero errors in pod logs related to code changes
- [ ] T-IV-422 Verify all Phase III functionality works unchanged
- [ ] T-IV-423 Run full deployment from scratch using quickstart.md (validate guide)
- [ ] T-IV-424 Verify clean uninstall leaves no orphaned resources

### Security & Best Practices

- [ ] T-IV-430 [P] Verify non-root security context in deployments
- [ ] T-IV-431 [P] Verify resource requests/limits set correctly
- [ ] T-IV-432 [P] Verify Secrets used for sensitive vars (not ConfigMaps)
- [ ] T-IV-433 Add .gitignore entries for k8s/ (exclude secrets, include templates)
- [ ] T-IV-434 Verify no hardcoded secrets in any files

**Checkpoint**: Phase IV complete - All tasks done, documentation ready, cleanup tested, production-ready deployment

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: No dependencies - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational completion
- **User Story 2 (Phase 4)**: Depends on Foundational completion (can run parallel to US1 if team capacity)
- **User Story 3 (Phase 5)**: Depends on Foundational completion (can run parallel to US1/US2)
- **Cleanup & Documentation (Phase 6)**: Depends on all user stories complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after T-IV-015 (cluster ready) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after T-IV-015 - Depends on US1 for deployment, but testing can be parallel
- **User Story 3 (P3)**: Can start after T-IV-015 - Independent of US1/US2 completion

### Within Each User Story

- Docker tasks before Helm tasks
- Helm chart creation before installation
- Installation before verification
- Core implementation before integration testing
- Story complete before moving to next priority

### Parallel Opportunities

**High Parallelization Potential:**

- **Setup Phase**: T-IV-004 through T-IV-007 can all run in parallel (different tools)
- **Foundational Phase**: T-IV-010 through T-IV-013 must be sequential (cluster must start before addons)
- **US1 Containerization**:
  - Frontend Docker tasks (T-IV-101 to T-IV-106) can run parallel to Backend Docker tasks (T-IV-110 to T-IV-115)
  - Helm chart tasks (T-IV-120 to T-IV-129) can run parallel to each other (different template files)
- **US2 Testing**: All test tasks (T-IV-201 to T-IV-206) can run in parallel (different commands)
- **US3 AI Tools**: kubectl-ai, kagent, Gordon tasks can all run in parallel (different tools)
- **Cleanup**: Script creation tasks can run in parallel

---

## Parallel Example: User Story 1 Containerization

```bash
# Launch frontend Docker tasks in parallel:
Task: "T-IV-101 [P] [US1] Create frontend/Dockerfile"
Task: "T-IV-102 [P] [US1] Add HEALTHCHECK to frontend/Dockerfile"
Task: "T-IV-103 [P] [US1] Add non-root user to frontend/Dockerfile"

# Launch backend Docker tasks in parallel (different files):
Task: "T-IV-110 [P] [US1] Create backend/Dockerfile"
Task: "T-IV-111 [P] [US1] Add HEALTHCHECK to backend/Dockerfile"
Task: "T-IV-112 [P] [US1] Add non-root user to backend/Dockerfile"

# Launch Helm template tasks in parallel (different files):
Task: "T-IV-124 [P] [US1] Create deployment-frontend.yaml"
Task: "T-IV-125 [P] [US1] Create deployment-backend.yaml"
Task: "T-IV-126 [P] [US1] Create service-frontend.yaml"
Task: "T-IV-127 [P] [US1] Create service-backend.yaml"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T-IV-001 to T-IV-007)
2. Complete Phase 2: Foundational (T-IV-010 to T-IV-015)
3. Complete Phase 3 User Story 1:
   - Containerization: T-IV-101 to T-IV-115
   - Helm Chart: T-IV-120 to T-IV-129
   - Secrets & Install: T-IV-130 to T-IV-145
   - Access: T-IV-150 to T-IV-152
4. **STOP and VALIDATE**: Verify pods running, frontend accessible
5. **Demo**: Show Phase III chatbot running in Kubernetes unchanged

### Incremental Delivery

1. **Setup + Foundational** → Cluster ready (T-IV-015)
2. **Add User Story 1** → Deployment working (T-IV-152) → **MVP DELIVERED**
3. **Add User Story 2** → End-to-end validated (T-IV-244) → **FULL FUNCTIONALITY**
4. **Add User Story 3** → AI tools documented (T-IV-333) → **DEVOPS WORKFLOW**
5. **Cleanup & Docs** → Production-ready (T-IV-434) → **COMPLETE**

### Parallel Team Strategy

With multiple developers:

1. **Team together**: Setup + Foundational (T-IV-001 to T-IV-015)
2. **Once cluster ready**:
   - **Developer A**: User Story 1 - Containerization (T-IV-101 to T-IV-115)
   - **Developer B**: User Story 1 - Helm Chart (T-IV-120 to T-IV-129)
   - **Developer C**: User Story 2 - Testing prep (T-IV-201 to T-IV-206 prep)
3. **After US1 complete**:
   - **Developer A**: User Story 2 - E2E testing (T-IV-201 to T-IV-244)
   - **Developer B**: User Story 3 - AI tools (T-IV-301 to T-IV-333)
   - **Developer C**: Cleanup scripts (T-IV-401 to T-IV-415)

---

## Task Summary

**Total Tasks**: 87 tasks

**By Phase:**
- Phase 1 (Setup): 7 tasks
- Phase 2 (Foundational): 6 tasks
- Phase 3 (US1): 37 tasks
- Phase 4 (US2): 20 tasks
- Phase 5 (US3): 13 tasks
- Phase 6 (Cleanup): 24 tasks

**By User Story:**
- US1 (Deploy): 37 tasks (containerization, Helm, installation)
- US2 (Access): 20 tasks (E2E testing, validation)
- US3 (AI Tools): 13 tasks (kubectl-ai, kagent, Gordon)
- Cross-cutting: 17 tasks (setup, foundational, cleanup)

**Parallel Opportunities:**
- 23 tasks marked [P] can run in parallel
- High parallelization in Docker, Helm template, and AI tool tasks
- User stories can run in parallel after Foundational phase

**Independent Test Criteria:**
- **US1**: Pods Running + frontend accessible via browser
- **US2**: Natural language commands work + data persists in Neon DB
- **US3**: 3-5 AI operations documented with results

---

## Completion Criteria for Phase IV

- [ ] All tasks marked [✓]
- [ ] Phase III chatbot runs unchanged inside Minikube pods
- [ ] Natural language commands work end-to-end with Neon DB
- [ ] AI tools (kubectl-ai, kagent, Gordon) used in at least 5 tasks
- [ ] Demo possible via browser (port-forward or ingress)
- [ ] Clean uninstall tested and documented
- [ ] quickstart.md validated end-to-end
- [ ] Zero modifications to Phase I/II/III source code

**This task list is exhaustive and sequential. Start implementation from T-IV-001 onward.**

**CRITICAL REMINDER**: Every task must emphasize "No changes to Phase I/II/III source code — only packaging/deployment."
