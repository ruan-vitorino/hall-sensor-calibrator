"""Tests for hall-sensor-calibrator."""

import numpy as np
from hall_calibrator import export_mcu_lut_header, fit_hall_calibration, kalman_filter_1d


def test_cubic_calibration_beats_linear_on_saturation() -> None:
    b = np.linspace(-80.0, 80.0, 40)
    v = 2.5 + 0.022 * b - 4.0e-7 * (b ** 3)
    lin = fit_hall_calibration(v, b, degree=1)
    cub = fit_hall_calibration(v, b, degree=3)
    assert cub.rmse_mT < lin.rmse_mT
    assert cub.r2_score > 0.999
    assert "hall_adc_to_mT" in export_mcu_lut_header(cub)


def test_kalman_reduces_measurement_noise() -> None:
    rng = np.random.default_rng(0)
    true_sig = np.sin(np.linspace(0, 6.0, 200)) * 20.0
    noisy = true_sig + rng.normal(0.0, 2.5, size=true_sig.shape)
    filt = kalman_filter_1d(noisy, process_var_q=0.4, meas_var_r=6.0)
    assert np.sqrt(np.mean((filt - true_sig) ** 2)) < np.sqrt(np.mean((noisy - true_sig) ** 2))
