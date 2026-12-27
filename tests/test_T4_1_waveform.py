"""Kiem tra T4.1: waveform OFDM + QAM (sim/waveform.py). Seed co dinh."""
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import waveform as wf  # noqa: E402

SEED = 1
M = 16
K = wf.K_DEFAULT
CP = wf.CP_DEFAULT
ORDERS = (4, 16)


def _all_labels_bits(order):
    k = int(np.log2(order))
    labels = np.arange(order)
    return ((labels[:, None] >> np.arange(k - 1, -1, -1)) & 1).ravel()


def test_ber_zero_ideal_channel():
    for order in ORDERS:
        k = int(np.log2(order))
        rng = np.random.default_rng(SEED)
        n_bits = M * K * k
        assert n_bits >= 10000
        bits = rng.integers(0, 2, n_bits)
        X = wf.qam_map(bits, order).reshape(M, K)
        x = wf.ofdm_mod(X, CP)
        X_hat = wf.ofdm_demod(x, CP)
        assert np.allclose(X_hat, X, atol=1e-12)
        bits_hat = wf.qam_demap(X_hat, order)
        assert np.mean(bits != bits_hat) == 0.0


def test_average_power_unity():
    for order in ORDERS:
        # Tinh chinh xac: trung binh deu tren toan bo diem chom (bit deu) = 1.
        s_all = wf.qam_map(_all_labels_bits(order), order)
        assert abs(np.mean(np.abs(s_all) ** 2) - 1.0) < 1e-12
        # Kiem tra mau ngau nhien co seed (sai so thong ke rat nho voi 16384 ky hieu).
        rng = np.random.default_rng(SEED)
        k = int(np.log2(order))
        s = wf.qam_map(rng.integers(0, 2, M * K * k), order)
        assert abs(np.mean(np.abs(s) ** 2) - 1.0) < 0.05


def test_output_shapes():
    assert wf.K_DEFAULT == 1024
    assert wf.CP_DEFAULT == wf.K_DEFAULT // 4
    for order in ORDERS:
        k = int(np.log2(order))
        rng = np.random.default_rng(SEED)
        s = wf.qam_map(rng.integers(0, 2, M * K * k), order)
        assert s.shape == (M * K,)
        X = s.reshape(M, K)
        x = wf.ofdm_mod(X, CP)
        assert x.shape == (M, K + CP)
        assert wf.ofdm_demod(x, CP).shape == (M, K)
        assert wf.qam_demap(s, order).shape == (M * K * k,)


def test_cp_is_tail_copy():
    rng = np.random.default_rng(SEED)
    s = wf.qam_map(rng.integers(0, 2, M * K * 2), 4)
    X = s.reshape(M, K)
    x = wf.ofdm_mod(X, CP)
    xt = np.fft.ifft(X, axis=1, norm="ortho")
    # Phan huu ich la x[:, CP:]; CP la copy cua cp_len mau cuoi cua no.
    assert np.allclose(x[:, CP:], xt, atol=1e-12)
    assert np.allclose(x[:, :CP], xt[:, K - CP:], atol=1e-12)
    # Dang tuong duong: dau CP trung voi doan [K, K+CP) cua ky hieu.
    assert np.allclose(x[:, :CP], x[:, K:K + CP], atol=1e-12)


def test_time_domain_energy_parseval():
    rng = np.random.default_rng(SEED)
    s = wf.qam_map(rng.integers(0, 2, M * K * 4), 16)
    X = s.reshape(M, K)
    x = wf.ofdm_mod(X, 0)  # không CP: kiểm năng lượng miền thời gian
    assert np.allclose(np.sum(np.abs(x) ** 2, axis=1), np.sum(np.abs(X) ** 2, axis=1), rtol=1e-12)
    assert abs(np.mean(np.abs(x) ** 2) - 1.0) < 0.05
