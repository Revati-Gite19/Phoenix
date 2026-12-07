# PHOENIX — Self-Healing Kubernetes Platform

A hands-on Kubernetes resilience engineering project that demonstrates how Kubernetes detects application failures, maintains the desired state of workloads, and automatically recovers unhealthy containers and Pods.

PHOENIX combines a FastAPI application, a multi-node local Kubernetes cluster, controlled failure simulations, resource monitoring, and Prometheus-Grafana observability.

## Project Overview

The objective of this project is to understand and demonstrate Kubernetes self-healing capabilities through practical experiments.

A FastAPI application is containerized using Docker and deployed on a multi-node Kubernetes cluster created using kind.

Failures are deliberately introduced to observe how Kubernetes responds through:

- Deployment and ReplicaSet reconciliation
- Startup, Liveness, and Readiness probes
- Automatic Pod replacement
- Container restart mechanisms
- Kubernetes Services and EndpointSlices
- Pod Disruption Budgets
- Pod scheduling and topology distribution
- CPU and memory resource management
- Prometheus metrics and Grafana dashboards
- Custom Prometheus alert rules

The project is developed and tested in a local environment using Windows 11, WSL2, Ubuntu, Docker Desktop, and kind.

## Architecture

### Application and Kubernetes Architecture

```mermaid
flowchart TB
    U["Client / HTTP Requests"]
    S["Kubernetes Service<br/>phoenix-service"]
    D["Deployment<br/>phoenix-deployment"]
    R["ReplicaSet"]

    P1["Phoenix Pod 1<br/>FastAPI :8000"]
    P2["Phoenix Pod 2<br/>FastAPI :8000"]
    P3["Phoenix Pod 3<br/>FastAPI :8000"]

    U --> S
    S --> P1
    S --> P2
    S --> P3

    D --> R
    R --> P1
    R --> P2
    R --> P3

    P1 -. "Health probes" .-> H["Kubernetes Kubelet"]
    P2 -. "Health probes" .-> H
    P3 -. "Health probes" .-> H
```

### Monitoring and Observability Architecture

```mermaid
flowchart TB
    A["Phoenix FastAPI Application"]
    M["/metrics Endpoint"]
    SM["ServiceMonitor"]
    P["Prometheus"]
    G["Grafana Dashboards"]
    AR["Prometheus Alert Rules"]
    AM["Alertmanager"]

    A --> M
    M --> SM
    SM --> P
    P --> G
    P --> AR
    AR --> AM
```

Prometheus collects application and Kubernetes metrics. Grafana visualizes the collected data, while custom Prometheus rules evaluate application availability, container restarts, and HTTP error rates.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.14 |
| Backend Framework | FastAPI |
| Containerization | Docker |
| Local Container Workflow | Docker Compose |
| Orchestration | Kubernetes |
| Local Kubernetes Cluster | kind |
| Kubernetes CLI | kubectl |
| Monitoring | Prometheus |
| Visualization | Grafana |
| Alerting | Prometheus Alertmanager |
| Kubernetes Monitoring Stack | kube-prometheus-stack |
| Resource Metrics | Metrics Server |
| Environment | Windows 11, WSL2, Ubuntu 24.04 |

## Application Features

The backend is implemented using FastAPI and exposes endpoints for health monitoring, failure simulation, resource load generation, and Prometheus metrics.

### Application Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Application information |
| `/healthz` | GET | Liveness health check |
| `/readyz` | GET | Readiness health check |
| `/startupz` | GET | Startup health check |
| `/metrics` | GET | Exposes Prometheus metrics |
| `/simulate/readiness` | POST | Simulates readiness failure or recovery |
| `/simulate/liveness` | POST | Simulates liveness failure or recovery |
| `/simulate/startup` | POST | Changes simulated startup state |
| `/simulate/http-error` | GET | Generates a controlled HTTP 500 response |
| `/load` | GET | Generates controlled CPU load |
| `/memory-load` | GET | Generates controlled memory load |

### Prometheus Application Metrics

The application exposes custom metrics:

- `phoenix_http_requests_total` — Total HTTP requests, categorized by method, endpoint, and status code.
- `phoenix_http_request_duration_seconds` — HTTP request processing duration.
- `phoenix_app_info` — Application version information.

Prometheus scraping requests to `/metrics` are excluded from the application HTTP request counters.

## Kubernetes Implementation

### Deployment

The application runs through a Kubernetes Deployment named `phoenix-deployment`.

- Desired replicas: 3
- Container image: `phoenix-api:v5`
- Container port: 8000
- Update strategy: RollingUpdate
- Image pull policy: IfNotPresent

The Deployment manages ReplicaSets, which maintain the desired number of application Pods.

### Health Probes

Three Kubernetes health probes are configured:

| Probe | Endpoint | Purpose |
|---|---|---|
| Startup | `/startupz` | Determines whether the application has completed startup |
| Liveness | `/healthz` | Detects an unhealthy application and triggers container restart |
| Readiness | `/readyz` | Determines whether a Pod should receive Service traffic |

### Resource Management

| Resource | Request | Limit |
|---|---:|---:|
| CPU | 50m | 500m |
| Memory | 64Mi | 256Mi |

Resource requests help Kubernetes schedule Pods, while limits constrain their resource consumption.

### Scheduling and Availability

The project uses:

- Pod anti-affinity preferences to encourage Pods to run on different nodes.
- Topology spread constraints to distribute Pods across nodes.
- Pod Disruption Budget with `minAvailable: 2`.
- ClusterIP Service for stable internal application access.
- EndpointSlices to track Service backends.

## Monitoring and Observability

The monitoring stack is deployed using Helm and kube-prometheus-stack.

### Components

| Component | Responsibility |
|---|---|
| Prometheus | Collects and stores time-series metrics |
| Grafana | Displays dashboards and visualizations |
| Alertmanager | Handles alerts generated by Prometheus |
| Node Exporter | Collects node-level metrics |
| kube-state-metrics | Exposes Kubernetes object-state metrics |
| Metrics Server | Provides resource usage metrics to Kubernetes |

### Phoenix Monitoring

A Kubernetes ServiceMonitor named `phoenix-servicemonitor` discovers the Phoenix Service and scrapes its `/metrics` endpoint every 30 seconds.

The custom Grafana dashboard includes panels for:

- Phoenix Ready Pods
- Phoenix Pod Ready Status
- Phoenix Pod CPU Usage
- Phoenix Pod Memory Usage
- Kubernetes Pods by Namespace
- HTTP Requests Per Second
- HTTP Requests by Status Code
- Average HTTP Request Latency
- HTTP Request P95 Latency
- Phoenix Application Version
- Phoenix Pod Restart Count

### Custom Prometheus Alert Rules

Three application-specific alert rules are configured:

| Alert | Condition | Severity |
|---|---|---|
| `PhoenixPodUnavailable` | Available replicas below 3 for 2 minutes | Warning |
| `PhoenixPodRestartDetected` | Container restart detected within the last 5 minutes | Warning |
| `PhoenixHighHTTPErrorRate` | HTTP 5xx error rate exceeds 5% for 2 minutes | Critical |

These rules are registered as a Kubernetes PrometheusRule resource.

## Self-Healing and Resilience Experiments

Controlled experiments were performed to observe Kubernetes workload recovery.

| Experiment | Observation |
|---|---|
| Pod deletion | ReplicaSet automatically created a replacement Pod |
| Readiness failure | Pod became NotReady and was removed from Service endpoints |
| Readiness recovery | Pod became Ready and returned to Service endpoints |
| Liveness failure | Kubelet restarted the unhealthy container |
| Container recovery | Container recovered while retaining the same Pod identity |
| CPU load testing | CPU usage increased during controlled load generation |
| Memory load testing | Memory usage increased during allocation and returned towards baseline after release |
| Monitoring verification | Prometheus continued scraping three Phoenix application targets |
| Restart metric verification | Prometheus exposed the container restart count |

Experiments were conducted in a local kind environment. Results demonstrate observed behavior in this lab and should not be interpreted as production-cluster guarantees.

## Environment

| Component | Configuration |
|---|---|
| Operating System | Windows 11 |
| Linux Environment | WSL2 |
| Linux Distribution | Ubuntu 24.04 LTS |
| Container Runtime | Docker Desktop |
| Kubernetes Distribution | kind |
| Cluster Name | `phoenix-cluster` |
| Kubernetes Version | `v1.37.0` |
| Application Image | `phoenix-api:v5` |
| Application Replicas | 3 |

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
│
├── k8s/
│   ├── cluster.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── phoenix-pdb.yaml
│   ├── phoenix-deployment-before-day5.yaml
│   └── phoenix-deployment-day5.yaml
│
├── monitoring/
│   ├── values.yaml
│   ├── phoenix-servicemonitor.yaml
│   └── phoenix-alert-rules.yaml
│
└── evidence/
    ├── week4/
    │   ├── day2/
    │   ├── day3/
    │   ├── day4/
    │   ├── day5/
    │   └── day6/
    │
    ├── week5/
    │   └── day7/
    │
    ├── week6/
    │   └── monitoring and alert configuration evidence
    │
    └── week7/
        ├── day1/
        ├── day2/
        ├── day3/
        ├── day4/
        └── day5/
```

The `evidence/` directory contains captured Kubernetes resource states, Pod status, events, EndpointSlices, monitoring configurations, resource usage, and Prometheus verification outputs.

## Useful Kubernetes Commands

Check cluster nodes:

```bash
kubectl get nodes -o wide
```

Check application Pods:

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

Check EndpointSlices:

```bash
kubectl get endpointslices
```

Check application logs:

```bash
kubectl logs deployment/phoenix-deployment
```

Check resource usage:

```bash
kubectl top pods
kubectl top nodes
```

Check monitoring resources:

```bash
kubectl get pods -n monitoring
kubectl get servicemonitor -A
kubectl get prometheusrule -A
```

## Accessing Monitoring Dashboards

Prometheus:

```bash
kubectl port-forward -n monitoring \
  svc/phoenix-monitoring-kube-pr-prometheus 9090:9090
```

Open `http://localhost:9090`.

Grafana:

```bash
kubectl port-forward -n monitoring \
  svc/phoenix-monitoring-grafana 3000:80
```

Open `http://localhost:3000`.

Grafana credentials depend on the Helm installation configuration.

## Project Progress

The project has progressed through application development, Kubernetes deployment, resilience experiments, and monitoring implementation.

- Application development and Docker containerization.
- Multi-node kind cluster setup.
- Deployment and Service configuration.
- Health probes and resource management.
- Pod Disruption Budget and scheduling policies.
- Kubernetes failure and recovery experiments.
- Metrics Server integration.
- Prometheus and Grafana deployment.
- Custom application metrics and dashboards.
- Prometheus alert rule configuration.
- End-to-end self-healing verification.
- Evidence collection and GitHub documentation.

## Learning Objectives

Through this project, the following concepts are explored practically:

- Kubernetes desired-state reconciliation.
- Deployment and ReplicaSet behavior.
- Pod lifecycle and container restart mechanisms.
- Startup, liveness, and readiness probes.
- Service discovery and EndpointSlices.
- Workload availability and Pod Disruption Budgets.
- Scheduling policies and topology spread.
- CPU and memory resource management.
- Prometheus metrics collection.
- Grafana monitoring and visualization.
- Alert rule configuration.
- Controlled failure injection and resilience testing.

---

**Project:** PHOENIX — Self-Healing Kubernetes Platform
**Backend:** FastAPI
**Orchestration:** Kubernetes using kind
**Monitoring:** Prometheus and Grafana
**Repository:** [GitHub - Phoenix](https://github.com/Revati-Gite19/Phoenix)
