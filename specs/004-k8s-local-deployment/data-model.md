# Data Model & Resource Relationships - Phase IV Kubernetes Deployment

**Created**: 2026-03-23
**Feature**: 004-k8s-local-deployment
**Purpose**: Document Kubernetes resource relationships and configuration structure

---

## Overview

Phase IV introduces Kubernetes orchestration layer without modifying Phase I/II/III application code. This document describes the resource model and relationships.

**Key Principle**: All resources are additive - no changes to existing application logic, APIs, or database schema.

---

## Kubernetes Resource Model

### High-Level Architecture

```
Minikube Cluster
└── Namespace: todo-app
    ├── Secrets: todo-secrets
    │   ├── DATABASE_URL → Neon PostgreSQL (external)
    │   ├── OPENROUTER_API_KEY → OpenRouter API
    │   ├── BETTER_AUTH_SECRET → JWT signing
    │   └── OPENAI_API_BASE → OpenRouter endpoint
    │
    ├── Deployment: todo-frontend
    │   └── Pod Template (replicas: 1)
    │       └── Container: todo-frontend
    │           ├── Image: todo-frontend:latest
    │           ├── Port: 3000
    │           ├── Env: From Secrets
    │           ├── Resources: CPU 500m-1, Memory 512Mi-1Gi
    │           └── Health: HTTP GET /:3000
    │
    ├── Service: todo-frontend
    │   └── Port: 80 → 3000
    │       Type: LoadBalancer / NodePort
    │
    ├── Deployment: todo-backend
    │   └── Pod Template (replicas: 1)
    │       └── Container: todo-backend
    │           ├── Image: todo-backend:latest
    │           ├── Port: 8000
    │           ├── Env: From Secrets
    │           ├── Resources: CPU 500m-1, Memory 512Mi-1Gi
    │           └── Health: HTTP GET /:8000
    │
    └── Service: todo-backend
        └── Port: 8000 → 8000
            Type: ClusterIP (internal only)
```

---

## Resource Details

### 1. Namespace

**Purpose**: Isolate Phase IV resources from other applications.

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: todo-app
```

**Relationships**:
- All other resources belong to this namespace
- Enables clean cleanup: `kubectl delete namespace todo-app`

---

### 2. Secrets

**Purpose**: Secure storage for sensitive environment variables.

**Name**: `todo-secrets`

**Fields**:
| Key | Description | Source |
|-----|-------------|--------|
| `DATABASE_URL` | Neon PostgreSQL connection string | Phase III .env |
| `OPENROUTER_API_KEY` | OpenRouter API key | Phase III .env |
| `BETTER_AUTH_SECRET` | JWT signing secret | Phase III .env |
| `OPENAI_API_BASE` | OpenRouter base URL | Phase III .env |

**Relationships**:
- Referenced by both Deployments via `envFrom`
- Created manually or via Helm template
- NOT stored in version control

---

### 3. Deployment: Frontend

**Purpose**: Orchestrate Next.js frontend pods.

**Name**: `todo-frontend`

**Spec**:
| Field | Value |
|-------|-------|
| Replicas | 1 |
| Image | `todo-frontend:latest` |
| Port | 3000 |
| CPU Request | 500m |
| CPU Limit | 1 |
| Memory Request | 512Mi |
| Memory Limit | 1Gi |
| Liveness Probe | HTTP GET /:3000 |
| Readiness Probe | HTTP GET /:3000 |

**Environment Variables** (from Secrets):
- `DATABASE_URL` (indirect, via backend API)
- `NEXT_PUBLIC_OPENAI_DOMAIN_KEY` (if used)

**Relationships**:
- Creates Pods with label `app: todo-frontend`
- Selected by Service: todo-frontend
- Depends on Service: todo-backend (for API calls)

---

### 4. Deployment: Backend

**Purpose**: Orchestrate FastAPI backend pods.

**Name**: `todo-backend`

**Spec**:
| Field | Value |
|-------|-------|
| Replicas | 1 |
| Image | `todo-backend:latest` |
| Port | 8000 |
| CPU Request | 500m |
| CPU Limit | 1 |
| Memory Request | 512Mi |
| Memory Limit | 1Gi |
| Liveness Probe | HTTP GET /:8000 |
| Readiness Probe | HTTP GET /:8000 |

**Environment Variables** (from Secrets):
- `DATABASE_URL` → Neon PostgreSQL
- `OPENROUTER_API_KEY` → OpenRouter authentication
- `BETTER_AUTH_SECRET` → JWT verification
- `OPENAI_API_BASE` → OpenRouter endpoint

**Relationships**:
- Creates Pods with label `app: todo-backend`
- Selected by Service: todo-backend
- Depends on Neon PostgreSQL (external)
- Depends on OpenRouter API (external)

---

### 5. Service: Frontend

**Purpose**: Expose frontend to external traffic.

**Name**: `todo-frontend`

**Spec**:
| Field | Value |
|-------|-------|
| Type | LoadBalancer / NodePort |
| Port | 80 |
| Target Port | 3000 |
| Selector | `app: todo-frontend` |

**Relationships**:
- Routes traffic to frontend Pods
- Exposed via Minikube IP or ingress
- Accessible from browser

---

### 6. Service: Backend

**Purpose**: Internal API access for frontend.

**Name**: `todo-backend`

**Spec**:
| Field | Value |
|-------|-------|
| Type | ClusterIP |
| Port | 8000 |
| Target Port | 8000 |
| Selector | `app: todo-backend` |

**Relationships**:
- Routes traffic to backend Pods
- Internal only (not exposed externally)
- Called by frontend via `NEXT_PUBLIC_API_URL`

---

### 7. Ingress (Optional)

**Purpose**: Clean URL access with host-based routing.

**Name**: `todo-ingress`

**Spec**:
| Field | Value |
|-------|-------|
| Host | `chat.local` (or similar) |
| Paths | `/` → todo-frontend:3000 |

**Relationships**:
- Routes external traffic to frontend Service
- Requires ingress addon enabled
- Provides nicer URL than NodePort

---

## State Transitions

### Pod Lifecycle

```
Pending → ContainerCreating → Running → Ready
   ↓            ↓              ↓         ↓
Scheduled   Image pulled   App starts  Health OK
```

### Deployment Rollout

```
Old ReplicaSet (v1)   New ReplicaSet (v2)
       ↓                     ↓
   Scale down            Scale up
       ↓                     ↓
    Terminated           Running
```

---

## Validation Rules

### Image Validation
- [ ] Image exists in Minikube (`minikube image list`)
- [ ] Tag matches between values.yaml and loaded image
- [ ] Image built from correct Dockerfile

### Secret Validation
- [ ] All required keys present
- [ ] Values match Phase III .env
- [ ] Secret created in correct namespace

### Resource Validation
- [ ] CPU requests < limits
- [ ] Memory requests < limits
- [ ] Values within Minikube capacity

### Health Check Validation
- [ ] Liveness probe endpoint exists
- [ ] Readiness probe endpoint exists
- [ ] Initial delay sufficient for app startup

---

## Helm Values Structure

```yaml
# values.yaml
namespace: todo-app

frontend:
  image:
    repository: todo-frontend
    tag: latest
  replicas: 1
  service:
    type: LoadBalancer
    port: 80
    targetPort: 3000
  resources:
    requests:
      cpu: 500m
      memory: 512Mi
    limits:
      cpu: 1
      memory: 1Gi

backend:
  image:
    repository: todo-backend
    tag: latest
  replicas: 1
  service:
    type: ClusterIP
    port: 8000
    targetPort: 8000
  resources:
    requests:
      cpu: 500m
      memory: 512Mi
    limits:
      cpu: 1
      memory: 1Gi
  secrets:
    create: true
    name: todo-secrets

ingress:
  enabled: false
  host: chat.local
```

---

## Quick Reference

### Common kubectl Commands

```bash
# View resources
kubectl get all -n todo-app
kubectl describe deployment todo-frontend -n todo-app
kubectl get pods -n todo-app -o wide

# Debug
kubectl logs <pod-name> -n todo-app
kubectl exec -it <pod-name> -n todo-app -- /bin/sh
kubectl describe pod <pod-name> -n todo-app

# Cleanup
kubectl delete namespace todo-app
helm uninstall todo-chatbot -n todo-app
```

### Helm Commands

```bash
# Install
helm install todo-chatbot ./helm/todo-chatbot -n todo-app

# Upgrade
helm upgrade todo-chatbot ./helm/todo-chatbot -n todo-app

# Uninstall
helm uninstall todo-chatbot -n todo-app

# Status
helm status todo-chatbot -n todo-app
```

---

**This data model preserves Phase I/II/III application structure while adding Kubernetes orchestration layer.**
