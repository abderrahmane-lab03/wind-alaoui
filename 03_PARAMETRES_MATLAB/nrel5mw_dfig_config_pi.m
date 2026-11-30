function cfg = nrel5mw_dfig_config()
%NREL5MW_DFIG_CONFIG Complete configuration for NREL 5 MW DFIG integrated model.
%
% Phase 55B.1: Integrated model with closed-loop PI speed regulation,
% anti-windup clamping, and harmonized mechanical power limiter (Variant B).
%
% All parameters in SI units unless explicitly noted.

folder = fileparts(mfilename('fullpath'));
simRoot = fileparts(folder);

% Locate Cp table CSV file (robust path lookup)
if isfile(fullfile(folder, 'Cp_NREL5MW_WT_Perf_corrected.csv'))
    cpCsvPath = fullfile(folder, 'Cp_NREL5MW_WT_Perf_corrected.csv');
elseif isfile(fullfile(simRoot, 'Cp_NREL5MW_WT_Perf_corrected.csv'))
    cpCsvPath = fullfile(simRoot, 'Cp_NREL5MW_WT_Perf_corrected.csv');
elseif isfile(fullfile(fileparts(simRoot), 'Cp_NREL5MW_WT_Perf_corrected.csv'))
    cpCsvPath = fullfile(fileparts(simRoot), 'Cp_NREL5MW_WT_Perf_corrected.csv');
else
    error('Cp CSV file not found.');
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
% Reflected equivalent inertia on HSS (Phase 26 convention, J_eq = 546.436757 kg*m^2)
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
% 4. Control Parameters & PI Speed Regulation (Phase 55B.1)
% =========================================================================
cfg.ctrl.ratedGeneratorSpeed_rad_s = 122.90957658394468; % 1173.7 rpm
cfg.ctrl.ratedRotorSpeed_rad_s = cfg.ctrl.ratedGeneratorSpeed_rad_s / cfg.mech.gearboxRatio; % 12.1 rpm
cfg.ctrl.speedRef_rad_s = cfg.ctrl.ratedGeneratorSpeed_rad_s;

% Analytically justified PI gains:
% Closed loop: s^2 + (Kp/J_eq)*s + (Ki/J_eq) = s^2 + 2*zeta*wn*s + wn^2 = 0
% Optimal damping: zeta = 0.90; Settling target: t_s(1%) = 4.6/(zeta*wn) = 1.0 s -> wn = 5.1111 rad/s
% Matches Phase 28 / Phase 36 analytical benchmark design:
cfg.ctrl.speedKp = 5027.218161845041; % N*m / (rad/s) (2 * zeta * wn * J_eq)
cfg.ctrl.speedKi = 14274.817002769867; % N*m / rad     (wn^2 * J_eq)
cfg.ctrl.torqueBase_Nm = -41875.8744; % Nominal generating torque
cfg.ctrl.torqueMin_Nm = -47402.9;     % Physical pull-out braking torque limit (Jonkman Table 5-1)
cfg.ctrl.torqueMax_Nm = 0.0;          % Motoring boundary (generation mode only)

% Decoupled rotor voltage law parameters (Probe 0 rated operating point & Jacobian decoupling)
cfg.ctrl.vdr_nom = 21.273913;         % V, rated d-axis rotor voltage
cfg.ctrl.vqr_nom = 1.519723;          % V, rated q-axis rotor voltage
cfg.ctrl.Kv_dr = -2.18116921e-04;     % V/(N*m), d-axis rotor voltage sensitivity w.r.t torque
cfg.ctrl.Kv_qr = -4.54427008e-05;     % V/(N*m), q-axis rotor voltage sensitivity w.r.t torque

% Alias also into cfg.dfig
cfg.dfig.vdr_nom = cfg.ctrl.vdr_nom;
cfg.dfig.vqr_nom = cfg.ctrl.vqr_nom;
cfg.dfig.Kv_dr = cfg.ctrl.Kv_dr;
cfg.dfig.Kv_qr = cfg.ctrl.Kv_qr;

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
cfg.init.speedErrorIntegral = 0.0; % Exactly 0 -> Zero initial torque command jump

% =========================================================================
% 6. Simulation & Solver Settings
% =========================================================================
cfg.sim.modelName = 'nrel5mw_dfig_pi_integrated';
cfg.sim.modelFile = fullfile(folder, [cfg.sim.modelName '.slx']);
cfg.sim.stopTime_s = 5.0;
cfg.sim.stepSize_s = 0.001; % 1 ms fixed-step for precision
cfg.sim.solver = 'ode4';    % Runge-Kutta 4th order
end
