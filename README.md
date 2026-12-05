
# Self-Healing Kubernetes Platform

A hands-on Kubernetes resilience engineering project that demonstrates how Kubernetes detects failures, maintains desired application state, and recovers workloads through automated orchestration.

## Project Overview

This project uses a FastAPI application deployed on a local multi-node Kubernetes cluster using kind.

The objective is to intentionally introduce failures and observe how Kubernetes responds through Deployments, health probes, Services, Pod Disruption Budgets, scheduling policies, and network recovery experiments.

## Architecture

```mermaid
flowchart TB
    U[Client / curl]
    S[Kubernetes Service]
    D[Deployment - 3 Replicas]
    P1[Phoenix Pod 1]
    P2[Phoenix Pod 2]
    P3[Phoenix Pod 3]

    U --> S
    S --> P1
    S --> P2
    S --> P3
    D -. manages .-> P1
    D -. manages .-> P2
    D -. manages .-> P3
```

## Technology Stack

- Python 3.14
- FastAPI
- Docker
- Docker Compose
- Kubernetes
- kind
- kubectl
- WSL2
- Ubuntu 24.04

## Application Endpoints

| Endpoint | Purpose |
|---|---|
| `/` | Application information |
| `/healthz` | Liveness health check |
| `/readyz` | Readiness health check |
| `/startupz` | Startup health check |
| `/simulate/readiness` | Simulate readiness failure |
| `/simulate/liveness` | Simulate liveness failure |
| `/simulate/startup` | Simulate startup state |
| `/load` | Generate CPU load |
| `/memory-load` | Generate memory load |

## Kubernetes Features

1. Deployment with three replicas.
2. Automatic Pod replacement.
3. Startup, Liveness, and Readiness probes.
4. CPU and memory requests and limits.
5. ClusterIP Service and EndpointSlices.
6. Pod Disruption Budget with `minAvailable: 2`.
7. Pod anti-affinity preferences.
8. Topology spread constraints.
9. Metrics Server for resource monitoring.

## Chaos Engineering Experiments

| Experiment | Observed Result |
|---|---|
| Single Pod deletion | Kubernetes recreated the deleted Pod |
| Multiple Pod deletion | Deployment recovered the desired replica count |
| Worker node failure | Replacement Pods ran on a healthy worker |
| Worker node recovery | Node returned to Ready state |
| PDB testing | Voluntary eviction was constrained by availability requirements |
| Network failure | Injected packet-drop rule interrupted selected Pod communication |
| Network recovery | Removing the rule restored connectivity |

These experiments were conducted in a local kind environment. Results demonstrate behavior in this lab and are not production-cluster guarantees.

## Environment

- Operating System: Windows 11
- Linux Environment: WSL2 with Ubuntu 24.04
- Container Runtime: Docker Desktop
- Cluster: `phoenix-cluster`
- Kubernetes Version: `v1.37.0`
- Application Image: `phoenix-api:v3`

## Project Structure

```text
Phoenix/
├── main.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
├── README.md
├── k8s/
│   ├── cluster.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── phoenix-deployment-before-day5.yaml
│   ├── phoenix-deployment-day5.yaml
│   └── phoenix-pdb.yaml
└── evidence/
    └── week5/
        └── day7/
```

## Useful Commands

Check Kubernetes nodes:

```bash
kubectl get nodes -o wide
```

Check Pods:

```bash
kubectl get pods -o wide -l app=phoenix-api
```

Check Deployment:

```bash
kubectl get deployment phoenix-deployment
```

Check Service:

```bash
kubectl get service phoenix-service
```

Check Pod Disruption Budget:

```bash
kubectl get pdb phoenix-pdb
```

Check application logs:

```bash
kubectl logs deployment/phoenix-deployment
```

## Project Progress

The implementation covers five weeks of development and experimentation:

- Application development and containerization.
- Local Kubernetes cluster setup.
- Deployment and Service configuration.
- Health probes and resource management.
- Metrics monitoring.
- Pod and worker-node failure experiments.
- Pod Disruption Budget.
- Pod anti-affinity and topology spread.
- Network failure injection and recovery.

## Learning Objectives

- Understand Kubernetes architecture and orchestration.
- Learn desired-state reconciliation.
- Explore Pod lifecycle and health monitoring.
- Understand workload availability and scheduling.
- Practice controlled chaos engineering.
- Observe failure detection and recovery.

---

**Project:** Self-Healing Kubernetes Platform  
**Application:** FastAPI  
**Environment:** Local Kubernetes cluster using kind
