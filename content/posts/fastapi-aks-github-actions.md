---
title: "Shipping FastAPI to AKS with GitHub Actions"
date: 2026-11-28
category: Cloud & DevOps
summary: "A minimal, production-minded pipeline: build a slim image, push to Azure Container Registry and roll out to Azure Kubernetes Service with zero downtime."
tags: [azure, aks, kubernetes, docker, github-actions]
---

This is a lean but production-minded path from `git push` to a running FastAPI service on Azure Kubernetes Service (AKS).

## 1. A slim, cache-friendly image

```dockerfile
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
RUN useradd -r appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
```

Copying `requirements.txt` before the source means dependency layers are cached across most builds. Running as a non-root user is a cheap security win.

## 2. Kubernetes manifests that support safe rollouts

The pieces that matter most are **probes**, **resource requests** and a **rolling update strategy**:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 3
  strategy:
    rollingUpdate: { maxUnavailable: 0, maxSurge: 1 }
  selector:
    matchLabels: { app: api }
  template:
    metadata:
      labels: { app: api }
    spec:
      containers:
        - name: api
          image: myregistry.azurecr.io/api:latest
          ports: [{ containerPort: 8000 }]
          readinessProbe:
            httpGet: { path: /health, port: 8000 }
            periodSeconds: 5
          livenessProbe:
            httpGet: { path: /health, port: 8000 }
            initialDelaySeconds: 10
          resources:
            requests: { cpu: 100m, memory: 128Mi }
            limits: { memory: 512Mi }
```

`maxUnavailable: 0` combined with a readiness probe means traffic only shifts to pods that are actually ready.

## 3. The GitHub Actions workflow

Use **OIDC federated credentials** instead of long-lived secrets: the workflow exchanges a short-lived GitHub token for Azure access.

```yaml
name: deploy
on:
  push:
    branches: [main]

permissions:
  id-token: write
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: azure/login@v2
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}

      - name: Build and push
        run: |
          az acr login --name myregistry
          docker build -t myregistry.azurecr.io/api:${{ github.sha }} .
          docker push myregistry.azurecr.io/api:${{ github.sha }}

      - uses: azure/aks-set-context@v4
        with:
          resource-group: my-rg
          cluster-name: my-aks

      - name: Roll out
        run: |
          kubectl set image deployment/api api=myregistry.azurecr.io/api:${{ github.sha }}
          kubectl rollout status deployment/api --timeout=180s
```

Tagging images with the commit SHA makes every deployment traceable and rollback trivial:

```bash
kubectl rollout undo deployment/api
```

## 4. Small things that save incidents

- **Graceful shutdown:** Uvicorn handles `SIGTERM`. Add a short `preStop` sleep so the load balancer stops routing traffic before the pod exits.
- **Config via environment:** load settings from env vars and mount secrets from Azure Key Vault through the CSI driver rather than baking them into images.
- **Fail the pipeline on rollout failure:** `kubectl rollout status` exits non-zero if the new pods never become ready, which keeps a broken deploy from going unnoticed.

None of this is exotic. It's a small set of defaults that makes deployments boring, which is exactly what you want.
