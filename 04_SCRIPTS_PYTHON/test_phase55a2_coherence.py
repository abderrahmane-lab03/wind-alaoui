"""
Phase 55A.2 — Automated Coherence & Physical Consistency Verification Suite
Validates the physical consistency, exact mechanical/electrical balances,
Python vs Simulink discrepancies, and modeling hypotheses.
"""

import math
import numpy as np
import pandas as pd
import pytest


PHASE55_CSV = "simulation/phase55_simulink_integrated_model/phase55_simulink_timeseries.csv"
PHASE36_CSV = "simulation/phase36_dfig_wrapper_and_metrics_fix/phase36_timeseries.csv"

# Electrical machine constants (Phase 25 / Phase 55)
RS = 0.0009522  # Stator resistance (Ohm)
RR = 0.0014283  # Rotor resistance referred to stator (Ohm)
J_EQ = 546.4367567222871  # Equivalent HSS inertia (kg*m^2)
GEAR_RATIO = 97.0  # Multiplier ratio


@pytest.fixture(scope="module")
def sim_data():
    """Load Simulink Phase 55A timeseries."""
    df = pd.read_csv(PHASE55_CSV)
    assert len(df) == 5001, f"Expected 5001 rows, got {len(df)}"
    return df


@pytest.fixture(scope="module")
def py_probe0():
    """Load Python Phase 36 Probe 0 timeseries."""
    df = pd.read_csv(PHASE36_CSV)
    p0 = df[df["phase36_probe_index"] == 0].copy()
    assert len(p0) == 601, f"Expected 601 rows for probe 0, got {len(p0)}"
    return p0


@pytest.fixture(scope="module")
def py_probe1():
    """Load Python Phase 36 Probe 1 timeseries (11.6 m/s rated wind)."""
    df = pd.read_csv(PHASE36_CSV)
    p1 = df[df["phase36_probe_index"] == 1].copy()
    assert len(p1) == 601, f"Expected 601 rows for probe 1, got {len(p1)}"
    return p1


# =============================================================================
# 1. Verification of Initial Mechanical Balance & Acceleration (Item 1 & Item 2)
# =============================================================================

def test_initial_mechanical_balance_and_acceleration_python(py_probe0):
    """Verify raw mechanical balance and initial acceleration for Python Probe 0 at t=0."""
    row0 = py_probe0.iloc[0]
    t = row0["time_s"]
    assert t == 0.0, f"Expected t=0.0, got {t}"

    t_drive = row0["torque_mechanical_transmitted_Nm"]
    t_em = row0["torque_electromagnetic_Nm"]
    inertia = row0["generator_equivalent_inertia_kg_m2"]
    accel_logged = row0["mechanical_acceleration_rad_s2"]

    # Expected values from raw CSV
    assert math.isclose(t_drive, 36331.530572, rel_tol=1e-5)
    assert math.isclose(t_em, -41875.874431, rel_tol=1e-5)
    assert math.isclose(inertia, J_EQ, rel_tol=1e-6)

    # Recalculate acceleration
    t_net = t_drive + t_em
    accel_calc = t_net / inertia
    assert math.isclose(accel_calc, accel_logged, rel_tol=1e-9)
    assert math.isclose(accel_calc, -10.146360, rel_tol=1e-5)


def test_initial_mechanical_balance_and_acceleration_simulink(sim_data):
    """Verify raw mechanical balance and initial acceleration for Simulink Phase 55A at t=0."""
    row0 = sim_data.iloc[0]
    t = row0["time_s"]
    assert t == 0.0, f"Expected t=0.0, got {t}"

    t_drive = row0["T_drive"]
    t_em = row0["Tem"]
    omega_g = row0["omega_g"]

    assert math.isclose(omega_g, 122.909577, rel_tol=1e-5)
    assert math.isclose(t_drive, 36018.455251, rel_tol=1e-5)
    assert math.isclose(t_em, -41875.874431, rel_tol=1e-5)

    # Recalculate acceleration
    t_net = t_drive + t_em
    accel_calc = t_net / J_EQ
    assert math.isclose(accel_calc, -10.719301, rel_tol=1e-5)


def test_acceleration_discrepancy_explanation(py_probe0, sim_data):
    """
    Demonstrate that the acceleration difference between -10.7193 and -10.1464 rad/s^2
    is 100% caused by the initial drive torque difference (BEM continuous vs 2D table Cp).
    """
    row0_py = py_probe0.iloc[0]
    row0_sl = sim_data.iloc[0]

    # Torques
    t_drv_py = row0_py["torque_mechanical_transmitted_Nm"]
    t_drv_sl = row0_sl["T_drive"]
    t_em_py = row0_py["torque_electromagnetic_Nm"]
    t_em_sl = row0_sl["Tem"]

    # Tem is identical at t=0 to 1e-10 Nm
    assert math.isclose(t_em_py, t_em_sl, abs_tol=1e-8)

    # Drive torque difference
    delta_t_drv = t_drv_sl - t_drv_py
    assert math.isclose(delta_t_drv, -313.075321, rel_tol=1e-4)

    # Theoretical delta acceleration caused strictly by delta T_drive
    delta_accel_theoretical = delta_t_drv / J_EQ

    # Observed accelerations
    accel_py = (t_drv_py + t_em_py) / J_EQ
    accel_sl = (t_drv_sl + t_em_sl) / J_EQ
    delta_accel_observed = accel_sl - accel_py

    # The difference must match to numerical precision (floating point machine epsilon)
    residual = abs(delta_accel_observed - delta_accel_theoretical)
    assert residual < 1e-12, f"Discrepancy residual non-zero: {residual}"
    assert math.isclose(delta_accel_observed, -0.572941, rel_tol=1e-4)


# =============================================================================
# 2. Verification of Efficiency & Losses at t = 5.0 s (Item 3)
# =============================================================================

def test_efficiency_and_losses_at_t5(sim_data):
    """
    Verify global power and efficiency at t = 5.0 s (high wind 11.5 m/s):
    Harmonized Variant B: P_mech = 5.146946 MW, P_cu = 0.146946 MW, P_export = 5.000000 MW.
    Demonstrate simulated copper-only efficiency of 97.145% yielding exact 5.0 MW export.
    """
    row5 = sim_data.iloc[-1]
    assert row5["time_s"] == 5.0

    p_mech = row5["P_mech"]
    p_exp = row5["P_export"]
    ids, iqs = row5["ids"], row5["iqs"]
    idr, iqr = row5["idr"], row5["iqr"]

    # 1. Mechanical power equals Variant B limit (5146945.995336 W)
    expected_p_limit = 5146945.995336
    assert math.isclose(p_mech, expected_p_limit, rel_tol=1e-9)
    assert math.isclose(p_mech, 5.146946e6, rel_tol=1e-6)

    # 2. Copper losses recalculation (~146.95 kW)
    p_cu_s = 1.5 * RS * (ids**2 + iqs**2)
    p_cu_r = 1.5 * RR * (idr**2 + iqr**2)
    p_cu_tot = p_cu_s + p_cu_r

    assert math.isclose(p_cu_tot, 146946.08, rel_tol=1e-4)
    assert math.isclose(p_cu_tot, 0.146946e6, rel_tol=1e-4)

    # 3. Exported power is exactly 5.000000 MW
    assert math.isclose(p_exp, 5.0e6, rel_tol=1e-5)

    # 4. Exact internal balance: P_mech == P_export + P_cu (at steady state)
    internal_residual = abs(p_mech - (p_exp + p_cu_tot))
    assert internal_residual < 1e-4, f"Steady-state balance residual: {internal_residual} W"

    # 5. Simulated efficiency (~97.145%)
    simulated_efficiency = (p_exp / p_mech) * 100.0
    assert math.isclose(simulated_efficiency, 97.145, abs_tol=0.01)


# =============================================================================
# 3. Verification of Sign Conventions and Reference Shafts (Item 4)
# =============================================================================

def test_shaft_ratio_and_sign_conventions_simulink(sim_data):
    """
    Verify across all 5001 samples:
    1. Kinematic ratio Omega_g == 97.0 * Omega_rot
    2. Power identity P_mech == T_drive * Omega_g
    3. Grid export identity P_export == -(P_stator + P_rotor)
    4. Sign conventions: T_drive >= 0, Tem <= 0, P_export >= 0
    """
    # 1. Shaft ratio
    diff_ratio = np.abs(sim_data["omega_rot"] - sim_data["omega_g"] / GEAR_RATIO)
    assert diff_ratio.max() < 1e-12

    # 2. Mechanical power identity
    diff_pmech = np.abs(sim_data["P_mech"] - sim_data["T_drive"] * sim_data["omega_g"])
    assert diff_pmech.max() < 1e-6

    # 3. Electrical grid export identity
    diff_pexp = np.abs(sim_data["P_export"] - (-(sim_data["P_stator"] + sim_data["P_rotor"])))
    assert diff_pexp.max() < 1e-6

    # 4. Signs
    assert (sim_data["T_drive"] >= 0.0).all(), "T_drive must be non-negative (driving torque)"
    assert (sim_data["Tem"] <= 0.0).all(), "Tem must be non-positive (generating torque)"
    assert (sim_data["P_export"] >= 0.0).all(), "P_export must be positive (grid export)"


# =============================================================================
# 4. Verification of Electromagnetic Energy Storage Rate (Item 4 & 6)
# =============================================================================

def test_complete_electromagnetic_balance_with_magnetic_rate(sim_data):
    """
    Verify that across dynamic transients (e.g., wind ramp at t=2.0-2.5s),
    the apparent difference (P_em - P_cu) - P_export is exactly accounted for
    by the magnetic field energy variation rate dW_mag/dt.
    """
    p_cu = 1.5 * RS * (sim_data["ids"]**2 + sim_data["iqs"]**2) + \
           1.5 * RR * (sim_data["idr"]**2 + sim_data["iqr"]**2)
    p_em = -sim_data["Tem"] * sim_data["omega_g"]

    # Magnetic stored energy: W_mag = 0.75 * (ids*psi_ds + iqs*psi_qs + idr*psi_dr + iqr*psi_qr)
    w_mag = 0.75 * (
        sim_data["ids"] * sim_data["psi_ds"] +
        sim_data["iqs"] * sim_data["psi_qs"] +
        sim_data["idr"] * sim_data["psi_dr"] +
        sim_data["iqr"] * sim_data["psi_qr"]
    )
    # Numerical derivative dW_mag/dt
    dw_mag_dt = np.gradient(w_mag, sim_data["time_s"])

    # Full electromagnetic power balance: P_em - P_cu - dW_mag_dt - P_export == 0
    full_residual = np.abs((p_em - p_cu - dw_mag_dt) - sim_data["P_export"])

    # In steady state (t in [1.0, 1.9]s and t >= 3.0s), magnetic derivative is zero
    # and algebraic residual is virtually 0 (< 1e-6 W)
    steady_mask = (sim_data["time_s"] >= 1.0) & (sim_data["time_s"] <= 1.9)
    assert full_residual[steady_mask].max() < 1e-6
    steady_mask_end = sim_data["time_s"] >= 3.0
    assert full_residual[steady_mask_end].max() < 1e-6

    # During the dynamic ramp, dW_mag/dt reaches ~6.07 kW (harmonized limit) and accounts for the transient
    assert math.isclose(dw_mag_dt.max(), 6075.0, rel_tol=1e-2)

    # Across all 5001 samples, numerical discretization residual from 1ms centered
    # differences (even at non-differentiable ramp corners) is < 250 W (< 0.005% of 5 MW)
    assert full_residual.max() < 250.0, f"Max full electromagnetic residual: {full_residual.max()} W"
    max_rel_error_pct = (full_residual.max() / 5.0e6) * 100.0
    assert max_rel_error_pct < 0.005, f"Relative energy error too high: {max_rel_error_pct}%"


# =============================================================================
# 5. Verification of Python vs Simulink Steady-State Discrepancies (Item 5)
# =============================================================================

def test_python_simulink_steady_state_discrepancies(py_probe0, sim_data):
    """
    Verify steady-state discrepancies at t = 1.99 s under nominal wind (10.6 m/s):
    - Generator speed error: |Delta omega| / omega_ref <= 0.5% (droop due to P-only control)
    - Drive torque error: |Delta T_drive| / T_drive <= 1.0% (Cp discretization)
    - Transmitted power error: |Delta P_mech| / P_mech <= 1.0%
    """
    # Sample at t = 1.99 s
    r_py = py_probe0[np.isclose(py_probe0["time_s"], 1.99)].iloc[0]
    r_sl = sim_data[np.isclose(sim_data["time_s"], 1.99)].iloc[0]

    # Generator speed: Droop of ~0.24% in Simulink
    omega_py = r_py["generator_speed_rad_s"]
    omega_sl = r_sl["omega_g"]
    delta_omega_pct = abs(omega_sl - omega_py) / omega_py * 100.0
    assert delta_omega_pct < 0.5, f"Speed discrepancy too large: {delta_omega_pct}%"
    assert math.isclose(delta_omega_pct, 0.24, abs_tol=0.05)

    # Drive torque: ~0.64% difference due to Cp table vs BEM
    t_drv_py = r_py["torque_mechanical_transmitted_Nm"]
    t_drv_sl = r_sl["T_drive"]
    delta_tdrv_pct = abs(t_drv_sl - t_drv_py) / t_drv_py * 100.0
    assert delta_tdrv_pct < 1.0, f"Drive torque discrepancy too large: {delta_tdrv_pct}%"
    assert math.isclose(delta_tdrv_pct, 0.64, abs_tol=0.05)

    # Transmitted mechanical power: ~0.87% difference
    p_mech_py = r_py["power_mechanical_transmitted_W"]
    p_mech_sl = r_sl["P_mech"]
    delta_pmech_pct = abs(p_mech_sl - p_mech_py) / p_mech_py * 100.0
    assert delta_pmech_pct < 1.0, f"Mechanical power discrepancy too large: {delta_pmech_pct}%"
    assert math.isclose(delta_pmech_pct, 0.87, abs_tol=0.05)
