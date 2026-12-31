# Hall-Effect Sensor Calibration & 1D Kalman Filter Toolkit

**Benchtop calibration, nonlinear polynomial linearization, real-time 1D Kalman filtering, and automatic C Look-Up Table (`.h`) export for linear Hall-effect sensors (SS49E / A1302) and analog transducers.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## Why It Matters in Hardware Projects

Linear Hall-effect sensors exhibit nonlinear saturation near magnetic flux extremes and noisy ADC readings on microcontrollers. This toolkit automates the full lab-to-firmware workflow:

1. **Polynomial Calibration (`fit_hall_calibration`)**: Fits linear and cubic calibration curves mapping measured sensor voltage $[V]$ to magnetic flux density $B\,[\text{mT}]$, reporting RMSE, max residual error, and $R^2$.
2. **Real-Time 1D Kalman Filter (`kalman_filter_1d`)**: Suppresses broadband ADC quantization and electromagnetic noise without heavy phase lag.
3. **Microcontroller LUT Export (`export_mcu_lut_header`)**: Generates a zero-dependency C header (`examples/hall_sensor_lut.h`) with linear interpolation (`hall_adc_to_mT()`) for 10-bit or 12-bit MCUs.

## Verified Demo Results

- **Calibration Accuracy**: Linear RMSE `1.60 mT` → Cubic Polynomial RMSE **`0.52 mT`** (`3.1x` error reduction)
- **Dynamic Noise Rejection**: Raw ADC Stream RMSE `3.55 mT` → 1D Kalman Filtered RMSE **`2.11 mT`** (`40.6%` noise reduction)

![Hall Calibration and Kalman Filtering](assets/hall_calibration_kalman.png)

## Quickstart

```bash
pip install -r requirements.txt

# Generate calibration curves, Kalman comparison plot, and C LUT header
python generate_demo.py

# Run unit tests
pytest -v
```

## Author

**Ruan Vitorino Souza** — Control & Automation Engineering @ IFMS (Brazil).
