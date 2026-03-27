# Research & Best Practices - Phase V: Event-Driven Cloud Deployment

**Created**: 2026-03-26
**Feature**: 005-cloud-deployment
**Purpose**: Document technical decisions, best practices, and alternatives for Phase V event-driven architecture

---

## 1. Dapr Pub/Sub Configuration for Kafka

### Decision
Use Dapr Pub/Sub component with Kafka broker for event-driven communication between microservices.

### Configuration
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
  - name: maxMessageBytes
    value: 1048576
```

### Rationale
- **Dapr abstraction**: Provides consistent API regardless of underlying message broker
- **Cloud portability**: Can switch from Kafka to Azure Service Bus, AWS SNS/SQS, etc. without code changes
- **Built-in retry**: Dapr handles retry logic automatically
- **Service isolation**: Services don't need Kafka client libraries

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Direct Kafka client | More control, no sidecar | Tightly coupled to Kafka, more code | Violates Dapr-first principle |
| RabbitMQ | Simpler setup | Less scalable than Kafka | Not suitable for cloud-scale |
| Azure Service Bus | Managed service | Cloud vendor lock-in | Reduces portability |
| AWS SNS/SQS | Managed service | Cloud vendor lock-in | Reduces portability |

### Best Practices
- Use consumer groups for service isolation
- Configure retry policies in Dapr component
- Monitor broker health via Dapr metrics
- Use topic naming convention: `{domain}.{event}`

---

## 2. Dapr Jobs API for Scheduling

### Decision
Use Dapr Jobs API with Kafka backend for scheduled reminders and recurring tasks.

### Configuration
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
  - name: consumerGroup
    value: jobs-consumer
```

### Usage Pattern
```python
# Schedule a one-time job
POST /v1.0/jobs/{job_name}
{
  "schedule": "2026-03-26T15:00:00Z",
  "data": {
    "reminder_id": 123,
    "user_id": "user-456",
    "type": "task_reminder"
  }
}

# Schedule a recurring job (cron)
POST /v1.0/jobs/{job_name}
{
  "schedule": "0 9 * * *",  # Every day at 9 AM
  "recurring": true,
  "data": {
    "type": "daily_summary"
  }
}
```

### Rationale
- **No cron polling**: Dapr triggers jobs at scheduled time
- **Cloud portable**: Same API across environments
- **Reliable**: Jobs persisted in Kafka, not lost on restart
- **Simple API**: HTTP endpoint, no complex scheduling libraries

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Cron jobs in Kubernetes | Native K8s feature | Not portable, hard to manage dynamically | Less flexible than Dapr Jobs |
| Quartz scheduler (Python/Java) | Rich features | Tightly coupled, not cloud-native | Violates Dapr-first principle |
| AWS EventBridge | Managed service | Cloud vendor lock-in | Reduces portability |
| Custom scheduling service | Full control | Complex, reinvents wheel | Dapr Jobs already solves this |

### Best Practices
- Use descriptive job names: `reminder-{reminder_id}`
- Store job metadata in data payload
- Handle job cancellation gracefully
- Monitor job execution via Dapr metrics

---

## 3. Kafka vs Redpanda for Local Development

### Decision
Use **Redpanda** for local development, Kafka (or Redpanda) for cloud production.

### Rationale
- **Resource efficiency**: Redpanda uses ~100MB RAM vs Kafka's ~1GB
- **No Zookeeper**: Redpanda is simpler (single binary)
- **Kafka-compatible**: Same API, no code changes
- **Faster**: Redpanda is 10x faster than Kafka for some workloads

### Redpanda Helm Chart (Local)
```yaml
# values.yaml for local development
replicas: 1
resources:
  limits:
    cpu: 1
    memory: 512Mi
```

### Kafka Helm Chart (Cloud - if not using Redpanda)
```yaml
# values.yaml for cloud
replicas: 3
resources:
  limits:
    cpu: 2
    memory: 2Gi
```

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Kafka with Zookeeper | Industry standard | Resource-heavy, complex setup | Overkill for local development |
| Confluent Cloud | Managed service | Cost ($/hour) | Redpanda free for development |
| AWS MSK | Managed service | Vendor lock-in, cost | Reduces portability |

### Best Practices
- Use Redpanda for local (lighter, simpler)
- Use Redpanda or Kafka for cloud (based on team preference)
- Configure resource limits appropriately
- Monitor broker health and lag

---

## 4. Cloud Provider Options (AKS/GKE/OKE)

### Decision
Support **all three** (AKS, GKE, OKE) with same Helm charts. Default recommendation: **GKE** for ease of use.

### Comparison

| Provider | Pricing (estimated) | Ease of Setup | Dapr Support | Recommendation |
|----------|---------------------|---------------|--------------|----------------|
| **GKE** | $0.10/hour (cluster) + nodes | ⭐⭐⭐⭐⭐ | ✅ Excellent | **Recommended** |
| **AKS** | $0.10/hour (cluster) + nodes | ⭐⭐⭐⭐ | ✅ Excellent | Good for Azure teams |
| **OKE** | Free control plane + nodes | ⭐⭐⭐ | ✅ Good | Cost-effective |

### GKE Setup (Recommended)
```bash
# Create GKE cluster
gcloud container clusters create todo-cluster \
  --zone us-central1-a \
  --num-nodes=3 \
  --machine-type=e2-standard-2

# Install Dapr
dapr init -k

# Deploy application
helm install todo-chatbot ./k8s/helm/todo-chatbot -n todo-app
```

### Rationale
- **GKE**: Most Kubernetes-native, easiest Dapr integration
- **AKS**: Good for teams already in Azure ecosystem
- **OKE**: Free control plane, cost-effective for production

### Best Practices
- Use same Helm charts for all environments
- Use values files for environment-specific configs (values.gke.yaml, values.aks.yaml)
- Configure auto-scaling for production
- Enable monitoring (Cloud Monitoring for GKE, etc.)

---

## 5. GitHub Actions for Kubernetes Deployment

### Decision
Use GitHub Actions with Helm for automated CI/CD pipeline.

### Pipeline Structure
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
      
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2
      
      - name: Login to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}
      
      - name: Build and push backend
        uses: docker/build-push-action@v4
        with:
          context: ./backend
          push: true
          tags: todo-backend:${{ github.sha }}
      
      - name: Build and push services
        # Similar for each microservice

  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up kubectl
        uses: azure/setup-kubectl@v3
      
      - name: Configure kubeconfig
        run: echo "${{ secrets.KUBE_CONFIG }}" | base64 -d > kubeconfig
      
      - name: Deploy with Helm
        run: |
          helm upgrade --install todo-chatbot ./k8s/helm/todo-chatbot \
            -n todo-app \
            --set backend.image.tag=${{ github.sha }} \
            --kubeconfig kubeconfig
```

### Rationale
- **Integrated with GitHub**: No separate CI/CD tool
- **Helm deployment**: Consistent, versioned deployments
- **Secrets management**: GitHub Secrets for sensitive data
- **Rollback support**: Helm rollback on failure

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Jenkins | Highly customizable | Complex setup, maintenance | GitHub Actions simpler |
| GitLab CI | Integrated with GitLab | Requires GitLab migration | Team uses GitHub |
| ArgoCD | GitOps approach | More complex setup | GitHub Actions sufficient for Phase V |
| CircleCI | Fast, reliable | Separate platform, cost | GitHub Actions free for public repos |

### Best Practices
- Store kubeconfig in GitHub Secrets (base64 encoded)
- Use Helm for deployments (not kubectl apply)
- Tag images with git SHA for traceability
- Implement rollback strategy
- Use environments (staging, production) with protection rules

---

## 6. Event Schema Governance

### Decision
All events MUST follow strict schema with versioning support.

### Event Schema (v1)
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["event_type", "task_id", "user_id", "timestamp", "data"],
  "properties": {
    "event_type": {
      "type": "string",
      "enum": ["task.created", "task.updated", "task.deleted", "reminder.triggered"]
    },
    "task_id": {
      "type": "integer"
    },
    "user_id": {
      "type": "string",
      "format": "uuid"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time"
    },
    "data": {
      "type": "object",
      "properties": {
        "title": { "type": "string" },
        "description": { "type": "string" },
        "completed": { "type": "boolean" },
        "previous_values": { "type": "object" }
      }
    }
  }
}
```

### Schema Evolution Strategy
- Version schemas: `v1`, `v2`, etc.
- Include schema_version in event metadata
- Consumers must support multiple schema versions
- Backward compatible changes only (additive fields)

### Best Practices
- Validate events before publishing
- Document schema in contracts/
- Use JSON Schema for validation
- Monitor schema evolution impact

---

## Summary of Decisions

| Category | Decision | Rationale |
|----------|----------|-----------|
| **Pub/Sub** | Dapr Pub/Sub with Kafka | Cloud portable, built-in retry |
| **Scheduling** | Dapr Jobs API | No cron polling, reliable |
| **Message Broker (Local)** | Redpanda | Lightweight, Kafka-compatible |
| **Message Broker (Cloud)** | Redpanda or Kafka | Based on team preference |
| **Cloud Provider** | GKE (default), AKS, OKE | GKE easiest, support all three |
| **CI/CD** | GitHub Actions + Helm | Integrated, simple, free |
| **Event Schema** | Strict JSON Schema with versioning | Governance, backward compatibility |

---

**All NEEDS CLARIFICATION items resolved. Ready for Phase 1 design.**
