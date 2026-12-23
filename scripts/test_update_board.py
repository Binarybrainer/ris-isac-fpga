#!/usr/bin/env python3
"""Test cho scripts/update_board.py (chạy bằng unittest, không cần pytest).

    python3 -m unittest discover -s scripts -p 'test_*.py' -v
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update_board as ub  # noqa: E402

SAMPLE_BOARD = """# Board

| Task | Gate | Owner | Status | Test Status | Test / Evidence | T1.4 Log | Commit | Last Update | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D3 | G1 | - | Bị chặn | - | chưa chốt | - | - | 2026-12-20 | - |
| T1.2 | G1 | - | Chưa bắt đầu | - | pytest | - | - | 2026-12-20 | - |
| T4.15 | G4 | - | Chưa bắt đầu | - | sim/ | - | - | 2026-12-20 | - |
"""

JUNIT = """<?xml version="1.0" encoding="utf-8"?>
<testsuites>
  <testsuite name="pytest" tests="4">
    <testcase classname="tests.test_dt" name="test_T1_2_round"/>
    <testcase classname="tests.test_dt" name="test_T1_2_overflow"/>
    <testcase classname="tests.test_hil" name="test_T4_15_mc">
      <failure message="mismatch">x</failure>
    </testcase>
    <testcase classname="tests.test_other" name="test_T1_20"/>
  </testsuite>
</testsuites>
"""


class UpdateBoardTests(unittest.TestCase):
    def test_latest_commit_matches_whole_task_token(self) -> None:
        commits = [
            ("aaaa111", "2026-12-24", "T1.20 other task", ""),
            ("bbbb222", "2026-12-23", "feat(T1.2): add golden vector", ""),
            ("cccc333", "2026-12-22", "T4.15 coordinate descent", "body mentions T1.2 too"),
        ]
        # Commit nhắc T1.2 trong body nhưng subject là T4.15 vẫn khớp T1.2;
        # commit T1.20 KHÔNG được khớp nhầm với T1.2 hay T1.2 với T1.20.
        self.assertEqual(ub.latest_commit_for_task(commits, "T1.2"), ("bbbb222", "2026-12-23"))
        self.assertEqual(ub.latest_commit_for_task(commits, "T4.15"), ("cccc333", "2026-12-22"))
        self.assertEqual(ub.latest_commit_for_task(commits, "T1.20"), ("aaaa111", "2026-12-24"))
        self.assertIsNone(ub.latest_commit_for_task(commits, "D3"))

    def test_junit_status_matches_task_token(self) -> None:
        cases = [
            ("tests.test_dt::test_T1_2_round", False, False),
            ("tests.test_dt::test_T1_2_overflow", False, False),
            ("tests.test_hil::test_T4_15_mc", True, False),
            ("tests.test_other::test_T1_20", False, False),
        ]
        self.assertEqual(ub.junit_status_for_task(cases, "T1.2"), "PASS 2/2")
        self.assertEqual(ub.junit_status_for_task(cases, "T4.15"), "FAIL 0/1")
        self.assertIsNone(ub.junit_status_for_task(cases, "D3"))

    def test_skipped_marks_incomplete(self) -> None:
        cases = [
            ("tests.test_dt::test_T1_2_a", False, False),
            ("tests.test_dt::test_T1_2_b", False, True),
        ]
        self.assertEqual(ub.junit_status_for_task(cases, "T1.2"), "INCOMPLETE 1/2 (1 skipped)")

    def run_board(self, *extra: str) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            board = tmp_path / "BOARD.md"
            board.write_text(SAMPLE_BOARD, encoding="utf-8")
            junit = tmp_path / "junit.xml"
            junit.write_text(JUNIT, encoding="utf-8")
            args = [
                "--board", str(board),
                "--junit", str(junit),
                "--date", "2026-12-24",
                "--no-git",
                *extra,
            ]
            import contextlib
            import io

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = ub.main(args)
            return rc, board.read_text(encoding="utf-8") if not extra else out.getvalue()

    def test_updates_test_status_and_last_update(self) -> None:
        rc, text = self.run_board()
        self.assertEqual(rc, 0)
        self.assertIn("| T1.2 | G1 | - | Chưa bắt đầu | PASS 2/2 | pytest | - | - | 2026-12-24 | - |", text)
        self.assertIn("| T4.15 | G4 | - | Chưa bắt đầu | FAIL 0/1 | sim/ | - | - | 2026-12-24 | - |", text)
        # Không đổi Status/Owner/QA và không đụng tới task không có bằng chứng (D3).
        self.assertIn("| D3 | G1 | - | Bị chặn | - | chưa chốt | - | - | 2026-12-20 | - |", text)

    def test_dry_run_does_not_write(self) -> None:
        rc, text = self.run_board("--dry-run")
        self.assertEqual(rc, 0)
        self.assertIn("PASS 2/2", text)
        self.assertNotIn("Đã cập nhật", text)

    def test_second_run_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            board = tmp_path / "BOARD.md"
            board.write_text(SAMPLE_BOARD, encoding="utf-8")
            junit = tmp_path / "junit.xml"
            junit.write_text(JUNIT, encoding="utf-8")
            args = ["--board", str(board), "--junit", str(junit), "--date", "2026-12-24", "--no-git"]
            ub.main(args)
            first = board.read_text(encoding="utf-8")
            ub.main(args)
            self.assertEqual(board.read_text(encoding="utf-8"), first)


if __name__ == "__main__":
    unittest.main()
