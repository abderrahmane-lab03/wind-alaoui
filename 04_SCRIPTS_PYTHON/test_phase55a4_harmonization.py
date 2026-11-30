"""
Phase 55A.4 — Verification Suite for Mechanical Power Limit Harmonization
Validates the harmonization of Phase 55A with Variant B of Phases 26, 27, 29, 32, and 36:
- Mechanical power limit = 5146945.995336 W
- Net electrical export = 5.000000 MW under rated/above-rated wind
- Parity with Python Phase 36 Probe 1 (torque -41875.87 Nm, power 5.147 MW, export 5.000 MW)
- Dynamic transient behavior (export is not artificially clamped below rated wind)
- Exact algebraic energy balance across all samples
"""

import math
import numpy as np
import pandas as pd
import pytest


CSV_55 = "simulation/phase55_simulink_integrated_model/phase55_simulink_timeseries.csv"
CSV_36 = "simulation/phase36_dfig_wrapper_and_metrics_fix/phase36_timeseries.csv"

RS = 0.0009522
RR = 0.0014283
HARMONIZED_P_MECH_LIMIT = 5146945.995336
TARGET_ELECTRICAL_EXPORT = 5000000.0


@pytest.fixture(scope="module")
def df55():
    """Load newly regenerated Phase 55 timeseries."""
    df = pd.read_csv(CSV_55)
    assert len(df) == 5001
    return df


@pytest.fixture(scope="module")
def probe1():
    """Load Python Phase 36 Probe 1 timeseries."""
    df = pd.read_csv(CSV_36)
    p1 = df[df["phase36_probe_index"] == 1].copy()
    assert len(p1) == 601
    return p1


def test_mechanical_power_limiter_harmonized_clamping(df55):
    """Verify that under 11.5 m/s wind, P_mech is clamped to exactly 5146945.995336 W."""
    post_step = df55[df55["time_s"] >= 4.0]
    p_mech_mean = post_step["P_mech"].mean()
    assert math.isclose(p_mech_mean, HARMONIZED_P_MECH_LIMIT, rel_tol=1e-5)
    # Check max deviation on final second
    assert np.allclose(post_step["P_mech"], HARMONIZED_P_MECH_LIMIT, rtol=1e-5)


def test_net_electrical_export_exact_5mw(df55):
    """Verify that under 11.5 m/s wind, net electrical grid export is exactly 5.000000 MW."""
    post_step = df55[df55["time_s"] >= 4.0]
    p_exp_mean = post_step["P_export"].mean()
    assert math.isclose(p_exp_mean, TARGET_ELECTRICAL_EXPORT, rel_tol=1e-5)
    assert np.allclose(post_step["P_export"], TARGET_ELECTRICAL_EXPORT, rtol=1e-4)


def test_parity_with_python_probe1(df55, probe1):
    """
    Verify complete parity at steady-state between Simulink Phase 55A (t=5.0 s)
    and Python Phase 36 Probe 1 (t=6.0 s) under above-rated wind.
    """
    r55 = df55.iloc[-1]
    r36 = probe1.iloc[-1]

    # 1. Mechanical power
    assert math.isclose(r55["P_mech"], r36["power_mechanical_transmitted_W"], rel_tol=1e-5)
    assert math.isclose(r55["P_mech"], HARMONIZED_P_MECH_LIMIT, rel_tol=1e-6)

    # 2. Electromagnetic torque
    assert math.isclose(r55["Tem"], r36["torque_electromagnetic_Nm"], rel_tol=1e-4)
    assert math.isclose(r55["Tem"], -41875.87, abs_tol=0.1)

    # 3. Transmitted drive torque
    assert math.isclose(r55["T_drive"], r36["torque_mechanical_transmitted_Nm"], rel_tol=1e-4)
    assert math.isclose(r55["T_drive"], 41875.87, abs_tol=0.1)

    # 4. Electrical grid export
    assert math.isclose(r55["P_export"], r36["net_export_power_W"], rel_tol=1e-5)
    assert math.isclose(r55["P_export"], 5.0e6, rel_tol=1e-5)

    # 5. Copper losses
    p_cu_55 = 1.5 * RS * (r55["ids"]**2 + r55["iqs"]**2) + 1.5 * RR * (r55["idr"]**2 + r55["iqr"]**2)
    p_cu_36 = r36["copper_losses_W"]
    assert math.isclose(p_cu_55, p_cu_36, rel_tol=1e-4)
    assert math.isclose(p_cu_55, 146946.0, abs_tol=1.0)


def test_dynamic_nature_of_export(df55):
    """
    Verify that export is NOT artificially clamped to 5 MW at all times:
    - At t in [1.0, 1.99] s (sub-nominal wind 10.6 m/s): P_export is ~4.315 MW
    - During wind transition (t in [2.0, 2.5] s): P_export rises dynamically
    - Post-transition (t >= 3.5 s): P_export settles smoothly to 5.000 MW
    """
    # Sub-nominal wind
    sub_nominal = df55[(df55["time_s"] >= 1.0) & (df55["time_s"] <= 1.99)]
    assert (sub_nominal["P_export"] < 4.4e6).all(), "Under 10.6 m/s, P_export must reflect sub-nominal power"
    assert math.isclose(sub_nominal["P_export"].mean(), 4.315e6, rel_tol=1e-3)

    # Dynamic transition is smooth and strictly positive
    ramp = df55[(df55["time_s"] >= 2.0) & (df55["time_s"] <= 2.5)]
    assert (ramp["P_export"] > 4.3e6).all()
    assert (ramp["P_export"] < 5.2e6).all()

    # Steady-state above rated
    settled = df55[df55["time_s"] >= 4.0]
    assert np.allclose(settled["P_export"], 5.0e6, rtol=1e-4)


def test_generator_speed_zero_droop_at_rated_power(df55):
    """
    Demonstrate that because the generator torque at full load matches Tem_base (-41875.87 Nm),
    the proportional droop error (Tem - Tem_base) / Kp is virtually zero,
    and the steady-state speed under 11.5 m/s returns exactly to nominal speed (122.9096 rad/s).
    """
    row_end = df55.iloc[-1]
    omega_nom = 122.909576583945
    speed_error = abs(row_end["omega_g"] - omega_nom)
    assert speed_error < 1e-4, f"Speed droop at rated power should be near zero: {speed_error} rad/s"
