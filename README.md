# CTF Platform

A **free and open-source** Capture-the-Flag training platform that mirrors premium features of popular platforms (HackTheBox, TryHackMe) while staying lightweight and easy to self-host.

**TL:DR** - Simply clone this repo, run `setup.sh`, and you'll have a fully functional CTF training platform on a single Ubuntu machine. PS. you can cluster multiple machine if thats your vibe ;)

## Table of contents.

1. [Features](#Features)
2. [Prerequisites](#prerequisites)
3. [Quick Start (Automated Setup)](#quick-start-automated)
4. [Access the CTF platform](#access-the-ctf-platform)
5. [Manual Deployment Steps](#manual-deployment-steps)
6. [Linking to Other Docs](#linking-to-other-docs)

## Features

- **One-click setup** (via `setup.sh`)
- In-browser Kali VM with pre-installed tools
- Per-user isolated networks
- Easy scale with Kubernetes (auto-load-balancing)
- Easily import any Docker based CTF challenge
- Free learning material
- Fully open-source

## Prerequisites

- Ubuntu Server version 22.04
- Static IP for host machine ([Tutorial](https://techwiser.com/assign-static-ip-address/))

## Quick Start (Automated)

## Manual Deployment Steps

### Ensure you can run VMs

```
egrep -c '(vmx|svm)' /proc/cpuinfo
```

If it outputs a number other than `0` you can move to the next section. Otherwise follow relevant docs:
- Baremetal: [Enable Virtualisation](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/7/html/virtualization_deployment_and_administration_guide/sect-troubleshooting-enabling_intel_vt_x_and_amd_v_virtualization_hardware_extensions_in_bios)
- VirtualBox: [Enable Virtualisation](https://stackoverflow.com/questions/54251855/virtualbox-enable-nested-vtx-amd-v-greyed-out) **Support varies** (Not recommended on Intel CPU)
- Hyper-V: [Enable Virtualisation](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/enable-nested-virtualization)
- virt-manager: [Enable Virtualisation](https://docs.fedoraproject.org/en-US/quick-docs/using-nested-virtualization-in-kvm/)

### Install microk8s and Kata

microk8s install

```
# Install microk8s
sudo snap install microk8s --classic --channel=1.33

# Check that it is ready to use
microk8s status --wait-ready

# Add yourself to the microk8s group
sudo usermod -aG microk8s $USER && newgrp microk8s

# Enable core addons
microk8s enable dns ingress helm3
```

Install Kata Containers

```
git clone https://github.com/kata-containers/kata-containers.git
cd kata-containers/tools/packaging/kata-deploy
microk8s kubectl apply -f kata-rbac/base/kata-rbac.yaml
microk8s kubectl apply -k kata-deploy/overlays/microk8s
microk8s kubectl -n kube-system wait --timeout=10m --for=condition=Ready -l name=kata-deploy pod
```

Verify Kata 

```
microk8s kubectl get runtimeclass | grep "kata-clh"
```

You should see output. If not Kata has not been installed properly.

### Deploy the CTF platform

These commands should be run from the root of this projects directory.

```
# Namespace for challenges
microk8s kubectl create namespace challenge

# Deploy API
microk8s helm3 upgrade --install challenge-api ./infrastructure/flask-api-helm/api-chart

# Deploy Frontend
microk8s helm3 upgrade --install platform-frontend ./infrastructure/platform-chart
```

Please allow a couple minutes for all images to download and setup before moving to next section.

### Confirm platform deployment (Optional)

Check Helm Charts have deployed

```
microk8s helm3 list --all-namespaces
```

You should see `challenge-api` and `platform-frontend` with status `deployed`

Check all containers are running without issue.

```
microk8s kubectl get pods -n challenge -o wide --all-namespaces
```

You should see all status `Running`. If they are still deploying, give them time and try again. If they raise errors, I wish you luck...

## Access the CTF platform

To access the platform you need to have DNS records for `ctf.local`. It is recommended to setup DNS records on a local DNS machine, but if that is not possible follow the following steps:

If accessing platform from a Linux machine. Replace `<Platform IP>` with IP of CTF platform's host macine.

```
echo "<Platform IP>   ctf.local" | sudo tee -a /etc/hosts >/dev/null
```

If accessing the platform from a windows machine. Replace `<Platform IP>` with IP of CTF platform's host macine.

```
'<Platform IP>   ctf.local' | Add-Content -Path "$env:SystemRoot\System32\drivers\etc\hosts"
```

## Linking to Other Docs

- [More on the web-based Kali VM](kali-vnc-container/README.md)
- [How we use Kubernetes](infrastructure/README.md)
- [Custom Kubernetes management API](infrastructure/flask-api-helm/README.md)












