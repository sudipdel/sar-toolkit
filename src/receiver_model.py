"""Version B receiver & V1 data-link model for sar-toolkit."""
from pathlib import Path
import numpy as np


def load_measured_ac(npz_path):
    d = np.load(npz_path)
    return d["f_ac"], d["H_nom"], d["H_p5"]


def _interp_H(freqs_pos, f_ac, H_ac):
    """Interpolates complex H(f) onto positive FFT frequencies (handles DC cleanly)."""
    re = np.interp(freqs_pos, f_ac, np.real(H_ac), left=np.real(H_ac[0]), right=np.real(H_ac[-1]))
    im = np.interp(freqs_pos, f_ac, np.imag(H_ac), left=np.imag(H_ac[0]), right=np.imag(H_ac[-1]))
    H = re + 1j * im
    H[0] = 0.0  # AC-coupled input/output caps block DC
    return H


def apply_adc(x, bits=12, v_fs=2.5):
    """Uniform mid-rise ADC quantization with full-scale rail saturation."""
    x_clip = np.clip(x, -v_fs, v_fs)
    levels = 2 ** bits
    lsb = (2.0 * v_fs) / levels
    return np.round(x_clip / lsb) * lsb


def apply_datalink_ber(x, bits=12, v_fs=2.5, ber=0.0, seed=42):
    """Passes quantized ADC echo words through a BSC wireless data link at given BER."""
    if ber <= 0.0:
        return apply_adc(x, bits=bits, v_fs=v_fs), 0
    rng = np.random.default_rng(seed)
    x_clip = np.clip(x, -v_fs, v_fs)
    levels = 2 ** bits
    codes = np.round((x_clip + v_fs) / (2.0 * v_fs) * (levels - 1)).astype(np.int32)
    codes = np.clip(codes, 0, levels - 1)

    # Flip bits independently with probability = ber
    n_flips_total = 0
    for b in range(bits):
        flips = rng.random(codes.shape) < ber
        codes ^= (flips.astype(np.int32) << b)
        n_flips_total += int(np.sum(flips))

    x_rx = (codes / (levels - 1)) * (2.0 * v_fs) - v_fs
    return x_rx, n_flips_total


def apply_receiver(
    x_volts,
    fs_Hz,
    mode="circuit",
    f_ac=None,
    H_ac=None,
    gain_scale=1.0,
    v_clip_pos=None,
    v_clip_neg=None,
    noise_rms_v=0.0,
    dc_offset_v=0.0,
    remove_dc=False,
    adc_bits=None,
    adc_vfs=2.5,
    ber=0.0,
    seed=42,
):
    """
    Applies ideal (Version A) or circuit-measured (Version B) receiver chain.
    If mode == "ideal" (or f_ac is None), returns exact copy (unity bypass).
    """
    x = np.asarray(x_volts, dtype=np.float64).copy()
    if mode == "ideal":
        return x

    # 1) Linear filtering using exact measured Ngspice H(f)
    if f_ac is not None and H_ac is not None:
        n = len(x)
        freqs = np.fft.rfftfreq(n, 1.0 / fs_Hz)
        H = _interp_H(freqs, f_ac, H_ac) * gain_scale
        x = np.fft.irfft(np.fft.rfft(x) * H, n=n)
    else:
        x = x * gain_scale

    # 2) Optional LO leakage / DC offset + optional DC blocking
    if dc_offset_v != 0.0:
        x = x + dc_offset_v
    if remove_dc:
        x = x - np.mean(x)

    # 3) Optional Friis thermal noise floor
    if noise_rms_v > 0.0:
        rng = np.random.default_rng(seed)
        x = x + rng.normal(0.0, noise_rms_v, size=x.shape)

    # 4) Supply-rail clipping
    if v_clip_pos is not None or v_clip_neg is not None:
        lo = -np.inf if v_clip_neg is None else v_clip_neg
        hi =  np.inf if v_clip_pos is None else v_clip_pos
        x = np.clip(x, lo, hi)

    # 5) Optional ADC quantization + wireless data-link BER
    if adc_bits is not None:
        if ber > 0.0:
            x, _ = apply_datalink_ber(x, bits=adc_bits, v_fs=adc_vfs, ber=ber, seed=seed)
        else:
            x = apply_adc(x, bits=adc_bits, v_fs=adc_vfs)
    return x
