# TachyonPulse

A Python profiler tool built with Python 3.15's built-in sampling profiler (`profiling.sampling`).

## Project Structure

- `target_app/` - The sample application to be profiled.
- `profiler/` - The profiler tool source code (`profiler/attach.py`).
- `output/` - Generated profiling reports and collapsed stack trace files.
- `tests/` - Automated tests for the project.
- `requirements.txt` - Python packages required by the project (`fastapi`, `uvicorn`).

## Setup (Windows 11)

1. Activate the Python 3.15 virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies when needed:
   ```powershell
   pip install -r requirements.txt
   ```

## Usage (`profiler/attach.py`)

Attach the profiler to a running Python 3.15 process by its Process ID (`pid`) and save collapsed stack traces to `output/`:

```powershell
.\.venv\Scripts\python.exe profiler\attach.py <PID> -d 5
```

### Options

- `pid` - Process ID (PID) of the running Python 3.15 process (must be a positive integer).
- `-d`, `--duration` - Sampling duration in seconds (default: `5`).
- `--collapsed-out` - Output file path for collapsed stack traces (default: `output/collapsed_<pid>.txt`). Missing parent folders are created automatically.

> **Windows `.venv` tip:** Launching a script with `.\.venv\Scripts\python.exe` starts a launcher process and a child `python.exe` process. Attach to the child Python process PID (for example, by printing `os.getpid()` inside your app).

## Output Format

Each line in `output/collapsed_<pid>.txt` shows a thread ID, the call stack separated by `;`, and the sample count at the end:

```text
tid:7632;<string>:<module>:10;<string>:outer_work:7;<string>:inner_calc:5 696
```
