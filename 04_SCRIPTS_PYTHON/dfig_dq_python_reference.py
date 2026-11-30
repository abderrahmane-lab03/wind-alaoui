"""Export an operating point from the existing Python DFIG solver as JSON."""

import argparse
import json
from pathlib import Path

import numpy as np

from dfig_model import (
    build_provisional_parameters,
    currents_from_fluxes,
    dfig_derivatives,
    fluxes_from_currents,
)
from dfig_power_control_experimental import solve_power_operating_point


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    parameters = build_provisional_parameters()
    point = solve_power_operating_point(
        active_export_W=1.0e6,
        stator_reactive_absorption_var=0.0,
        generator_speed_rpm=1176.0,
        parameters=parameters,
    )
    omega_s = 2.0 * np.pi * 60.0
    omega_m = point.generator_speed_rpm * 2.0 * np.pi / 60.0
    voltages = {
        "v_ds": 0.0,
        "v_qs": np.sqrt(2.0 / 3.0) * 575.0,
        "v_dr": point.v_dr_V,
        "v_qr": point.v_qr_V,
        "omega_s": omega_s,
        "omega_m": omega_m,
    }
    electrical_residual = dfig_derivatives(
        0.0, point.psi_Wb, voltages, parameters
    )
    currents_recovered = currents_from_fluxes(point.psi_Wb, parameters)
    fluxes_recovered = fluxes_from_currents(currents_recovered, parameters)

    result = {
        "active_export_command_W": 1.0e6,
        "stator_reactive_absorption_command_var": 0.0,
        "generator_speed_rpm": point.generator_speed_rpm,
        "omega_m_rad_s": omega_m,
        "slip": point.slip,
        "rotor_frequency_hz": point.rotor_frequency_hz,
        "flux_Wb": point.psi_Wb.tolist(),
        "currents_A": [
            point.i_ds_A,
            point.i_qs_A,
            point.i_dr_A,
            point.i_qr_A,
        ],
        "currents_recovered_from_flux_A": currents_recovered.tolist(),
        "fluxes_recovered_from_currents_Wb": fluxes_recovered.tolist(),
        "max_abs_flux_reconstruction_error_Wb": float(
            np.max(np.abs(fluxes_recovered - point.psi_Wb))
        ),
        "voltages_dq_V": [
            voltages["v_ds"],
            voltages["v_qs"],
            voltages["v_dr"],
            voltages["v_qr"],
        ],
        "electrical_residual_Wb_s": electrical_residual.tolist(),
        "max_abs_electrical_residual_Wb_s": float(
            np.max(np.abs(electrical_residual))
        ),
        "torque_e_Nm": point.torque_e_Nm,
        "p_stator_W": point.p_stator_W,
        "p_rotor_W": point.p_rotor_W,
        "p_export_W": point.p_grid_export_W,
        "q_stator_absorption_var": point.q_stator_absorption_var,
        "power_balance_residual_W": point.power_balance_residual_W,
        "active_command_residual_W": point.active_command_residual_W,
        "reactive_command_residual_var": point.reactive_command_residual_var,
        "parameters_SI": {
            "Rs_Ohm": parameters.Rs,
            "Rr_Ohm": parameters.Rr,
            "Lls_H": parameters.Lls,
            "Llr_referred_H": parameters.Llr,
            "Lm_H": parameters.Lm,
            "polePairs": parameters.pole_pairs,
        },
        "parameter_status": "PROVISIONAL_GENERIC_NOT_NREL_VALIDATED",
        "inductance_conversion_status": (
            "ASSUMED_REACTANCE_AT_BASE_FREQUENCY; SOURCE CONVENTION UNCONFIRMED"
        ),
    }
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Reference written: {args.output}")
    print(
        "max_abs_electrical_residual_Wb_s="
        f"{result['max_abs_electrical_residual_Wb_s']:.12e}"
    )
    print(f"p_export_W={point.p_grid_export_W:.12f}")
    print(f"torque_e_Nm={point.torque_e_Nm:.12f}")


if __name__ == "__main__":
    main()
