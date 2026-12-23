"""Test định dạng nhật ký thí nghiệm T1.4."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from validate_experiment_log import validate_experiment_log  # noqa: E402

VALID_SAMPLE = """# Nhật ký

## Bảng tổng hợp

| ID | Ngày | Task | Cấu hình | Commit | Kết quả | Bằng chứng / tái lập |
| --- | --- | --- | --- | --- | --- | --- |
| EXP-T1.4-01 | 2026-12-24 | T1.4 | Python 3.12.3 | 5cee472 | OK | `pytest` |
"""


def test_T1_4_experiment_log_hien_tai_hop_le() -> None:
    errors = validate_experiment_log(ROOT / "docs" / "EXPERIMENT_LOG.md")
    assert errors == []


def test_T1_4_cli_tra_ma_0_cho_log_hop_le() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_experiment_log.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "hợp lệ" in result.stdout


def test_T1_4_phat_hien_loi_dinh_dang(tmp_path: Path) -> None:
    bad = tmp_path / "bad.md"
    bad.write_text(
        """# Nhật ký

## Bảng tổng hợp

| ID | Ngày | Cấu hình | Commit | Kết quả | Bằng chứng / tái lập |
| --- | --- | --- | --- | --- | --- |
| EXP-T1.4-01 | 24/12/2026 |  | XYZ | OK |  |
| EXP-T1.4-01 | 2026-12-24 | Python | 5cee472 | OK | pytest |
""",
        encoding="utf-8",
    )
    errors = validate_experiment_log(bad)
    joined = "\n".join(errors)
    assert "ngày không hợp lệ" in joined
    assert "commit không phải hash" in joined
    assert "ID bị trùng" in joined
    assert "thiếu cấu hình" in joined


def test_T1_4_bao_thieu_cot(tmp_path: Path) -> None:
    missing = tmp_path / "missing.md"
    missing.write_text(
        "## Bảng tổng hợp\n\n| ID | Ngày |\n| --- | --- |\n",
        encoding="utf-8",
    )
    errors = validate_experiment_log(missing)
    assert any("Thiếu cột" in error for error in errors)
