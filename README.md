# ESOF401 Final Assignment — From Code to Production
**Student:** Mohammed Ahmed (`20222022655`)  
**Course:** Software Deployment & Maintenance (2026–27)

## Quick Start
```bash
docker compose up --build -d
```

## Endpoints & Tools
- **API & Swagger Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health
- **Metrics:** http://localhost:8000/metrics
- **Prometheus:** http://localhost:9090
- **Grafana:** http://localhost:3000 (`admin` / `admin`) — Dashboard: *ESOF401 Notes API - 20222022655*
- **Jaeger UI (Bonus Tracing):** http://localhost:16686

## Generate Sample Traffic
```bash
for i in {1..10}; do curl -s http://localhost:8000/notes > /dev/null; done
curl -s -X POST http://localhost:8000/notes -H "Content-Type: application/json" -d '{"title":"Demo","content":"Traffic test"}'
curl -s -X DELETE http://localhost:8000/notes/999   # triggers 404 warning log
curl -s http://localhost:8000/slow                 # triggers slow trace in Jaeger
```
