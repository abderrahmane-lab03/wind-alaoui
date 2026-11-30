"""
test_phase55_simulink.py
Automated verification suite for Phase 55A Simulink integrated model.

Tests:
1. File deliverables integrity and SLX size.
2. Timeseries numerical sanity (finite values, no NaNs/Infs, time monotonicity).
3. Physical conventions & sign consistency (Tem <= 0, P_export > 0, P_mech = T_drive * omega_g).
4. Mathematical parity with Python Phase 36 Probe 0 at t = 0 s.
5. Dynamic stability and mechanical power limiter behavior during 10.6 -> 11.5 m/s wind step.
"""

from pathlib import Path
import json
import math
import numpy as np
import pandas as pd
import pytest

PHASE55_DIR = Path(__file__).resolve().parent
SIM_ROOT = PHASE55_DIR.parent

BUILD_SCRIPT = PHASE55_DIR / "build_nrel5mw_dfig_integrated.m"
CONFIG_SCRIPT = PHASE55_DIR / "nrel5mw_dfig_config.m"
RUN_SCRIPT = PHASE55_DIR / "run_phase55_simulation.m"
MODEL_SLX = PHASE55_DIR / "nrel5mw_dfig_integrated.slx"
CSV_PATH = PHASE55_DIR / "phase55_simulink_timeseries.csv"
JSON_PATH = PHASE55_DIR / "phase55_simulink_results.json"


def test_phase55_deliverables_exist():
    """Verify that all Phase 55A code, model, and output artifacts exist."""
    assert BUILD_SCRIPT.is_file(), f"Missing build script: {BUILD_SCRIPT}"
    assert CONFIG_SCRIPT.is_file(), f"Missing config script: {CONFIG_SCRIPT}"
    assert RUN_SCRIPT.is_file(), f"Missing run script: {RUN_SCRIPT}"
    assert MODEL_SLX.is_file(), f"Missing SLX model file: {MODEL_SLX}"
    assert CSV_PATH.is_file(), f"Missing timeseries CSV: {CSV_PATH}"
    assert JSON_PATH.is_file(), f"Missing results JSON: {JSON_PATH}"

    # SLX file size must be non-trivial (> 100 KB)
    slx_size = MODEL_SLX.stat().st_size
    assert slx_size > 100_000, f"SLX file appears incomplete ({slx_size} bytes)"


def test_timeseries_numerical_integrity():
    """Verify that CSV output contains valid, finite, monotonic timeseries data."""
    df = pd.read_csv(CSV_PATH)
    assert len(df) == 5001, f"Expected 5001 rows (5.0s @ 1ms), got {len(df)}"

    required_columns = [
        "time_s", "v_wind", "omega_g", "omega_rot", "Cp", "lambda",
        "P_aero", "P_mech", "T_drive", "Tem", "P_stator", "P_rotor",
        "P_export", "Q_stator", "S_stator", "ids", "iqs", "idr", "iqr",
        "psi_ds", "psi_qs", "psi_dr", "psi_qr", "vdr", "vqr", "slip"
    ]
    for col in required_columns:
        assert col in df.columns, f"Missing column: {col}"
        assert not df[col].isna().any(), f"NaN detected in column {col}"
        assert not np.isinf(df[col]).any(), f"Inf detected in column {col}"

    # Time grid check
    assert df["time_s"].iloc[0] == 0.0
    assert math.isclose(df["time_s"].iloc[-1], 5.0, abs_tol=1e-6)
    diffs = np.diff(df["time_s"].values)
    assert np.all(diffs > 0), "Time must be strictly increasing"
    assert np.allclose(diffs, 0.001, atol=1e-6), "Step size must be exactly 1 ms"


def test_physical_conventions_and_sign_consistency():
    """Verify electrical and mechanical sign conventions across the whole run."""
    df = pd.read_csv(CSV_PATH)

    # 1. Generating mode: Tem <= 0 (braking torque on generator shaft)
    assert (df["Tem"] <= 0.0).all(), "Electromagnetic torque must be non-positive in generation"

    # 2. Net export power: P_export > 0
    assert (df["P_export"] > 0.0).all(), "Net export power must be positive in generation"

    # 3. Electrical power balance: P_export == -(P_stator + P_rotor)
    p_net_calc = -(df["P_stator"] + df["P_rotor"])
    assert np.allclose(df["P_export"], p_net_calc, rtol=1e-6, atol=1.0), "Power export mismatch"

    # 4. Mechanical power identity: P_mech == T_drive * omega_g
    p_mech_calc = df["T_drive"] * df["omega_g"]
    assert np.allclose(df["P_mech"], p_mech_calc, rtol=1e-6, atol=1.0), "P_mech identity mismatch"

    # 5. Gearbox speed identity: omega_rot == omega_g / 97.0
    omega_rot_calc = df["omega_g"] / 97.0
    assert np.allclose(df["omega_rot"], omega_rot_calc, rtol=1e-6), "Gearbox ratio mismatch"


def test_python_phase36_probe0_parity_at_t0():
    """Verify numerical parity of t=0 state with Python Phase 36 Probe 0 values."""
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        res = json.load(f)

    t0 = res["t0_metrics"]

    # Target values from Phase 36 Probe 0
    target_omega_g = 122.90957658394468
    target_Tem = -41875.87443050536
    target_P_export = 4999999.999999949
    target_P_stator = -5202490.374394573
    target_P_rotor = 202490.37439462487
    target_Q_stator = 1681575.5045587092
    target_ids = -6156.25449710518
    target_iqs = -1989.8560145565243
    target_idr = 6369.422404400245
    target_iqr = -335.0972259255973

    # Check tolerances
    assert math.isclose(t0["omega_g_rad_s"], target_omega_g, rel_tol=1e-6)
    assert math.isclose(t0["Tem_Nm"], target_Tem, rel_tol=1e-4)
    assert math.isclose(t0["P_export_W"], target_P_export, rel_tol=1e-4)
    assert math.isclose(t0["P_stator_W"], target_P_stator, rel_tol=1e-4)
    assert math.isclose(t0["P_rotor_W"], target_P_rotor, rel_tol=1e-3)
    assert math.isclose(t0["Q_stator_var"], target_Q_stator, rel_tol=1e-4)

    # Currents
    c_dq = t0["currents_dq_A"]
    assert math.isclose(c_dq[0], target_ids, rel_tol=1e-4)
    assert math.isclose(c_dq[1], target_iqs, rel_tol=1e-4)
    assert math.isclose(c_dq[2], target_idr, rel_tol=1e-4)
    assert math.isclose(c_dq[3], target_iqr, rel_tol=1e-3)


def test_dynamic_stability_and_power_limiter():
    """Verify stability and mechanical power limiter clamping under wind step."""
    df = pd.read_csv(CSV_PATH)

    # 1. Generator speed remains bounded within normal operational band [120, 125] rad/s
    assert (df["omega_g"] >= 120.0).all() and (df["omega_g"] <= 125.0).all(), \
        f"Speed exceeded operational envelope: min={df['omega_g'].min()}, max={df['omega_g'].max()}"

    # 2. Steady-state pre-step (t in [1.5, 1.99]): mechanical acceleration near zero
    pre_step = df[(df["time_s"] >= 1.5) & (df["time_s"] <= 1.99)]
    torque_net = pre_step["T_drive"] + pre_step["Tem"]
    assert np.abs(torque_net).mean() < 50.0, "Pre-step torque balance must be near zero"

    # 3. Post-step wind is 11.5 m/s, raw aero power is ~5.57 MW
    post_step = df[df["time_s"] >= 4.5]
    assert (post_step["v_wind"] == 11.5).all()
    assert (post_step["P_aero"] > 5.5e6).all(), "Aero power at 11.5 m/s should exceed 5.5 MW"

    # 4. Power limiter is active: P_mech clamped to ~5.1469 MW (Harmonized Variant B)
    p_mech_rated = 5146945.995336
    assert np.allclose(post_step["P_mech"], p_mech_rated, rtol=1e-4), \
        f"P_mech not properly clamped: mean={post_step['P_mech'].mean()} vs {p_mech_rated}"

    # 5. Export power clamped exactly to rated electrical grid target (5.0000 MW)
    assert np.allclose(post_step["P_export"], 5.0e6, rtol=1e-4), \
        f"P_export not properly clamped to 5.0 MW: mean={post_step['P_export'].mean()}"


if __name__ == "__main__":
    pytest.main(["-v", str(Path(__file__))])
