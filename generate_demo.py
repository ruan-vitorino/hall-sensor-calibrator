"""Generate calibration & 1D Kalman filtering demo plot + MCU LUT header."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from hall_calibrator import export_mcu_lut_header, fit_hall_calibration, kalman_filter_1d

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "figure.facecolor": "#0d1117",
        "axes.facecolor": "#161b22",
        "axes.edgecolor": "#30363d",
        "axes.labelcolor": "#e6edf3",
        "text.color": "#e6edf3",
        "xtick.color": "#8b949e",
        "ytick.color": "#8b949e",
        "grid.color": "#21262d",
        "legend.facecolor": "#161b22",
        "legend.edgecolor": "#30363d",
    }
)

rng = np.random.default_rng(42)
# Realistic SS49E / A1302 Hall sensor sweep with mild magnetic saturation at extremes
b_true = np.linspace(-80.0, 80.0, 45)
v_ideal = 2.5 + 0.022 * b_true - 3.8e-7 * (b_true ** 3)
v_meas = v_ideal + rng.normal(0.0, 0.012, size=b_true.shape)

lin_model = fit_hall_calibration(v_meas, b_true, degree=1)
poly_model = fit_hall_calibration(v_meas, b_true, degree=3)

# Dynamic sensor stream with ADC quantization + Gaussian noise
t = np.linspace(0, 4.0, 400)
b_stream_true = 45.0 * np.sin(2.0 * np.pi * 0.35 * t) + 10.0 * np.cos(2.0 * np.pi * 0.8 * t)
v_stream = 2.5 + 0.022 * b_stream_true - 3.8e-7 * (b_stream_true ** 3) + rng.normal(0.0, 0.075, size=t.shape)
b_raw = poly_model.predict(v_stream)
b_kalman = kalman_filter_1d(b_raw, process_var_q=2.2, meas_var_r=12.0)

rmse_raw = float(np.sqrt(np.mean((b_raw - b_stream_true) ** 2)))
rmse_kf = float(np.sqrt(np.mean((b_kalman - b_stream_true) ** 2)))

fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
v_dense = np.linspace(v_meas.min(), v_meas.max(), 200)
axes[0].scatter(v_meas, b_true, color="#8b949e", s=22, label="Bench Measurements")
axes[0].plot(v_dense, lin_model.predict(v_dense), "--", color="#f0883e", lw=1.8, label=f"Linear Fit (RMSE={lin_model.rmse_mT:.2f} mT)")
axes[0].plot(v_dense, poly_model.predict(v_dense), color="#3fb950", lw=2.2, label=f"Cubic Fit (RMSE={poly_model.rmse_mT:.2f} mT)")
axes[0].set_title("Hall Sensor Nonlinear Calibration Curve", fontweight="bold")
axes[0].set_xlabel("Sensor Output Voltage [V]")
axes[0].set_ylabel("Magnetic Flux Density B [mT]")
axes[0].grid(True, alpha=0.5)
axes[0].legend()

axes[1].plot(t, b_raw, color="#8b949e", alpha=0.65, lw=1.0, label=f"Raw ADC Stream (RMSE={rmse_raw:.2f} mT)")
axes[1].plot(t, b_stream_true, color="#58a6ff", lw=2.0, label="True Flux Density")
axes[1].plot(t, b_kalman, "--", color="#3fb950", lw=2.0, label=f"1D Kalman Filtered (RMSE={rmse_kf:.2f} mT)")
axes[1].set_title("Real-Time 1D Kalman Noise Rejection", fontweight="bold")
axes[1].set_xlabel("Time [s]")
axes[1].set_ylabel("Magnetic Flux Density B [mT]")
axes[1].grid(True, alpha=0.5)
axes[1].legend()

fig.tight_layout()
fig.savefig(ASSETS / "hall_calibration_kalman.png", dpi=150)
plt.close(fig)

(ROOT / "examples").mkdir(exist_ok=True)
(ROOT / "examples" / "hall_sensor_lut.h").write_text(export_mcu_lut_header(poly_model), encoding="utf-8")
print(f"Linear RMSE={lin_model.rmse_mT} mT | Cubic RMSE={poly_model.rmse_mT} mT | Raw Stream RMSE={rmse_raw:.2f} mT -> Kalman RMSE={rmse_kf:.2f} mT")
