#!/bin/bash
# Phase IV - Install Kubernetes Tools
# This script installs kubectl, Minikube, and Helm

set -e

echo "=== Installing Kubernetes Tools ==="

# Install kubectl
echo "Installing kubectl..."
curl -LO "https://dl.k8s.io/release/v1.29.0/bin/linux/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/kubectl
kubectl version --client

# Install Minikube
echo "Installing Minikube..."
curl -LO "https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64"
chmod +x minikube-linux-amd64
sudo mv minikube-linux-amd64 /usr/local/bin/minikube
minikube version

# Install Helm
echo "Installing Helm..."
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
helm version

echo ""
echo "=== All Tools Installed Successfully ==="
echo "Docker: $(docker --version)"
echo "Minikube: $(minikube version)"
echo "kubectl: $(kubectl version --client)"
echo "Helm: $(helm version)"
