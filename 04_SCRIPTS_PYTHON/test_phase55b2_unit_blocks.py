#!/usr/bin/env python3
"""
test_phase55b2_unit_blocks.py
Independent unit tests for Phase 55B.2 standalone control and aerodynamic blocks:
1. Cp calculation from Cp_NREL5MW_ROSCO_extended.csv with explicit bilinear interpolation.
2. Boundary refusal (out-of-range rejection).
3. Aerodynamic power and torque calculations.
4. Pitch action direction: dCp/dtheta < 0 -> dTaero/dtheta < 0 for Region 3.
5. Pitch actuator dynamics (tau_p=0.1 s), rate limit (+-8 deg/s), and angle limits [0, 90 deg].
6. Pitch anti-windup clamping (DISCON two-stage clamping).
7. DFIG tracking anti-windup integrator convergence.
"""

import math
import sys
import numpy as np
import pandas as pd
from pathlib import Path

# Paths
HERE = Path(__file__).resolve().parent
CSV_PATH = HERE / "Cp_NREL5MW_ROSCO_extended.csv"

def load_rosco_grid():
    df = pd.read_csv(CSV_PATH)
    lambdas = np.sort(df["lambda"].unique())
    pitches = np.sort(df["beta_deg"].unique())
    cp_grid = np.zeros((len(lambdas), len(pitches)))
    for _, row in df.iterrows():
        l_idx = np.where(np.isclose(lambdas, row["lambda"]))[0][0]
        p_idx = np.where(np.isclose(pitches, row["beta_deg"]))[0][0]
        cp_grid[l_idx, p_idx] = row["Cp"]
    return lambdas, pitches, cp_grid

def interpolate_cp(lambda_val, pitch_deg, lambdas, pitches, cp_grid, reject_out_of_bounds=True):
    """Bilinear point-slope interpolation with domain refusal."""
    l_min, l_max = lambdas[0], lambdas[-1]
    p_min, p_max = pitches[0], pitches[-1]
    
    if reject_out_of_bounds:
        tol = 1e-5
        if lambda_val < l_min - tol or lambda_val > l_max + tol:
            raise ValueError(f"Lambda {lambda_val} outside [{l_min}, {l_max}]")
        if pitch_deg < p_min - tol or pitch_deg > p_max + tol:
            raise ValueError(f"Pitch {pitch_deg} outside [{p_min}, {p_max}]")
    
    # Clip to boundary for interpolation index math
    l_clamped = np.clip(lambda_val, l_min, l_max)
    p_clamped = np.clip(pitch_deg, p_min, p_max)
    
    # Find intervals
    i = np.searchsorted(lambdas, l_clamped) - 1
    i = max(0, min(i, len(lambdas) - 2))
    j = np.searchsorted(pitches, p_clamped) - 1
    j = max(0, min(j, len(pitches) - 2))
    
    l1, l2 = lambdas[i], lambdas[i + 1]
    p1, p2 = pitches[j], pitches[j + 1]
    
    t = (l_clamped - l1) / (l2 - l1)
    u = (p_clamped - p1) / (p2 - p1)
    
    cp = (1 - t) * (1 - u) * cp_grid[i, j] + \
         t * (1 - u) * cp_grid[i + 1, j] + \
         (1 - t) * u * cp_grid[i, j + 1] + \
         t * u * cp_grid[i + 1, j + 1]
    return cp

def test_unit_blocks():
    print("=" * 70)
    print("PHASE 55B.2 STANDALONE UNIT TESTS")
    print("=" * 70)
    
    lambdas, pitches, cp_grid = load_rosco_grid()
    print(f"[OK] Loaded ROSCO grid: {len(lambdas)} lambdas ({lambdas[0]} to {lambdas[-1]}), "
          f"{len(pitches)} pitches ({pitches[0]} to {pitches[-1]})")
    
    # -------------------------------------------------------------
    # Test 1: Exact point retrieval
    # -------------------------------------------------------------
    print("\n--- Test 1: Exact Point Retrieval ---")
    test_pts = [(7.5, 0.0, 0.465861), (8.0, 0.0, 0.465005), (5.0, 10.0, 0.223439)]
    for l_val, p_val, expected in test_pts:
        val = interpolate_cp(l_val, p_val, lambdas, pitches, cp_grid)
        diff = abs(val - expected)
        assert diff < 1e-5, f"Mismatch at ({l_val}, {p_val}): {val} vs {expected}"
        print(f"  Cp(lambda={l_val}, beta={p_val}) = {val:.6f} (expected {expected:.6f}, diff={diff:.2e}) -> PASS")
    
    # -------------------------------------------------------------
    # Test 2: Out of domain refusal
    # -------------------------------------------------------------
    print("\n--- Test 2: Out-of-Domain Refusal ---")
    invalid_pts = [(1.5, 0.0), (15.0, 0.0), (7.5, -6.0), (7.5, 35.0)]
    for l_val, p_val in invalid_pts:
        try:
            interpolate_cp(l_val, p_val, lambdas, pitches, cp_grid, reject_out_of_bounds=True)
            print(f"  FAILED: Point ({l_val}, {p_val}) should have been rejected!")
            sys.exit(1)
        except ValueError as e:
            print(f"  Correctly rejected out-of-domain ({l_val}, {p_val}): {e} -> PASS")
            
    # -------------------------------------------------------------
    # Test 3: Aerodynamic power and torque
    # -------------------------------------------------------------
    print("\n--- Test 3: Aerodynamic Power and Torque ---")
    rho = 1.225
    R = 63.0
    A = math.pi * R**2
    v_wind = 11.4
    omega_rot = 122.909577 / 97.0 # 1.267109 rad/s
    lambda_val = omega_rot * R / v_wind # ~ 7.0024
    cp_val = interpolate_cp(lambda_val, 0.0, lambdas, pitches, cp_grid)
    P_aero = 0.5 * rho * A * (v_wind**3) * cp_val
    T_aero_lss = P_aero / omega_rot
    T_aero_hss = T_aero_lss / 97.0
    print(f"  At rated wind 11.4 m/s, beta=0.0 deg:")
    print(f"    lambda = {lambda_val:.4f}, Cp = {cp_val:.6f}")
    print(f"    P_aero = {P_aero / 1e6:.4f} MW")
    print(f"    T_aero_lss = {T_aero_lss:.1f} N.m")
    print(f"    T_aero_hss = {T_aero_hss:.1f} N.m (Target rated ~41876 N.m)")
    assert 4.5e6 < P_aero < 6.0e6, "P_aero out of realistic range"
    print("  -> PASS")

    # -------------------------------------------------------------
    # Test 4: Pitch action direction in Region 3 (dCp/dtheta < 0 for beta >= beta_opt)
    # -------------------------------------------------------------
    print("\n--- Test 4: Pitch Action Direction (dCp/dtheta < 0 for beta >= beta_opt) ---")
    # For wind speeds 12, 15, 18, 20 m/s with rotor at rated speed
    for v in [12.0, 15.0, 18.0, 20.0]:
        lam = omega_rot * R / v
        # In Region 3 operating range, beta >= 5.0 deg (well above beta_opt)
        cp_5 = interpolate_cp(lam, 5.0, lambdas, pitches, cp_grid)
        cp_10 = interpolate_cp(lam, 10.0, lambdas, pitches, cp_grid)
        cp_15 = interpolate_cp(lam, 15.0, lambdas, pitches, cp_grid)
        cp_20 = interpolate_cp(lam, 20.0, lambdas, pitches, cp_grid)
        print(f"  v = {v:4.1f} m/s (lambda={lam:.2f}): Cp(5)={cp_5:.4f} > Cp(10)={cp_10:.4f} > Cp(15)={cp_15:.4f} > Cp(20)={cp_20:.4f}")
        assert cp_5 > cp_10 > cp_15 > cp_20, f"Monotonic decrease violated at v={v}"
    print("  Pitch action direction strictly decreases Cp and aerodynamic torque for beta in operating range [5, 30 deg] -> PASS")

    # -------------------------------------------------------------
    # Test 5: Pitch Actuator Dynamics & Limits
    # -------------------------------------------------------------
    print("\n--- Test 5: Pitch Actuator Dynamics & Limits ---")
    tau_p = 0.10
    rate_limit = 8.0 # deg/s
    dt = 0.001
    
    # Step response from 0 to 20 deg
    theta = 0.0
    theta_cmd = 20.0
    t_history = []
    theta_history = []
    rate_history = []
    
    for k in range(int(3.0 / dt)):
        raw_rate = (theta_cmd - theta) / tau_p
        rate = np.clip(raw_rate, -rate_limit, rate_limit)
        theta = np.clip(theta + rate * dt, 0.0, 90.0)
        t_history.append(k * dt)
        theta_history.append(theta)
        rate_history.append(rate)
        
    max_rate = max(np.abs(rate_history))
    final_theta = theta_history[-1]
    print(f"  Step command: 0 -> 20.0 deg")
    print(f"  Max observed pitch rate: {max_rate:.4f} deg/s (limit: {rate_limit:.1f} deg/s)")
    print(f"  Final pitch angle at t=3.0 s: {final_theta:.4f} deg")
    assert max_rate <= rate_limit + 1e-6, "Rate limit exceeded"
    assert abs(final_theta - 20.0) < 0.01, "Actuator did not reach target within tolerance"
    print("  -> PASS")

    # -------------------------------------------------------------
    # Test 6: Pitch Anti-Windup Clamping (DISCON Two-Stage)
    # -------------------------------------------------------------
    print("\n--- Test 6: DISCON Pitch Anti-Windup Clamping ---")
    Kp0 = 1.0786884
    Ki0 = 0.4622976
    theta_k = 6.302336
    
    # Case A: Negative error (underspeed), theta = 0, u_i = 0
    # Integral must NOT wind down below 0
    x_int = 0.0
    e_omega = -2.0 # rad/s underspeed
    theta_meas = 0.0
    GK = 1.0 / (1.0 + theta_meas / theta_k)
    u_i = GK * Ki0 * x_int
    if (u_i <= 0.0 and e_omega < 0) or (u_i >= 90.0 and e_omega > 0):
        dx_int = 0.0
    else:
        dx_int = e_omega
    assert dx_int == 0.0, "Integrator should be clamped at lower bound"
    print(f"  Underspeed at 0 deg: e_omega={e_omega}, u_i={u_i} -> dx_int={dx_int} (CLAMPED) -> PASS")
    
    # Case B: Positive error (overspeed), theta = 0, u_i = 0
    # Integral must integrate up
    e_omega = +2.0
    if (u_i <= 0.0 and e_omega < 0) or (u_i >= 90.0 and e_omega > 0):
        dx_int = 0.0
    else:
        dx_int = e_omega
    assert dx_int == e_omega, "Integrator should integrate upward"
    print(f"  Overspeed at 0 deg: e_omega={e_omega}, u_i={u_i} -> dx_int={dx_int} (INTEGRATING) -> PASS")

    # Case C: Two-stage saturation test:
    # If u_i = 60 deg, and u_p = 40 deg (strong overspeed)
    # theta_raw = 100 deg -> theta_cmd = 90 deg (saturated).
    # But u_i = 60 < 90 deg -> dx_int MUST CONTINUE INTEGRATING per DISCON.F90!
    u_i = 60.0
    x_int = u_i / (GK * Ki0)
    u_p = 40.0
    theta_raw = u_p + u_i # 100 deg
    theta_cmd = np.clip(theta_raw, 0.0, 90.0) # 90 deg
    if (u_i <= 0.0 and e_omega < 0) or (u_i >= 90.0 and e_omega > 0):
        dx_int = 0.0
    else:
        dx_int = e_omega
    assert theta_cmd == 90.0, "theta_cmd should saturate at 90"
    assert dx_int == e_omega, "dx_int should NOT be clamped because u_i < 90 deg"
    print(f"  Two-stage test: u_i={u_i} deg, u_p={u_p} deg -> theta_raw={theta_raw} deg, theta_cmd={theta_cmd} deg")
    print(f"  Integrator derivative dx_int = {dx_int} (continues integrating as specified) -> PASS")

    # -------------------------------------------------------------
    # Test 7: DFIG Tracking Anti-Windup Stability
    # -------------------------------------------------------------
    print("\n--- Test 7: DFIG Tracking Anti-Windup Stability ---")
    Kp_dfig = 5027.218162
    Ki_dfig = 14274.817003
    Tt_dfig = Kp_dfig / Ki_dfig # 0.3521738 s
    
    # Under Region 3 (w = 1.0, Tem_ref = T_base, raw torque differs)
    # dx_int = e_omega - (1 / (Tt * Ki)) * (Tem_ref - Tem_raw)
    # Since Tem_ref - Tem_raw = T_base - (T_base - Kp*e_omega - Ki*x_int) = Kp*e_omega + Ki*x_int
    # dx_int = e_omega - (1/Kp) * (Kp*e_omega + Ki*x_int) = - (Ki/Kp) * x_int = - x_int / Tt
    x_int_dfig = 5.0 # initial offset
    for _ in range(5000): # 5 seconds at dt = 0.001
        dx = - x_int_dfig / Tt_dfig
        x_int_dfig += dx * 0.001
    print(f"  Initial DFIG x_int = 5.0 rad; after 5 s decay with pole -1/Tt: x_int = {x_int_dfig:.2e} rad")
    assert abs(x_int_dfig) < 1e-5, "DFIG integrator state did not converge to zero"
    print("  -> PASS")

    print("\n" + "=" * 70)
    print("ALL STANDALONE UNIT TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    test_unit_blocks()
