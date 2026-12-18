"""Unit tests for main.py: the one-line status update entry."""

import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import main

EXPECTED = (
    "Day three of a five-minute task, and I have now optimised this "
    "status update more than the task itself."
)


class TestLineContent(unittest.TestCase):
    def test_exact_content(self):
        self.assertEqual(main.LINE, EXPECTED)

    def test_char_count_within_cap(self):
        self.assertGreaterEqual(len(main.LINE), 1)
        self.assertLessEqual(len(main.LINE), main.MAX_CHARS)

    def test_one_line(self):
        self.assertNotIn("\n", main.LINE)
        self.assertNotIn("\r", main.LINE)

    def test_one_sentence(self):
        self.assertIsNone(main.gate(main.LINE))
        self.assertTrue(main.LINE.endswith("."))

    def test_deterministic(self):
        self.assertEqual(main.LINE, main.LINE)


class TestGateRejections(unittest.TestCase):
    def test_two_sentences_rejected(self):
        self.assertIsNotNone(main.gate("Day three. Still going."))

    def test_two_lines_rejected(self):
        self.assertIsNotNone(main.gate("Day three of a task.\nStill going."))

    def test_overlong_rejected(self):
        self.assertIsNotNone(main.gate("x" * 161 + "."))

    def test_empty_rejected(self):
        self.assertIsNotNone(main.gate(""))
        self.assertIsNotNone(main.gate("   "))

    def test_no_full_stop_rejected(self):
        self.assertIsNotNone(main.gate("Day three of a five-minute task"))

    def test_question_mark_rejected(self):
        self.assertIsNotNone(main.gate("Day three of a five-minute task?"))


class TestOutputPath(unittest.TestCase):
    def test_positional_arg(self):
        path = main.resolve_output_path(["main.py", "/tmp/out/entry.txt"])
        self.assertEqual(path, "/tmp/out/entry.txt")

    def test_output_flag(self):
        path = main.resolve_output_path(["main.py", "--output", "/tmp/a.txt"])
        self.assertEqual(path, "/tmp/a.txt")

    def test_output_equals_flag(self):
        path = main.resolve_output_path(["main.py", "--output=/tmp/b.txt"])
        self.assertEqual(path, "/tmp/b.txt")

    def test_env_var(self):
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR="/tmp/envdir")
        old = os.environ.get("MAKEFUN_OUTPUT_DIR")
        os.environ["MAKEFUN_OUTPUT_DIR"] = "/tmp/envdir"
        try:
            path = main.resolve_output_path(["main.py"])
        finally:
            if old is None:
                del os.environ["MAKEFUN_OUTPUT_DIR"]
            else:
                os.environ["MAKEFUN_OUTPUT_DIR"] = old
        self.assertEqual(path, "/tmp/envdir/entry.txt")

    def test_default(self):
        env = dict(os.environ)
        env.pop("MAKEFUN_OUTPUT_DIR", None)
        old = os.environ.pop("MAKEFUN_OUTPUT_DIR", None)
        try:
            path = main.resolve_output_path(["main.py"])
        finally:
            if old is not None:
                os.environ["MAKEFUN_OUTPUT_DIR"] = old
        self.assertEqual(path, "/output/entry.txt")

    def test_run_writes_and_round_trips(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "entry.txt")
            proc = subprocess.run(
                [sys.executable, "-P", "-s", "main.py", target],
                cwd=os.path.dirname(os.path.abspath(__file__)),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            with open(target, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), EXPECTED + "\n")


if __name__ == "__main__":
    unittest.main()
