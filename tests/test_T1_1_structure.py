"""Kiểm tra cấu trúc repo tối thiểu của T1.1 (G1).

Chạy: .venv/bin/pytest tests/test_T1_1_structure.py -v
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_DIRS = (
    "sim",
    "fixedpoint",
    "rtl",
    "tb",
    "fw",
    "hw",
    "data",
    "paper",
    "docs",
)

EXTRA_DIRS = (
    "constraints",
    "python_dt",
    "figures",
    "scripts",
    "tests",
)


def test_T1_1_required_directories() -> None:
    for name in REQUIRED_DIRS + EXTRA_DIRS:
        path = ROOT / name
        assert path.is_dir(), f"Thiếu thư mục {name}/"


def test_T1_1_core_files_present() -> None:
    for name in ("PLAN.md", "AGENTS.md", "README.md", "docs/BOARD.md"):
        path = ROOT / name
        assert path.is_file(), f"Thiếu tệp {name}"


def test_T1_1_is_git_repository() -> None:
    result = subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "true"


def test_T1_1_gitignore_covers_generated_files() -> None:
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    for entry in (".venv/", "reports/", "__pycache__/", ".pytest_cache/", ".Xil/"):
        assert entry in ignored, f".gitignore thiếu {entry!r}"
