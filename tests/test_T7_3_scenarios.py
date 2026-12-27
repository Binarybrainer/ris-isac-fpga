import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "hil"))
import gen_scenarios as gs  # noqa: E402

N_SCEN = 1000


@pytest.fixture(scope="module")
def ds():
    return gs.generate(N_SCEN, dict(gs.PARAMS))


def test_count_is_1000(ds):
    assert ds["Y_q"].shape[0] == N_SCEN
    assert ds["X_ref_q"].shape[0] == N_SCEN
    assert np.array_equal(ds["scenario_id"], np.arange(N_SCEN))


def test_same_seed_same_hash(ds):
    ds2 = gs.generate(N_SCEN, dict(gs.PARAMS))
    assert gs.dataset_sha256(ds) == gs.dataset_sha256(ds2)


def test_different_seed_different_data(ds):
    other = gs.generate(20, {**gs.PARAMS, "seed": gs.PARAMS["seed"] + 1})
    assert not np.array_equal(other["Y_q"], ds["Y_q"][:20])


def test_quantized_values_in_range(ds):
    w = gs.PARAMS["w_in"]
    lo, hi = -(2 ** (w - 1)), 2 ** (w - 1) - 1
    for key in ("Y_q", "X_ref_q"):
        assert ds[key].min() >= lo
        assert ds[key].max() <= hi
    assert ds["Y_q"].dtype == np.int16


def test_metadata_fields(ds):
    meta = gs.build_meta(gs.PARAMS, ds)
    for key in ("seed", "n_scenarios", "params", "fields", "format", "dataset_sha256", "dataset_sha256_scope", "git_head", "dirty", "status"):
        assert key in meta
    assert meta["n_scenarios"] == N_SCEN
    assert meta["seed"] == gs.PARAMS["seed"]
    assert meta["dataset_sha256"] == gs.dataset_sha256(ds)
    assert meta["format"]["w_in"] == gs.PARAMS["w_in"]
    assert meta["format"]["f_in"] == gs.PARAMS["f_in"]
    for f in gs.FIELDS:
        assert f in ds
    json.loads(json.dumps(meta))


def test_quantize_rounding_known_values():
    # floor(x*2^13 + 0.5), giá trị tính tay
    lsb = 2.0 ** -13
    x = np.array([0.0, 0.5 * lsb, 0.4999 * lsb, -0.5 * lsb, -0.5001 * lsb, 1.5 * lsb, -1.5 * lsb, 1.0, -1.0, 0.5])
    expected = np.array([0, 1, 0, 0, -1, 2, -1, 8192, -8192, 4096])
    q, n_sat = gs._quantize(x, 16, 13)
    assert np.array_equal(q, expected)
    assert n_sat == 0
    # bão hòa: 4.0*2^13 = 32768 > 32767; -4.0 -> -32768 nằm trong dải
    q, n_sat = gs._quantize(np.array([4.0, -4.0, 5.0, -5.0]), 16, 13)
    assert list(q) == [32767, -32768, 32767, -32768]
    assert n_sat == 3


def test_agc_peak_is_half(ds):
    # [Giả định] agc_target_peak=0.5: đỉnh |Re|,|Im| của Y*agc = 0,5 -> 4096 LSB; dung sai 1 LSB
    target = round(gs.PARAMS["agc_target_peak"] * 2 ** gs.PARAMS["f_in"])
    peak = np.abs(ds["Y_q"].astype(np.int64)).reshape(N_SCEN, -1).max(axis=1)
    assert np.all(np.abs(peak - target) <= 1), (peak.min(), peak.max(), target)


def test_no_saturation(ds):
    assert np.all(ds["n_sat"] == 0)


def test_npz_content_hash_matches_manifest():
    out = ROOT / "hil" / "out"
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    npz_path = out / f"scenarios_seed{manifest['seed']}_n{manifest['n_scenarios']}.npz"
    with np.load(npz_path) as z:
        loaded = {k: z[k] for k in gs.FIELDS}
        meta_in_npz = json.loads(str(z["meta_json"]))
    assert gs.dataset_sha256(loaded) == manifest["dataset_sha256"]
    assert meta_in_npz["dataset_sha256"] == manifest["dataset_sha256"]
    assert "KHÔNG phải hash file" in manifest["dataset_sha256_scope"]
    assert "dirty" in manifest and "git_head" in manifest
