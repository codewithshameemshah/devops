
Monitoring Setup (Prometheus + Grafana + Loki)
1. Overview
For monitoring a microservices application, I have implemented a standard CNCF-aligned monitoring stack using:
Prometheus → metrics collection & alerting
Grafana → dashboards & visualization
This stack is lightweight, cloud-native, and works perfectly for Kubernetes.

2. Why These Tools ?

Prometheus - Prometheus is the most widely used monitoring system in Kubernetes environments also Native support for scraping Kubernetes pods, services, and endpoints, Works automatically with Kubernetes service discovery

Grafana - Grafana integrates seamlessly with Prometheus:
Clean dashboarding UI,Ready-made Kubernetes dashboards, Supports alerts, annotations, and templating.

3. How Metrics and Logs Are Collected

Metrics Flow is as follows

Both services (frontend + backend) expose HTTP endpoints:
Backend → /metrics via Prometheus client
Frontend (nginx) → metrics exposed via nginx-exporter

Prometheus scrapes the metrics based on Kubernetes labels via: PodMonitor, ServiceMonitor or direct scraping based on annotations


C. Alerting Rules (3 critical alerts)

1. Pod Restart Frequency
alert: HighPodRestarts
expr: increase(kube_pod_container_status_restarts_total[10m]) > 3
for: 5m
labels:
  severity: warning
annotations:
  description: "Pod {{ $labels.pod }} restarted more than 3 times in 10 minutes"

2. High CPU/Memory Usage
alert: HighCPUUsage
expr: container_cpu_usage_seconds_total > 0.8
for: 2m
labels:
  severity: critical
annotations:
  description: "High CPU usage detected on {{ $labels.container }}"

alert: HighMemoryUsage
expr: container_memory_usage_bytes > 0.8 * container_spec_memory_limit_bytes
for: 3m
labels:
  severity: critical
annotations:
  description: "High memory usage detected"

3. Service Availability / Uptime
alert: ServiceDown
expr: up{job="backend"} == 0
for: 1m
labels:
  severity: critical
annotations:
  description: "Backend service is not responding"


**Setup Instructions**

# build docker
docker build -t backend:latest .\docker\backend
docker build -t frontend:latest .\docker\frontend

# loading images into kind so the cluster can run them
kind load docker-image backend:latest
kind load docker-image frontend:latest

# apply Kubernetes manifests
kubectl apply -f kubernetes/namespace.yaml
kubectl apply -f kubernetes/backend -n devops
kubectl apply -f kubernetes/frontend -n devops

# apply sample monitoring configs
kubectl apply -f kubernetes/monitoring -n devops
  

# Monitoring Setup

  helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
  helm repo add grafana https://grafana.github.io/helm-charts
  helm repo update

  # kube-prometheus-stack
  helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring 

  # Loki + Promtail (logs)
  helm upgrade --install loki grafana/loki-stack -n monitoring


# Architecture Decisions & Reasoning

Prometheus and Grafana are used because they provide a reliable, Kubernetes-native monitoring and visualization stack. Prometheus handles metrics collection and alerting, while Grafana offers clear dashboards. Alertmanager manages alert notifications, and Loki with Promtail provides lightweight, scalable log aggregation. Helm charts are used to deploy everything in a consistent, repeatable way.


# Accessing & Verify the Monitoring Setup

Prometheus UI
kubectl -n monitoring port-forward svc/prometheus-kube-prometheus-prometheus 9090:9090

Grafana UI
kubectl -n monitoring port-forward svc/grafana 3000:80

Alertmanager UI
kubectl -n monitoring port-forward svc/alertmanager-operated 9093:9093

# Check app metrics directly
kubectl -n devops port-forward svc/backend-service 5000:5000
curl http://localhost:5000/metrics



