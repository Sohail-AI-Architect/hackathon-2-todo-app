#!/bin/bash
# Phase IV: Complete Deployment Script
# This script completes the entire Phase IV deployment

set -e

echo "=========================================="
echo "Phase IV: Local Kubernetes Deployment"
echo "=========================================="
echo ""

# Configuration
NAMESPACE="todo-app"
CHART_PATH="./k8s/helm/todo-chatbot"
IMAGE_TAG="latest"

echo "Step 1: Verify prerequisites..."
echo "  - Docker: $(docker --version | cut -d' ' -f3)"
echo "  - Minikube: $(minikube version --short)"
echo "  - Helm: $(helm version --short | cut -d'"' -f2)"
echo "  - kubectl: $(kubectl version --client --short 2>&1 | grep -oP 'v\d+\.\d+\.\d+' | head -1)"
echo ""

echo "Step 2: Ensure cluster is running..."
minikube status > /dev/null 2>&1 || {
    echo "  Starting Minikube..."
    minikube start --cpus=2 --memory=3072 --driver=docker
}
echo "  ✅ Cluster running"
echo ""

echo "Step 3: Verify namespace..."
kubectl get namespace $NAMESPACE > /dev/null 2>&1 || {
    echo "  Creating namespace $NAMESPACE..."
    kubectl create namespace $NAMESPACE
}
echo "  ✅ Namespace ready"
echo ""

echo "Step 4: Verify secrets..."
kubectl get secret todo-secrets -n $NAMESPACE > /dev/null 2>&1 || {
    echo "  ❌ ERROR: Secrets not found! Run this first:"
    echo "     kubectl create secret generic todo-secrets -n $NAMESPACE \\"
    echo "       --from-literal=DATABASE_URL='...' \\"
    echo "       --from-literal=OPENROUTER_API_KEY='...' \\"
    echo "       --from-literal=BETTER_AUTH_SECRET='...' \\"
    echo "       --from-literal=OPENAI_API_BASE='https://openrouter.ai/api/v1'"
    exit 1
}
echo "  ✅ Secrets ready"
echo ""

echo "Step 5: Build Docker images..."
echo "  Building frontend image..."
cd frontend
docker build -t todo-frontend:$IMAGE_TAG -f Dockerfile.local . || {
    echo "  ⚠️  Frontend build failed. Trying alternative..."
    docker build -t todo-frontend:$IMAGE_TAG -f Dockerfile.simple . || {
        echo "  ❌ ERROR: Frontend build failed. Please check network connectivity."
        exit 1
    }
}
cd ..
echo "  ✅ Frontend image built: todo-frontend:$IMAGE_TAG"

echo "  Building backend image..."
cd backend
docker build -t todo-backend:$IMAGE_TAG -f Dockerfile . || {
    echo "  ❌ ERROR: Backend build failed."
    exit 1
}
cd ..
echo "  ✅ Backend image built: todo-backend:$IMAGE_TAG"
echo ""

echo "Step 6: Load images into Minikube..."
minikube image load todo-frontend:$IMAGE_TAG
minikube image load todo-backend:$IMAGE_TAG
echo "  ✅ Images loaded"
echo ""

echo "Step 7: Deploy with Helm..."
helm uninstall todo-chatbot -n $NAMESPACE 2>/dev/null || true
helm install todo-chatbot $CHART_PATH \
    --namespace $NAMESPACE \
    --set frontend.image.tag=$IMAGE_TAG \
    --set backend.image.tag=$IMAGE_TAG \
    --wait --timeout 5m
echo "  ✅ Helm deployment complete"
echo ""

echo "Step 8: Verify deployment..."
echo "  Pods:"
kubectl get pods -n $NAMESPACE
echo ""
echo "  Services:"
kubectl get services -n $NAMESPACE
echo ""

echo "Step 9: Check pod status..."
FRONTEND_POD=$(kubectl get pods -n $NAMESPACE -l app=todo-frontend -o jsonpath='{.items[0].status.phase}')
BACKEND_POD=$(kubectl get pods -n $NAMESPACE -l app=todo-backend -o jsonpath='{.items[0].status.phase}')

if [ "$FRONTEND_POD" == "Running" ] && [ "$BACKEND_POD" == "Running" ]; then
    echo "  ✅ All pods running!"
else
    echo "  ⚠️  Some pods not running. Check logs:"
    echo "     kubectl logs -l app=todo-frontend -n $NAMESPACE"
    echo "     kubectl logs -l app=todo-backend -n $NAMESPACE"
fi
echo ""

echo "Step 10: Access application..."
echo "  Use this command to open in browser:"
echo "    minikube service todo-frontend -n $NAMESPACE"
echo ""

echo "=========================================="
echo "✅ Phase IV Deployment Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Open the application: minikube service todo-frontend -n $NAMESPACE"
echo "2. Test chatbot functionality"
echo "3. Verify database connectivity"
echo "4. Check pod logs for any errors"
