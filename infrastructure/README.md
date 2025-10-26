# Infrastructure

We have decided to use Kubernetes for hosting this platform, as it opens up the possibility to cluster multiple hosts and, if done correctly, could simplify managing container orchestration. We are using a single Helm chart that creates a full deployment of everything you will need and pulls down Docker images as needed.

Kubernetes CRDs and operators are the best practices for spinning up challenge instances, but due to the learning curve and time constraints of this project, we have decided to use the Kubernetes API and some manual logic in the meantime.

The flask-api-helm directory is for anything related to our Kubernetes management API Docker image and is planned to be replaced with CRDs and an operator at a later time.

The platform-chart directory is where our Helm chart for the platform lives. There is a values.yaml file where you can customise some of the containers used in the chart.

**TL:DR** - We use `microk8s` and `Kata Containers` to provide a secure scalable platform.

## Table of contents

- [Why microk8s](#why-microk8s)
- [How we use Kata](#how-we-use-kata)
- [Future plans](#future-plans)

## Why microk8s

Kubernetes is hard. microk8s makes it easy configure and replicate.

## How we use Kata

As this platform is hosting vulnerable and untrusted Docker containers we need a way to ensure security. Docker containers bring security risks as they share the same Kernel as the host operating system, VMs solve this but add resource overhead and don't scale easily.

Kata Containers solve both these two challenges by using microVMs, to wrap containers, in a Kubernetes deployment. This way we get the scalability and reliability of Kubernetes, while getting the isolation VMs provide.

Kata Containers supports many VM hypevisors such as QEMU, FireCracker (runs AWS Lambda) and many more. Kata configures everything and we simply define a runtimeclass in our kubernetes deployments.

We have chosen to [CloudHypervisor](https://www.cloudhypervisor.org/) as our hypervisor. It is written in Rust and is cross-platform.

For more information on Kata Containers check: [Hypervisors](https://github.com/kata-containers/kata-containers/blob/main/docs/hypervisors.md)

## Future plans

- Network interface level networking between VMs
- Ability to host in cloud K8s wrappers
