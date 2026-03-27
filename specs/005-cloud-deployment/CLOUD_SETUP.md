# Phase V: Cloud Deployment Guide

**Purpose**: Deploy Phase V event-driven architecture to production cloud Kubernetes (AKS/GKE/OKE)

---

## 🎯 Overview

This guide covers deployment to three major cloud providers:
- **GKE** (Google Kubernetes Engine) - Recommended
- **AKS** (Azure Kubernetes Service)
- **OKE** (Oracle Kubernetes Engine)

All deployments use the **same Helm charts** with environment-specific values files.

---

## 📋 Prerequisites

### Required Tools
```bash
# Install cloud CLIs
curl -O https://dl.google.com/dl/cloudsdk/channels/rapid/downloads/google-cloud-cli-456.0.0-linux-x86_64.tar.gz
az --version
oci --version

# Install kubectl
kubectl version --client

# Install Helm
helm version

# Install Dapr CLI
dapr --version
```

### Required Secrets
Create these GitHub Secrets before deployment:
- `DOCKER_USERNAME` - Docker Hub username
- `DOCKER_PASSWORD` - Docker Hub password/access token
- `KUBE_CONFIG` - Base64 encoded kubeconfig
- `DATABASE_URL` - Neon PostgreSQL connection string
- `OPENROUTER_API_KEY` - OpenRouter API key
- `BETTER_AUTH_SECRET` - Better Auth shared secret

---

## 🌊 Google Kubernetes Engine (GKE)

### Step 1: Create GKE Cluster

```bash
# Set project
export PROJECT_ID=your-project-id
gcloud config set project $PROJECT_ID

# Create GKE cluster
gcloud container clusters create todo-cluster \
  --zone us-central1-a \
  --num-nodes=3 \
  --machine-type=e2-standard-2 \
  --enable-autoscaling \
  --min-nodes=1 \
  --max-nodes=5

# Get credentials
gcloud container clusters get-credentials todo-cluster --zone us-central1-a
```

### Step 2: Install Dapr

```bash
# Initialize Dapr in GKE
dapr init -k

# Verify Dapr pods
kubectl get pods -n dapr-system
```

### Step 3: Deploy Redpanda (Kafka)

```bash
# Add Redpanda Helm repo
helm repo add redpanda https://charts.redpanda.com
helm repo update

# Install Redpanda
helm install redpanda redpanda/redpanda \
  --namespace redpanda \
  --create-namespace \
  --set replicas=3 \
  --set resources.requests.cpu=1 \
  --set resources.requests.memory=2Gi
```

### Step 4: Create Kubernetes Secrets

```bash
# Create namespace
kubectl create namespace todo-app

# Create secrets
kubectl create secret generic todo-secrets \
  --from-literal=DATABASE_URL="$DATABASE_URL" \
  --from-literal=OPENROUTER_API_KEY="$OPENROUTER_API_KEY" \
  --from-literal=BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET" \
  --namespace todo-app
```

### Step 5: Deploy Application

```bash
# Deploy with Helm
helm install todo-chatbot ./k8s/helm/todo-chatbot \
  --namespace todo-app \
  --set backend.image.repository=docker.io/your-username/todo-backend \
  --set backend.image.tag=latest \
  --set notification.image.repository=docker.io/your-username/todo-notification \
  --set notification.image.tag=latest \
  --set reminder.image.repository=docker.io/your-username/todo-reminder \
  --set reminder.image.tag=latest \
  --set audit.image.repository=docker.io/your-username/todo-audit \
  --set audit.image.tag=latest \
  --set websocket.image.repository=docker.io/your-username/todo-websocket \
  --set websocket.image.tag=latest
```

### Step 6: Configure External Access

```bash
# Get external IP
kubectl get svc todo-frontend -n todo-app

# Or create LoadBalancer
kubectl patch svc todo-frontend -n todo-app -p '{"spec": {"type": "LoadBalancer"}}'

# Wait for external IP
kubectl get svc todo-frontend -n todo-app -w
```

### Step 7: Verify Deployment

```bash
# Check all pods
kubectl get pods -n todo-app

# Check Dapr components
kubectl get components -n todo-app

# Check Dapr subscriptions
kubectl get subscriptions -n todo-app

# Check Dapr sidecars
dapr list -n todo-app

# View logs
kubectl logs -l app=todo-backend -n todo-app --all-containers
```

---

## ☁️ Azure Kubernetes Service (AKS)

### Step 1: Create AKS Cluster

```bash
# Login to Azure
az login

# Set subscription
az account set --subscription your-subscription-id

# Create resource group
az group create --name todo-rg --location eastus

# Create AKS cluster
az aks create \
  --resource-group todo-rg \
  --name todo-cluster \
  --node-count 3 \
  --node-vm-size Standard_DS2_v2 \
  --enable-cluster-autoscaler \
  --min-count 1 \
  --max-count 5

# Get credentials
az aks get-credentials --resource-group todo-rg --name todo-cluster
```

### Step 2: Install Dapr

```bash
# Initialize Dapr in AKS
dapr init -k

# Verify Dapr pods
kubectl get pods -n dapr-system
```

### Step 3: Deploy Azure Redpanda or Confluent Cloud

**Option A: Redpanda on AKS**
```bash
helm install redpanda redpanda/redpanda \
  --namespace redpanda \
  --create-namespace
```

**Option B: Confluent Cloud (Managed Kafka)**
```bash
# Update kafka-pubsub.yaml with Confluent Cloud brokers
# Update secrets with Confluent credentials
```

### Step 4-7: Same as GKE

Follow Steps 4-7 from GKE section above.

---

## 🏢 Oracle Kubernetes Engine (OKE)

### Step 1: Create OKE Cluster

```bash
# Login to Oracle Cloud
oci setup config

# Create VCN
oci network vcn create \
  --compartment-id <compartment-ocid> \
  --display-name todo-vcn \
  --cidr-block 10.0.0.0/16

# Create OKE cluster
oci ce cluster create \
  --compartment-id <compartment-ocid> \
  --vcn-id <vcn-ocid> \
  --name todo-cluster \
  --kubernetes-version v1.27.0 \
  --options '{"serviceLbSubnetIds": ["<subnet-ocid>"]}'

# Create node pool
oci ce node-pool create \
  --cluster-id <cluster-ocid> \
  --compartment-id <compartment-ocid> \
  --name todo-node-pool \
  --node-shape VM.Standard.E2.2 \
  --node-configuration-details size=3

# Get kubeconfig
oci ce cluster create-kubeconfig --cluster-id <cluster-ocid} > ~/.kube/config
```

### Step 2-7: Same as GKE

Follow Steps 2-7 from GKE section above.

---

## 🔧 Environment-Specific Values

### values.gke.yaml
```yaml
namespace: todo-app

backend:
  image:
    repository: docker.io/your-username/todo-backend
    tag: latest
  resources:
    requests:
      cpu: 500m
      memory: 512Mi
    limits:
      cpu: "1"
      memory: 1Gi

notification:
  image:
    repository: docker.io/your-username/todo-notification
    tag: latest

reminder:
  image:
    repository: docker.io/your-username/todo-reminder
    tag: latest

audit:
  image:
    repository: docker.io/your-username/todo-audit
    tag: latest

websocket:
  image:
    repository: docker.io/your-username/todo-websocket
    tag: latest

ingress:
  enabled: true
  className: "gce"
  host: todo-app.example.com
```

### values.aks.yaml
```yaml
namespace: todo-app

# Same as values.gke.yaml but with:
ingress:
  enabled: true
  className: "nginx"
  host: todo-app.example.com
```

### values.oke.yaml
```yaml
namespace: todo-app

# Same as values.gke.yaml but with:
ingress:
  enabled: true
  className: "nginx"
  host: todo-app.example.com
```

---

## 📊 Monitoring & Observability

### Enable Cloud Monitoring

**GKE**:
```bash
# Enable Cloud Monitoring
gcloud container clusters update todo-cluster \
  --zone us-central1-a \
  --enable-managed-prometheus

# View metrics in Cloud Console
```

**AKS**:
```bash
# Enable Azure Monitor
az aks enable-addons \
  --resource-group todo-rg \
  --name todo-cluster \
  --addons azure-monitor
```

**OKE**:
```bash
# Enable Oracle Cloud Monitoring
# Configure OCI Monitoring service
```

### Install Prometheus + Grafana (Optional)

```bash
# Add Prometheus Helm repo
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts

# Install Prometheus
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace
```

---

## 🚨 Troubleshooting

### Pod Not Starting

```bash
# Check pod status
kubectl describe pod <pod-name> -n todo-app

# Check logs
kubectl logs <pod-name> -n todo-app --all-containers

# Check events
kubectl get events -n todo-app --sort-by='.lastTimestamp'
```

### Dapr Sidecar Not Injected

```bash
# Check Dapr injector
kubectl get pods -n dapr-system | grep sidecar-injector

# Restart Dapr operator
kubectl rollout restart deployment/dapr-operator -n dapr-system

# Restart application pod
kubectl delete pod <pod-name> -n todo-app
```

### Kafka Connection Issues

```bash
# Test Kafka connectivity
kubectl run kafka-test --image=bitnami/kafka:latest -n redpanda --rm -it -- bash

# Inside pod:
kafka-console-producer.sh --broker-list redpanda:9092 --topic test
```

---

## 💰 Cost Estimates

### GKE (us-central1)
- 3 nodes × e2-standard-2 (2 vCPU, 8GB) = ~$150/month
- Redpanda (3 nodes) = ~$100/month
- **Total**: ~$250/month

### AKS (eastus)
- 3 nodes × Standard_DS2_v2 = ~$180/month
- Control plane: Free
- **Total**: ~$180/month (without managed Kafka)

### OKE (us-ashburn-1)
- 3 nodes × VM.Standard.E2.2 = ~$90/month
- Control plane: Free
- **Total**: ~$90/month

---

## ✅ Deployment Checklist

- [ ] Cloud provider account configured
- [ ] Cloud CLI installed and authenticated
- [ ] Kubernetes cluster created
- [ ] Dapr initialized in cluster
- [ ] Kafka/Redpanda deployed
- [ ] Docker images built and pushed
- [ ] Kubernetes secrets created
- [ ] Helm chart deployed
- [ ] All pods running (2/2 with Dapr sidecars)
- [ ] External access configured
- [ ] Monitoring enabled
- [ ] Event flow tested end-to-end

---

**Last Updated**: 2026-03-26
**Status**: Ready for production deployment
