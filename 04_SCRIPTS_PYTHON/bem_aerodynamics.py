"""Steady blade-element/momentum model using the supplied NREL 5-MW data.

The model reads the WT_Perf geometry and airfoil polars from Files(1).zip.
It uses Prandtl tip/hub losses and classical momentum relations. This is a
steady, uniform-inflow BEM calculation; it does not model dynamic stall,
unsteady induction, yaw, shear, or drivetrain/controller dynamics.
"""

import math
import re
import zipfile
from pathlib import Path

import numpy as np


def _float_row(line, minimum_columns=4):
    fields = line.split()
    if len(fields) < minimum_columns:
        return None
    try:
        return [float(value) for value in fields[:minimum_columns]]
    except ValueError:
        return None


def _read_wt_perf_polar(text):
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        row = _float_row(line)
        if row is not None and math.isclose(row[0], -180.0, abs_tol=1e-8):
            start = i
            break
    if start is None:
        raise ValueError("Could not find the -180 degree polar row.")

    rows = []
    for line in lines[start:]:
        row = _float_row(line)
        if row is None:
            break
        rows.append(row)
    polar = np.asarray(rows, dtype=float)
    if len(polar) < 3 or np.any(np.diff(polar[:, 0]) < 0):
        raise ValueError("Airfoil polar must contain sorted angle data.")
    if np.any(np.diff(polar[:, 0]) == 0):
        angles, starts, counts = np.unique(
            polar[:, 0], return_index=True, return_counts=True
        )
        averaged = [
            np.mean(polar[start : start + count, 1:], axis=0)
            for start, count in zip(starts, counts)
        ]
        polar = np.column_stack([angles, np.asarray(averaged)])
    return polar


def _source_root_polar():
    """Cylinder1.dat root polar from the public NREL 5-MW OpenFAST files."""
    return np.asarray(
        [(-180.0, 0.0, 0.50, 0.0), (0.0, 0.0, 0.50, 0.0), (180.0, 0.0, 0.50, 0.0)],
        dtype=float,
    )


class NREL5MWBEM:
    """Axisymmetric steady BEM solver configured from the bundled WT_Perf zip."""

    def __init__(self, source_zip=None):
        if source_zip is None:
            source_zip = Path(__file__).with_name("Files(1).zip")
        self.source_zip = Path(source_zip)

        with zipfile.ZipFile(self.source_zip) as archive:
            names = archive.namelist()
            wtp_name = next(
                (name for name in names if name.endswith("NRELOffshrBsline5MW.WTP")),
                None,
            )
            if wtp_name is None:
                raise FileNotFoundError("NREL 5-MW WT_Perf input was not found in the zip.")
            self.wtp_text = archive.read(wtp_name).decode("latin1")
            self._read_configuration()

            airfoil_names = self._read_airfoil_names()
            self.airfoils = {}
            for name in airfoil_names:
                basename = Path(name.replace("\\", "/")).name
                matches = [item for item in names if item.endswith(basename)]
                if matches:
                    self.airfoils[basename] = _read_wt_perf_polar(
                        archive.read(matches[0]).decode("latin1")
                    )
                elif basename.lower() == "cylinder1.dat":
                    self.airfoils[basename] = _source_root_polar()
                else:
                    raise FileNotFoundError(
                        f"Required airfoil file is missing from the zip: {basename}"
                    )

        self.sections = self._read_blade_sections()
        self._section_airfoils = [airfoil_names[i - 1] for i in self.sections[:, 3].astype(int)]

    def _read_configuration(self):
        labels = {
            "NumBlade": int,
            "RotorRad": float,
            "HubRad": float,
            "Rho": float,
            "NumAF": int,
        }
        self.config = {}
        for line in self.wtp_text.splitlines():
            fields = line.split()
            if len(fields) >= 2 and fields[1] in labels:
                self.config[fields[1]] = labels[fields[1]](fields[0])
        missing = set(labels) - set(self.config)
        if missing:
            raise ValueError(f"Missing WT_Perf settings: {sorted(missing)}")

    def _read_airfoil_names(self):
        lines = self.wtp_text.splitlines()
        index = next(i for i, line in enumerate(lines) if "NumAF" in line.split())
        names = []
        for line in lines[index + 1 :]:
            found = re.search(r'"([^"\r\n]+\.dat)"', line, re.IGNORECASE)
            if found:
                names.append(found.group(1))
                if len(names) == self.config["NumAF"]:
                    break
        if len(names) != self.config["NumAF"]:
            raise ValueError("WT_Perf airfoil file list is incomplete.")
        return names

    def _read_blade_sections(self):
        lines = self.wtp_text.splitlines()
        index = next(i for i, line in enumerate(lines) if line.strip().startswith("RElm"))
        sections = []
        for line in lines[index + 1 :]:
            fields = line.split()
            if len(fields) < 4:
                break
            try:
                sections.append(
                    [float(fields[0]), float(fields[1]), float(fields[2]), int(fields[3])]
                )
            except ValueError:
                break
        values = np.asarray(sections, dtype=float)
        if len(values) < 2 or np.any(np.diff(values[:, 0]) <= 0):
            raise ValueError("WT_Perf blade geometry is incomplete or unsorted.")
        if values[0, 0] < self.config["HubRad"] or values[-1, 0] > self.config["RotorRad"]:
            raise ValueError("Blade section radii are outside the rotor geometry.")
        return values

    @staticmethod
    def _loss_factor(blades, radius, hub_radius, tip_radius, phi):
        sine = max(abs(math.sin(phi)), 1e-8)
        tip_arg = math.exp(-0.5 * blades * (tip_radius - radius) / (radius * sine))
        hub_arg = math.exp(-0.5 * blades * (radius - hub_radius) / (hub_radius * sine))
        tip = 2.0 / math.pi * math.acos(min(1.0, max(0.0, tip_arg)))
        hub = 2.0 / math.pi * math.acos(min(1.0, max(0.0, hub_arg)))
        return max(tip * hub, 1e-4)

    def cp_at_point(self, wind_speed_ms, rotor_speed_rpm, beta_deg):
        """Return Cp at a specified wind, rotor speed, and collective pitch."""
        if not math.isfinite(wind_speed_ms) or wind_speed_ms <= 0:
            raise ValueError("Wind speed must be finite and positive.")
        if not math.isfinite(rotor_speed_rpm) or rotor_speed_rpm <= 0:
            raise ValueError("Rotor speed must be finite and positive.")
        if not math.isfinite(beta_deg):
            raise ValueError("Pitch angle must be finite.")

        blades = self.config["NumBlade"]
        tip_radius = self.config["RotorRad"]
        hub_radius = self.config["HubRad"]
        density = self.config["Rho"]
        omega = rotor_speed_rpm * 2.0 * math.pi / 60.0
        radii = self.sections[:, 0]
        edges = np.empty(len(radii) + 1)
        edges[0] = hub_radius
        edges[-1] = tip_radius
        edges[1:-1] = 0.5 * (radii[:-1] + radii[1:])

        torque = 0.0
        for i, (radius, twist, chord, airfoil_index) in enumerate(self.sections):
            polar_name = self._section_airfoils[i]
            polar = self.airfoils[Path(polar_name).name]
            width = edges[i + 1] - edges[i]
            sigma = blades * chord / (2.0 * math.pi * radius)
            axial = 0.25
            tangential = 0.0
            converged = False

            for _ in range(200):
                phi = math.atan2(
                    (1.0 - axial) * wind_speed_ms,
                    (1.0 + tangential) * omega * radius,
                )
                sine = math.sin(phi)
                cosine = math.cos(phi)
                alpha_deg = math.degrees(phi) - twist - beta_deg
                cl = float(np.interp(alpha_deg, polar[:, 0], polar[:, 1]))
                cd = float(np.interp(alpha_deg, polar[:, 0], polar[:, 2]))
                cn = cl * cosine + cd * sine
                ct = cl * sine - cd * cosine
                loss = self._loss_factor(blades, radius, hub_radius, tip_radius, phi)

                axial_denominator = (
                    4.0 * loss * sine**2 / (sigma * cn)
                    if abs(cn) > 1e-12
                    else 1e12
                )
                tangential_denominator = (
                    4.0 * loss * sine * cosine / (sigma * ct)
                    if abs(ct) > 1e-12
                    else 1e12
                )
                axial_target = float(np.clip(1.0 / (1.0 + axial_denominator), -0.5, 0.95))
                tangential_target = (
                    float(np.clip(1.0 / (tangential_denominator - 1.0), -0.8, 1.5))
                    if abs(tangential_denominator - 1.0) > 1e-8
                    else tangential
                )

                if (
                    abs(axial_target - axial) < 1e-7
                    and abs(tangential_target - tangential) < 1e-7
                ):
                    axial, tangential = axial_target, tangential_target
                    converged = True
                    break
                axial = 0.7 * axial + 0.3 * axial_target
                tangential = 0.7 * tangential + 0.3 * tangential_target

            if not converged:
                raise RuntimeError(
                    f"BEM induction did not converge at r={radius:.3f} m, "
                    f"beta={beta_deg:.2f} deg."
                )

            phi = math.atan2(
                (1.0 - axial) * wind_speed_ms,
                (1.0 + tangential) * omega * radius,
            )
            alpha_deg = math.degrees(phi) - twist - beta_deg
            cl = float(np.interp(alpha_deg, polar[:, 0], polar[:, 1]))
            cd = float(np.interp(alpha_deg, polar[:, 0], polar[:, 2]))
            ct = cl * math.sin(phi) - cd * math.cos(phi)
            relative_speed_sq = (
                ((1.0 - axial) * wind_speed_ms) ** 2
                + ((1.0 + tangential) * omega * radius) ** 2
            )
            torque += (
                0.5
                * density
                * relative_speed_sq
                * blades
                * chord
                * ct
                * radius
                * width
            )

        power = torque * omega
        swept_area = math.pi * tip_radius**2
        return power / (0.5 * density * swept_area * wind_speed_ms**3)

    def cp(self, lam, beta_deg):
        """Return Cp(lambda,beta) for compatibility with CpTable callers."""
        if not math.isfinite(lam) or lam <= 0:
            raise ValueError("lambda must be finite and positive.")
        reference_wind = 1.0
        rotor_speed_rpm = (
            lam
            * reference_wind
            / self.config["RotorRad"]
            * 60.0
            / (2.0 * math.pi)
        )
        return self.cp_at_point(reference_wind, rotor_speed_rpm, beta_deg)

    def power(self, wind_speed_ms, rotor_speed_rpm, beta_deg):
        cp = self.cp_at_point(wind_speed_ms, rotor_speed_rpm, beta_deg)
        power = (
            0.5
            * self.config["Rho"]
            * math.pi
            * self.config["RotorRad"] ** 2
            * wind_speed_ms**3
            * cp
        )
        return {"Cp": cp, "power_aero_W": power}
