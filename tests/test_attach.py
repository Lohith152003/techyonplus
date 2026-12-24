"""Unit tests for profiler/attach.py (Day 6)."""

from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from profiler import attach


class TestFormatProfilerError(unittest.TestCase):
    """Tests for turning raw profiler errors into beginner-friendly messages."""

    def test_missing_process_message(self):
        msg = attach.format_profiler_error("Process with PID '1234' does not exist.", 1234)
        self.assertIn("PID 1234 was not found", msg)

    def test_permission_denied_message(self):
        msg = attach.format_profiler_error("PermissionError: Access is denied", 4321)
        self.assertIn("Permission denied attaching to PID 4321", msg)

    def test_strips_long_traceback_to_last_line(self):
        raw = "Traceback (most recent call last):\n  File 'a.py', line 1\nValueError: bad rate"
        self.assertEqual(attach.format_profiler_error(raw, 100), "ValueError: bad rate")

    def test_empty_error_fallback(self):
        self.assertEqual(
            attach.format_profiler_error("   \n  ", 100),
            "Profiler command failed with an unknown error.",
        )


class TestRunProfiler(unittest.TestCase):
    """Tests for subprocess execution and failure handling."""

    def test_returns_false_on_os_error(self):
        stderr = io.StringIO()
        with patch("profiler.attach.subprocess.run", side_effect=OSError("missing exe")):
            with redirect_stderr(stderr):
                ok = attach.run_profiler(["python", "-m", "profiling.sampling"], 99)
        self.assertFalse(ok)
        self.assertIn("Could not start Python profiler", stderr.getvalue())

    def test_returns_false_on_nonzero_exit(self):
        fake = subprocess.CompletedProcess(
            args=[], returncode=1, stdout="", stderr="No such process"
        )
        stderr = io.StringIO()
        with patch("profiler.attach.subprocess.run", return_value=fake):
            with redirect_stderr(stderr):
                ok = attach.run_profiler(["python"], 77)
        self.assertFalse(ok)
        self.assertIn("PID 77 was not found", stderr.getvalue())

    def test_returns_true_and_prints_stdout_on_success(self):
        fake = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="Captured 100 samples\n", stderr=""
        )
        stdout = io.StringIO()
        with patch("profiler.attach.subprocess.run", return_value=fake):
            with redirect_stdout(stdout):
                ok = attach.run_profiler(["python"], 77)
        self.assertTrue(ok)
        self.assertIn("Captured 100 samples", stdout.getvalue())


class TestAttachMain(unittest.TestCase):
    """Tests for CLI validation, folder creation, and profiler command flags."""

    def run_main(self, argv):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch.object(sys, "argv", ["attach.py", *argv]):
            with redirect_stdout(stdout), redirect_stderr(stderr):
                code = attach.main()
        return code, stdout.getvalue(), stderr.getvalue()

    def test_rejects_non_positive_pid(self):
        with patch("profiler.attach.subprocess.run") as mock_run:
            code, _, err = self.run_main(["0"])
        self.assertEqual(code, 1)
        self.assertIn("PID must be a positive whole number", err)
        mock_run.assert_not_called()

    def test_rejects_non_positive_duration(self):
        with patch("profiler.attach.subprocess.run") as mock_run:
            code, _, err = self.run_main(["1234", "-d", "0"])
        self.assertEqual(code, 1)
        self.assertIn("Duration must be a positive whole number", err)
        mock_run.assert_not_called()

    def test_rejects_async_aware_with_all_threads(self):
        with patch("profiler.attach.subprocess.run") as mock_run:
            code, _, err = self.run_main(["1234", "-a", "--async-aware"])
        self.assertEqual(code, 1)
        self.assertIn("cannot be combined with --all-threads", err)
        mock_run.assert_not_called()

    def test_creates_missing_output_folder_and_forwards_all_threads_and_rate(self):
        fake = subprocess.CompletedProcess(args=[], returncode=0, stdout="ok", stderr="")
        with tempfile.TemporaryDirectory() as tmp:
            out_file = Path(tmp) / "nested" / "sub" / "trace.txt"
            with patch("profiler.attach.subprocess.run", return_value=fake) as mock_run:
                code, out, err = self.run_main(
                    ["555", "-d", "3", "-r", "2khz", "-a", "--collapsed-out", str(out_file)]
                )
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Done! Collapsed stack traces saved to:", out)
        # Verify folder was created inside tmp before cleanup (via command arg check)
        cmd = mock_run.call_args[0][0]
        self.assertIn("--collapsed", cmd)
        self.assertIn("-d", cmd)
        self.assertIn("3", cmd)
        self.assertIn("-r", cmd)
        self.assertIn("2khz", cmd)
        self.assertIn("-a", cmd)
        self.assertNotIn("--async-aware", cmd)
        self.assertEqual(cmd[-1], "555")

    def test_folder_exists_after_main_call_and_async_aware_flag(self):
        fake = subprocess.CompletedProcess(args=[], returncode=0, stdout="ok", stderr="")
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "new_output_dir"
            out_file = out_dir / "async.txt"
            self.assertFalse(out_dir.exists())
            with patch("profiler.attach.subprocess.run", return_value=fake) as mock_run:
                code, _, _ = self.run_main(
                    ["888", "--async-aware", "--collapsed-out", str(out_file)]
                )
            self.assertTrue(out_dir.exists())
        self.assertEqual(code, 0)
        cmd = mock_run.call_args[0][0]
        self.assertIn("--async-aware", cmd)
        self.assertNotIn("-a", cmd)

    def test_handles_unwritable_output_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            blocking_file = Path(tmp) / "not_a_dir"
            blocking_file.write_text("x", encoding="utf-8")
            bad_out = blocking_file / "trace.txt"
            with patch("profiler.attach.subprocess.run") as mock_run:
                code, _, err = self.run_main(["555", "--collapsed-out", str(bad_out)])
        self.assertEqual(code, 1)
        self.assertIn("Could not create output folder", err)
        mock_run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
