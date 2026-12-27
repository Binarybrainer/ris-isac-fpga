"""Kenh 3GPP TR 38.901 (UMi) qua Sionna 2.2.1 (sionna.phy.channel.tr38901), T4.22.

Mo hinh nay thay the duong kenh don gian trong sim/channel_simple.py cho so sanh; channel_simple.py giu nguyen.
Tham số giả định, chưa khớp T3.1 (không lấy từ số đo): tan so song mang fc = 5,8 GHz, Delta f = 30 kHz, B = 30,72 MHz
(khop T3.2), kich ban UMi (Urban Micro), O2I = "low" (khong xuyen tuong), BS anten 1x1 omni,
UE anten 1x1 omni, khong shadow fading (de kiem tra suy hao).
Vi tri lay tu tham so ham (BS, UE); T3.1 chua chot so cu the, nen tham so do nguoi goi truyen vao.

Don vi: duong dan h [khong thu nguyen, bien do phuc], tre tau [s], tan so [Hz], H[k] [khong thu nguyen].
Cong suat tuyen tinh; suy hao dB chi dung o phia kiem tra.
Ghi chu gioi han: Sionna chi mo phong lien ket truc tiep BS-UE (khong co RIS). Lien ket qua RIS
khong duoc tinh o day; chua co tham so RIS trong mo hinh nay.
"""

from __future__ import annotations

import numpy as np
import torch

from sionna.phy import config as sionna_config
from sionna.phy.channel.tr38901 import AntennaArray, UMi

FC_HZ = 5.8e9
SAMPLING_HZ = 30.72e6
DELTA_F_HZ = 30e3


def _omni_array(fc_hz: float) -> AntennaArray:
    return AntennaArray(
        num_rows=1,
        num_cols=1,
        polarization="single",
        polarization_type="V",
        antenna_pattern="omni",
        carrier_frequency=fc_hz,
        precision="single",
        device="cpu",
    )


def umi_channel(
    bs_loc: np.ndarray,
    ut_loc: np.ndarray,
    seed: int,
    fc_hz: float = FC_HZ,
    shadow_fading: bool = False,
    num_time_samples: int = 1,
    sampling_hz: float = SAMPLING_HZ,
) -> tuple[np.ndarray, np.ndarray]:
    """Tra ve (h, tau) cho lien ket BS-UE, LOS, UMi.

    bs_loc, ut_loc: mang shape (3,) [m] (x, y, z), hoac (B, 3) de sinh B drop doc lap voi cung vi tri.
    Tra ve:
      h   : complex128, shape (B, L, T) [khong thu nguyen], L = so duong, T = so mau thoi gian.
      tau : float64, shape (B, L) [s].
    Tham so fc_hz, shadow_fading, sampling_hz là tham số giả định, chưa khớp T3.1.
    """
    sionna_config.seed = seed  # seed RNG noi bo cua Sionna (torch, numpy, python)
    torch.manual_seed(seed)
    bs = np.atleast_2d(np.asarray(bs_loc, dtype=np.float32))
    ut = np.atleast_2d(np.asarray(ut_loc, dtype=np.float32))
    if bs.shape[0] == 1 and ut.shape[0] > 1:
        bs = np.repeat(bs, ut.shape[0], axis=0)
    if ut.shape[0] == 1 and bs.shape[0] > 1:
        ut = np.repeat(ut, bs.shape[0], axis=0)
    batch = ut.shape[0]
    ch = UMi(
        carrier_frequency=fc_hz,
        o2i_model="low",
        ut_array=_omni_array(fc_hz),
        bs_array=_omni_array(fc_hz),
        direction="downlink",
        enable_pathloss=True,
        enable_shadow_fading=shadow_fading,
        precision="single",
        device="cpu",
    )
    ut_t = torch.tensor(ut).unsqueeze(1)
    bs_t = torch.tensor(bs).unsqueeze(1)
    ch.set_topology(
        ut_loc=ut_t,
        bs_loc=bs_t,
        ut_orientations=torch.zeros(batch, 1, 3),
        bs_orientations=torch.zeros(batch, 1, 3),
        ut_velocities=torch.zeros(batch, 1, 3),
        in_state=torch.zeros(batch, 1, dtype=torch.bool),
        los=True,
    )
    h, tau = ch(num_time_samples=num_time_samples, sampling_frequency=sampling_hz)
    # h: (B, 1rx, 1rxant, 1tx, 1txant, L, T) -> (B, L, T); tau: (B, 1rx, 1tx, L) -> (B, L)
    h_np = h[:, 0, 0, 0, 0, :, :].detach().cpu().numpy().astype(np.complex128)
    tau_np = tau[:, 0, 0, :].detach().cpu().numpy().astype(np.float64)
    return h_np, tau_np


def frequency_response(h: np.ndarray, tau: np.ndarray, n_sub: int, delta_f: float = DELTA_F_HZ) -> np.ndarray:
    """H[b, k, t] = sum_l h[b, l, t] exp(-j 2 pi k delta_f tau[b, l]), k = 0..n_sub-1.

    Dau ra shape (B, n_sub, T), don vi khong thu nguyen (cung don vi voi h).
    """
    k = np.arange(n_sub, dtype=np.float64)
    phase = np.exp(-2j * np.pi * k[None, :, None] * delta_f * tau[:, None, :])  # (B, K, L)
    return np.einsum("bkl,blt->bkt", phase, h)

