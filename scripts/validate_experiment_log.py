#!/usr/bin/env python3
"""Kiểm tra định dạng nhật ký thí nghiệm Markdown (T1.4).

Quy ước tối thiểu cho mỗi dòng trong bảng "## Bảng tổng hợp":
- ID duy nhất dạng EXP-<task>-<số>, ví dụ EXP-T1.4-01
- Ngày dạng YYYY-MM-DD
- Cấu hình, Commit (hash hex 7-40 ký tự), Kết quả, Bằng chứng / tái lập không rỗng

Chạy: .venv/bin/python scripts/validate_experiment_log.py docs/EXPERIMENT_LOG.md
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

ID_RE = re.compile(r"^EXP-[A-Za-z0-9.]+-\d+$")
COMMIT_RE = re.compile(r"^[0-9a-f]{7,40}(?=$|[\s,;(])")
SEP_RE = re.compile(r"^:?-{3,}:?$")
REQUIRED_COLUMNS = ("id", "ngày", "cấu hình", "commit", "kết quả")
EVIDENCE_COLUMN = "bằng chứng / tái lập"


def split_row(line: str) -> list[str]:
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        raise ValueError(f"Không phải dòng bảng Markdown: {line!r}")
    return [cell.strip() for cell in stripped[1:-1].split("|")]


def _normalize_header(cell: str) -> str:
    return cell.strip().strip("`*").lower()


def _locate_table(lines: list[str]) -> int:
    start = 0
    for index, line in enumerate(lines):
        if line.strip().lower().startswith("## bảng tổng hợp"):
            start = index
            break
    for index in range(start, len(lines) - 1):
        if not (lines[index].strip().startswith("|") and lines[index + 1].strip().startswith("|")):
            continue
        try:
            sep_cells = split_row(lines[index + 1])
        except ValueError:
            continue
        if sep_cells and all(SEP_RE.match(cell.replace(" ", "")) for cell in sep_cells):
            return index
    raise ValueError('Không tìm thấy bảng Markdown sau tiêu đề "## Bảng tổng hợp"')


def validate_experiment_log(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    errors: list[str] = []
    try:
        header_idx = _locate_table(lines)
    except ValueError as exc:
        return [str(exc)]

    headers = [_normalize_header(cell) for cell in split_row(lines[header_idx])]
    sep_count = len(split_row(lines[header_idx + 1]))
    if sep_count != len(headers):
        errors.append(f"Dòng phân cách có {sep_count} cột, header có {len(headers)} cột")
    for col in REQUIRED_COLUMNS:
        if col not in headers:
            errors.append(f"Thiếu cột bắt buộc: {col!r}")
    if EVIDENCE_COLUMN not in headers:
        errors.append(f"Thiếu cột bằng chứng: {EVIDENCE_COLUMN!r}")
    if errors:
        return errors

    seen_ids: set[str] = set()
    row_count = 0
    line_idx = header_idx + 2
    while line_idx < len(lines) and lines[line_idx].strip().startswith("|"):
        row_count += 1
        cells = split_row(lines[line_idx])
        if len(cells) != len(headers):
            errors.append(f"Dòng {line_idx + 1}: có {len(cells)} cột, cần {len(headers)}")
            line_idx += 1
            continue
        row = dict(zip(headers, cells))
        exp_id = row["id"]
        if not ID_RE.match(exp_id):
            errors.append(f"Dòng {line_idx + 1}: ID không hợp lệ {exp_id!r}")
        if exp_id in seen_ids:
            errors.append(f"Dòng {line_idx + 1}: ID bị trùng {exp_id!r}")
        seen_ids.add(exp_id)
        try:
            date_value = dt.date.fromisoformat(row["ngày"])
            if date_value.isoformat() != row["ngày"]:
                raise ValueError
        except ValueError:
            errors.append(f"Dòng {line_idx + 1}: ngày không hợp lệ {row['ngày']!r} (cần YYYY-MM-DD)")
        if not row["cấu hình"] or row["cấu hình"] == "-":
            errors.append(f"Dòng {line_idx + 1}: thiếu cấu hình")
        commit_cell = row["commit"].replace("`", "").strip("* \t")
        if not COMMIT_RE.match(commit_cell):
            errors.append(
                f"Dòng {line_idx + 1}: commit không phải hash hex 7-40 ký tự ở đầu ô: {row['commit']!r}"
            )
        for key in ("kết quả", EVIDENCE_COLUMN):
            if not row[key] or row[key] == "-":
                errors.append(f"Dòng {line_idx + 1}: thiếu cột {key!r}")
        line_idx += 1
    if row_count == 0:
        errors.append("Bảng chưa có thí nghiệm nào")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "log",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "docs" / "EXPERIMENT_LOG.md",
        help="Đường dẫn file nhật ký (mặc định docs/EXPERIMENT_LOG.md)",
    )
    args = parser.parse_args(argv)
    if not args.log.is_file():
        print(f"Lỗi: không tìm thấy {args.log}", file=sys.stderr)
        return 2
    errors = validate_experiment_log(args.log)
    if errors:
        for err in errors:
            print(f"LỖI: {err}", file=sys.stderr)
        return 1
    print(f"OK: {args.log} hợp lệ")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
