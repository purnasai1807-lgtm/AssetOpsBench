"""Offline, deterministic signal feature extraction for benchmark recordings.

This module is not a real-time protection path and does not classify faults.
Input samples must be calibrated/normalized by the acquisition pipeline before
interpreting amplitudes across sensors.
"""
from __future__ import annotations

from typing import Sequence
import numpy as np


def analyze_frame(
    samples: Sequence[float],
    *,
    sample_rate_hz: int = 48_000,
    expected_sample_rate_hz: int = 48_000,
) -> dict[str, float | int | str]:
    """Return reproducible time/frequency features for one finite PCM frame."""
    if sample_rate_hz <= 0 or expected_sample_rate_hz <= 0:
        raise ValueError("sample rates must be positive")
    if sample_rate_hz != expected_sample_rate_hz:
        raise ValueError("sample rate does not match the configured acquisition rate")
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim != 1 or x.size < 32:
        raise ValueError("frame must be a one-dimensional sequence of at least 32 samples")
    if not np.isfinite(x).all():
        raise ValueError("frame contains NaN or infinite samples")

    mean = float(np.mean(x))
    centered = x - mean
    rms = float(np.sqrt(np.mean(centered ** 2)))
    peak = float(np.max(np.abs(centered)))
    crest = peak / rms if rms > 0 else 0.0
    variance = float(np.mean(centered ** 2))
    kurtosis = float(np.mean(centered ** 4) / (variance ** 2)) if variance > 0 else 0.0

    windowed = centered * np.hanning(x.size)
    spectrum = np.abs(np.fft.rfft(windowed))
    power = spectrum ** 2
    frequencies = np.fft.rfftfreq(x.size, d=1.0 / sample_rate_hz)
    total_power = float(np.sum(power))
    if total_power > 0:
        centroid = float(np.sum(frequencies * power) / total_power)
        normalized = power / total_power
        positive = normalized[normalized > 0]
        spectral_flatness = float(np.exp(np.mean(np.log(positive))) / np.mean(normalized)) if positive.size else 0.0
        dominant_frequency = float(frequencies[int(np.argmax(power))])
    else:
        centroid = spectral_flatness = dominant_frequency = 0.0

    nyquist = sample_rate_hz / 2.0
    bands = ((0, 500), (500, 2_000), (2_000, 8_000), (8_000, nyquist))
    result: dict[str, float | int | str] = {
        "feature_version": "aob-dsp-1.0",
        "sample_count": int(x.size),
        "sample_rate_hz": int(sample_rate_hz),
        "duration_ms": float(x.size / sample_rate_hz * 1000.0),
        "mean": mean,
        "rms": rms,
        "peak": peak,
        "crest_factor": crest,
        "kurtosis": kurtosis,
        "spectral_centroid_hz": centroid,
        "spectral_flatness": spectral_flatness,
        "dominant_frequency_hz": dominant_frequency,
    }
    for low, high in bands:
        mask = (frequencies >= low) & (frequencies < high if high < nyquist else frequencies <= high)
        band_power = float(np.sum(power[mask]))
        result[f"band_power_{low}_{int(high)}_hz"] = band_power / total_power if total_power > 0 else 0.0
    return result
