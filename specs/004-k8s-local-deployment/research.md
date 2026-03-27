# Research & Best Practices - Phase IV: Local Kubernetes Deployment

**Created**: 2026-03-23
**Feature**: 004-k8s-local-deployment
**Purpose**: Document technical decisions, best practices, and alternatives considered for Phase IV deployment

---

## 1. Docker Multi-Stage Builds for Next.js

### Decision
Use `node:20-alpine` as base image with 3-stage build process:
1. **Dependencies stage**: Install npm packages
2. **Build stage**: Run `npm run build`
3. **Production stage**: Serve static files with minimal runtime image

### Rationale
- **Alpine**: Smallest image size (~50MB vs ~900MB for full node)
- **Node 20**: LTS version, matches Phase III development environment
- **Multi-stage**: Reduces final image size by excluding dev dependencies and build tools
- **3 stages**: Clear separation of concerns, optimal caching

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| `node:20-slim` | More complete than Alpine | Larger image size (~400MB) | Alpine sufficient for Next.js |
| Single-stage build | Simpler Dockerfile | Larger image, slower builds | Multi-stage provides better optimization |
| Custom Node image | Full control | Maintenance overhead | Official images well-maintained |

### Best Practices
- Use `.dockerignore` to exclude `node_modules`, `.next`, `.git`
- Copy `package.json` and `package-lock.json` before other files (better caching)
- Run as non-root user for security
- Add `HEALTHCHECK` instruction
- Use `npm ci` instead of `npm install` for reproducible builds

---

## 2. Docker Multi-Stage Builds for FastAPI

### Decision
Use `python:3.13-slim` as base image with uv package manager and 2-stage build:
1. **Dependencies stage**: Install uv and sync dependencies
2. **Production stage**: Copy application, run uvicorn with minimal image

### Rationale
- **Python 3.13**: Matches Phase III development environment
- **Slim variant**: Smaller than full image (~120MB vs ~900MB)
- **uv package manager**: Faster than pip (10-100x), better dependency resolution
- **2 stages**: Sufficient for Python apps (no separate build step needed)

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| `python:3.13-alpine` | Smaller image | Compatibility issues with some Python packages | Slim more reliable for FastAPI/SQLModel |
| pip instead of uv | More familiar | Much slower, worse caching | uv provides significant speed improvement |
| Single-stage | Simpler | Larger image | Multi-stage better for production |

### Best Practices
- Use `.dockerignore` to exclude `__pycache__`, `*.pyc`, `.venv`, `.git`
- Copy `pyproject.toml` and `uv.lock` before application code
- Create non-root user for security
- Add `HEALTHCHECK` with HTTP endpoint check
- Use `uv sync --frozen` for reproducible builds
- Set `PYTHONUNBUFFERED=1` for proper logging

---

## 3. Minikube Best Practices

### Decision
Use Minikube with Docker driver, 4 CPUs, 8GB RAM, enable ingress and metrics-server addons.

### Rationale
- **Docker driver**: Most stable, works with existing Docker installation
- **4 CPUs / 8GB RAM**: Sufficient for 2 deployments with headroom
- **Ingress addon**: Required for clean URL access
- **Metrics-server**: Enables resource monitoring and HPA (if needed later)

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| `minikube start --driver=kvm2` | Better performance | Requires KVM setup, Linux-only | Docker driver cross-platform |
| `--cpus=2 --memory=4096` | Less resource usage | May cause OOM with 2 deployments | 8GB provides safe margin |
| Kind (Kubernetes in Docker) | Lighter weight | Less feature-complete | Minikube better for development |

### Best Practices
- Start with `--cpus=4 --memory=8192` for development
- Enable only essential addons (ingress, metrics-server)
- Use namespaces to isolate applications
- Regular cleanup with `minikube delete --all`
- Use `minikube image load` instead of image pull for local images

---

## 4. Helm Chart Structure

### Decision
Create Helm chart `todo-chatbot` with Chart.yaml, values.yaml, and templates for deployments, services, secrets, and optional ingress.

### Rationale
- **Single chart**: Simplifies deployment of coupled frontend+backend
- **values.yaml**: Centralized configuration, environment-specific overrides
- **Templates**: Reusable, parameterized manifests
- **Secrets template**: Secure handling of sensitive variables

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Separate charts for frontend/backend | Independent versioning | More complex deployment | Coupled lifecycle justifies single chart |
| Kustomize | Simpler templating | Less powerful than Helm | Helm better for complex configurations |
| Raw YAML manifests | No learning curve | Hard to manage, no versioning | Helm provides better organization |

### Best Practices
- Use semantic versioning for Chart.yaml (e.g., `version: 1.0.0`)
- Keep values.yaml flat and well-documented
- Use `_helpers.tpl` for reusable template functions
- Include resource requests/limits in values
- Use `{{ .Release.Namespace }}` instead of hardcoded namespace
- Add NOTES.txt for post-install instructions

---

## 5. AI Tools for Kubernetes

### kubectl-ai

**Decision**: Use for generating deployment and service manifests from natural language.

**Capabilities**:
- Generate K8s resources from plain English
- Explain existing resources
- Suggest fixes for common errors
- Generate kubectl commands

**Example Usage**:
```bash
kubectl ai create deployment todo-backend --image=todo-backend:latest --port=8000
kubectl ai explain pod todo-frontend-xyz
```

### kagent

**Decision**: Use for debugging, optimization suggestions, and log analysis.

**Capabilities**:
- Cluster health checks
- Resource optimization recommendations
- Pod log analysis
- Event correlation
- Troubleshooting guidance

**Example Usage**:
```bash
kagent debug pod todo-backend-abc --namespace=todo-app
kagent optimize deployment todo-frontend
```

### Gordon (Docker AI)

**Decision**: Use for Dockerfile generation and validation if available.

**Capabilities**:
- Generate Dockerfiles from project structure
- Validate Dockerfile best practices
- Security scanning
- Optimization suggestions

**Example Usage**:
```bash
gordon validate Dockerfile.backend
gordon generate ./backend
```

### Best Practices for AI Tools
- Always review AI-generated manifests before applying
- Use AI for acceleration, not replacement of understanding
- Document all AI commands used for reproducibility
- Combine AI tools with manual verification
- Keep AI tool versions documented

---

## 6. Kubernetes Security Best Practices

### Non-Root Containers

**Decision**: All containers MUST run as non-root user.

**Implementation**:
```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 1000
  fsGroup: 1000
```

### Resource Limits

**Decision**: Set requests and limits for CPU and memory.

**Implementation**:
```yaml
resources:
  requests:
    cpu: 500m
    memory: 512Mi
  limits:
    cpu: 1
    memory: 1Gi
```

### Secrets Management

**Decision**: Use Kubernetes Secrets for sensitive variables, never plain ConfigMaps.

**Sensitive Variables**:
- DATABASE_URL
- OPENROUTER_API_KEY
- BETTER_AUTH_SECRET

**Implementation**:
```bash
kubectl create secret generic todo-secrets \
  --from-literal=DATABASE_URL="<value>" \
  --from-literal=OPENROUTER_API_KEY="<value>" \
  --namespace=todo-app
```

---

## 7. Health Checks

### Frontend Health Check

**Decision**: HTTP GET on `/` or `/health` endpoint.

**Implementation**:
```yaml
livenessProbe:
  httpGet:
    path: /
    port: 3000
  initialDelaySeconds: 10
  periodSeconds: 10
readinessProbe:
  httpGet:
    path: /
    port: 3000
  initialDelaySeconds: 5
  periodSeconds: 5
```

### Backend Health Check

**Decision**: HTTP GET on `/` or `/health` endpoint.

**Implementation**:
```yaml
livenessProbe:
  httpGet:
    path: /
    port: 8000
  initialDelaySeconds: 10
  periodSeconds: 10
readinessProbe:
  httpGet:
    path: /
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5
```

---

## 8. Troubleshooting Common Issues

### Pod Stuck in Pending

**Cause**: Insufficient resources
**Solution**: 
```bash
kubectl describe pod <pod-name> -n todo-app
minikube stop && minikube start --cpus=4 --memory=8192
```

### ImagePullBackOff

**Cause**: Image not found or authentication required
**Solution**:
```bash
minikube image load todo-frontend:latest
kubectl get pods -n todo-app  # Verify image name matches
```

### CrashLoopBackOff

**Cause**: Application error or missing environment variables
**Solution**:
```bash
kubectl logs <pod-name> -n todo-app
kubectl describe pod <pod-name> -n todo-app
```

### Service Not Accessible

**Cause**: Wrong service type or port mapping
**Solution**:
```bash
kubectl get services -n todo-app
minikube service <service-name> -n todo-app
```

---

## Summary of Decisions

| Category | Decision | Rationale |
|----------|----------|-----------|
| Frontend Base Image | `node:20-alpine` | Small size, matches Phase III |
| Backend Base Image | `python:3.13-slim` | Reliable, matches Phase III |
| Package Manager (Backend) | uv | 10-100x faster than pip |
| Minikube Driver | docker | Cross-platform, stable |
| Minikube Resources | 4 CPUs, 8GB RAM | Safe margin for 2 deployments |
| Helm Chart | Single chart (todo-chatbot) | Coupled lifecycle |
| AI Tools | kubectl-ai, kagent, Gordon | Accelerate workflow |
| Security | Non-root, resource limits, secrets | Best practices |
| Health Checks | HTTP GET on / or /health | Simple, effective |

---

**All NEEDS CLARIFICATION items resolved. Ready for Phase 1 design.**
