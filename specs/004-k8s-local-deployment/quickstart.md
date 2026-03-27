# Quickstart Guide - Phase IV: Local Kubernetes Deployment

**Created**: 2026-03-23
**Feature**: 004-k8s-local-deployment
**Purpose**: Step-by-step guide for deploying Phase III chatbot to Minikube

---

## Prerequisites

### Required Software

1. **Docker** - Container runtime
   ```bash
   # Verify installation
   docker --version
   ```

2. **Minikube** - Local Kubernetes cluster
   ```bash
   # Install (Linux)
   curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
   sudo install minikube-linux-amd64 /usr/local/bin/minikube
   
   # Verify installation
   minikube version
   ```

3. **Helm** - Kubernetes package manager
   ```bash
   # Install (Linux)
   curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
   
   # Verify installation
   helm version
   ```

4. **kubectl** - Kubernetes CLI
   ```bash
   # Usually installed with Minikube
   kubectl version --client
   ```

### Optional AI Tools

5. **kubectl-ai** - AI-assisted Kubernetes operations
   ```bash
   # Install from https://github.com/sozercan/kubectl-ai
   ```

6. **kagent** - Kubernetes AI agent
   ```bash
   # Install from https://github.com/kagent/kagent
   ```

7. **Gordon** - Docker AI assistant
   ```bash
   # Install if available
   ```

---

## Step 1: Start Minikube Cluster

```bash
# Start cluster with recommended resources
minikube start --cpus=4 --memory=8192 --driver=docker

# Enable required addons
minikube addons enable ingress
minikube addons enable metrics-server

# Verify cluster
kubectl get nodes
# Output should show: minikube Ready control-plane,master
```

**Expected Time**: 2-3 minutes

---

## Step 2: Build Docker Images

```bash
# Navigate to repository root
cd /home/sohailnawaz/todo-app

# Build frontend image
docker build -t todo-frontend:latest -f frontend/Dockerfile .

# Build backend image
docker build -t todo-backend:latest -f backend/Dockerfile .

# Verify images built
docker images | grep todo
# Should show: todo-frontend and todo-backend
```

**Expected Time**: 3-5 minutes (first build)

---

## Step 3: Load Images into Minikube

```bash
# Load frontend image
minikube image load todo-frontend:latest

# Load backend image
minikube image load todo-backend:latest

# Verify images loaded
minikube image list | grep todo
```

**Expected Time**: 30 seconds

---

## Step 4: Create Namespace and Secrets

```bash
# Create namespace
kubectl create namespace todo-app

# Create secrets (replace <values> with actual Phase III .env values)
kubectl create secret generic todo-secrets \
  --from-literal=DATABASE_URL="postgresql://..." \
  --from-literal=OPENROUTER_API_KEY="sk-or-v1-..." \
  --from-literal=BETTER_AUTH_SECRET="your-secret-key" \
  --from-literal=OPENAI_API_BASE="https://openrouter.ai/api/v1" \
  --namespace=todo-app

# Verify secrets created
kubectl get secrets -n todo-app
```

**Expected Time**: 30 seconds

---

## Step 5: Install Helm Chart

```bash
# Navigate to Helm chart directory
cd specs/004-k8s-local-deployment/helm

# Install chart
helm install todo-chatbot ./todo-chatbot \
  --namespace=todo-app \
  --set frontend.image.repository=todo-frontend \
  --set frontend.image.tag=latest \
  --set backend.image.repository=todo-backend \
  --set backend.image.tag=latest

# Verify installation
helm status todo-chatbot -n todo-app
helm list -n todo-app
```

**Expected Time**: 1 minute

---

## Step 6: Verify Deployment

```bash
# Check pods status
kubectl get pods -n todo-app

# Wait for pods to be Running (should take < 60 seconds)
# Output should show:
# todo-frontend-xxxxx   1/1     Running   0          1m
# todo-backend-xxxxx    1/1     Running   0          1m

# Check deployments
kubectl get deployments -n todo-app

# Check services
kubectl get services -n todo-app
```

**Expected Time**: 1-2 minutes for pods to become ready

---

## Step 7: Access the Chatbot

### Option A: Minikube Service (Recommended)

```bash
# Open frontend in browser
minikube service todo-frontend -n todo-app

# This will open your default browser automatically
```

### Option B: Port Forward

```bash
# Start port forwarding
kubectl port-forward service/todo-frontend 3000:80 -n todo-app

# Open browser to http://localhost:3000
```

### Option C: NodePort

```bash
# Get Minikube IP
minikube ip

# Get NodePort
kubectl get service todo-frontend -n todo-app -o jsonpath='{.spec.ports[0].nodePort}'

# Access via: http://<minikube-ip>:<nodeport>
```

---

## Step 8: Test End-to-End Functionality

### 1. Access Chat Page

Open browser to chat URL and verify:
- [ ] Login page appears (if not authenticated)
- [ ] Chat interface loads after login
- [ ] Welcome message from AI assistant appears

### 2. Test Natural Language Commands

```
Test 1: Add Task
→ Type: "Add task buy groceries"
→ Expected: Task created confirmation

Test 2: List Tasks
→ Type: "Show my pending tasks"
→ Expected: Task list with "buy groceries"

Test 3: Complete Task
→ Type: "Mark task 1 as complete"
→ Expected: Task marked complete

Test 4: Delete Task
→ Type: "Delete task 1"
→ Expected: Task deleted confirmation
```

### 3. Verify Database Persistence

```bash
# Check backend logs
kubectl logs -l app=todo-backend -n todo-app

# Verify no errors related to database connection
# Look for: Successful task operations in Neon DB
```

---

## Step 9: AI Tool Usage (Optional but Recommended)

### Using kubectl-ai

```bash
# Generate a deployment
kubectl ai create deployment todo-backend \
  --image=todo-backend:latest \
  --port=8000 \
  --namespace=todo-app

# Explain a pod
kubectl ai explain pod todo-frontend-xxxxx -n todo-app
```

### Using kagent

```bash
# Debug a pod
kagent debug pod todo-backend-xxxxx -n todo-app

# Optimize deployment
kagent optimize deployment todo-frontend -n todo-app
```

### Using Gordon

```bash
# Validate Dockerfile
gordon validate frontend/Dockerfile
gordon validate backend/Dockerfile
```

**Document all AI tool usage for Phase IV acceptance criteria.**

---

## Troubleshooting

### Pods Stuck in Pending

```bash
# Check events
kubectl describe pod <pod-name> -n todo-app

# Likely cause: Insufficient resources
# Solution: Restart Minikube with more resources
minikube stop
minikube start --cpus=4 --memory=8192
```

### ImagePullBackOff Error

```bash
# Verify image loaded
minikube image list | grep todo

# Reload image if needed
minikube image load todo-frontend:latest
```

### CrashLoopBackOff Error

```bash
# Check logs
kubectl logs <pod-name> -n todo-app

# Check environment variables
kubectl describe pod <pod-name> -n todo-app | grep -A 10 Environment

# Likely cause: Missing or incorrect secrets
# Solution: Recreate secrets with correct values
```

### Service Not Accessible

```bash
# Check service exists
kubectl get services -n todo-app

# Verify port mapping
kubectl describe service todo-frontend -n todo-app

# Try alternative access method
minikube service todo-frontend -n todo-app --url
```

### Database Connection Errors

```bash
# Verify secret value
kubectl get secret todo-secrets -n todo-app -o jsonpath='{.data.DATABASE_URL}' | base64 -d

# Check backend can reach Neon
kubectl exec -it <backend-pod> -n todo-app -- ping <neon-host>
```

---

## Cleanup

### Uninstall Helm Chart

```bash
helm uninstall todo-chatbot -n todo-app
```

### Delete Namespace

```bash
kubectl delete namespace todo-app
```

### Stop Minikube

```bash
minikube stop
```

### Delete Cluster (Optional)

```bash
minikube delete --all
```

### Remove Docker Images

```bash
docker rmi todo-frontend:latest
docker rmi todo-backend:latest
```

---

## Next Steps

After successful deployment:

1. **Document AI Tool Usage**: Record all kubectl-ai, kagent, Gordon commands used
2. **Verify All MCP Tools**: Test add_task, list_tasks, complete_task, delete_task, update_task
3. **Test Conversation Persistence**: Restart pods and verify conversations persist
4. **Monitor Resources**: Use metrics-server to view CPU/memory usage
5. **Explore Scaling**: Try `kubectl scale deployment todo-backend --replicas=2 -n todo-app`

---

## Reference

- **Feature Spec**: [spec.md](./spec.md)
- **Implementation Plan**: [plan.md](./plan.md)
- **Data Model**: [data-model.md](./data-model.md)
- **Research**: [research.md](./research.md)

---

**Estimated Total Time**: 15-20 minutes (first-time setup)

**Success Criteria**: All pods Running, chatbot accessible, natural language commands working, tasks saved to Neon DB.
