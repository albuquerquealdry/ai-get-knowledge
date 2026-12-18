import asyncio
import random
import time

from fastapi import FastAPI, HTTPException, Request
from prometheus_client import Counter, Gauge, Histogram, make_asgi_app

app = FastAPI(title="target-app")

# Tráfego e erros: counter com labels de baixa cardinalidade (rota, método, status).
REQUESTS = Counter(
    "http_requests_total",
    "Total de requests HTTP",
    ["method", "route", "status"],
)

# Latência: histogram. Os buckets definem a resolução do histogram_quantile().
LATENCY = Histogram(
    "http_request_duration_seconds",
    "Latência das requests HTTP em segundos",
    ["method", "route"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)

# Saturação: quantas requests estão sendo atendidas agora.
IN_PROGRESS = Gauge(
    "http_requests_in_progress",
    "Requests em andamento",
)

# Process metrics (CPU, memória, fds) já vêm do registry default do prometheus_client.
app.mount("/metrics", make_asgi_app())


@app.middleware("http")
async def instrument(request: Request, call_next):
    if request.url.path.startswith("/metrics"):
        return await call_next(request)

    IN_PROGRESS.inc()
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        # Usa o template da rota ("/items/{item_id}"), não a URL real, para não
        # criar uma série nova por valor de parâmetro.
        route = request.scope.get("route")
        route_label = route.path if route else "unmatched"
        LATENCY.labels(request.method, route_label).observe(time.perf_counter() - start)
        REQUESTS.labels(request.method, route_label, str(status)).inc()
        IN_PROGRESS.dec()


@app.get("/")
async def root():
    return {"status": "ok"}


@app.get("/items/{item_id}")
async def get_item(item_id: int):
    # Latência "normal": ~20ms com variação, e 1% de erro de base.
    await asyncio.sleep(random.gauss(0.02, 0.005))
    if random.random() < 0.01:
        raise HTTPException(status_code=500, detail="falha aleatória de base")
    return {"id": item_id}


@app.get("/compute")
async def compute():
    # Endpoint mais pesado: gasta um pouco de CPU de verdade.
    n = random.randint(20_000, 40_000)
    total = sum(i * i for i in range(n))
    await asyncio.sleep(random.gauss(0.05, 0.01))
    return {"n": n, "total": total}
