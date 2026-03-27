# Implementation Plan: Phase V - Event-Driven Cloud Deployment

**Branch**: `005-cloud-deployment` | **Date**: 2026-03-26 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification for Phase V event-driven cloud deployment

## Summary

Transform the Todo Chatbot into a scalable, event-driven microservices architecture using Dapr + Kafka on Kubernetes. The system will publish events for all task actions, enable scheduled reminders via Dapr Jobs, provide real-time notifications, and support seamless deployment from local Minikube to cloud Kubernetes (AKS/GKE/OKE) while maintaining backward compatibility with Phase III APIs.

**Technical Approach**: 
- Dapr Pub/Sub for event-driven communication (Kafka abstraction)
- Dapr Jobs API for scheduled reminders
- Microservices: Todo Service, Notification Service, Audit Service, WebSocket Service
- Helm charts for deployment (local = cloud parity)
- GitHub Actions for CI/CD automation

## Technical Context

**Language/Version**: 
- Backend: Python 3.13 (existing Phase III/IV)
- New Services: Node.js 20.x or Python 3.13 (consistent with existing stack)

**Primary Dependencies**: 
- Dapr runtime (sidecar pattern)
- Kafka or Kafka-compatible (Redpanda for local, Confluent/Strimzi for cloud)
- FastAPI (existing backend framework)
- SQLModel (existing ORM)
- Helm (existing from Phase IV)

**Storage**: 
- Neon Serverless PostgreSQL (existing, unchanged)
- Dapr State Store (optional, for service state)
- Kafka topics for event streaming

**Testing**: 
- pytest (existing for Python services)
- Integration tests for event flows
- Contract tests for event schemas

**Target Platform**: 
- Local: Minikube with Dapr runtime
- Cloud: AKS/GKE/OKE with Dapr installed

**Project Type**: Web application with microservices architecture

**Performance Goals**:
- Event publishing latency <100ms
- Reminder trigger accuracy <5s
- Notification delivery <10s
- Real-time updates <1s
- Support 10,000 concurrent users

**Constraints**:
- Zero modifications to Phase III APIs (constitution requirement)
- All services must use Dapr for infrastructure (no direct Kafka clients)
- Environment parity: Minikube = Cloud (same Helm charts)
- All secrets via Dapr Secrets or Kubernetes Secrets (no hardcoded credentials)

**Scale/Scope**:
- 4 new microservices (Todo Event Publisher, Notification, Reminder, Audit)
- 3 Kafka topics (task-events, reminders, task-updates)
- 1 WebSocket service for real-time updates
- CI/CD pipeline with GitHub Actions
- Cloud deployment to AKS/GKE/OKE

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase V Constitution Compliance

✅ **Principle XI - Event-Driven Architecture**: All cross-service communication will use Dapr Pub/Sub. No direct service-to-service calls.

✅ **Principle XII - Dapr-First Design**: All infrastructure concerns abstracted using Dapr (Pub/Sub, Jobs, State, Secrets). No direct Kafka client usage.

✅ **Principle XIII - Cloud-Native Kubernetes**: All components containerized, deployable via Helm, scalable from Minikube to cloud.

✅ **Principle XIV - CI/CD Automation**: GitHub Actions will be used for automated builds and deployments. No manual production changes.

✅ **Principle XV - Observability & Reliability**: Structured logging, metrics exposure, Dapr retry patterns, idempotent event processing.

✅ **Phase IV Additive Only (Retained)**: Zero modifications to Phase I/II/III source code. Only additive services and infrastructure.

✅ **Phase V Event Schema Rules**: All events will follow strict schema (event_type, task_id, user_id, timestamp, data).

✅ **Phase V Topics**: Required topics implemented (task-events, reminders, task-updates).

✅ **Phase V Loose Coupling**: Producers don't know consumers. Consumers handle failures independently.

**GATE STATUS**: ✅ PASSED - All constitutional principles satisfied. No violations.

## Project Structure

### Documentation (this feature)

```text
specs/005-cloud-deployment/
├── plan.md              # This file
├── research.md          # Phase 0 output (Dapr, Kafka, cloud best practices)
├── data-model.md        # Phase 1 output (event schemas, service data models)
├── quickstart.md        # Phase 1 output (local development setup)
├── contracts/           # Phase 1 output (event schemas, API contracts)
└── tasks.md             # Phase 2 output (NOT created by /sp.plan)
```

### Source Code (repository root)

```text
# Phase V Structure: Additive microservices architecture
backend/
├── ... (unchanged Phase III/IV code)
└── src/
    └── services/        # NEW: Microservices
        ├── todo-service/        # Event publisher (extends existing)
        ├── notification-service/ # NEW: Event consumer
        ├── reminder-service/     # NEW: Dapr Jobs consumer
        └── audit-service/        # NEW: Event consumer for audit

k8s/
├── helm/
│   └── todo-chatbot/    # Extended from Phase IV
│       └── templates/
│           ├── dapr-components/  # NEW: Dapr Pub/Sub, Jobs configs
│           └── ... (existing templates)
└── manifests/
    └── dapr/            # NEW: Dapr runtime configs

services/                # NEW: Independent microservices
├── notification/
│   ├── src/
│   ├── Dockerfile
│   └── package.json
├── reminder/
│   ├── src/
│   ├── Dockerfile
│   └── package.json
└── audit/
    ├── src/
    ├── Dockerfile
    └── package.json

.github/
└── workflows/           # NEW: CI/CD pipelines
    ├── build.yml
    └── deploy.yml
```

**Structure Decision**: 
- Microservices in separate `services/` directory for independent scaling
- Backend extends existing Phase III/IV code with event publishing
- Dapr components configured in `k8s/helm/todo-chatbot/templates/dapr-components/`
- CI/CD pipelines in `.github/workflows/`

## Complexity Tracking

> **No violations requiring justification** - Phase V is additive with zero Phase I/II/III modifications.

---

## High-Level Implementation Sequence

**CRITICAL CONSTRAINT**: No changes to Phase I/II/III source code. Only new microservices and infrastructure.

1. **Phase 0: Research & Best Practices**
   - Research Dapr Pub/Sub configuration for Kafka
   - Research Dapr Jobs API for scheduling
   - Research Kafka vs Redpanda for local development
   - Document cloud provider options (AKS/GKE/OKE)
   - Research GitHub Actions for Kubernetes deployment

2. **Phase 1: Event Schema & Contracts**
   - Define event schemas (task-events, reminders, task-updates)
   - Create event contract documentation
   - Design Dapr Pub/Sub component configuration
   - Design Dapr Jobs component configuration

3. **Phase 2: Dapr Infrastructure Setup**
   - Configure Dapr runtime in Minikube
   - Deploy Kafka/Redpanda to Minikube
   - Create Dapr Pub/Sub component
   - Create Dapr Jobs component
   - Create Dapr State Store component (optional)

4. **Phase 3: Todo Service Event Publishing**
   - Extend backend to publish events via Dapr
   - Implement event schema validation
   - Test event publishing to Kafka topics
   - Verify events in Kafka

5. **Phase 4: Notification Service**
   - Create notification service (Node.js or Python)
   - Subscribe to task-events and reminders topics
   - Implement notification delivery (log, API, websocket)
   - Implement retry logic via Dapr

6. **Phase 5: Reminder Service**
   - Create reminder service
   - Implement Dapr Jobs API integration
   - Schedule reminders based on user input
   - Publish reminder events to reminders topic

7. **Phase 6: Audit Service**
   - Create audit service
   - Subscribe to all topics
   - Store events in database for audit trail
   - Implement query API for audit logs

8. **Phase 7: WebSocket Service (Real-Time Updates)**
   - Create WebSocket service
   - Subscribe to events
   - Push updates to connected frontend clients
   - Implement user isolation (JWT-based)

9. **Phase 8: CI/CD Pipeline**
   - Create GitHub Actions workflows
   - Implement build, test, push steps
   - Implement Helm deployment
   - Test automated deployment

10. **Phase 9: Cloud Deployment**
    - Select cloud provider (AKS/GKE/OKE)
    - Configure cloud Kubernetes cluster
    - Deploy same Helm charts to cloud
    - Verify environment parity
    - Test cloud deployment end-to-end

---

## Detailed Plan Breakdown

### 1. Dapr Infrastructure

**Goal**: Setup Dapr runtime and components for event-driven communication.

#### Dapr Pub/Sub Component (Kafka)
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
  namespace: todo-app
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: kafka:9092
  - name: consumerGroup
    value: todo-services
  - name: authRequired
    value: "false"
```

#### Dapr Jobs Component
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: jobs
  namespace: todo-app
spec:
  type: jobs.kafka
  version: v1
  metadata:
  - name: kafkaBrokers
    value: kafka:9092
```

#### Installation Steps:
1. Install Dapr CLI: `dapr init`
2. Initialize Dapr in Kubernetes: `dapr init -k`
3. Deploy Kafka/Redpanda to Minikube
4. Apply Dapr component configurations
5. Verify Dapr sidecars injected into pods

#### Acceptance Criteria:
- [ ] Dapr runtime running in Minikube
- [ ] Kafka/Redpanda deployed and accessible
- [ ] Dapr Pub/Sub component configured
- [ ] Dapr Jobs component configured
- [ ] Services can publish/subscribe via Dapr

### 2. Event Schema Design

**Goal**: Define strict event schemas for all topics.

#### Event Schema (All Events)
```json
{
  "event_type": "string (e.g., task.created, task.updated, task.deleted)",
  "task_id": "number",
  "user_id": "string (UUID from Better Auth)",
  "timestamp": "ISO-8601 datetime",
  "data": {
    "title": "string (for created/updated)",
    "description": "string (optional)",
    "completed": "boolean (for updated)",
    "previous_values": "object (for updated)"
  }
}
```

#### Topics:
- `task-events`: Task lifecycle events (created, updated, deleted)
- `task-updates`: Task update stream for real-time/audit
- `reminders`: Scheduled reminder events

#### Acceptance Criteria:
- [ ] Event schema documented in contracts/
- [ ] Schema validation implemented in publisher
- [ ] Consumers validate incoming events
- [ ] Schema evolution strategy documented

### 3. Todo Service Event Publishing

**Goal**: Extend existing backend to publish events via Dapr.

#### Implementation:
- Add Dapr client to backend
- Create event publisher service
- Publish events on task CRUD operations
- Use Dapr HTTP API: `POST /v1.0/publish/kafka-pubsub/{topic}`

#### Code Pattern:
```python
async def publish_event(event_type: str, task_id: int, user_id: str, data: dict):
    event = {
        "event_type": event_type,
        "task_id": task_id,
        "user_id": user_id,
        "timestamp": datetime.utcnow().isoformat(),
        "data": data
    }
    async with aiohttp.ClientSession() as session:
        await session.post(
            f"http://localhost:{DAPR_PORT}/v1.0/publish/kafka-pubsub/task-events",
            json=event
        )
```

#### Acceptance Criteria:
- [ ] Events published on task.create
- [ ] Events published on task.update
- [ ] Events published on task.delete
- [ ] Events follow defined schema
- [ ] Zero modifications to Phase III API endpoints

### 4. Notification Service

**Goal**: Consume events and send notifications to users.

#### Service Design:
- Language: Node.js 20 or Python 3.13 (consistent with stack)
- Subscriptions: task-events, reminders
- Delivery channels: Log (initial), API (future), WebSocket (real-time)
- Retry logic: Via Dapr retry policies

#### Dapr Subscription:
```yaml
apiVersion: dapr.io/v2alpha1
kind: Subscription
metadata:
  name: notification-subscription
spec:
  topic: task-events
  route: /notify
  pubsubname: kafka-pubsub
```

#### Acceptance Criteria:
- [ ] Service consumes task-events
- [ ] Service consumes reminders
- [ ] Notifications sent to users
- [ ] Retry logic working via Dapr
- [ ] Service scales independently

### 5. Reminder Service

**Goal**: Schedule and trigger reminders using Dapr Jobs API.

#### Service Design:
- Schedule reminders via Dapr Jobs
- Publish reminder events when triggered
- Support cron-based scheduling for recurring tasks

#### Dapr Jobs API Usage:
```python
async def schedule_reminder(reminder_id: int, scheduled_time: datetime):
    job = {
        "schedule": scheduled_time.isoformat(),
        "data": {
            "reminder_id": reminder_id,
            "type": "task_reminder"
        }
    }
    async with aiohttp.ClientSession() as session:
        await session.post(
            f"http://localhost:{DAPR_PORT}/v1.0/jobs/{reminder_id}",
            json=job
        )
```

#### Acceptance Criteria:
- [ ] Reminders scheduled via Dapr Jobs
- [ ] Jobs trigger at scheduled time
- [ ] Reminder events published to reminders topic
- [ ] Recurring reminders supported via cron

### 6. Audit Service

**Goal**: Track all events for compliance and debugging.

#### Service Design:
- Subscribe to all topics
- Store events in database (Neon PostgreSQL or Dapr State Store)
- Provide query API for audit log retrieval
- Ensure immutability of audit records

#### Acceptance Criteria:
- [ ] All events logged to audit store
- [ ] Query API retrieves audit history
- [ ] Audit records are immutable
- [ ] Service scales independently

### 7. WebSocket Service (Real-Time Updates)

**Goal**: Push real-time updates to connected frontend clients.

#### Service Design:
- WebSocket server (Node.js with ws or Python with websockets)
- Subscribe to task-events and task-updates
- Push updates to connected clients based on user_id
- JWT-based authentication for user isolation

#### Acceptance Criteria:
- [ ] WebSocket server running
- [ ] Clients can connect and authenticate
- [ ] Events pushed to connected clients in real-time
- [ ] User isolation enforced (users only see their events)
- [ ] Service scales horizontally

### 8. CI/CD Pipeline (GitHub Actions)

**Goal**: Automate build, test, and deployment.

#### Pipeline Stages:
1. **Build**: Install dependencies, run tests, build Docker images
2. **Test**: Run unit tests, integration tests, contract tests
3. **Push**: Push images to container registry (Docker Hub/ACR/GCR)
4. **Deploy**: Deploy to Kubernetes via Helm

#### GitHub Actions Workflow:
```yaml
name: Build and Deploy

on:
  push:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker images
        run: docker build -t todo-backend:latest ./backend
      - name: Push to registry
        run: docker push todo-backend:latest
      
  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Kubernetes
        run: helm install todo-chatbot ./k8s/helm/todo-chatbot -n todo-app
```

#### Acceptance Criteria:
- [ ] Pipeline triggers on push to main
- [ ] Docker images built successfully
- [ ] Images pushed to registry
- [ ] Deployment to Kubernetes successful
- [ ] Rollback on failure

### 9. Cloud Deployment

**Goal**: Deploy same application to cloud Kubernetes (AKS/GKE/OKE).

#### Cloud Provider Options:
- **AKS (Azure Kubernetes Service)**: Integrated with Azure ecosystem
- **GKE (Google Kubernetes Engine)**: Native Kubernetes support
- **OKE (Oracle Kubernetes Engine)**: Cost-effective option

#### Deployment Steps:
1. Create cloud Kubernetes cluster
2. Install Dapr runtime: `dapr init -k`
3. Deploy Kafka (managed or self-hosted)
4. Configure Helm values for cloud (values.cloud.yaml)
5. Deploy same Helm charts: `helm install todo-chatbot ...`
6. Configure ingress/load balancer for external access
7. Configure cloud monitoring (optional)

#### Acceptance Criteria:
- [ ] Same Helm charts deploy to cloud
- [ ] All services running in cloud
- [ ] Events flowing correctly
- [ ] External access configured
- [ ] Cloud monitoring enabled (optional)

---

## Dependencies & Risks (with mitigations)

### Dependencies

| Dependency | Status | Mitigation |
|------------|--------|------------|
| Phase III application complete | ✅ Complete | Constitution ensures no modifications |
| Phase IV Kubernetes infrastructure | ✅ Complete | Existing Helm charts extended |
| Dapr runtime installed | ⚠️ Required | Document installation in quickstart.md |
| Kafka/Redpanda available | ⚠️ Required | Use Redpanda for local (simpler than Kafka) |
| Cloud Kubernetes cluster | ⚠️ User responsibility | Document setup for AKS/GKE/OKE |
| Container registry | ⚠️ Required | Use Docker Hub (free tier) or cloud registry |

### Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Dapr sidecar injection fails | High | Low | Document troubleshooting in quickstart.md |
| Kafka/Redpanda resource-intensive | Medium | Medium | Use Redpanda (lighter than Kafka) for local |
| Event schema evolution breaks consumers | High | Low | Document schema versioning strategy |
| Cloud deployment cost | Medium | Medium | Document cost estimates, use free tiers |
| CI/CD pipeline complexity | Medium | Low | Start simple, add complexity incrementally |
| WebSocket scaling challenges | Medium | Medium | Document horizontal scaling pattern |

---

## Milestones for Implementation

### Milestone 1: Dapr Infrastructure Complete
- [ ] Dapr runtime installed in Minikube
- [ ] Kafka/Redpanda deployed
- [ ] Dapr Pub/Sub component configured
- [ ] Dapr Jobs component configured

### Milestone 2: Event Publishing Working
- [ ] Backend publishes events via Dapr
- [ ] Events follow defined schema
- [ ] Events visible in Kafka topics

### Milestone 3: Notification Service Deployed
- [ ] Service consumes task-events
- [ ] Notifications sent successfully
- [ ] Retry logic working via Dapr

### Milestone 4: Reminder Service Deployed
- [ ] Reminders scheduled via Dapr Jobs
- [ ] Jobs trigger at scheduled time
- [ ] Reminder events published

### Milestone 5: Audit Service Deployed
- [ ] All events logged
- [ ] Query API working
- [ ] Audit records immutable

### Milestone 6: Real-Time Updates Working
- [ ] WebSocket service running
- [ ] Clients connected and receiving updates
- [ ] User isolation enforced

### Milestone 7: CI/CD Pipeline Functional
- [ ] GitHub Actions workflow created
- [ ] Build, test, push steps working
- [ ] Deployment automated

### Milestone 8: Cloud Deployment Complete
- [ ] Cloud Kubernetes cluster created
- [ ] Same Helm charts deployed
- [ ] All services running in cloud
- [ ] External access configured

---

## Phase 0: Research & Best Practices

### Research Tasks

1. **Dapr Pub/Sub Configuration for Kafka**
   - Research Dapr Kafka pub/sub component
   - Document configuration options
   - Research authentication patterns

2. **Dapr Jobs API for Scheduling**
   - Research Dapr Jobs API capabilities
   - Document scheduling patterns
   - Research cron expression support

3. **Kafka vs Redpanda for Local Development**
   - Compare resource requirements
   - Compare feature compatibility
   - Document recommendation (Redpanda recommended for local)

4. **Cloud Provider Options (AKS/GKE/OKE)**
   - Compare pricing
   - Compare ease of setup
   - Compare Dapr support
   - Document recommendation

5. **GitHub Actions for Kubernetes Deployment**
   - Research best practices
   - Document security patterns (secrets management)
   - Research rollback strategies

### Research Output: research.md

All findings documented in `research.md` with:
- Decision: What was chosen
- Rationale: Why chosen
- Alternatives considered: What else evaluated

---

## Phase 1: Design & Contracts

### Prerequisites
- `research.md` complete

### Deliverables

1. **data-model.md**: Event schemas and service data models
   - Event schema definitions
   - Service state models
   - Database schema for audit logs

2. **contracts/**: API and event contracts
   - Event schemas (JSON Schema)
   - Dapr subscription contracts
   - API endpoint contracts (OpenAPI)

3. **quickstart.md**: Local development setup guide
   - Dapr installation
   - Kafka/Redpanda setup
   - Service development workflow
   - Testing procedures

4. **Agent Context Update**:
   - Run `.specify/scripts/bash/update-agent-context.sh qwen`
   - Add Dapr, Kafka, microservices to technology context
   - Preserve manual additions between markers

---

This plan provides a clear path from spec to code generation for Phase V event-driven cloud deployment.

**Next**: Break into granular speckit.tasks for Qwen Code to implement step-by-step.

**CRITICAL REMINDER**: Zero modifications to Phase I/II/III source code — only additive microservices and infrastructure.
