"""Smoke test môi trường Python cho T1.2 (G1).

Chạy: .venv/bin/pytest --junitxml=reports/junit.xml
"""

from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_VERSIONS = {
    "numpy": "2.5.5",
    "scipy": "1.18.1",
    "matplotlib": "3.11.2",
    "cvxpy": "1.10.0",
    "pytest": "9.2.0",
    "cocotb": "2.1.0",
    "fxpmath": "0.4.10",
    "pandas": "3.1.2",
    "h5py": "3.16.0",
}


def test_T1_2_imports_and_versions() -> None:
    for name, expected in REQUIRED_VERSIONS.items():
        mod = importlib.import_module(name)
        actual = getattr(mod, "__version__", None)
        assert actual == expected, f"{name}: {actual!r} != {expected!r}"


def test_T1_2_python_version() -> None:
    assert sys.version_info[:2] == (3, 12), sys.version


def test_T1_2_numeric_smoke() -> None:
    import numpy as np
    from fxpmath import Fxp

    a = np.array([1.0 + 2.0j, -3.0 + 0.5j])
    b = np.array([0.5 - 1.0j, 2.0 + 1.5j])
    assert np.allclose(a * b, [2.5 + 0.0j, -6.75 - 3.5j])
    assert np.allclose(np.fft.fft([1.0, 0.0, 0.0, 0.0]), np.ones(4))
    assert float(Fxp(1.25, signed=True, n_word=8, n_frac=4)) == 1.25


def test_T1_2_demo_script() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "sim" / "demo.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "demo OK" in result.stdout


@pytest.mark.parametrize(
    "module",
    ["scipy.fft", "scipy.signal", "matplotlib.pyplot", "cvxpy", "pandas", "h5py"],
)
def test_T1_2_submodules_import(module: str) -> None:
    importlib.import_module(module)
