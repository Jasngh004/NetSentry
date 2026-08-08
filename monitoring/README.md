# Monitoring

`prometheus.yml` scrapes the FastAPI app's `/metrics` endpoint (exposed automatically by
`prometheus-fastapi-instrumentator`) for request counts, latencies, and status codes.

To turn this into a resume-worthy Grafana dashboard:
1. Open Grafana at http://localhost:3000 (admin/admin)
2. Add a Prometheus data source pointing at `http://prometheus:9090`
3. Import a starter dashboard (Grafana dashboard ID 14282 works well for FastAPI/Prometheus)
4. Add a custom panel for `compliance_checks_total` style business metrics once you extend
   `app/tasks.py` to emit custom Prometheus counters (e.g. drift_detected_total, remediations_total)
   — that's a great "I went beyond the tutorial" talking point for interviews.
