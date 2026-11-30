function results = run_phase55_simulation()
%RUN_PHASE55_SIMULATION Execute the integrated NREL 5 MW DFIG Simulink model.
%
% Runs a 5.0-second dynamic simulation with:
% - Fixed-step solver ode4 (Runge-Kutta 4th order, dt = 1 ms)
% - Wind profile: 10.6 m/s nominal steady-state, stepping to 11.5 m/s at t = 2.0 s
% - Full logging of aerodynamic, mechanical, electrical dq, and control variables
% - Exports phase55_simulink_timeseries.csv and phase55_simulink_results.json

fprintf('=== Running Phase 55A Integrated Simulink Simulation ===\n');

folder = fileparts(mfilename('fullpath'));
addpath(folder);

cfg = nrel5mw_dfig_config();
model = cfg.sim.modelName;

if ~bdIsLoaded(model)
    load_system(cfg.sim.modelFile);
end

% Set simulation stop time to 5.0 s
set_param(model, 'StopTime', '5.0');

fprintf('Executing sim(''%s'')...\n', model);
tic;
simOut = sim(model);
elapsedSec = toc;
fprintf('Simulation completed in %.2f seconds.\n', elapsedSec);

% Extract signals from simulation output or base workspace
varNames = simOut.who;
fprintf('Logged simulation output variables: %s\n', strjoin(varNames, ', '));

if ismember('omega_g_ts', varNames)
    ts_w = simOut.get('omega_g_ts');
    ts_w_rot = simOut.get('omega_rot_ts');
    ts_v_wind = simOut.get('v_wind_ts');
    ts_paero = simOut.get('P_aero_ts');
    ts_pmech = simOut.get('P_mech_ts');
    ts_tem = simOut.get('Tem_ts');
    ts_powers = simOut.get('powers_ts');
    ts_currents = simOut.get('currents_ts');
    ts_flux = simOut.get('flux_ts');
    ts_vrotor = simOut.get('V_rotor_ts');
    ts_slip = simOut.get('slip_ts');
    ts_cp = simOut.get('Cp_ts');
    ts_lambda = simOut.get('lambda_ts');
    ts_tdrive = simOut.get('T_drive_ts');
elseif exist('omega_g_ts', 'var')
    ts_w = omega_g_ts;
    ts_w_rot = omega_rot_ts;
    ts_v_wind = v_wind_ts;
    ts_paero = P_aero_ts;
    ts_pmech = P_mech_ts;
    ts_tem = Tem_ts;
    ts_powers = powers_ts;
    ts_currents = currents_ts;
    ts_flux = flux_ts;
    ts_vrotor = V_rotor_ts;
    ts_slip = slip_ts;
    ts_cp = Cp_ts;
    ts_lambda = lambda_ts;
    ts_tdrive = T_drive_ts;
else
    error('Could not locate logged timeseries signals.');
end

time_s = ts_w.Time;
omega_g = squeeze(ts_w.Data);
omega_rot = squeeze(ts_w_rot.Data);
v_wind = squeeze(ts_v_wind.Data);
P_aero = squeeze(ts_paero.Data);
P_mech = squeeze(ts_pmech.Data);
Tem = squeeze(ts_tem.Data);
T_drive = squeeze(ts_tdrive.Data);
slip = squeeze(ts_slip.Data);
Cp = squeeze(ts_cp.Data);
lambda = squeeze(ts_lambda.Data);

powers = squeeze(ts_powers.Data);     % Expected N x 5
currents = squeeze(ts_currents.Data); % Expected N x 4
fluxes = squeeze(ts_flux.Data);       % Expected N x 4
V_rotor = squeeze(ts_vrotor.Data);    % Expected N x 2

% Transpose if Simulink oriented signals as [Channels x Samples]
if size(powers, 1) == 5 && size(powers, 2) == numel(time_s)
    powers = powers';
end
if size(currents, 1) == 4 && size(currents, 2) == numel(time_s)
    currents = currents';
end
if size(fluxes, 1) == 4 && size(fluxes, 2) == numel(time_s)
    fluxes = fluxes';
end
if size(V_rotor, 1) == 2 && size(V_rotor, 2) == numel(time_s)
    V_rotor = V_rotor';
end

P_stator = powers(:, 1);
P_rotor = powers(:, 2);
P_export = powers(:, 3);
Q_stator = powers(:, 4);
S_stator = powers(:, 5);

ids = currents(:, 1);
iqs = currents(:, 2);
idr = currents(:, 3);
iqr = currents(:, 4);

psi_ds = fluxes(:, 1);
psi_qs = fluxes(:, 2);
psi_dr = fluxes(:, 3);
psi_qr = fluxes(:, 4);

vdr = V_rotor(:, 1);
vqr = V_rotor(:, 2);

% Consistency checks
assert(~any(isnan(omega_g)), 'NaN detected in omega_g');
assert(~any(isinf(omega_g)), 'Inf detected in omega_g');
assert(~any(isnan(P_export)), 'NaN detected in P_export');
assert(~any(isinf(P_export)), 'Inf detected in P_export');
assert(~any(isnan(Tem)), 'NaN detected in Tem');

% Print Initial conditions comparison (t=0)
fprintf('\n--- Conditions Initiales (t = 0.000 s) ---\n');
fprintf('  Omega_g:        %10.4f rad/s  (cible: %10.4f)\n', omega_g(1), cfg.init.omegaG_rad_s);
fprintf('  Tem:            %10.2f N.m    (cible: %10.2f)\n', Tem(1), cfg.ctrl.torqueBase_Nm);
fprintf('  P_export:       %10.4f MW     (cible:    5.0000)\n', P_export(1)/1e6);
fprintf('  P_stator:       %10.4f MW     (cible:   -5.2025)\n', P_stator(1)/1e6);
fprintf('  P_rotor:        %10.4f MW     (cible:    0.2025)\n', P_rotor(1)/1e6);
fprintf('  Q_stator:       %10.4f MVAR   (cible:    1.6816)\n', Q_stator(1)/1e6);
fprintf('  i_ds:           %10.2f A      (cible:  -6156.25)\n', ids(1));
fprintf('  i_qs:           %10.2f A      (cible:  -1989.86)\n', iqs(1));
fprintf('  i_dr:           %10.2f A      (cible:   6369.42)\n', idr(1));
fprintf('  i_qr:           %10.2f A      (cible:   -335.10)\n', iqr(1));
fprintf('  psi_ds:         %10.6f Wb     (cible:    0.005026)\n', psi_ds(1));
fprintf('  psi_qs:         %10.6f Wb     (cible:   -1.509968)\n', psi_qs(1));
fprintf('  psi_dr:         %10.6f Wb     (cible:    0.241856)\n', psi_dr(1));
fprintf('  psi_qr:         %10.6f Wb     (cible:   -1.473728)\n', psi_qr(1));

% Print steady-state before step (t = 1.999 s)
idx_pre = find(time_s >= 1.999, 1);
fprintf('\n--- Régime Permanent Nominal (t = 1.999 s, v_wind = 10.6 m/s) ---\n');
fprintf('  Omega_g:        %10.4f rad/s  (%6.2f rpm)\n', omega_g(idx_pre), omega_g(idx_pre)*60/(2*pi));
fprintf('  Omega_rot:      %10.4f rad/s  (%6.2f rpm)\n', omega_rot(idx_pre), omega_rot(idx_pre)*60/(2*pi));
fprintf('  Cp:             %10.4f\n', Cp(idx_pre));
fprintf('  lambda:         %10.4f\n', lambda(idx_pre));
fprintf('  P_aero:         %10.4f MW\n', P_aero(idx_pre)/1e6);
fprintf('  P_mech:         %10.4f MW\n', P_mech(idx_pre)/1e6);
fprintf('  Tem:            %10.2f N.m\n', Tem(idx_pre));
fprintf('  T_drive:        %10.2f N.m\n', T_drive(idx_pre));
fprintf('  P_export:       %10.4f MW\n', P_export(idx_pre)/1e6);
fprintf('  Slip:           %10.4f\n', slip(idx_pre));

% Print post-step state (t = 5.000 s, v_wind = 11.5 m/s)
fprintf('\n--- Réponse à l''échelon de vent (t = 5.000 s, v_wind = 11.5 m/s) ---\n');
fprintf('  Omega_g:        %10.4f rad/s  (%6.2f rpm)\n', omega_g(end), omega_g(end)*60/(2*pi));
fprintf('  Omega_rot:      %10.4f rad/s  (%6.2f rpm)\n', omega_rot(end), omega_rot(end)*60/(2*pi));
fprintf('  Cp:             %10.4f\n', Cp(end));
fprintf('  P_aero:         %10.4f MW\n', P_aero(end)/1e6);
fprintf('  P_mech:         %10.4f MW\n', P_mech(end)/1e6);
fprintf('  Tem:            %10.2f N.m\n', Tem(end));
fprintf('  T_drive:        %10.2f N.m\n', T_drive(end));
fprintf('  P_export:       %10.4f MW\n', P_export(end)/1e6);
fprintf('  Slip:           %10.4f\n', slip(end));

% Export timeseries table to CSV
tTable = table(time_s, v_wind, omega_g, omega_rot, Cp, lambda, ...
    P_aero, P_mech, T_drive, Tem, P_stator, P_rotor, P_export, Q_stator, S_stator, ...
    ids, iqs, idr, iqr, psi_ds, psi_qs, psi_dr, psi_qr, vdr, vqr, slip);

csvPath = fullfile(folder, 'phase55_simulink_timeseries.csv');
writetable(tTable, csvPath);
fprintf('\nSaved timeseries to: %s (%d rows)\n', csvPath, height(tTable));

% Export summary metrics to JSON
results = struct();
results.status = 'SUCCESS';
results.modelName = model;
results.simDuration_s = time_s(end);
results.stepSize_s = cfg.sim.stepSize_s;
results.solver = cfg.sim.solver;
results.t0_metrics = struct( ...
    'time_s', 0.0, ...
    'omega_g_rad_s', omega_g(1), ...
    'omega_rot_rad_s', omega_rot(1), ...
    'P_export_W', P_export(1), ...
    'P_stator_W', P_stator(1), ...
    'P_rotor_W', P_rotor(1), ...
    'Q_stator_var', Q_stator(1), ...
    'Tem_Nm', Tem(1), ...
    'slip', slip(1), ...
    'currents_dq_A', [ids(1), iqs(1), idr(1), iqr(1)], ...
    'flux_dq_Wb', [psi_ds(1), psi_qs(1), psi_dr(1), psi_qr(1)]);
results.pre_step_metrics = struct( ...
    'time_s', time_s(idx_pre), ...
    'v_wind_ms', v_wind(idx_pre), ...
    'omega_g_rad_s', omega_g(idx_pre), ...
    'P_export_W', P_export(idx_pre), ...
    'Tem_Nm', Tem(idx_pre));
results.final_metrics = struct( ...
    'time_s', time_s(end), ...
    'v_wind_ms', v_wind(end), ...
    'omega_g_rad_s', omega_g(end), ...
    'P_export_W', P_export(end), ...
    'Tem_Nm', Tem(end), ...
    'P_mech_W', P_mech(end));

jsonPath = fullfile(folder, 'phase55_simulink_results.json');
fid = fopen(jsonPath, 'w');
fprintf(fid, '%s\n', jsonencode(results, 'PrettyPrint', true));
fclose(fid);
fprintf('Saved summary to: %s\n', jsonPath);

close_system(model, 0);
fprintf('=== Simulation Finished Cleanly ===\n');
end
