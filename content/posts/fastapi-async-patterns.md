---
title: "Async FastAPI in Production: Patterns That Actually Matter"
date: 2026-11-10
category: Python
summary: "When async helps, when it silently hurts, and the handful of patterns that keep FastAPI services fast under real load."
tags: [fastapi, asyncio, performance]
---

FastAPI makes async look effortless: add `async def` and you're done. In practice, the difference between a service that handles thousands of concurrent requests and one that stalls at fifty usually comes down to a few decisions.

## Know what blocks the event loop

An `async def` endpoint runs **on the event loop**. Any blocking call inside it, such as a synchronous DB driver, `requests.get()` or heavy CPU work, freezes *every* in-flight request on that worker.

```python
# Bad: blocks the loop for every concurrent request
@app.get("/report")
async def report():
    data = requests.get(UPSTREAM_URL).json()
    return summarize(data)
```

You have two correct options:

```python
# Option 1: a plain def endpoint (FastAPI runs it in a threadpool)
@app.get("/report")
def report():
    data = requests.get(UPSTREAM_URL).json()
    return summarize(data)


# Option 2: a truly async client
@app.get("/report")
async def report(client: httpx.AsyncClient = Depends(get_client)):
    resp = await client.get(UPSTREAM_URL)
    return summarize(resp.json())
```

The rule of thumb: **use `async def` only when everything inside it is awaitable.** Otherwise, plain `def` is the safer default.

## Reuse clients through the lifespan

Creating an HTTP client or connection pool per request throws away connection reuse. Create them once and share them:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http = httpx.AsyncClient(timeout=10)
    yield
    await app.state.http.aclose()

app = FastAPI(lifespan=lifespan)

def get_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http
```

The same applies to async SQLAlchemy engines and Redis pools.

## Fan out with `asyncio.gather`, but bound it

Concurrent I/O is where async pays off. Unbounded concurrency, though, will exhaust connection pools or trip upstream rate limits. A semaphore keeps it in check:

```python
sem = asyncio.Semaphore(10)

async def fetch(client, url):
    async with sem:
        r = await client.get(url)
        r.raise_for_status()
        return r.json()

results = await asyncio.gather(*(fetch(client, u) for u in urls))
```

## Push slow work off the request path

If a request triggers work that takes seconds, such as report generation or third-party syncs, don't make the client wait. `BackgroundTasks` is fine for small fire-and-forget jobs. For anything that needs retries, visibility or durability, use a real queue such as Celery or Kafka.

## Checklist

| Concern | Pattern |
| --- | --- |
| Sync library in endpoint | `def` endpoint or `run_in_threadpool` |
| Shared clients and pools | Create in `lifespan`, inject via `Depends` |
| Parallel I/O | `asyncio.gather` + `Semaphore` |
| Slow or retryable work | Task queue, not the request cycle |
| Timeouts | Always set them on outbound calls |

Async is a tool for **I/O concurrency**, not a speed switch. Treat the event loop as a shared resource, and FastAPI will scale a long way on modest hardware.
