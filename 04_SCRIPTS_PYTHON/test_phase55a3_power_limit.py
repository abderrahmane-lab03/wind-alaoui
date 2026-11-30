"""
Phase 55A.3 — Verification Test Suite for Efficiency, Losses and Power Limiting
Validates the origins of GenEff=0.944, the 5 distinct power components,
the energy balance at key timestamps, and the mechanical vs electrical 5 MW limit.
"""

import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
import pytest


PHASE55_CSV = "simulation/phase55_simulink_integrated_model/phase55_simulink_timeseries.csv"
PHASE36_CSV = "simulation/phase36_dfig_wrapper_and_metrics_fix/phase36_timeseries.csv"
PHASE25_JSON = "simulation/phase25_dfig_reference_design/phase25_parameters.json"
PHASE25_RESULTS = "simulation/phase25_dfig_reference_design/phase25_results.json"

RS = 0.0009522
RR = 0.0014283
OMEGA_NOM = 122.909576583945
T_EM_NOM_5MW = -41875.8744305054


@pytest.fixture(scope="module")
def sim_timeseries():
    """Load Phase 55A timeseries."""
    df = pd.read_csv(PHASE55_CSV)
    assert len(df) == 5001
    return df


@pytest.fixture(scope="module")
def py_probe1():
    """Load Phase 36 Probe 1 (above-rated wind 11.6 m/s)."""
    df = pd.read_csv(PHASE36_CSV)
    p1 = df[df["phase36_probe_index"] == 1].copy()
    assert len(p1) == 601
    return p1


# =============================================================================
# 1. Verification of the Origin and Historical Sourcing of GenEff = 0.944
# =============================================================================

def test_sourcing_of_geneff_0944():
    """Verify that GenEff=0.944 is sourced from Jonkman Table 5-1 and Phase 25."""
    with open(PHASE25_JSON, "r") as f:
        p25 = json.load(f)

    turb = p25["design"]["turbine_reference"]
    assert turb["rated_active_power_W"] == 5000000.0
    assert turb["generator_efficiency"] == 0.944
    assert "94.4%" in turb["efficiency_note"]
    assert "Table 5-1" in turb["efficiency_note"]

    # Verify that Phase 25 results explicitly computed the unallocated loss budget
    with open(PHASE25_RESULTS, "r") as f:
        r25 = json.load(f)

    stat = r25["stationary_operating_point"]
    assert math.isclose(stat["loss_budget_from_efficiency_reference_W"], 296610.169, rel_tol=1e-4)
    assert math.isclose(stat["copper_losses_W"], 155183.319, rel_tol=1e-4)
    assert math.isclose(stat["unallocated_loss_budget_W"], 141426.851, rel_tol=1e-4)
    assert math.isclose(stat["net_active_export_W"], 5141426.851, rel_tol=1e-4)


# =============================================================================
# 2. Distinction of the 5 Power Components at t = 5.0 s (High Wind 11.5 m/s)
# =============================================================================

def test_five_power_components_at_t5(sim_timeseries):
    """
    Recalculate and distinguish the 5 distinct power components at t = 5.0 s:
    1. P_mech: mechanical shaft power transmitted by gearbox
    2. P_em: electromechanical power converted across air-gap
    3. P_cu: copper Joule losses in stator & rotor windings
    4. P_omitted: unmodeled complementary losses (iron, friction, converter)
    5. P_export: net active electrical power exported to the grid
    """
    row5 = sim_timeseries.iloc[-1]
    assert row5["time_s"] == 5.0

    # 1. P_mech harmonized to Variant B limit (5146945.995336 W)
    p_mech = row5["P_mech"]
    assert math.isclose(p_mech, 5146945.995336, rel_tol=1e-9)

    # 2. P_em
    p_em = -row5["Tem"] * row5["omega_g"]
    assert math.isclose(p_em, p_mech, rel_tol=1e-9)  # In steady-state, P_em == P_mech

    # 3. P_cu (~146.95 kW)
    ids, iqs = row5["ids"], row5["iqs"]
    idr, iqr = row5["idr"], row5["iqr"]
    p_cu_s = 1.5 * RS * (ids**2 + iqs**2)
    p_cu_r = 1.5 * RR * (idr**2 + iqr**2)
    p_cu_tot = p_cu_s + p_cu_r
    assert math.isclose(p_cu_tot, 146946.08, rel_tol=1e-4)

    # 4. P_export is exactly 5.000000 MW
    p_export = row5["P_export"]
    assert math.isclose(p_export, 5.0e6, rel_tol=1e-5)

    # Verify algebraic balance: P_export == P_em - P_cu
    assert abs(p_export - (p_em - p_cu_tot)) < 1e-4

    # 5. Demonstrated parity with electrical target: excess is 0.0 W
    export_excess = abs(p_export - 5.0e6)
    assert export_excess < 1.0  # Under 1 Watt out of 5 MW (< 2e-7 relative)


# =============================================================================
# 3. Electrical vs Mechanical Sizing: Python Variant B Reference
# =============================================================================

def test_variant_b_parity_with_python_probe1(py_probe1):
    """
    Demonstrate that Python Phase 26/36 Variant B sizes the mechanical power
    limit to 5.146946 MW so that electrical grid export is exactly 5.000000 MW.
    """
    row_end = py_probe1.iloc[-1]
    assert row_end["wind_speed_ms"] == 11.6

    p_mech_py = row_end["power_mechanical_transmitted_W"]
    p_exp_py = row_end["net_export_power_W"]
    p_cu_py = row_end["copper_losses_W"]
    t_drv_py = row_end["torque_mechanical_transmitted_Nm"]
    t_em_py = row_end["torque_electromagnetic_Nm"]
    omega_py = row_end["generator_speed_rad_s"]

    # Target electrical export is exactly 5.0 MW
    assert math.isclose(p_exp_py, 5.0e6, rel_tol=1e-6)

    # Copper losses are ~146.95 kW
    assert math.isclose(p_cu_py, 146945.995, rel_tol=1e-4)

    # Mechanical power is exactly P_export + P_cu = 5.146946 MW
    expected_p_mech = 5.0e6 + 146945.995336
    assert math.isclose(p_mech_py, expected_p_mech, rel_tol=1e-6)
    assert math.isclose(p_mech_py, 5146945.995336, rel_tol=1e-6)

    # Torque is -41875.87 Nm
    assert math.isclose(t_em_py, -41875.874431, rel_tol=1e-5)
    assert math.isclose(t_drv_py, 41875.874431, rel_tol=1e-5)

    # Simulated electrical efficiency
    simulated_eff = (p_exp_py / p_mech_py) * 100.0
    assert math.isclose(simulated_eff, 97.145, abs_tol=0.01)


# =============================================================================
# 4. Energy Balance at Multiple Operating Points
# =============================================================================

def test_energy_balance_across_regimes(sim_timeseries):
    """
    Verify exact power conservation across all simulation regimes:
    P_mech - P_cu - dW_mag/dt == P_export
    """
    # Test at t = 1.0 s, 1.99 s, 4.0 s, 5.0 s
    test_times = [1.0, 1.99, 4.0, 5.0]
    for t in test_times:
        row = sim_timeseries[np.isclose(sim_timeseries["time_s"], t)].iloc[0]
        p_cu = 1.5 * RS * (row["ids"]**2 + row["iqs"]**2) + \
               1.5 * RR * (row["idr"]**2 + row["iqr"]**2)
        p_em = -row["Tem"] * row["omega_g"]
        p_export = row["P_export"]

        residual = abs((p_em - p_cu) - p_export)
        assert residual < 1e-4, f"Steady-state residual non-zero at t={t}: {residual} W"
