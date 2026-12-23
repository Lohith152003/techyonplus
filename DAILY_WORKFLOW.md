# TachyonPulse — Project Analysis & Daily Workflow

Based on **Project 2: "TachyonPulse" — Zero-Overhead Production Async & Thread Profiler** (Infotact Solutions, Frontier Python Engineering Vol. IV).

---

## 1. Progress Analysis (Where We Are Now)

### Completed So Far
- **Project skeleton & Python 3.15 environment** (`target_app/`, `profiler/`, `output/`, `tests/`, `.venv/` with Python 3.15.2, `requirements.txt`, `README.md`).
- **Initial CLI PID Attachment Engine** (`profiler/attach.py`, commit `45fcb78`):
  - Wraps `python -m profiling.sampling attach --collapsed -d <seconds> -o <file> <pid>`.
  - Creates `output/` automatically and handles invalid PIDs, duration errors, and folder errors cleanly.
  - Verified live on Windows 11 (`output/collapsed_16772.txt`).

### What Is Still Missing (Compared to Project PDF)
| PDF Milestone | Status | Gap / Next Step |
|---|---|---|
| **Week 1:** PID Attachment Engine | In Progress | Add `--async-aware`, `-a` (all threads), `-r` (sampling rate), and automated unit tests in `tests/`. |
| **Week 1:** Target Workload Simulator | Not Started | Install `fastapi` & `uvicorn` in `.venv`; build `target_app/` with normal, CPU-spike, memory-leak, and blocking-loop endpoints. |
| **Week 2:** Async-Aware Walking & Blocker Detector | Not Started | Reconstruct `await` chains + OS thread dumps; build `sys.monitoring` blocker detector (>20ms threshold). |
| **Week 2:** Flamegraph UI (React + `d3-flame-graph`) | Not Started | Scaffold React dashboard to render static folded stack profiles from `output/`. |
| **Mid-Project Review:** Overhead & 50ms Blocker Audit | Not Started | Benchmark FastAPI throughput (<2% overhead) and catch a hidden 50ms `time.sleep()` inside `async def` without editing `target_app`. |
| **Week 3:** Differential Analysis & Live Streaming | Not Started | Diff two folded snapshots (before/after regression) and stream samples every 2s via WebSockets. |
| **Week 4:** Hung-Process Snapshots & Polish | Not Started | Auto-trigger one-shot dumps on health-check timeout; add search, blocker alerts, and HTML report export. |

---

## 2. Daily Routine (Every Day's Workflow)

Follow these 5 small steps each day so every session ends with working code on GitHub:

1. **Activate `.venv` & pull latest branch:**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   git pull origin intern-Lohith
   ```
2. **Pick 1 small task** from the Day-by-Day Plan below (keep changes focused on 1–2 files).
3. **Build & test locally** (run the command or `pytest` / `unittest` so you know it works).
4. **Review what changed before committing:**
   ```powershell
   git status
   git diff
   ```
5. **Commit & push to GitHub:**
   ```powershell
   git add <changed-files>
   git commit -m "Day <N>: <short summary of what works>"
   git -c http.sslBackend=openssl push origin intern-Lohith
   ```

---

## 3. Day-by-Day Task Plan

### Week 1 — Foundation, PID Engine & Target Workload Simulator
- [x] **Day 1:** Set up project folders, Python 3.15 `.venv`, `requirements.txt`, and `README.md`.
- [x] **Day 2:** Build `profiler/attach.py` using `python -m profiling.sampling attach --collapsed` and verify on a live PID.
- [ ] **Day 3 (Today's Coding Task):** Install `fastapi` and `uvicorn` into `.venv`, and create `target_app/app.py` with a `/health` endpoint and a `/cpu-spike` endpoint.
- [ ] **Day 4:** Add `/event-loop-block` (sync `time.sleep` / `json.loads` inside `async def`) and `/memory-leak` endpoints to `target_app/app.py`.
- [ ] **Day 5:** Upgrade `profiler/attach.py` with `--async-aware`, `--all-threads` (`-a`), and `--rate` (`-r`) flags (verified against `attach --help`), and profile `target_app`.
- [ ] **Day 6:** Add unit tests in `tests/test_attach.py` for CLI validation, folder creation, and error formatting.

### Week 2 — Async-Aware Parser, Blocker Detector & Static Flamegraph UI
- [ ] **Day 7:** Build `profiler/parser.py` to parse folded stack lines (`output/*.txt`) into structured JSON (top functions, total samples, thread/async breakdown).
- [ ] **Day 8:** Add a `sys.monitoring` / event-loop lag detector prototype (`profiler/blocker_detector.py`) that flags tasks blocking >20ms.
- [ ] **Day 9:** Build a simple FastAPI backend endpoint in `profiler/server.py` to serve parsed profile JSON from `output/`.
- [ ] **Day 10:** Scaffold the frontend (`dashboard/`) with React and integrate `d3-flame-graph` to render a static folded profile.
- [ ] **Day 11 (Mid-Project Review Prep):** Write a benchmark script comparing `target_app` throughput with vs. without `attach.py` (target: <2% overhead).
- [ ] **Day 12 (Mid-Project Review Check):** Add a hidden 50ms `time.sleep()` route in `target_app` and verify `profiler/` pinpoints it without modifying `target_app` code.

### Week 3 — Differential Compiler & Live WebSocket Streaming
- [ ] **Day 13:** Build `profiler/diff_compiler.py` to compare two folded stack files (Baseline vs. Current) and compute per-stack sample deltas.
- [ ] **Day 14:** Add unit tests in `tests/test_diff_compiler.py` covering regressions, improvements, and new functions.
- [ ] **Day 15:** Add a WebSocket endpoint in `profiler/server.py` that runs short sampling windows and pushes updates every 2 seconds.
- [ ] **Day 16:** Connect the React `d3-flame-graph` UI to the WebSocket feed for live 2-second updates and add a Before/After diff view.

### Week 4 — Hung-Process Snapshots, Alerts & Final Polish
- [ ] **Day 17:** Build `profiler/watchdog.py` to poll `/health` and auto-run `python -m profiling.sampling dump <pid>` when a timeout happens.
- [ ] **Day 18:** Add search filtering and "Event Loop Blocker" alerts in the dashboard UI.
- [ ] **Day 19:** Add one-click HTML report export (or `--flamegraph` / `--heatmap` export) and document full architecture in `README.md`.
- [ ] **Day 20 (Final Review):** Run full end-to-end tests, clean up code, record demo screenshots/outputs, and verify everything on GitHub.
