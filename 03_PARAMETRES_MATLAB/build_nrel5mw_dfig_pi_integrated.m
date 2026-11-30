function modelFile = build_nrel5mw_dfig_pi_integrated()
%BUILD_NREL5MW_DFIG_PI_INTEGRATED Programmatic builder for NREL 5 MW DFIG with PI speed control.
%
% Architecture adheres strictly to Phase 55 specifications:
% 1. Wind_and_Aerodynamics: Cp lookup table, aerodynamic power and torque
% 2. Mechanical_Drivetrain: 97:1 gearbox, equivalent inertia J_eq, motion ODE
% 3. DFIG_Generator_dq: 4 flux state integrators, dq equations, torque, powers
% 4. Control_and_Limiter: PI speed regulation, anti-windup, power limiter, rotor dq voltage
% 5. Measurements_and_Export: Signal buses and To Workspace export blocks
%
% Standard Simulink blocks and MATLAB Function blocks only (NO Simscape).

fprintf('=== Building NREL 5 MW DFIG PI Integrated Simulink Model ===\n');

cfg = nrel5mw_dfig_config();
folder = fileparts(mfilename('fullpath'));
model = cfg.sim.modelName;
modelFile = cfg.sim.modelFile;

if bdIsLoaded(model)
    close_system(model, 0);
end
if isfile(modelFile)
    delete(modelFile);
end

new_system(model);
fprintf('System %s created.\n', model);
cleanup = onCleanup(@() close_if_loaded(model));

% -------------------------------------------------------------------------
% Populate Model Workspace
% -------------------------------------------------------------------------
mws = get_param(model, 'ModelWorkspace');
assignin(mws, 'cfg', cfg);
assignin(mws, 'psi0', cfg.init.psi_Wb);
assignin(mws, 'omegaG0', cfg.init.omegaG_rad_s);
assignin(mws, 'paramsVector', cfg.elec.paramsVector);
assignin(mws, 'V_stator_dq', [cfg.elec.vds_V; cfg.elec.vqs_V]);
assignin(mws, 'omega_s', cfg.elec.omegaS_rad_s);
assignin(mws, 'cpTable', cfg.aero.cpTable);
assignin(mws, 'lambdaBreakpoints', cfg.aero.lambdaBreakpoints);
assignin(mws, 'pitchBreakpoints', cfg.aero.pitchBreakpoints);
assignin(mws, 'J_eq', cfg.mech.equivalentInertia_HSS_kg_m2);
assignin(mws, 'gearRatio', cfg.mech.gearboxRatio);
assignin(mws, 'P_mech_limit', cfg.mech.powerLimit_W);
assignin(mws, 'V_rotor_init', cfg.init.rotorVoltageDQ_V);

% PI Control & Wind Workspace Variables
assignin(mws, 'speed_Kp', cfg.ctrl.speedKp);
assignin(mws, 'speed_Ki', cfg.ctrl.speedKi);
assignin(mws, 'torque_base', cfg.ctrl.torqueBase_Nm);
assignin(mws, 'omega_ref', cfg.ctrl.speedRef_rad_s);
assignin(mws, 'torque_min', cfg.ctrl.torqueMin_Nm);
assignin(mws, 'torque_max', cfg.ctrl.torqueMax_Nm);
assignin(mws, 'vdr_nom', cfg.ctrl.vdr_nom);
assignin(mws, 'vqr_nom', cfg.ctrl.vqr_nom);
assignin(mws, 'Kv_dr', cfg.ctrl.Kv_dr);
assignin(mws, 'Kv_qr', cfg.ctrl.Kv_qr);
assignin(mws, 'speed_error_int_init', cfg.init.speedErrorIntegral);

assignin(mws, 'wind_step_time', 2.0);
assignin(mws, 'wind_v_before', 10.6);
assignin(mws, 'wind_v_after', 11.5);

% -------------------------------------------------------------------------
% Top-level Sources
% -------------------------------------------------------------------------
% Wind speed: step profile configurable via workspace
add_block('simulink/Sources/Step', [model '/Wind Speed Step'], ...
    'Position', [30 80 75 110], ...
    'Time', 'wind_step_time', ...
    'Before', 'wind_v_before', ...
    'After', 'wind_v_after', ...
    'SampleTime', '0');

% Pitch angle: constant 0.0 deg
add_block('simulink/Sources/Constant', [model '/Pitch Angle Deg'], ...
    'Position', [30 160 75 190], ...
    'Value', '0.0');

% -------------------------------------------------------------------------
% 1. Subsystem: Wind_and_Aerodynamics (Exact Phase 55A)
% -------------------------------------------------------------------------
fprintf('Building Subsystem 1: Wind_and_Aerodynamics...\n');
sub1 = [model '/Wind_and_Aerodynamics'];
add_block('simulink/Ports & Subsystems/Subsystem', sub1, ...
    'Position', [140 70 330 200]);
clear_subsystem(sub1);

add_block('simulink/Sources/In1', [sub1 '/v_wind'], 'Position', [30 40 60 60], 'Port', '1');
add_block('simulink/Sources/In1', [sub1 '/Omega_rot'], 'Position', [30 100 60 120], 'Port', '2');
add_block('simulink/Sources/In1', [sub1 '/pitch_deg'], 'Position', [30 160 60 180], 'Port', '3');

add_block('simulink/User-Defined Functions/MATLAB Function', [sub1 '/TipSpeedRatio'], ...
    'Position', [120 40 230 100]);
set_matlab_function_script([sub1 '/TipSpeedRatio'], sprintf([ ...
    'function lambda = fcn(v_wind, omega_rot)\n' ...
    '%% Tip-speed ratio for R = 63.0 m\n' ...
    'R = 63.0;\n' ...
    'v_eff = max(v_wind, 0.1);\n' ...
    'omega_eff = max(omega_rot, 0.0);\n' ...
    'lambda = omega_eff * R / v_eff;\n' ...
    'end\n']));

add_block('simulink/Lookup Tables/n-D Lookup Table', [sub1 '/CpLookup'], ...
    'Position', [290 60 410 130]);
set_param([sub1 '/CpLookup'], ...
    'NumberOfTableDimensions', '2', ...
    'Table', 'cpTable', ...
    'BreakpointsForDimension1', 'lambdaBreakpoints', ...
    'BreakpointsForDimension2', 'pitchBreakpoints', ...
    'InterpMethod', 'Linear point-slope', ...
    'ExtrapMethod', 'Clip');

add_block('simulink/User-Defined Functions/MATLAB Function', [sub1 '/AeroPowerTorque'], ...
    'Position', [470 60 590 150]);
set_matlab_function_script([sub1 '/AeroPowerTorque'], sprintf([ ...
    'function [P_aero, T_aero_lss] = fcn(v_wind, omega_rot, Cp)\n' ...
    '%% Aerodynamic power and LSS aerodynamic torque\n' ...
    'rho = 1.225;\n' ...
    'A = 12468.98;\n' ...
    'v_eff = max(v_wind, 0.0);\n' ...
    'P_aero = 0.5 * rho * A * (v_eff^3) * max(Cp, 0.0);\n' ...
    'omega_safe = max(abs(omega_rot), 0.01);\n' ...
    'T_aero_lss = P_aero / omega_safe;\n' ...
    'end\n']));

add_block('simulink/Sinks/Out1', [sub1 '/P_aero'], 'Position', [660 60 690 80], 'Port', '1');
add_block('simulink/Sinks/Out1', [sub1 '/T_aero_lss'], 'Position', [660 100 690 120], 'Port', '2');
add_block('simulink/Sinks/Out1', [sub1 '/Cp'], 'Position', [660 140 690 160], 'Port', '3');
add_block('simulink/Sinks/Out1', [sub1 '/lambda'], 'Position', [660 180 690 200], 'Port', '4');

add_line(sub1, 'v_wind/1', 'TipSpeedRatio/1');
add_line(sub1, 'Omega_rot/1', 'TipSpeedRatio/2');
add_line(sub1, 'TipSpeedRatio/1', 'CpLookup/1');
add_line(sub1, 'pitch_deg/1', 'CpLookup/2');
add_line(sub1, 'v_wind/1', 'AeroPowerTorque/1');
add_line(sub1, 'Omega_rot/1', 'AeroPowerTorque/2');
add_line(sub1, 'CpLookup/1', 'AeroPowerTorque/3');
add_line(sub1, 'AeroPowerTorque/1', 'P_aero/1');
add_line(sub1, 'AeroPowerTorque/2', 'T_aero_lss/1');
add_line(sub1, 'CpLookup/1', 'Cp/1');
add_line(sub1, 'TipSpeedRatio/1', 'lambda/1');

% -------------------------------------------------------------------------
% 2. Subsystem: Mechanical_Drivetrain (Exact Phase 55A)
% -------------------------------------------------------------------------
fprintf('Building Subsystem 2: Mechanical_Drivetrain...\n');
sub2 = [model '/Mechanical_Drivetrain'];
add_block('simulink/Ports & Subsystems/Subsystem', sub2, ...
    'Position', [400 70 590 200]);
clear_subsystem(sub2);

add_block('simulink/Sources/In1', [sub2 '/T_aero_lss'], 'Position', [30 40 60 60], 'Port', '1');
add_block('simulink/Sources/In1', [sub2 '/T_em_hss'], 'Position', [30 100 60 120], 'Port', '2');
add_block('simulink/Sources/In1', [sub2 '/P_mech_limit'], 'Position', [30 160 60 180], 'Port', '3');

add_block('simulink/User-Defined Functions/MATLAB Function', [sub2 '/TorqueLimiter'], ...
    'Position', [110 35 250 175]);
set_matlab_function_script([sub2 '/TorqueLimiter'], sprintf([ ...
    'function [T_drive_hss, P_mech] = fcn(T_aero_lss, P_limit, omega_g)\n' ...
    '%% Drive torque limiter with 97:1 ratio\n' ...
    'N = 97.0;\n' ...
    'T_aero_hss = T_aero_lss / N;\n' ...
    'omega_safe = max(abs(omega_g), 0.1);\n' ...
    'T_cap = P_limit / omega_safe;\n' ...
    'T_drive_hss = min(T_aero_hss, T_cap);\n' ...
    'P_mech = T_drive_hss * omega_g;\n' ...
    'end\n']));

add_block('simulink/Math Operations/Sum', [sub2 '/TorqueSum'], ...
    'Position', [290 85 315 115], ...
    'Inputs', '++');

add_block('simulink/Math Operations/Gain', [sub2 '/InertiaGain'], ...
    'Position', [350 85 410 115], ...
    'Gain', '1/J_eq');

add_block('simulink/Continuous/Integrator', [sub2 '/SpeedIntegrator'], ...
    'Position', [440 85 475 115], ...
    'InitialCondition', 'omegaG0', ...
    'LimitOutput', 'off');

add_block('simulink/Math Operations/Gain', [sub2 '/GearboxGain'], ...
    'Position', [520 125 570 155], ...
    'Gain', '1/gearRatio');

add_block('simulink/Sinks/Out1', [sub2 '/Omega_g'], 'Position', [620 40 650 60], 'Port', '1');
add_block('simulink/Sinks/Out1', [sub2 '/Omega_rot'], 'Position', [620 80 650 100], 'Port', '2');
add_block('simulink/Sinks/Out1', [sub2 '/T_drive_hss'], 'Position', [620 120 650 140], 'Port', '3');
add_block('simulink/Sinks/Out1', [sub2 '/P_mech'], 'Position', [620 160 650 180], 'Port', '4');

add_line(sub2, 'T_aero_lss/1', 'TorqueLimiter/1');
add_line(sub2, 'P_mech_limit/1', 'TorqueLimiter/2');
add_line(sub2, 'SpeedIntegrator/1', 'TorqueLimiter/3', 'autorouting', 'on');

add_line(sub2, 'TorqueLimiter/1', 'TorqueSum/1');
add_line(sub2, 'T_em_hss/1', 'TorqueSum/2');
add_line(sub2, 'TorqueSum/1', 'InertiaGain/1');
add_line(sub2, 'InertiaGain/1', 'SpeedIntegrator/1');

add_line(sub2, 'SpeedIntegrator/1', 'Omega_g/1', 'autorouting', 'on');
add_line(sub2, 'SpeedIntegrator/1', 'GearboxGain/1', 'autorouting', 'on');
add_line(sub2, 'GearboxGain/1', 'Omega_rot/1');
add_line(sub2, 'TorqueLimiter/1', 'T_drive_hss/1', 'autorouting', 'on');
add_line(sub2, 'TorqueLimiter/2', 'P_mech/1', 'autorouting', 'on');

% -------------------------------------------------------------------------
% 3. Subsystem: DFIG_Generator_dq (Exact Phase 55A)
% -------------------------------------------------------------------------
fprintf('Building Subsystem 3: DFIG_Generator_dq...\n');
sub3 = [model '/DFIG_Generator_dq'];
add_block('simulink/Ports & Subsystems/Subsystem', sub3, ...
    'Position', [660 70 850 210]);
clear_subsystem(sub3);

add_block('simulink/Sources/In1', [sub3 '/Omega_g'], 'Position', [30 40 60 60], 'Port', '1');
add_block('simulink/Sources/In1', [sub3 '/V_rotor_dq'], 'Position', [30 100 60 120], 'Port', '2');

add_block('simulink/Sources/Constant', [sub3 '/V_stator_dq_const'], ...
    'Position', [30 160 80 180], 'Value', 'V_stator_dq');
add_block('simulink/Sources/Constant', [sub3 '/params_const'], ...
    'Position', [30 210 80 230], 'Value', 'paramsVector');
add_block('simulink/Sources/Constant', [sub3 '/omega_s_const'], ...
    'Position', [30 260 80 280], 'Value', 'omega_s');

add_block('simulink/Continuous/Integrator', [sub3 '/FluxIntegrator'], ...
    'Position', [420 80 450 110], ...
    'InitialCondition', 'psi0');

add_block('simulink/User-Defined Functions/MATLAB Function', [sub3 '/CurrentsAndTorque'], ...
    'Position', [150 40 330 130]);
set_matlab_function_script([sub3 '/CurrentsAndTorque'], sprintf([ ...
    'function [currents, Tem] = fcn(psi, params)\n' ...
    '%% Algebraic currents and electromagnetic torque from fluxes\n' ...
    'Lls = params(3); Llr = params(4); Lm = params(5);\n' ...
    'polePairs = params(6);\n' ...
    'Ls = Lls + Lm; Lr = Llr + Lm;\n' ...
    'delta = Ls * Lr - Lm^2;\n' ...
    '\n' ...
    'ids = (Lr * psi(1) - Lm * psi(3)) / delta;\n' ...
    'iqs = (Lr * psi(2) - Lm * psi(4)) / delta;\n' ...
    'idr = (Ls * psi(3) - Lm * psi(1)) / delta;\n' ...
    'iqr = (Ls * psi(4) - Lm * psi(2)) / delta;\n' ...
    'currents = [ids; iqs; idr; iqr];\n' ...
    '\n' ...
    'Tem = 1.5 * polePairs * (psi(1) * iqs - psi(2) * ids);\n' ...
    'end\n']));

add_block('simulink/User-Defined Functions/MATLAB Function', [sub3 '/FluxDerivsAndPowers'], ...
    'Position', [150 155 350 315]);
set_matlab_function_script([sub3 '/FluxDerivsAndPowers'], sprintf([ ...
    'function [dpsi, powers, slip] = fcn(psi, currents, omega_g, V_rotor_dq, V_stator_dq, params, omega_s)\n' ...
    '%% Differential flux equations and power calculations\n' ...
    'Rs = params(1); Rr = params(2);\n' ...
    'polePairs = params(6);\n' ...
    'ids = currents(1); iqs = currents(2);\n' ...
    'idr = currents(3); iqr = currents(4);\n' ...
    '\n' ...
    'vds = V_stator_dq(1); vqs = V_stator_dq(2);\n' ...
    'vdr = V_rotor_dq(1);  vqr = V_rotor_dq(2);\n' ...
    '\n' ...
    'omega_r = polePairs * omega_g;\n' ...
    'omega_slip = omega_s - omega_r;\n' ...
    'slip = omega_slip / omega_s;\n' ...
    '\n' ...
    'dpsi_ds = vds - Rs * ids + omega_s * psi(2);\n' ...
    'dpsi_qs = vqs - Rs * iqs - omega_s * psi(1);\n' ...
    'dpsi_dr = vdr - Rr * idr + omega_slip * psi(4);\n' ...
    'dpsi_qr = vqr - Rr * iqr - omega_slip * psi(3);\n' ...
    'dpsi = [dpsi_ds; dpsi_qs; dpsi_dr; dpsi_qr];\n' ...
    '\n' ...
    'P_stator = 1.5 * (vds * ids + vqs * iqs);\n' ...
    'P_rotor  = 1.5 * (vdr * idr + vqr * iqr);\n' ...
    'P_export = -(P_stator + P_rotor);\n' ...
    'Q_stator = 1.5 * (vqs * ids - vds * iqs);\n' ...
    'S_stator = hypot(P_stator, Q_stator);\n' ...
    'powers = [P_stator; P_rotor; P_export; Q_stator; S_stator];\n' ...
    'end\n']));

add_block('simulink/Sinks/Out1', [sub3 '/Tem'], 'Position', [600 40 630 60], 'Port', '1');
add_block('simulink/Sinks/Out1', [sub3 '/powers'], 'Position', [600 80 630 100], 'Port', '2');
add_block('simulink/Sinks/Out1', [sub3 '/currents_dq'], 'Position', [600 120 630 140], 'Port', '3');
add_block('simulink/Sinks/Out1', [sub3 '/psi_dq'], 'Position', [600 160 630 180], 'Port', '4');
add_block('simulink/Sinks/Out1', [sub3 '/slip'], 'Position', [600 200 630 220], 'Port', '5');

add_line(sub3, 'FluxIntegrator/1', 'CurrentsAndTorque/1', 'autorouting', 'on');
add_line(sub3, 'params_const/1', 'CurrentsAndTorque/2', 'autorouting', 'on');
add_line(sub3, 'FluxIntegrator/1', 'FluxDerivsAndPowers/1', 'autorouting', 'on');
add_line(sub3, 'CurrentsAndTorque/1', 'FluxDerivsAndPowers/2', 'autorouting', 'on');
add_line(sub3, 'Omega_g/1', 'FluxDerivsAndPowers/3', 'autorouting', 'on');
add_line(sub3, 'V_rotor_dq/1', 'FluxDerivsAndPowers/4', 'autorouting', 'on');
add_line(sub3, 'V_stator_dq_const/1', 'FluxDerivsAndPowers/5', 'autorouting', 'on');
add_line(sub3, 'params_const/1', 'FluxDerivsAndPowers/6', 'autorouting', 'on');
add_line(sub3, 'omega_s_const/1', 'FluxDerivsAndPowers/7', 'autorouting', 'on');
add_line(sub3, 'FluxDerivsAndPowers/1', 'FluxIntegrator/1', 'autorouting', 'on');

add_line(sub3, 'CurrentsAndTorque/2', 'Tem/1', 'autorouting', 'on');
add_line(sub3, 'FluxDerivsAndPowers/2', 'powers/1', 'autorouting', 'on');
add_line(sub3, 'CurrentsAndTorque/1', 'currents_dq/1', 'autorouting', 'on');
add_line(sub3, 'FluxIntegrator/1', 'psi_dq/1', 'autorouting', 'on');
add_line(sub3, 'FluxDerivsAndPowers/3', 'slip/1', 'autorouting', 'on');

% -------------------------------------------------------------------------
% 4. Subsystem: Control_and_Limiter (PI Controller + Anti-Windup)
% -------------------------------------------------------------------------
fprintf('Building Subsystem 4: Control_and_Limiter (PI Speed Controller)...\n');
sub4 = [model '/Control_and_Limiter'];
add_block('simulink/Ports & Subsystems/Subsystem', sub4, ...
    'Position', [520 280 750 430]);
clear_subsystem(sub4);

add_block('simulink/Sources/In1', [sub4 '/Omega_g'], 'Position', [30 40 60 60], 'Port', '1');
add_block('simulink/Sources/In1', [sub4 '/P_aero'], 'Position', [30 100 60 120], 'Port', '2');
add_block('simulink/Sources/In1', [sub4 '/currents_dq'], 'Position', [30 160 60 180], 'Port', '3');

add_block('simulink/Sources/Constant', [sub4 '/P_mech_limit_const'], ...
    'Position', [30 220 80 240], 'Value', 'P_mech_limit');

% Continuous Integrator for speed error integral
add_block('simulink/Continuous/Integrator', [sub4 '/SpeedIntegrator'], ...
    'Position', [330 150 360 180], ...
    'InitialCondition', 'speed_error_int_init', ...
    'LimitOutput', 'on', ...
    'UpperSaturationLimit', '50.0', ...
    'LowerSaturationLimit', '-50.0');

add_block('simulink/User-Defined Functions/MATLAB Function', [sub4 '/ControllerFunction'], ...
    'Position', [140 30 290 150]);
set_matlab_function_script([sub4 '/ControllerFunction'], sprintf([ ...
    'function [V_rotor_dq, Tem_ref, d_int, speed_error, int_out] = fcn(omega_g, int_state, Kp, Ki, T_base, omega_ref, Tem_min, Tem_max, vdr_nom, vqr_nom, Kv_dr, Kv_qr)\n' ...
    '%%%% Phase 55B.1: Closed-Loop PI Speed Regulation with Anti-Windup Clamping\n' ...
    'speed_error = omega_g - omega_ref;\n' ...
    'u_p = -Kp * speed_error;\n' ...
    'u_i = -Ki * int_state;\n' ...
    'Tem_raw = T_base + u_p + u_i;\n' ...
    'Tem_ref = min(max(Tem_raw, Tem_min), Tem_max);\n' ...
    'if (Tem_raw <= Tem_min && speed_error > 0) || (Tem_raw >= Tem_max && speed_error < 0)\n' ...
    '    d_int = 0.0;\n' ...
    'else\n' ...
    '    d_int = speed_error;\n' ...
    'end\n' ...
    'delta_T = Tem_ref - T_base;\n' ...
    'vdr = vdr_nom + Kv_dr * delta_T;\n' ...
    'vqr = vqr_nom + Kv_qr * delta_T;\n' ...
    'V_rotor_dq = [vdr; vqr];\n' ...
    'int_out = int_state;\n' ...
    'end\n']));

add_block('simulink/Sources/Constant', [sub4 '/Kp_const'], 'Position', [40 260 70 280], 'Value', 'speed_Kp');
add_block('simulink/Sources/Constant', [sub4 '/Ki_const'], 'Position', [40 300 70 320], 'Value', 'speed_Ki');
add_block('simulink/Sources/Constant', [sub4 '/Tbase_const'], 'Position', [40 340 70 360], 'Value', 'torque_base');
add_block('simulink/Sources/Constant', [sub4 '/OmegaRef_const'], 'Position', [40 380 70 400], 'Value', 'omega_ref');
add_block('simulink/Sources/Constant', [sub4 '/TemMin_const'], 'Position', [40 420 70 440], 'Value', 'torque_min');
add_block('simulink/Sources/Constant', [sub4 '/TemMax_const'], 'Position', [40 460 70 480], 'Value', 'torque_max');
add_block('simulink/Sources/Constant', [sub4 '/VdrNom_const'], 'Position', [40 500 70 520], 'Value', 'vdr_nom');
add_block('simulink/Sources/Constant', [sub4 '/VqrNom_const'], 'Position', [40 540 70 560], 'Value', 'vqr_nom');
add_block('simulink/Sources/Constant', [sub4 '/KvDr_const'], 'Position', [40 580 70 600], 'Value', 'Kv_dr');
add_block('simulink/Sources/Constant', [sub4 '/KvQr_const'], 'Position', [40 620 70 640], 'Value', 'Kv_qr');

add_block('simulink/Sinks/Out1', [sub4 '/V_rotor_dq'], 'Position', [450 40 480 60], 'Port', '1');
add_block('simulink/Sinks/Out1', [sub4 '/P_mech_limit'], 'Position', [450 90 480 110], 'Port', '2');
add_block('simulink/Sinks/Out1', [sub4 '/Tem_ref'], 'Position', [450 140 480 160], 'Port', '3');
add_block('simulink/Sinks/Out1', [sub4 '/speed_error'], 'Position', [450 190 480 210], 'Port', '4');
add_block('simulink/Sinks/Out1', [sub4 '/int_state'], 'Position', [450 240 480 260], 'Port', '5');

add_line(sub4, 'Omega_g/1', 'ControllerFunction/1');
add_line(sub4, 'SpeedIntegrator/1', 'ControllerFunction/2', 'autorouting', 'on');
add_line(sub4, 'Kp_const/1', 'ControllerFunction/3', 'autorouting', 'on');
add_line(sub4, 'Ki_const/1', 'ControllerFunction/4', 'autorouting', 'on');
add_line(sub4, 'Tbase_const/1', 'ControllerFunction/5', 'autorouting', 'on');
add_line(sub4, 'OmegaRef_const/1', 'ControllerFunction/6', 'autorouting', 'on');
add_line(sub4, 'TemMin_const/1', 'ControllerFunction/7', 'autorouting', 'on');
add_line(sub4, 'TemMax_const/1', 'ControllerFunction/8', 'autorouting', 'on');
add_line(sub4, 'VdrNom_const/1', 'ControllerFunction/9', 'autorouting', 'on');
add_line(sub4, 'VqrNom_const/1', 'ControllerFunction/10', 'autorouting', 'on');
add_line(sub4, 'KvDr_const/1', 'ControllerFunction/11', 'autorouting', 'on');
add_line(sub4, 'KvQr_const/1', 'ControllerFunction/12', 'autorouting', 'on');

% Integrator loop
add_line(sub4, 'ControllerFunction/3', 'SpeedIntegrator/1', 'autorouting', 'on');

% Outputs
add_line(sub4, 'ControllerFunction/1', 'V_rotor_dq/1');
add_line(sub4, 'P_mech_limit_const/1', 'P_mech_limit/1');
add_line(sub4, 'ControllerFunction/2', 'Tem_ref/1');
add_line(sub4, 'ControllerFunction/4', 'speed_error/1');
add_line(sub4, 'ControllerFunction/5', 'int_state/1');

% -------------------------------------------------------------------------
% 5. Subsystem: Measurements_and_Export (Exact Phase 55A)
% -------------------------------------------------------------------------
fprintf('Building Subsystem 5: Measurements_and_Export...\n');
sub5 = [model '/Measurements_and_Export'];
add_block('simulink/Ports & Subsystems/Subsystem', sub5, ...
    'Position', [920 60 1110 440]);
clear_subsystem(sub5);

signals = { ...
    'v_wind', 'v_wind_ts'; ...
    'P_aero', 'P_aero_ts'; ...
    'Cp', 'Cp_ts'; ...
    'lambda', 'lambda_ts'; ...
    'Omega_g', 'omega_g_ts'; ...
    'Omega_rot', 'omega_rot_ts'; ...
    'T_drive_hss', 'T_drive_ts'; ...
    'P_mech', 'P_mech_ts'; ...
    'Tem', 'Tem_ts'; ...
    'powers', 'powers_ts'; ...
    'currents_dq', 'currents_ts'; ...
    'psi_dq', 'flux_ts'; ...
    'V_rotor_dq', 'V_rotor_ts'; ...
    'slip', 'slip_ts'; ...
    'speed_error', 'speed_error_ts'; ...
    'int_state', 'int_state_ts'};

for sIdx = 1:size(signals, 1)
    sigName = signals{sIdx, 1};
    tsName = signals{sIdx, 2};
    yPos = 30 + (sIdx - 1) * 25;
    
    add_block('simulink/Sources/In1', [sub5 '/' sigName], ...
        'Position', [30 yPos 60 (yPos + 15)], 'Port', num2str(sIdx));
    
    add_block('simulink/Sinks/To Workspace', [sub5 '/ToWS_' sigName], ...
        'Position', [140 yPos 230 (yPos + 15)], ...
        'VariableName', tsName, ...
        'SaveFormat', 'Timeseries', ...
        'SampleTime', '-1');
    
    add_line(sub5, [sigName '/1'], ['ToWS_' sigName '/1']);
end

% -------------------------------------------------------------------------
% Top-Level Routing
% -------------------------------------------------------------------------
fprintf('Routing top-level lines...\n');

add_line(model, 'Wind Speed Step/1', 'Wind_and_Aerodynamics/1');
add_line(model, 'Pitch Angle Deg/1', 'Wind_and_Aerodynamics/3');
add_line(model, 'Mechanical_Drivetrain/2', 'Wind_and_Aerodynamics/2', 'autorouting', 'on');
add_line(model, 'Wind_and_Aerodynamics/2', 'Mechanical_Drivetrain/1');
add_line(model, 'Wind_and_Aerodynamics/1', 'Control_and_Limiter/2', 'autorouting', 'on');
add_line(model, 'Control_and_Limiter/2', 'Mechanical_Drivetrain/3', 'autorouting', 'on');
add_line(model, 'DFIG_Generator_dq/1', 'Mechanical_Drivetrain/2', 'autorouting', 'on');
add_line(model, 'Mechanical_Drivetrain/1', 'DFIG_Generator_dq/1');
add_line(model, 'Mechanical_Drivetrain/1', 'Control_and_Limiter/1', 'autorouting', 'on');
add_line(model, 'Control_and_Limiter/1', 'DFIG_Generator_dq/2', 'autorouting', 'on');
add_line(model, 'DFIG_Generator_dq/3', 'Control_and_Limiter/3', 'autorouting', 'on');

% Measurement routing
add_line(model, 'Wind Speed Step/1', 'Measurements_and_Export/1', 'autorouting', 'on');
add_line(model, 'Wind_and_Aerodynamics/1', 'Measurements_and_Export/2', 'autorouting', 'on');
add_line(model, 'Wind_and_Aerodynamics/3', 'Measurements_and_Export/3', 'autorouting', 'on');
add_line(model, 'Wind_and_Aerodynamics/4', 'Measurements_and_Export/4', 'autorouting', 'on');
add_line(model, 'Mechanical_Drivetrain/1', 'Measurements_and_Export/5', 'autorouting', 'on');
add_line(model, 'Mechanical_Drivetrain/2', 'Measurements_and_Export/6', 'autorouting', 'on');
add_line(model, 'Mechanical_Drivetrain/3', 'Measurements_and_Export/7', 'autorouting', 'on');
add_line(model, 'Mechanical_Drivetrain/4', 'Measurements_and_Export/8', 'autorouting', 'on');
add_line(model, 'DFIG_Generator_dq/1', 'Measurements_and_Export/9', 'autorouting', 'on');
add_line(model, 'DFIG_Generator_dq/2', 'Measurements_and_Export/10', 'autorouting', 'on');
add_line(model, 'DFIG_Generator_dq/3', 'Measurements_and_Export/11', 'autorouting', 'on');
add_line(model, 'DFIG_Generator_dq/4', 'Measurements_and_Export/12', 'autorouting', 'on');
add_line(model, 'Control_and_Limiter/1', 'Measurements_and_Export/13', 'autorouting', 'on');
add_line(model, 'DFIG_Generator_dq/5', 'Measurements_and_Export/14', 'autorouting', 'on');
add_line(model, 'Control_and_Limiter/4', 'Measurements_and_Export/15', 'autorouting', 'on');
add_line(model, 'Control_and_Limiter/5', 'Measurements_and_Export/16', 'autorouting', 'on');

% -------------------------------------------------------------------------
% Solver Configuration (ode4 Runge-Kutta 4, 1 ms fixed-step)
% -------------------------------------------------------------------------
set_param(model, ...
    'StopTime', num2str(cfg.sim.stopTime_s, 17), ...
    'SolverType', 'Fixed-step', ...
    'Solver', cfg.sim.solver, ...
    'FixedStep', num2str(cfg.sim.stepSize_s, 17), ...
    'SaveOutput', 'on', ...
    'OutputSaveName', 'yout', ...
    'SaveFormat', 'Dataset');

fprintf('Updating model diagram (compilation check)...\n');
set_param(model, 'SimulationCommand', 'update');
fprintf('Saving system to %s...\n', modelFile);
save_system(model, modelFile);
close_system(model, 0);
clear cleanup;

fprintf('SUCCESS: Model built and saved to: %s\n', modelFile);
end

% =========================================================================
% Helper Functions
% =========================================================================
function clear_subsystem(subsystemPath)
    lines = find_system(subsystemPath, 'FindAll', 'on', 'Type', 'line');
    delete_line(lines);
    blocks = find_system(subsystemPath, 'SearchDepth', 1, 'Type', 'block');
    for i = 1:numel(blocks)
        if ~strcmp(blocks{i}, subsystemPath)
            delete_block(blocks{i});
        end
    end
end

function set_matlab_function_script(blockPath, scriptContent)
    config = get_param(blockPath, 'UserData');
    if isempty(config)
        sfRoot = Stateflow.Root;
        chart = sfRoot.find('-isa', 'Stateflow.EMChart', 'Path', blockPath);
        if ~isempty(chart)
            chart.Script = scriptContent;
            return;
        end
    end
    r = sfroot();
    chart = r.find('-isa', 'Stateflow.EMChart', 'Path', blockPath);
    if isempty(chart)
        error('Could not find Stateflow.EMChart for block: %s', blockPath);
    end
    chart.Script = scriptContent;
end

function close_if_loaded(modelName)
    if bdIsLoaded(modelName)
        close_system(modelName, 0);
    end
end
