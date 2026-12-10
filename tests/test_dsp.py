import numpy as np
import pytest
from assetopsbench.dsp import analyze_frame


def test_extracts_expected_frequency_for_sine_wave():
    rate = 48_000
    t = np.arange(4096) / rate
    result = analyze_frame(0.5 * np.sin(2 * np.pi * 1500 * t), sample_rate_hz=rate)
    assert result["feature_version"] == "aob-dsp-1.0"
    assert abs(result["dominant_frequency_hz"] - 1500) < 20
    assert 0 < result["rms"] < 1
    assert result["sample_rate_hz"] == 48_000


def test_rejects_nonfinite_samples():
    with pytest.raises(ValueError, match="NaN or infinite"):
        analyze_frame([0.0] * 40 + [float("nan")])


def test_rejects_wrong_sample_rate():
    with pytest.raises(ValueError, match="does not match"):
        analyze_frame([0.0] * 64, sample_rate_hz=44_100)


def test_rejects_too_short_frame():
    with pytest.raises(ValueError, match="at least 32"):
        analyze_frame([0.0] * 12)
