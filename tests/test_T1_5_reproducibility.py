"""Test quy ước seed cố định và sinh hình tái lập (T1.5)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

from plotting import close, new_figure, save_figure  # noqa: E402
from repro import MASTER_SEED, derive_seed, make_rng  # noqa: E402


def test_T1_5_master_seed_co_dinh() -> None:
    assert MASTER_SEED == 20261224


def test_T1_5_derive_seed_on_dinh_va_khac_nhau() -> None:
    assert derive_seed("T4.4/rd_map") == derive_seed("T4.4/rd_map")
    assert derive_seed("T4.4/rd_map") != derive_seed("T4.4/channel")
    assert derive_seed("x", seed=1) != derive_seed("x", seed=2)


def test_T1_5_make_rng_tai_lap_va_doc_lap() -> None:
    a = make_rng("T4.2/channel").normal(size=8)
    b = make_rng("T4.2/channel").normal(size=8)
    c = make_rng("T4.2/other").normal(size=8)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, c)
    # Cùng tham số seed tường minh cũng tái lập được.
    assert np.array_equal(make_rng("x", seed=7).integers(0, 100, 5), make_rng("x", seed=7).integers(0, 100, 5))


def test_T1_5_validate_label_seed() -> None:
    for bad_label in ("", None):
        try:
            derive_seed(bad_label)  # type: ignore[arg-type]
        except ValueError:
            pass
        else:
            raise AssertionError("label rỗng phải lỗi")
    try:
        derive_seed("x", seed=-1)
    except ValueError:
        pass
    else:
        raise AssertionError("seed âm phải lỗi")


def _make_demo_figure(path: Path) -> dict[str, Path]:
    rng = make_rng("T1.5/demo")
    x = np.linspace(0, 1, 50)
    fig, ax = new_figure()
    ax.plot(x, rng.normal(size=x.size), label="mẫu")
    ax.set_xlabel("Thời gian (s)")
    ax.set_ylabel("Biên độ (đơn vị tùy ý)")
    ax.set_title("Hình demo quy ước T1.5")
    ax.legend()
    ax.grid(True, alpha=0.3)
    paths = save_figure(
        fig,
        "demo_T1_5",
        out_dir=path,
        metadata={"task": "T1.5", "seed": MASTER_SEED, "script": "tests/test_T1_5_reproducibility.py"},
    )
    close(fig)
    return paths


def test_T1_5_save_figure_tai_lap_byte(tmp_path: Path) -> None:
    p1 = _make_demo_figure(tmp_path / "a")
    p2 = _make_demo_figure(tmp_path / "b")
    for fmt in ("pdf", "png", "json"):
        assert p1[fmt].read_bytes() == p2[fmt].read_bytes(), f"{fmt} không tái lập"
    meta = json.loads(p1["json"].read_text(encoding="utf-8"))
    assert meta == {"seed": MASTER_SEED, "script": "tests/test_T1_5_reproducibility.py", "task": "T1.5"}


def test_T1_5_save_figure_tu_choi_ten_nguy_hiem(tmp_path: Path) -> None:
    fig, _ = new_figure()
    for bad_name in ("", "a/b", "../escape", "x..y"):
        try:
            save_figure(fig, bad_name, out_dir=tmp_path)
        except ValueError:
            pass
        else:
            raise AssertionError(f"Tên {bad_name!r} phải bị từ chối")
    close(fig)
