#!/usr/bin/env python3
"""Đồng bộ docs/BOARD.md từ git log và kết quả pytest (JUnit XML).

Script chỉ cập nhật 3 cột: Commit, Test Status, Last Update.
Nó KHÔNG đổi Status/Owner/QA — việc chuyển sang "Xong" vẫn do pm-scrum
thực hiện sau khi qa-auditor kết luận PASS và đủ DoD 4 mục.

Cách dùng:
    pytest --junitxml=reports/junit.xml
    python3 scripts/update_board.py --junit reports/junit.xml

Quy ước:
- Commit được khớp nếu message chứa task ID (ví dụ T1.2) như một token.
- Test được khớp nếu classname/name trong JUnit chứa T1.2 hoặc T1_2
  (không phân biệt hoa thường).
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BOARD = PROJECT_ROOT / "docs" / "BOARD.md"

SEPARATOR_CELL = re.compile(r"^:?-{1,}:?$")


class BoardError(RuntimeError):
    pass


@dataclass
class Change:
    task: str
    column: str
    old: str
    new: str


def split_table_row(line: str) -> list[str]:
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        raise BoardError(f"Không phải dòng bảng markdown: {line!r}")
    return [cell.strip() for cell in stripped[1:-1].split("|")]


def find_column(headers: list[str], aliases: set[str]) -> int | None:
    for index, header in enumerate(headers):
        if header.strip().lower() in aliases:
            return index
    return None


def locate_board_table(lines: list[str]) -> tuple[int, int, int]:
    """Trả về (header_idx, separator_idx, end_idx) của bảng đầu tiên."""
    for index in range(len(lines) - 1):
        if not lines[index].strip().startswith("|"):
            continue
        if not lines[index + 1].strip().startswith("|"):
            continue
        try:
            sep_cells = split_table_row(lines[index + 1])
        except BoardError:
            continue
        if sep_cells and all(SEPARATOR_CELL.match(cell.replace(" ", "")) for cell in sep_cells):
            end = index + 2
            while end < len(lines) and lines[end].strip().startswith("|"):
                end += 1
            return index, index + 1, end
    raise BoardError("Không tìm thấy bảng markdown nào trong BOARD.md")


def task_regex(task: str) -> re.Pattern[str]:
    escaped = re.escape(task)
    return re.compile(
        rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9]|\.\d)",
        re.IGNORECASE,
    )


def test_regex(task: str) -> re.Pattern[str]:
    tokens = {task, task.replace(".", "_")}
    alternation = "|".join(re.escape(token) for token in sorted(tokens))
    return re.compile(
        rf"(?<![A-Za-z0-9])(?:{alternation})(?![A-Za-z0-9]|\.\d)",
        re.IGNORECASE,
    )


def load_git_commits(repo_root: Path) -> list[tuple[str, str, str, str]] | None:
    """Trả về [(short_hash, date, subject, body)] mới nhất trước, hoặc None nếu không có git."""
    try:
        inside = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return None
    if inside.returncode != 0 or inside.stdout.strip() != "true":
        return None

    result = subprocess.run(
        [
            "git",
            "-C",
            str(repo_root),
            "log",
            "--all",
            "-n",
            "5000",
            "--format=%h%x1f%cs%x1f%s%x1f%b%x1e",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return None

    commits: list[tuple[str, str, str, str]] = []
    for record in result.stdout.split("\x1e"):
        record = record.strip("\n")
        if not record:
            continue
        parts = record.split("\x1f")
        if len(parts) < 4:
            continue
        short_hash, date, subject, body = (part.strip() for part in parts[:4])
        commits.append((short_hash, date, subject, body))
    return commits


def latest_commit_for_task(
    commits: list[tuple[str, str, str, str]] | None, task: str
) -> tuple[str, str] | None:
    if not commits:
        return None
    pattern = task_regex(task)
    for short_hash, date, subject, body in commits:
        if pattern.search(f"{subject}\n{body}"):
            return short_hash, date
    return None


def load_junit_cases(junit_path: Path) -> list[tuple[str, bool, bool]]:
    """Trả về [(tên test, failed, skipped)] từ JUnit XML."""
    tree = ET.parse(junit_path)
    root = tree.getroot()
    cases: list[tuple[str, bool, bool]] = []
    for testcase in root.iter("testcase"):
        name = " ".join(
            part for part in (testcase.get("classname") or "", testcase.get("name") or "") if part
        )
        failed = testcase.find("failure") is not None or testcase.find("error") is not None
        skipped = testcase.find("skipped") is not None
        cases.append((name, failed, skipped))
    return cases


def junit_status_for_task(
    cases: list[tuple[str, bool, bool]] | None, task: str
) -> str | None:
    if not cases:
        return None
    pattern = test_regex(task)
    matched = [case for case in cases if pattern.search(case[0])]
    if not matched:
        return None
    total = len(matched)
    failed = sum(1 for _, is_failed, _ in matched if is_failed)
    skipped = sum(1 for _, is_failed, is_skipped in matched if not is_failed and is_skipped)
    passed = total - failed - skipped
    if failed:
        return f"FAIL {passed}/{total}"
    if skipped:
        return f"INCOMPLETE {passed}/{total} ({skipped} skipped)"
    return f"PASS {passed}/{total}"


def update_board(
    board_path: Path,
    *,
    junit_path: Path | None,
    junit_cases: list[tuple[str, bool, bool]] | None,
    commits: list[tuple[str, str, str, str]] | None,
    only_tasks: set[str],
    today: str,
    dry_run: bool,
) -> list[Change]:
    original = board_path.read_text(encoding="utf-8")
    lines = original.splitlines()

    header_idx, sep_idx, end_idx = locate_board_table(lines)
    headers = split_table_row(lines[header_idx])
    counts = [len(split_table_row(lines[i])) for i in range(header_idx, end_idx)]
    if len(set(counts)) != 1:
        raise BoardError(
            f"Các dòng bảng có số cột không khớp nhau: {counts}. Hãy sửa bảng trước khi chạy script."
        )

    task_col = find_column(headers, {"task"})
    commit_col = find_column(headers, {"commit"})
    test_col = find_column(headers, {"test status", "test_status"})
    update_col = find_column(headers, {"last update", "last_update", "updated"})
    missing = [
        name
        for name, col in (
            ("Task", task_col),
            ("Commit", commit_col),
            ("Test Status", test_col),
            ("Last Update", update_col),
        )
        if col is None
    ]
    if missing:
        raise BoardError(f"Thiếu cột bắt buộc trong BOARD.md: {', '.join(missing)}")

    assert task_col is not None and commit_col is not None
    assert test_col is not None and update_col is not None

    changes: list[Change] = []
    new_lines = list(lines)

    for line_idx in range(sep_idx + 1, end_idx):
        cells = split_table_row(lines[line_idx])
        task = cells[task_col].strip()
        if not task or task == "-":
            continue
        if only_tasks and task not in only_tasks:
            continue

        row_changed = False

        commit_info = latest_commit_for_task(commits, task)
        if commit_info is not None and commit_info[0] != cells[commit_col]:
            changes.append(Change(task, "Commit", cells[commit_col], commit_info[0]))
            cells[commit_col] = commit_info[0]
            row_changed = True

        junit_status = junit_status_for_task(junit_cases, task)
        if junit_status is not None and junit_status != cells[test_col]:
            changes.append(Change(task, "Test Status", cells[test_col], junit_status))
            cells[test_col] = junit_status
            row_changed = True

        if row_changed:
            if cells[update_col] != today:
                changes.append(Change(task, "Last Update", cells[update_col], today))
                cells[update_col] = today
            new_lines[line_idx] = "| " + " | ".join(cells) + " |"

    if changes and not dry_run:
        board_path.write_text("\n".join(new_lines) + ("\n" if original.endswith("\n") else ""), encoding="utf-8")

    return changes


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Đồng bộ cột Commit / Test Status / Last Update trong docs/BOARD.md từ git log và JUnit XML."
    )
    parser.add_argument("--board", type=Path, default=DEFAULT_BOARD, help="Đường dẫn BOARD.md")
    parser.add_argument(
        "--junit",
        type=Path,
        default=None,
        help="Tệp JUnit XML do pytest tạo (ví dụ reports/junit.xml)",
    )
    parser.add_argument(
        "--task",
        action="append",
        default=[],
        metavar="TASK",
        help="Chỉ cập nhật task này (có thể lặp lại, ví dụ --task T1.2)",
    )
    parser.add_argument(
        "--date",
        default=dt.date.today().isoformat(),
        help="Ngày ghi vào Last Update (mặc định: hôm nay, YYYY-MM-DD)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Chỉ in thay đổi, không ghi file")
    parser.add_argument(
        "--no-git",
        action="store_true",
        help="Bỏ qua bước đối chiếu git log",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    board_path = args.board.expanduser().resolve()
    if not board_path.is_file():
        print(f"Lỗi: không tìm thấy BOARD.md tại {board_path}", file=sys.stderr)
        return 2

    commits = None if args.no_git else load_git_commits(PROJECT_ROOT)
    if commits is None and not args.no_git:
        print(
            "Cảnh báo: không đọc được git log (chưa khởi tạo repo hoặc không có commit); bỏ qua cột Commit.",
            file=sys.stderr,
        )

    junit_cases = None
    if args.junit is not None:
        junit_path = args.junit.expanduser().resolve()
        if not junit_path.is_file():
            print(f"Lỗi: không tìm thấy tệp JUnit {junit_path}", file=sys.stderr)
            return 2
        try:
            junit_cases = load_junit_cases(junit_path)
        except ET.ParseError as exc:
            print(f"Lỗi: không đọc được JUnit XML {junit_path}: {exc}", file=sys.stderr)
            return 2
    else:
        default_junit = PROJECT_ROOT / "reports" / "junit.xml"
        if default_junit.is_file():
            junit_cases = load_junit_cases(default_junit)
            print(f"Đã dùng JUnit mặc định: {default_junit}")

    try:
        changes = update_board(
            board_path,
            junit_path=args.junit,
            junit_cases=junit_cases,
            commits=commits,
            only_tasks=set(args.task),
            today=args.date,
            dry_run=args.dry_run,
        )
    except BoardError as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 1

    if not changes:
        print("Không có thay đổi.")
        return 0

    prefix = "[dry-run] " if args.dry_run else ""
    for change in changes:
        print(f"{prefix}{change.task}: {change.column}: {change.old!r} -> {change.new!r}")
    if not args.dry_run:
        print(f"Đã cập nhật {board_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
