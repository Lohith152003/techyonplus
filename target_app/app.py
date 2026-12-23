"""Sample FastAPI target application for TachyonPulse profiling."""

import os

from fastapi import FastAPI
import uvicorn

app = FastAPI(title="TachyonPulse Target App")


def heavy_computation(iterations: int) -> int:
    """Run a simple CPU-bound loop so the profiler can sample active frames."""
    total = 0
    for i in range(iterations):
        total += (i * i) % 97
    return total


@app.get("/health")
def health_check():
    """Return app health status and the real Python process ID (PID)."""
    return {"status": "ok", "pid": os.getpid()}


@app.get("/cpu-spike")
def cpu_spike(rounds: int = 5, iterations: int = 200_000):
    """Trigger a short CPU spike to test sampling profiler capture."""
    if rounds <= 0 or iterations <= 0:
        return {"error": "rounds and iterations must be positive integers"}

    checksum = 0
    for _ in range(rounds):
        checksum += heavy_computation(iterations)

    return {
        "status": "completed",
        "pid": os.getpid(),
        "rounds": rounds,
        "checksum": checksum,
    }


if __name__ == "__main__":
    print(f"Starting TachyonPulse Target App (PID: {os.getpid()})...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
