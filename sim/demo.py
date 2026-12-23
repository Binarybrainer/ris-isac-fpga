#!/usr/bin/env python3
"""Demo kiểm tra môi trường Python cho mức A (T1.2 / G1).

Chạy: .venv/bin/python sim/demo.py
"""

from __future__ import annotations

import importlib
import platform


REQUIRED = (
    "numpy",
    "scipy",
    "matplotlib",
    "cvxpy",
    "pytest",
    "cocotb",
    "fxpmath",
    "pandas",
    "h5py",
)


def main() -> int:
    print(f"Python {platform.python_version()} ({platform.platform()})")
    for name in REQUIRED:
        module = importlib.import_module(name)
        print(f"  {name:12s} {getattr(module, '__version__', '?')}")

    import numpy as np

    # Demo nhỏ: nhân phức, FFT và fixed-point rounding (giống phần cứng).
    a = np.array([1.0 + 2.0j, -3.0 + 0.5j])
    b = np.array([0.5 - 1.0j, 2.0 + 1.5j])
    product = a * b
    expected = np.array([2.5 + 0.0j, -6.75 - 3.5j])
    assert np.allclose(product, expected), product

    spectrum = np.fft.fft(np.array([1.0, 0.0, 0.0, 0.0]))
    assert np.allclose(spectrum, np.ones(4, dtype=complex)), spectrum

    from fxpmath import Fxp

    q = Fxp(1.25, signed=True, n_word=8, n_frac=4)
    assert float(q) == 1.25, q

    print(f"demo OK: complex multiply, FFT, Fxp examples pass | numpy {np.__version__}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
