"""Sinh file golden T4.7: tests/golden/T4_7_golden.json.

Chay: ./.venv/bin/python scripts/gen_golden_T4_7.py
Gia tri duoc tinh bang run_chain() trong tests/test_T4_7_regression.py voi seed repro.MASTER_SEED.
Doi golden phai la quyet dinh co chu y (ghi vao experiment log), khong phai de test pass.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "sim"))

import repro  # noqa: E402
import test_T4_7_regression as t  # noqa: E402

OUT = ROOT / "tests" / "golden" / "T4_7_golden.json"

if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "_meta": {
            "master_seed": repro.MASTER_SEED,
            "generator": "scripts/gen_golden_T4_7.py (run_chain trong tests/test_T4_7_regression.py)",
            "snr_db": t.SNR_DB,
        },
        "values": t.run_chain(),
    }
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"da ghi {OUT}")
