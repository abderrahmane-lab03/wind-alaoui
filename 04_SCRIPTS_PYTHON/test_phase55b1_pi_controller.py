"""
Automated Pytest Suite for Phase 55B.1 PI Speed Regulation in Integrated Simulink Model.
"""

import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

HERE = Path(__file__).resolve().parent
SIM_ROOT = HERE.parent

CSV_VAR = HERE / "phase55b_simulink_timeseries_variable.csv"
CSV_SUB = HERE / "phase55b_simulink_timeseries_subnominal.csv"
CSV_NOM = HERE / "phase55b_simulink_timeseries_nominal.csv"
CSV_DEF = HERE / "phase55b_simulink_timeseries.csv"
JSON_RES = HERE / "phase55b_simulink_results.json"
MODEL_SLX = HERE / "nrel5mw_dfig_pi_integrated.slx"
PLOT_PNG = HERE / "phase55b1_comparison_plots.png"
CSV_P55A = SIM_ROOT / "phase55_simulink_timeseries.csv"


def test_deliverable_files_exist_and_nonempty():
    """Verify all Phase 55B.1 deliverables exist and are non-empty."""
    required_files = [
        MODEL_SLX,
        HERE / "build_nrel5mw_dfig_pi_integrated.m",
        HERE / "nrel5mw_dfig_config.m",
        HERE / "run_phase55b_simulation.m",
        CSV_VAR,
        CSV_SUB,
        CSV_NOM,
        CSV_DEF,
        JSON_RES,
        PLOT_PNG,
    ]
    for f in required_files:
        assert f.is_file(), f"Missing required file: {f.name}"
        assert f.stat().st_size > 0, f"File is empty: {f.name}"


def test_initial_continuity_zero_torque_jump():
    """Verify perfect continuity at t=0 with zero initial torque jump."""
    df = pd.read_csv(CSV_VAR)
    row0 = df.iloc[0]
    
    omega_ref = 122.909577
    T_base = -41875.8744
    
    assert abs(row0["omega_g"] - omega_ref) < 1e-4, f"Initial omega_g mismatch: {row0['omega_g']}"
    assert abs(row0["Tem"] - T_base) < 0.05, f"Initial Tem mismatch: {row0['Tem']}"
    assert abs(row0["P_export"] - 5.0e6) < 1.0, f"Initial P_export mismatch: {row0['P_export']}"
    
    with open(JSON_RES, encoding="utf-8") as f:
        data = json.load(f)
    assert data["startup_metrics"]["initial_torque_jump_Nm"] < 0.001


def test_statisme_reduction_under_subnominal_wind():
    """Verify zero-error permanent tracking under 10.6 m/s wind (>90% reduction vs Phase 55A.4)."""
    df_sub = pd.read_csv(CSV_SUB)
    omega_ref = 122.909577
    
    # End of simulation (t = 5.0 s)
    omega_end = df_sub.iloc[-1]["omega_g"]
    error_pi = abs(omega_end - omega_ref)
    
    # Phase 55A.4 error was ~0.2961 rad/s
    error_p = 0.2961
    reduction_pct = (1.0 - error_pi / error_p) * 100.0
    
    assert error_pi < 0.02, f"PI speed error at 10.6 m/s too large: {error_pi:.6f} rad/s"
    assert reduction_pct > 90.0, f"Statisme reduction insufficient: {reduction_pct:.2f}%"


def test_closed_loop_stability_under_wind_step():
    """Verify dynamic stability, bounded overshoot, and integral convergence during wind step."""
    df_var = pd.read_csv(CSV_VAR)
    omega_ref = 122.909577
    
    # Check no NaN or Inf
    assert not df_var.isna().any().any(), "Timeseries contains NaN"
    assert np.all(np.isfinite(df_var.values)), "Timeseries contains Inf"
    
    # Transient overshoot after t=2.0s
    post_step = df_var[df_var["time_s"] >= 2.0]
    max_speed = post_step["omega_g"].max()
    overshoot_rad_s = max_speed - omega_ref
    overshoot_pct = (overshoot_rad_s / omega_ref) * 100.0
    
    assert overshoot_rad_s < 0.5, f"Overshoot too high: {overshoot_rad_s:.4f} rad/s"
    assert overshoot_pct < 0.5, f"Overshoot percentage too high: {overshoot_pct:.4f}%"
    
    # Integral state boundedness
    assert np.all(np.abs(df_var["int_state"]) < 10.0), "Integrator state drifted excessively"


def test_mechanical_power_identity():
    """Verify P_mech = T_drive * Omega_g identity across all scenarios."""
    for csv_file in [CSV_VAR, CSV_SUB, CSV_NOM]:
        df = pd.read_csv(csv_file)
        expected_pmech = df["T_drive"] * df["omega_g"]
        pmech_diff = np.abs(df["P_mech"] - expected_pmech)
        max_err = pmech_diff.max()
        assert max_err < 1e-4, f"P_mech identity violated in {csv_file.name}: max diff = {max_err}"


def test_rated_mechanical_and_electrical_power_balance():
    """Verify rated power limiting and steady-state electrical energy balance (P_mech = P_export + P_cu)."""
    df_nom = pd.read_csv(CSV_NOM)
    row_end = df_nom.iloc[-1]
    
    P_mech_limit = 5146945.995336
    P_mech = row_end["P_mech"]
    P_export = row_end["P_export"]
    
    # Rated mechanical power capped at 5.147 MW
    assert abs(P_mech - P_mech_limit) < 10.0, f"P_mech not at rated limit: {P_mech}"
    
    # Net export power at 5.000 MW
    assert abs(P_export - 5.0e6) < 5000.0, f"P_export not at rated 5 MW: {P_export}"
    
    # Electrical copper losses
    Rs = 0.012 * 0.07935
    Rr = 0.018 * 0.07935
    P_cu = 1.5 * (Rs * (row_end["ids"]**2 + row_end["iqs"]**2) + Rr * (row_end["idr"]**2 + row_end["iqr"]**2))
    
    # Balance: P_mech = P_export + P_cu
    balance_diff = abs(P_mech - (P_export + P_cu))
    assert balance_diff < 50.0, f"Energy balance discrepancy too high: {balance_diff:.2f} W"


def test_antiwindup_clamping_integrity():
    """Verify anti-windup clamping limits and torque bounds."""
    for csv_file in [CSV_VAR, CSV_SUB, CSV_NOM]:
        df = pd.read_csv(csv_file)
        assert np.all(df["int_state"] >= -50.0) and np.all(df["int_state"] <= 50.0), "Integrator violated saturation bounds"
        # Generator mode: Tem should stay negative (braking) and above pull-out limit
        assert np.all(df["Tem"] <= 0.0), "Torque entered motoring region"
        assert np.all(df["Tem"] >= -47402.9), "Torque exceeded pull-out limit"


def test_comparison_with_phase55a4():
    """Verify Phase 55B.1 strictly improves on Phase 55A.4 speed tracking error."""
    assert CSV_P55A.is_file(), "Phase 55A.4 reference CSV missing"
    df_p55a = pd.read_csv(CSV_P55A)
    df_p55b = pd.read_csv(CSV_VAR)
    
    omega_ref = 122.909577
    # At t=1.999s (before step)
    idx_pre = (df_p55b["time_s"] - 1.999).abs().idxmin()
    err_p55a = abs(df_p55a.iloc[idx_pre]["omega_g"] - omega_ref)
    err_p55b = abs(df_p55b.iloc[idx_pre]["omega_g"] - omega_ref)
    
    assert err_p55b < err_p55a, f"Phase 55B.1 error ({err_p55b}) not lower than Phase 55A.4 error ({err_p55a})"
