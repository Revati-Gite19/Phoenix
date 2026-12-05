
from fastapi import FastAPI, HTTPException, Query
import time

app = FastAPI(
    title="Self-Healing Kubernetes Platform",
    description="Backend for Kubernetes resilience experiments",
    version="1.0.0"
)

# Initial application state
app.state.is_alive = True
app.state.is_ready = True
app.state.is_started = True

# Simulate application startup duration
app.state.start_time = time.monotonic()
app.state.startup_delay = 25



# Homepage
@app.get("/")
def home():
    return {
        "application": "Self-Healing Kubernetes Platform",
        "status": "running"
    }


# Liveness probe
@app.get("/healthz")
def liveness_check():

    if not app.state.is_alive:
        raise HTTPException(
            status_code=503,
            detail="Application is unhealthy"
        )

    return {
        "status": "alive",
        "check": "liveness"
    }


# Readiness probe
@app.get("/readyz")
def readiness_check():

    if not app.state.is_ready:
        raise HTTPException(
            status_code=503,
            detail="Application is not ready"
        )

    return {
        "status": "ready",
        "check": "readiness"
    }


# Startup probe
@app.get("/startupz")
def startup_check():

    elapsed = time.monotonic() - app.state.start_time

    if not app.state.is_started or elapsed < app.state.startup_delay:
        raise HTTPException(
            status_code=503,
            detail="Application is still starting"
        )

    return {
        "status": "started",
        "check": "startup",
        "startup_time": round(elapsed, 2)
    }
# Simulate readiness failure
@app.post("/simulate/readiness")
def simulate_readiness(ready: bool):

    app.state.is_ready = ready

    return {
        "is_ready": app.state.is_ready
    }


# Simulate liveness failure
@app.post("/simulate/liveness")
def simulate_liveness(alive: bool):

    app.state.is_alive = alive

    return {
        "is_alive": app.state.is_alive
    }


# Simulate startup state
@app.post("/simulate/startup")
def simulate_startup(started: bool):

    app.state.is_started = started

    return {
        "is_started": app.state.is_started
    }


# Generate CPU load
@app.get("/load")
def generate_load(seconds: int = 2):

    seconds = max(1, min(seconds, 10))
    start_time = time.time()

    while time.time() - start_time < seconds:
        sum(i * i for i in range(10000))

    return {
        "message": "CPU load generated successfully",
        "duration_seconds": seconds
    }
# Generate controlled memory load
@app.get("/memory-load")
def generate_memory_load(
    mb: int = Query(default=32, ge=1, le=160),
    seconds: int = Query(default=10, ge=1, le=30)
):
    blocks = []

    # Allocate memory in 1 MiB blocks
    for _ in range(mb):
        block = bytearray(1024 * 1024)

        # Touch each memory page so allocation becomes resident
        for offset in range(0, len(block), 4096):
            block[offset] = 1

        blocks.append(block)

    # Keep allocated memory alive during the experiment
    time.sleep(seconds)

    return {
        "message": "Memory load generated successfully",
        "allocated_mb": mb,
        "duration_seconds": seconds
    }
