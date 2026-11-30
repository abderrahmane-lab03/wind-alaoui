function cfg = nrel5mw_dfig_config()
%NREL5MW_DFIG_CONFIG Complete configuration for NREL 5 MW DFIG integrated model.
%
% Reuses exact equations and parameters from Python Phases 19, 25, 26 and 36:
% - Turbine: NREL 5 MW baseline (Jonkman et al., 2009), R = 63 m, 97:1 gearbox.
% - Aerodynamics: WT_Perf Cp table (Cp_NREL5MW_WT_Perf_corrected.csv).
% - DFIG: 690 V L-L RMS, 60 Hz, 3 pole pairs (omega_s = 376.9911 rad/s).
%   Equivalent parameters adapted from literature (Petersson / Behabtu).
% - Initial conditions: Aligned with Phase 36 Probe 0 (10.6 m/s steady state).

folder = fileparts(mfilename('fullpath'));
simRoot = fileparts(folder);
cpCsvPath = fullfile(simRoot, 'Cp_NREL5MW_WT_Perf_corrected.csv');

if ~isfile(cpCsvPath)
    error('Cp CSV file not found: %s', cpCsvPath);
end

% =========================================================================
% 1. Aerodynamic Parameters & Cp Lookup Table
% =========================================================================
cfg.aero.airDensity_kg_m3 = 1.225;
cfg.aero.rotorRadius_m = 63.0;
cfg.aero.rotorArea_m2 = pi * cfg.aero.rotorRadius_m^2;

cpData = readtable(cpCsvPath);
cfg.aero.lambdaBreakpoints = unique(cpData.lambda, 'stable')';
cfg.aero.pitchBreakpoints = unique(cpData.beta_deg, 'stable')';
nLambda = numel(cfg.aero.lambdaBreakpoints);
nPitch = numel(cfg.aero.pitchBreakpoints);

cfg.aero.cpTable = nan(nLambda, nPitch);
for idx = 1:height(cpData)
    lIdx = find(cfg.aero.lambdaBreakpoints == cpData.lambda(idx), 1);
    pIdx = find(cfg.aero.pitchBreakpoints == cpData.beta_deg(idx), 1);
    cfg.aero.cpTable(lIdx, pIdx) = cpData.Cp(idx);
end

if any(isnan(cfg.aero.cpTable), 'all')
    error('Cp table construction failed: contains NaN values.');
end

% =========================================================================
% 2. Mechanical Drivetrain Parameters
% =========================================================================
cfg.mech.gearboxRatio = 97.0;
cfg.mech.generatorInertia_HSS_kg_m2 = 534.116;
cfg.mech.hubInertia_LSS_kg_m2 = 115926.0;
% Reflected equivalent inertia on HSS (Phase 26 convention)
cfg.mech.equivalentInertia_HSS_kg_m2 = ...
    cfg.mech.generatorInertia_HSS_kg_m2 + cfg.mech.hubInertia_LSS_kg_m2 / (cfg.mech.gearboxRatio^2);
cfg.mech.viscousDamping_HSS_Nm_s = 0.0; % Idealized rigid shaft
cfg.mech.powerLimit_W = 5146945.995336;  % Variant B mechanical rating (~5.147 MW, harmonized with Phases 26/27/29/32/36)
cfg.mech.powerLimit_Jonkman_reference_W = 5.0e6 / 0.944; % Jonkman (2009) reference rating (~5.297 MW)
cfg.mech.powerCurtailedLimit_W = 5.0e6; % Net export limit

% =========================================================================
% 3. DFIG Generator Electrical Parameters (Phase 25 Design)
% =========================================================================
cfg.elec.voltageLLrms_V = 690.0;
cfg.elec.frequency_Hz = 60.0;
cfg.elec.polePairs = 3;
cfg.elec.omegaS_rad_s = 2.0 * pi * cfg.elec.frequency_Hz; % 376.9911 rad/s
cfg.elec.omegaSync_rad_s = cfg.elec.omegaS_rad_s / cfg.elec.polePairs; % 125.6637 rad/s (1200 rpm)

cfg.elec.powerBase_VA = 6.0e6;
cfg.elec.zBase_Ohm = cfg.elec.voltageLLrms_V^2 / cfg.elec.powerBase_VA; % 0.07935 Ohm
cfg.elec.lBase_H = cfg.elec.zBase_Ohm / cfg.elec.omegaS_rad_s; % 0.21048 mH

% Equivalent circuit SI parameters from Phase 25 per-unit values:
cfg.elec.Rs_Ohm = 0.012 * cfg.elec.zBase_Ohm;              % 0.9522 mOhm
cfg.elec.Rr_Ohm = 0.018 * cfg.elec.zBase_Ohm;              % 1.4283 mOhm
cfg.elec.Lls_H = 0.10 * cfg.elec.lBase_H;                  % 0.021048 mH
cfg.elec.Llr_H = 0.08 * cfg.elec.lBase_H;                  % 0.016839 mH
cfg.elec.Lm_H  = 3.00 * cfg.elec.lBase_H;                  % 0.63145 mH
cfg.elec.Ls_H  = cfg.elec.Lls_H + cfg.elec.Lm_H;          % 0.65250 mH
cfg.elec.Lr_H  = cfg.elec.Llr_H + cfg.elec.Lm_H;          % 0.64829 mH
cfg.elec.delta_H2 = cfg.elec.Ls_H * cfg.elec.Lr_H - cfg.elec.Lm_H^2; % 2.434e-8 H^2

% Stator voltage dq (peak amplitude-invariant convention, d-axis aligned)
cfg.elec.vds_V = cfg.elec.voltageLLrms_V * sqrt(2.0 / 3.0); % ~563.3826 V
cfg.elec.vqs_V = 0.0;

% Vector parameters passed to blocks [Rs; Rr; Lls; Llr; Lm; polePairs]
cfg.elec.paramsVector = [ ...
    cfg.elec.Rs_Ohm; ...
    cfg.elec.Rr_Ohm; ...
    cfg.elec.Lls_H; ...
    cfg.elec.Llr_H; ...
    cfg.elec.Lm_H; ...
    cfg.elec.polePairs];

% =========================================================================
% 4. Control Parameters
% =========================================================================
cfg.ctrl.ratedGeneratorSpeed_rad_s = 122.90957658394468; % 1173.7 rpm
cfg.ctrl.ratedRotorSpeed_rad_s = cfg.ctrl.ratedGeneratorSpeed_rad_s / cfg.mech.gearboxRatio; % 12.1 rpm
cfg.ctrl.speedRef_rad_s = cfg.ctrl.ratedGeneratorSpeed_rad_s;
cfg.ctrl.speedKp = 1500.0; % Speed loop proportional gain (N*m / (rad/s))
cfg.ctrl.speedKi = 300.0;  % Speed loop integral gain (N*m / rad)
cfg.ctrl.torqueBase_Nm = -41875.8744; % Nominal generating torque

% =========================================================================
% 5. Initial Conditions (Phase 36 Probe 0 at t=0)
% =========================================================================
cfg.init.omegaG_rad_s = 122.90957658394468;
cfg.init.psi_Wb = [ ...
    0.005025956327426431; ...   % psi_ds
    -1.5099682685941096; ...    % psi_qs
    0.24185639739803458; ...    % psi_dr
    -1.4737278649946837];       % psi_qr
cfg.init.rotorVoltageDQ_V = [21.273913; 1.519723]; % Initial rotor dq voltage (Probe 0 steady state)
cfg.init.speedErrorIntegral = 0.0;

% =========================================================================
% 6. Simulation & Solver Settings
% =========================================================================
cfg.sim.modelName = 'nrel5mw_dfig_integrated';
cfg.sim.modelFile = fullfile(folder, [cfg.sim.modelName '.slx']);
cfg.sim.stopTime_s = 6.0;
cfg.sim.stepSize_s = 0.001; % 1 ms fixed-step for precision
cfg.sim.solver = 'ode4';    % Runge-Kutta 4th order
end
