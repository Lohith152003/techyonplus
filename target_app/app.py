"""Sample FastAPI target application for TachyonPulse profiling."""

import json
import os
import time

from fastapi import FastAPI
import uvicorn

app = FastAPI(title="TachyonPulse Target App")

# Deliberate in-memory store used by /memory-leak to simulate a growing leak.
_LEAKED_CHUNKS: list[bytes] = []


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


@app.get("/event-loop-block")
async def event_loop_block(delay_ms: int = 100, payload_items: int = 5000):
    """Simulate a synchronous block inside an async route (freezes event loop)."""
    if delay_ms < 0 or payload_items < 0:
        return {"error": "delay_ms and payload_items must be non-negative"}

    # Intentionally blocking calls inside async def for profiler detection testing.
    if delay_ms > 0:
        time.sleep(delay_ms / 1000)

    raw_json = json.dumps([{"id": i, "value": f"item-{i}"} for i in range(payload_items)])
    parsed = json.loads(raw_json)

    return {
        "status": "blocked",
        "pid": os.getpid(),
        "delay_ms": delay_ms,
        "parsed_items": len(parsed),
    }


@app.get("/memory-leak")
def memory_leak(size_kb: int = 512, reset: bool = False):
    """Append byte chunks to a global list to simulate a memory leak."""
    if reset:
        _LEAKED_CHUNKS.clear()
        return {"status": "cleared", "pid": os.getpid(), "chunks_held": 0, "total_kb": 0}

    if size_kb <= 0:
        return {"error": "size_kb must be a positive integer"}

    _LEAKED_CHUNKS.append(b"x" * (size_kb * 1024))
    total_kb = sum(len(chunk) for chunk in _LEAKED_CHUNKS) // 1024
    return {
        "status": "leaked",
        "pid": os.getpid(),
        "chunks_held": len(_LEAKED_CHUNKS),
        "total_kb": total_kb,
    }


if __name__ == "__main__":
    print(f"Starting TachyonPulse Target App (PID: {os.getpid()})...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
