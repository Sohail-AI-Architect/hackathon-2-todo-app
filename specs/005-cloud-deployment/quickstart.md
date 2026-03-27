# Quickstart Guide - Phase V: Event-Driven Cloud Deployment

**Created**: 2026-03-26
**Feature**: 005-cloud-deployment
**Purpose**: Step-by-step guide for setting up local development environment with Dapr + Kafka

---

## Prerequisites

### Required Software

1. **Docker** - Container runtime
   ```bash
   docker --version
   # Required: v20.10+
   ```

2. **kubectl** - Kubernetes CLI
   ```bash
   kubectl version --client
   # Required: v1.20+
   ```

3. **Helm** - Kubernetes package manager
   ```bash
   helm version
   # Required: v3.7+
   ```

4. **Dapr CLI** - Dapr command-line tool
   ```bash
   # Install Dapr CLI
   wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash
   
   # Verify installation
   dapr --version
   # Required: v1.10+
   ```

5. **Minikube** - Local Kubernetes cluster
   ```bash
   minikube version
   # Required: v1.30+
   ```

---

## Step 1: Start Minikube Cluster

```bash
# Start Minikube with sufficient resources
minikube start --cpus=4 --memory=8192 --driver=docker

# Verify cluster is running
kubectl get nodes
# Output should show: minikube Ready control-plane
```

**Expected Time**: 2-3 minutes

---

## Step 2: Install Dapr Runtime

```bash
# Initialize Dapr in Kubernetes
dapr init -k

# Verify Dapr components
kubectl get pods -n dapr-system
# Expected output:
# dapr-dashboard-xxxxx-xxxxx   1/1   Running
# dapr-operator-xxxxx-xxxxx    1/1   Running
# dapr-placement-server-xxxxx  1/1   Running
# dapr-sentry-xxxxx-xxxxx      1/1   Running
# dapr-sidecar-injector-xxxxx  1/1   Running
```

**Expected Time**: 3-5 minutes

---

## Step 3: Deploy Kafka/Redpanda

### Option A: Redpanda (Recommended for Local)

```bash
# Add Redpanda Helm repository
helm repo add redpanda https://charts.redpanda.com
helm repo update

# Install Redpanda
helm install redpanda redpanda/redpanda \
  --namespace redpanda \
  --create-namespace \
  --set replicas=1 \
  --set resources.requests.cpu=1 \
  --set resources.requests.memory=1Gi

# Verify Redpanda is running
kubectl get pods -n redpanda
# Expected: redpanda-0 Running
```

**Expected Time**: 3-5 minutes

### Option B: Kafka (Alternative)

```bash
# Add Bitnami Helm repository
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update

# Install Kafka
helm install kafka bitnami/kafka \
  --namespace kafka \
  --create-namespace \
  --set replicas=1 \
  --set zookeeper.replicaCount=1

# Verify Kafka is running
kubectl get pods -n kafka
# Expected: kafka-0 Running, zookeeper-0 Running
```

**Expected Time**: 5-7 minutes

---

## Step 4: Configure Dapr Components

### Create Dapr Pub/Sub Component

```bash
# Create namespace
kubectl create namespace todo-app

# Apply Dapr Pub/Sub component (Redpanda)
cat <<EOF | kubectl apply -f -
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
    value: redpanda.redpanda.svc.cluster.local:9092
  - name: consumerGroup
    value: todo-services
  - name: authRequired
    value: "false"
EOF

# Verify component
kubectl get components -n todo-app
# Expected: kafka-pubsub Ready
```

### Create Dapr Jobs Component

```bash
cat <<EOF | kubectl apply -f -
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
    value: redpanda.redpanda.svc.cluster.local:9092
  - name: consumerGroup
    value: jobs-consumer
EOF

# Verify component
kubectl get components -n todo-app
# Expected: jobs Ready
```

**Expected Time**: 1-2 minutes

---

## Step 5: Deploy Application

### Build Docker Images

```bash
# Build backend image
cd /home/sohailnawaz/todo-app/backend
docker build -t todo-backend:latest -f Dockerfile .

# Build microservice images
cd ../services/notification
docker build -t todo-notification:latest .

cd ../reminder
docker build -t todo-reminder:latest .

cd ../audit
docker build -t todo-audit:latest .
```

**Expected Time**: 10-15 minutes (first build)

### Load Images into Minikube

```bash
minikube image load todo-backend:latest
minikube image load todo-notification:latest
minikube image load todo-reminder:latest
minikube image load todo-audit:latest

# Verify images loaded
minikube image list | grep todo
```

**Expected Time**: 2-3 minutes

### Deploy with Helm

```bash
cd /home/sohailnawaz/todo-app

# Deploy application
helm install todo-chatbot ./k8s/helm/todo-chatbot \
  --namespace todo-app \
  --set backend.image.repository=todo-backend \
  --set backend.image.tag=latest \
  --set notification.image.repository=todo-notification \
  --set notification.image.tag=latest \
  --set reminder.image.repository=todo-reminder \
  --set reminder.image.tag=latest \
  --set audit.image.repository=todo-audit \
  --set audit.image.tag=latest

# Verify deployment
helm list -n todo-app
```

**Expected Time**: 2-3 minutes

---

## Step 6: Verify Deployment

### Check Pods Status

```bash
kubectl get pods -n todo-app

# Expected output:
# NAME                                READY   STATUS    RESTARTS   AGE
# todo-backend-xxxxx-xxxxx            2/2     Running   0          2m
# todo-notification-xxxxx-xxxxx       2/2     Running   0          2m
# todo-reminder-xxxxx-xxxxx           2/2     Running   0          2m
# todo-audit-xxxxx-xxxxx              2/2     Running   0          2m
# (2/2 = application container + Dapr sidecar)
```

### Check Dapr Components

```bash
# List Dapr components
kubectl get components -n todo-app

# Expected output:
# NAME           AGE
# kafka-pubsub   5m
# jobs           5m
```

### Check Dapr Subscriptions

```bash
# List Dapr subscriptions
kubectl get subscriptions -n todo-app

# Expected output:
# NAME                 PUBSUBNAME      TOPIC          AGE
# notification-sub     kafka-pubsub    task-events    2m
# reminder-sub         kafka-pubsub    reminders      2m
# audit-sub            kafka-pubsub    task-events    2m
```

### Check Services

```bash
kubectl get services -n todo-app

# Expected output:
# NAME                TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)    AGE
# todo-backend        ClusterIP   10.x.x.x        <none>        8000/TCP   2m
# todo-notification   ClusterIP   10.x.x.x        <none>        8080/TCP   2m
# todo-reminder       ClusterIP   10.x.x.x        <none>        8080/TCP   2m
# todo-audit          ClusterIP   10.x.x.x        <none>        8080/TCP   2m
```

**Expected Time**: 2-3 minutes

---

## Step 7: Test Event Flow

### Test 1: Publish Event to Kafka

```bash
# Get backend pod name
BACKEND_POD=$(kubectl get pods -n todo-app -l app=todo-backend -o jsonpath='{.items[0].metadata.name}')

# Exec into backend pod and test Dapr Pub/Sub
kubectl exec -it $BACKEND_POD -n todo-app -c dapr-sidecar -- curl -X POST \
  http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "task.created",
    "task_id": 1,
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "timestamp": "2026-03-26T10:30:00Z",
    "data": {
      "title": "Test task",
      "completed": false
    }
  }'

# Expected response: {"status": "SUCCESS"}
```

### Test 2: Verify Event Consumed

```bash
# Check notification service logs
kubectl logs -l app=todo-notification -n todo-app | grep "task.created"

# Expected: Notification service received task.created event

# Check audit service logs
kubectl logs -l app=todo-audit -n todo-app | grep "task.created"

# Expected: Audit service logged task.created event
```

### Test 3: Create Task via API

```bash
# Port-forward backend service
kubectl port-forward service/todo-backend 8000:8000 -n todo-app

# In another terminal, create task via API
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "title": "Buy groceries",
    "description": "Milk, eggs, bread"
  }'

# Expected: Task created, events published to Kafka
```

**Expected Time**: 5-10 minutes

---

## Step 8: Monitor and Debug

### View Dapr Dashboard

```bash
# Start Dapr dashboard
dapr dashboard -p 8080

# Open browser: http://localhost:8080
# View applications, components, subscriptions
```

### View Kafka Topics (Redpanda)

```bash
# Get Redpanda pod
REDPANDA_POD=$(kubectl get pods -n redpanda -l app.kubernetes.io/name=redpanda -o jsonpath='{.items[0].metadata.name}')

# List topics
kubectl exec -it $REDPANDA_POD -n redpanda -- rpk topic list

# Expected topics:
# task-events
# task-updates
# reminders
```

### View Logs

```bash
# View all logs in namespace
kubectl logs -l app=todo-backend -n todo-app --all-containers

# View specific pod logs
kubectl logs todo-backend-xxxxx-xxxxx -n todo-app -c dapr-sidecar
kubectl logs todo-backend-xxxxx-xxxxx -n todo-app -c backend
```

### Describe Pod

```bash
# Get detailed pod information
kubectl describe pod todo-backend-xxxxx-xxxxx -n todo-app

# Check for events, errors, resource usage
```

---

## Troubleshooting

### Issue: Dapr Sidecar Not Injected

**Symptoms**: Pod shows 1/1 instead of 2/2

**Solution**:
```bash
# Check Dapr injector
kubectl get pods -n dapr-system | grep sidecar-injector

# Restart Dapr operator
kubectl rollout restart deployment/dapr-operator -n dapr-system

# Restart application pod
kubectl delete pod todo-backend-xxxxx-xxxxx -n todo-app
```

### Issue: Kafka Connection Failed

**Symptoms**: Dapr sidecar logs show connection errors

**Solution**:
```bash
# Verify Kafka/Redpanda is running
kubectl get pods -n redpanda

# Test Kafka connectivity
kubectl run kafka-test --image=bitnami/kafka:latest -n redpanda --rm -it -- bash
# Inside pod: kafka-console-producer.sh --broker-list redpanda:9092 --topic test
```

### Issue: Events Not Consumed

**Symptoms**: Events published but not received by consumers

**Solution**:
```bash
# Check Dapr subscriptions
kubectl get subscriptions -n todo-app

# Verify subscription routes match service endpoints
kubectl describe subscription notification-sub -n todo-app

# Check consumer service logs
kubectl logs -l app=todo-notification -n todo-app
```

### Issue: Pod CrashLoopBackOff

**Symptoms**: Pod restarts repeatedly

**Solution**:
```bash
# Check logs
kubectl logs todo-backend-xxxxx-xxxxx -n todo-app --previous

# Describe pod for events
kubectl describe pod todo-backend-xxxxx-xxxxx -n todo-app

# Check resource limits
kubectl get pod todo-backend-xxxxx-xxxxx -n todo-app -o jsonpath='{.spec.containers[*].resources}'
```

---

## Development Workflow

### Add New Event Type

1. Update event schema in `data-model.md`
2. Update backend event publisher
3. Update consumer services (if needed)
4. Deploy updated services

### Add New Service

1. Create service in `services/` directory
2. Add Dapr subscription YAML
3. Deploy service with Helm
4. Verify subscription active

### Test Locally

```bash
# Run service locally with Dapr
dapr run \
  --app-id my-service \
  --app-port 8080 \
  --dapr-http-port 3500 \
  --components-path ./components \
  python main.py
```

---

## Next Steps

After local development:

1. **CI/CD Setup**: Configure GitHub Actions (see Phase V plan)
2. **Cloud Deployment**: Deploy to AKS/GKE/OKE (same Helm charts)
3. **Monitoring**: Add Prometheus + Grafana
4. **Testing**: Add integration tests for event flows

---

**Estimated Total Time**: 30-45 minutes (first-time setup)

**Success Criteria**:
- ✅ All pods Running (2/2 with Dapr sidecars)
- ✅ Dapr components configured
- ✅ Events published to Kafka
- ✅ Events consumed by services
- ✅ End-to-end event flow working

---

**Last Updated**: 2026-03-26
**Status**: Ready for development
