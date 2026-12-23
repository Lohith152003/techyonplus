"""Attach Python 3.15's sampling profiler to a running process."""

import argparse
from pathlib import Path
import subprocess
import sys


def parse_args():
    """Read command-line options from the user."""
    parser = argparse.ArgumentParser(
        description="Attach Python 3.15's sampling profiler to a running PID."
    )
    parser.add_argument(
        "pid",
        type=int,
        help="Process ID (PID) of the running Python process.",
    )
    parser.add_argument(
        "-d",
        "--duration",
        type=int,
        default=5,
        help="Sampling duration in seconds (default: 5).",
    )
    parser.add_argument(
        "--collapsed-out",
        default=None,
        help="Output file for collapsed stack traces (default: output/collapsed_<pid>.txt).",
    )
    parser.add_argument(
        "-r",
        "--rate",
        "--sampling-rate",
        dest="rate",
        default=None,
        help="Sampling rate passed to profiling.sampling, e.g. 1khz, 5khz, 1000 (default: 1khz).",
    )
    parser.add_argument(
        "-a",
        "--all-threads",
        action="store_true",
        help="Sample all threads instead of only the main thread.",
    )
    parser.add_argument(
        "--async-aware",
        action="store_true",
        help="Use async-aware task stack reconstruction (cannot be combined with -a).",
    )
    return parser.parse_args()


def format_profiler_error(raw_output, pid):
    """Turn raw profiler stderr/stdout into a short, readable error message."""
    text = (raw_output or "").strip()
    lower = text.lower()

    # Check for common PID or Windows permission problems first.
    if "does not exist" in lower or "no such process" in lower or "cannot find" in lower:
        return f"Process with PID {pid} was not found. Check that the app is running."
    if "permission" in lower or "access is denied" in lower or "privilege" in lower:
        return (
            f"Permission denied attaching to PID {pid}. "
            "Try running both the app and profiler as the same user (or Administrator)."
        )

    # Otherwise return only the last non-empty line so we avoid a long traceback.
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[-1] if lines else "Profiler command failed with an unknown error."


def run_profiler(command, pid):
    """Run one profiling.sampling command and handle errors cleanly."""
    try:
        result = subprocess.run(command, capture_output=True, text=True)
    except OSError as err:
        print(f"Error: Could not start Python profiler: {err}", file=sys.stderr)
        return False

    if result.returncode != 0:
        detail = result.stderr or result.stdout
        print(f"Error: {format_profiler_error(detail, pid)}", file=sys.stderr)
        return False

    if result.stdout.strip():
        print(result.stdout.strip())
    return True


def main():
    args = parse_args()

    # Validate PID and duration before running the profiler.
    if args.pid <= 0:
        print("Error: PID must be a positive whole number.", file=sys.stderr)
        return 1
    if args.duration <= 0:
        print("Error: Duration must be a positive whole number of seconds.", file=sys.stderr)
        return 1
    if args.async_aware and args.all_threads:
        print(
            "Error: --async-aware cannot be combined with --all-threads (-a). Pick one mode.",
            file=sys.stderr,
        )
        return 1

    # Pick the collapsed output file path and make sure its folder exists.
    collapsed_path = (
        Path(args.collapsed_out)
        if args.collapsed_out
        else Path("output") / f"collapsed_{args.pid}.txt"
    )
    try:
        collapsed_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as err:
        print(
            f"Error: Could not create output folder '{collapsed_path.parent}': {err}",
            file=sys.stderr,
        )
        return 1

    # Run the profiler once in collapsed mode and save stack counts to a file.
    collapsed_cmd = [
        sys.executable,
        "-m",
        "profiling.sampling",
        "attach",
        "--collapsed",
        "-d",
        str(args.duration),
        "-o",
        str(collapsed_path),
    ]
    if args.rate:
        collapsed_cmd.extend(["-r", args.rate])
    if args.all_threads:
        collapsed_cmd.append("-a")
    if args.async_aware:
        collapsed_cmd.append("--async-aware")
    collapsed_cmd.append(str(args.pid))
    print(f"Profiling PID {args.pid} for {args.duration}s (collapsed)...")
    if not run_profiler(collapsed_cmd, args.pid):
        return 1

    print(f"Done! Collapsed stack traces saved to: {collapsed_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
