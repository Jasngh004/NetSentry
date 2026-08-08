# NetSentry — Network Compliance-as-Code & Auto-Remediation Platform

A production-style platform that continuously audits network device configurations against a
"golden config" baseline, flags drift, and auto-remediates it — the same category of problem
you solved manually-turned-automated at Airtel (bandwidth-policy remediation, redundancy/drift
validation), rebuilt as a proper backend service with the DevOps toolchain your target roles expect.


## Architecture

```
                    ┌─────────────┐
   HTTP  ────────▶  │  FastAPI    │ ── /devices, /compliance/scan, /compliance/results, /metrics
                    │  (app/main) │
                    └──────┬──────┘
                           │ enqueues job
                           ▼
                    ┌─────────────┐        ┌──────────────┐
                    │   Celery    │──────▶ │ DeviceClient │  (Netmiko in prod / Mock in dev)
                    │   worker    │        └──────────────┘
                    └──────┬──────┘
                           │ writes results
                           ▼
                    ┌─────────────┐       ┌────────────┐
                    │  PostgreSQL │       │   Redis    │ (Celery broker)
                    └─────────────┘       └────────────┘

Observability: Prometheus scrapes /metrics, Grafana dashboards on top.
Deployment:    Docker images built in CI, pushed to a registry, deployed to AWS ECS Fargate via Terraform.
```

## Stack

- **API:** FastAPI + Pydantic
- **Async jobs:** Celery + Redis
- **Storage:** PostgreSQL (SQLAlchemy ORM)
- **Device automation:** Netmiko (real devices) with a swappable `MockDeviceClient` for local dev/demo —
  same abstraction pattern you'd use to test automation against a lab (Containerlab/GNS3) before
  touching production gear
- **Containerization:** Docker + docker-compose
- **CI/CD:** GitHub Actions (lint → test → build → push → deploy)
- **IaC:** Terraform (AWS ECS Fargate, RDS, ECR, ALB)
- **Observability:** Prometheus + Grafana

## Quick start (local, mocked devices — no real network gear needed)

```bash
cp .env.example .env
docker compose up --build


Without Docker, run just the API to poke around:
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```


## Running tests

```bash
pytest -v
```
