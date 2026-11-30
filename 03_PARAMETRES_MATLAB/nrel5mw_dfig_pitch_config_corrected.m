function cfg = nrel5mw_dfig_pitch_config_corrected()
%NREL5MW_DFIG_PITCH_CONFIG Complete configuration for NREL 5 MW DFIG with Pitch Controller.
%
% Phase 55B.2: Integrated closed-loop pitch PI controller with gain scheduling,
% speed filtering (fc=0.25 Hz), rate limiter (+-8 deg/s), angle bounds [0, 90 deg],
% DISCON anti-windup clamping, and Hermite C1 DFIG torque coordination with tracking anti-windup.
% Uses exclusively Cp_NREL5MW_ROSCO_extended.csv.
%
% All parameters in SI units unless explicitly noted.

folder = fileparts(mfilename('fullpath'));
cpCsvPath = fullfile(folder, 'Cp_NREL5MW_ROSCO_extended.csv');
if ~isfile(cpCsvPath)
    error('Cp_NREL5MW_ROSCO_extended.csv not found in folder: %s', folder);
end

% =========================================================================
% 1. Aerodynamic Parameters & Extended ROSCO Cp Lookup Table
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
    lIdx = find(abs(cfg.aero.lambdaBreakpoints - cpData.lambda(idx)) < 1e-6, 1);
    pIdx = find(abs(cfg.aero.pitchBreakpoints - cpData.beta_deg(idx)) < 1e-6, 1);
    cfg.aero.cpTable(lIdx, pIdx) = cpData.Cp(idx);
end

if any(isnan(cfg.aero.cpTable), 'all')
    error('Cp table construction failed: contains NaN values.');
end

cfg.aero.lambdaMin = min(cfg.aero.lambdaBreakpoints);
cfg.aero.lambdaMax = max(cfg.aero.lambdaBreakpoints);
cfg.aero.pitchMin = min(cfg.aero.pitchBreakpoints);
cfg.aero.pitchMax = max(cfg.aero.pitchBreakpoints);

% =========================================================================
% 2. Mechanical Drivetrain Parameters
% =========================================================================
cfg.mech.gearboxRatio = 97.0;
cfg.mech.generatorInertia_HSS_kg_m2 = 534.116;
cfg.mech.hubInertia_LSS_kg_m2 = 115926.0;
% Reflected equivalent inertia on HSS (J_eq = 546.436757 kg*m^2)
% Full NREL 5 MW rotor assembly inertia about LSS (Jonkman 2009, Table 4-1; OpenFAST baseline)
cfg.mech.rotorInertia_LSS_kg_m2 = 38759228.0;
cfg.mech.equivalentInertia_HSS_kg_m2 = ...
    cfg.mech.generatorInertia_HSS_kg_m2 + cfg.mech.rotorInertia_LSS_kg_m2 / (cfg.mech.gearboxRatio^2);
cfg.mech.powerLimit_nominal_W = 5146945.995336;  % Variant B nominal mechanical rating (~5.147 MW)
cfg.mech.powerLimit_protective_W = 1.25 * cfg.mech.powerLimit_nominal_W; % Protective ceiling for natural pitch regulation (~6.434 MW)
cfg.mech.powerLimit_W = cfg.mech.powerLimit_protective_W; % Model workspace default
cfg.mech.powerCurtailedLimit_W = 5.0e6;   % Net export rating

% =========================================================================
% 3. DFIG Generator Electrical Parameters (Phase 25 / Phase 55B.1)
% =========================================================================
cfg.elec.voltageLLrms_V = 690.0;
cfg.elec.frequency_Hz = 60.0;
cfg.elec.polePairs = 3;
cfg.elec.omegaS_rad_s = 2.0 * pi * cfg.elec.frequency_Hz; % 376.9911 rad/s
cfg.elec.omegaSync_rad_s = cfg.elec.omegaS_rad_s / cfg.elec.polePairs; % 125.6637 rad/s

cfg.elec.powerBase_VA = 6.0e6;
cfg.elec.zBase_Ohm = cfg.elec.voltageLLrms_V^2 / cfg.elec.powerBase_VA; % 0.07935 Ohm
cfg.elec.lBase_H = cfg.elec.zBase_Ohm / cfg.elec.omegaS_rad_s; % 0.21048 mH

cfg.elec.Rs_Ohm = 0.012 * cfg.elec.zBase_Ohm;              % 0.9522 mOhm
cfg.elec.Rr_Ohm = 0.018 * cfg.elec.zBase_Ohm;              % 1.4283 mOhm
cfg.elec.Lls_H = 0.10 * cfg.elec.lBase_H;                  % 0.021048 mH
cfg.elec.Llr_H = 0.08 * cfg.elec.lBase_H;                  % 0.016839 mH
cfg.elec.Lm_H  = 3.00 * cfg.elec.lBase_H;                  % 0.63145 mH
cfg.elec.Ls_H  = cfg.elec.Lls_H + cfg.elec.Lm_H;          % 0.65250 mH
cfg.elec.Lr_H  = cfg.elec.Llr_H + cfg.elec.Lm_H;          % 0.64829 mH
cfg.elec.delta_H2 = cfg.elec.Ls_H * cfg.elec.Lr_H - cfg.elec.Lm_H^2;

% Stator voltage dq (peak amplitude-invariant convention, d-axis aligned)
cfg.elec.vds_V = cfg.elec.voltageLLrms_V * sqrt(2.0 / 3.0); % ~563.3826 V
cfg.elec.vqs_V = 0.0;

cfg.elec.paramsVector = [ ...
    cfg.elec.Rs_Ohm; ...
    cfg.elec.Rr_Ohm; ...
    cfg.elec.Lls_H; ...
    cfg.elec.Llr_H; ...
    cfg.elec.Lm_H; ...
    cfg.elec.polePairs];

% =========================================================================
% 4. DFIG Speed / Torque Control & Coordination (Phase 55B.2)
% =========================================================================
cfg.dfig.speedKp = 5027.218161845041;   % N*m / (rad/s)
cfg.dfig.speedKi = 14274.817002769867;  % N*m / rad
cfg.dfig.Tt = cfg.dfig.speedKp / cfg.dfig.speedKi; % Tracking time constant (~0.3522 s)
cfg.dfig.torqueBase_Nm = -41875.8744;   % Rated generating torque
cfg.dfig.torqueMin_Nm = -47402.9;       % Pull-out torque limit
cfg.dfig.torqueMax_Nm = 0.0;            % Motoring limit

cfg.dfig.vdr_nom = 21.273913;
cfg.dfig.vqr_nom = 1.519723;
cfg.dfig.Kv_dr = -2.18116921e-04;
cfg.dfig.Kv_qr = -4.54427008e-05;
cfg.dfig.Kv_dr_w = -4.650756;   % V/(rad/s), slip back-EMF d-axis decoupling
cfg.dfig.Kv_qr_w = -0.710849;   % V/(rad/s), slip back-EMF q-axis decoupling

% Smoothstep torque transition thresholds (PHASE55B2_DESIGN.md Section 6.1)
cfg.dfig.theta1_deg = 0.20; % Transition start (deg)
cfg.dfig.theta2_deg = 1.20; % Full rated torque lock (deg)

% =========================================================================
% 5. Pitch PI Controller Parameters (PHASE55B2_DESIGN.md Section 3-5)
% =========================================================================
cfg.pitch.ratedGeneratorSpeed_rad_s = 122.90957658394468; % 1173.7 rpm
cfg.pitch.speedRef_rad_s = cfg.pitch.ratedGeneratorSpeed_rad_s;

% Low-pass filter for generator speed (DISCON 0.25 Hz cutoff)
cfg.pitch.filterCutoffFreq_Hz = 0.25;
cfg.pitch.filterTau_s = 1.0 / (2.0 * pi * cfg.pitch.filterCutoffFreq_Hz); % ~0.636620 s

% Converted Jonkman (2009) gains in deg units
cfg.pitch.Kp0_deg = 1.0786884;  % deg / (rad/s)
cfg.pitch.Ki0_deg = 0.4622976;  % deg / rad
cfg.pitch.thetaK_deg = 6.302336; % deg

% Actuator first-order dynamics and constraints
cfg.pitch.actuatorTau_s = 0.10;  % s
cfg.pitch.rateLimit_deg_s = 8.0; % +-8.0 deg/s
cfg.pitch.pitchMin_deg = 0.0;    % deg
cfg.pitch.pitchMax_deg = 90.0;   % deg

% =========================================================================
% 6. Initial Conditions (Probe 0 at rated speed)
% =========================================================================
cfg.init.omegaG_rad_s = 122.90957658394468;
cfg.init.psi_Wb = [ ...
    0.005025956327426431; ...   % psi_ds
    -1.5099682685941096; ...    % psi_qs
    0.24185639739803458; ...    % psi_dr
    -1.4737278649946837];       % psi_qr
cfg.init.rotorVoltageDQ_V = [21.273913; 1.519723];

% Initial conditions for pitch controller
cfg.init.pitch_deg = 0.0;
cfg.init.omegaG_filtered_rad_s = cfg.init.omegaG_rad_s;
cfg.init.x_int_pitch_rad = 0.0;
cfg.init.x_int_dfig_rad = 0.0;

% =========================================================================
% 7. Simulation & Solver Settings
% =========================================================================
cfg.sim.modelName = 'nrel5mw_dfig_pitch_corrected';
cfg.sim.modelFile = fullfile(folder, [cfg.sim.modelName '.slx']);
cfg.sim.stopTime_s = 20.0;
cfg.sim.stepSize_s = 0.001; % 1 ms fixed-step
cfg.sim.solver = 'ode4';    % Runge-Kutta 4th order
end
