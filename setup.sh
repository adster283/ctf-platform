#!/usr/bin/env bash

# This script deploys the CTF platform on a fresh install of Ubuntu Server.
# It requires CPU virtualisation to be enabled.
# It includes basic checks to ensure each step completes.

set -euo pipefail

SCRIPT_PATH="$(realpath "$0")"
PROJECT_DIR="$(dirname "$SCRIPT_PATH")"

# ---First we check that CPU has virtualisation enabled---
echo "[*] Checking CPU virtualisation is enabled..."
if [[ $(egrep -c '(vmx|svm)' /proc/cpuinfo) -gt 0 ]]; then
    echo "- CPU supports virtualisation!"
else
    echo "- Virtualisation is not enabled..."
    exit 1
fi

# If we re-entered after group change, skip sudo sections
if [[ "${1:-}" != "continue" ]]; then
    echo "[*] Installing microk8s..."
    sudo snap install microk8s --classic --channel=1.33

    # ---Ensure user is in microk8s group---
    if ! id -nG "$USER" | grep -qw microk8s; then
        echo "[*] Adding $USER to microk8s group..."
        sudo usermod -aG microk8s "$USER"
        mkdir -p ~/.kube
        sudo chown -R "$USER" ~/.kube
        echo "[*] Restarting script in a new shell to apply group changes..."
        exec su -l "$USER" -c "cd '$PROJECT_DIR' && bash '$SCRIPT_PATH' continue"
    fi
	echo "- $USER already in microk8s group"
else
    echo "[*] Continuing after group change..."
fi

# Check that it is ready to use
microk8s status --wait-ready
echo "- microk8s is installed and ready."

# ---Enable core addons---
echo "[*] Enabling microk8s addons..."
microk8s enable dns
microk8s enable ingress
microk8s enable helm3
echo "- Addons enabled."

# ---Install Kata Containers---
echo "[*] Installing Kata Containers..."
cd "$PROJECT_DIR"
git clone https://github.com/kata-containers/kata-containers.git
cd kata-containers/tools/packaging/kata-deploy
microk8s kubectl apply -f kata-rbac/base/kata-rbac.yaml
microk8s kubectl apply -k kata-deploy/overlays/microk8s
microk8s kubectl -n kube-system wait --timeout=10m --for=condition=Ready -l name=kata-deploy pod
echo "- Kata Containers has been installed."

# Go back to project directory
cd "$PROJECT_DIR"

# We sleep for 30 seconds to let kata deploy
echo "- Sleeping for 30 seconds..."
sleep 30

# Check Kata Containers enabled the correct runtime
if microk8s kubectl get runtimeclass | grep -q "kata-clh"; then
    echo "- Kata runtimes are enabled."
else
    echo "- Kata runtimes have not been enabled..."
    exit 1
fi

# ---Deploy the platform to Kubernetes cluster---
echo "[*] Deploying the platform..."

# Namespace for challenges
microk8s kubectl create namespace challenge || echo "Namespace already exists."

# Deploy API
microk8s helm3 upgrade --install challenge-api "$PROJECT_DIR/infrastructure/flask-api-helm/api-chart"

# Deploy Frontend
microk8s helm3 upgrade --install platform-frontend "$PROJECT_DIR/infrastructure/platform-chart"

# Check that both charts have been deployed
if microk8s helm3 list --all-namespaces | grep -q "challenge-api"; then
    echo "- Challenge API has been deployed."
else
    echo "- Challenge API not found after deploy."
    exit 1
fi

if microk8s helm3 list --all-namespaces | grep -q "platform-frontend"; then
    echo "- Web frontend has been deployed."
else
    echo "- Web frontend not found after deploy."
    exit 1
fi

echo "[*] Deployment completed successfully."

IP=$(hostname -I | awk '{print $1}')
echo "[*] Ensure you have DNS pointing ctf.local at $IP"
exit 0
