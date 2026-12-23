"""Quy ước seed ngẫu nhiên cố định cho mô phỏng/thí nghiệm (T1.5).

Mọi script mô phỏng hoặc sinh hình dùng ``MASTER_SEED`` mặc định và tạo
bộ sinh số ngẫu nhiên riêng cho từng mục đích bằng ``make_rng``. Không dùng
``random``/``np.random`` toàn cục để kết quả không phụ thuộc thứ tự gọi.
"""

from __future__ import annotations

import hashlib

import numpy as np

MASTER_SEED = 20261224
"""Seed gốc cố định (YYYYMMDD của mốc chốt D3/T1.3)."""


def derive_seed(label: str, seed: int = MASTER_SEED) -> int:
    """Sinh seed con 32-bit ổn định theo nhãn (ví dụ ``"T4.4/rd_map"``)."""
    if not isinstance(label, str) or not label:
        raise ValueError("label phải là chuỗi không rỗng")
    if not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError("seed phải là số nguyên không âm")
    digest = hashlib.sha256(f"{int(seed)}:{label}".encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big")


def make_rng(label: str = "default", seed: int = MASTER_SEED) -> np.random.Generator:
    """Trả về ``numpy.random.Generator`` độc lập, tái lập theo nhãn và seed."""
    child = derive_seed(label, seed)
    return np.random.default_rng(np.random.SeedSequence([int(seed), child]))
