"""Quy ước lưu hình vẽ tái lập được cho T1.5/T4.29.

- Mọi hình bài báo sinh bằng script trong repo, xuất PDF (vector) kèm PNG.
- Metadata PDF cố định (không chứa thời gian) để hai lần chạy cho cùng byte.
- Nếu truyền ``metadata`` (script, seed, task...), lưu thêm JSON cùng tên.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FIG_DIR = PROJECT_ROOT / "figures"

_FIXED_PDF_METADATA = {
    "Creator": "ris-isac-fpga",
    "CreationDate": None,
    "ModDate": None,
}


def new_figure(*, figsize: tuple[float, float] = (5.0, 3.2), dpi: int = 150) -> tuple[Figure, Any]:
    """Tạo Figure/Axes với backend Agg (không mở cửa sổ, an toàn CI)."""
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    return fig, ax


def save_figure(
    fig: Figure,
    name: str,
    *,
    out_dir: str | Path = DEFAULT_FIG_DIR,
    metadata: Mapping[str, Any] | None = None,
    formats: tuple[str, ...] = ("pdf", "png"),
) -> dict[str, Path]:
    """Lưu hình theo quy ước, trả về đường dẫn các tệp đã ghi.

    ``name`` không được chứa đường dẫn; phần mở rộng tự thêm theo ``formats``.
    """
    if not name or "/" in name or "\\" in name or ".." in name:
        raise ValueError(f"Tên hình không hợp lệ: {name!r}")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written: dict[str, Path] = {}
    for fmt in formats:
        if fmt not in ("pdf", "png", "svg"):
            raise ValueError(f"Định dạng không hỗ trợ: {fmt!r}")
        path = out / f"{name}.{fmt}"
        kwargs: dict[str, Any] = {"format": fmt, "bbox_inches": "tight"}
        if fmt == "pdf":
            kwargs["metadata"] = _FIXED_PDF_METADATA
        fig.savefig(path, **kwargs)
        written[fmt] = path
    if metadata is not None:
        meta_path = out / f"{name}.json"
        meta_path.write_text(
            json.dumps(dict(metadata), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        written["json"] = meta_path
    return written


def close(fig: Figure) -> None:
    """Giải phóng figure sau khi lưu."""
    plt.close(fig)
