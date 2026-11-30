function audit_temporal_convergence()
folder = fileparts(mfilename('fullpath'));
addpath(folder);

cfg = nrel5mw_dfig_pitch_config();
model = cfg.sim.modelName;
if ~bdIsLoaded(model)
    load_system(cfg.sim.modelFile);
end
mws = get_param(model, 'ModelWorkspace');

assignin(mws, 'wind_mode', 1);
assignin(mws, 'wind_v0', 11.4);
assignin(mws, 'wind_v1', 15.0);
assignin(mws, 'wind_t_start', 3.0);
assignin(mws, 'wind_ramp_rate', 0.0);
assignin(mws, 'P_mech_limit', cfg.mech.powerLimit_protective_W);
assignin(mws, 'pitch_min_deg', cfg.pitch.pitchMin_deg);
assignin(mws, 'pitch_max_deg', cfg.pitch.pitchMax_deg);

set_param(model, 'StopTime', '10.0');

steps = [0.001, 0.0005, 0.0002];
step_names = {'1.0 ms', '0.5 ms', '0.2 ms'};

res = struct();

for i = 1:numel(steps)
    h = steps(i);
    set_param(model, 'FixedStep', num2str(h, '%.6f'));
    simOut = sim(model);
    
    t = simOut.get('omega_g_ts').Time;
    w = squeeze(simOut.get('omega_g_ts').Data);
    p = squeeze(simOut.get('pitch_deg_ts').Data);
    pm = squeeze(simOut.get('P_mech_ts').Data);
    
    pow_raw = squeeze(simOut.get('powers_ts').Data);
    if size(pow_raw, 1) == 5
        pe = pow_raw(3, :)';
    else
        pe = pow_raw(:, 3);
    end
    
    res(i).h = h;
    res(i).name = step_names{i};
    res(i).w_max = max(w);
    res(i).P_mech_max = max(pm);
    res(i).P_export_max = max(pe);
    res(i).pitch_max = max(p);
    res(i).pitch_final = p(end);
    res(i).w_final = w(end);
    res(i).E_export_MJ = trapz(t, pe) * 1e-6;
    res(i).E_mech_MJ = trapz(t, pm) * 1e-6;
end

fprintf('\n========================================================================================\n');
fprintf('CONVERGENCE TEMPORELLE S3 (11.4 -> 15.0 m/s, t=0..10 s)\n');
fprintf('========================================================================================\n');
fprintf('%-10s | %-14s | %-14s | %-14s | %-12s | %-12s | %-12s\n', ...
    'Pas h', 'Omega_max', 'P_mech_max', 'P_exp_max', 'Pitch_max', 'Pitch(10s)', 'E_exp(MJ)');
fprintf('----------------------------------------------------------------------------------------\n');
for i = 1:numel(steps)
    fprintf('%-10s | %10.5f rad/s | %10.4f MW | %10.4f MW | %9.4f ° | %9.4f ° | %9.4f MJ\n', ...
        res(i).name, res(i).w_max, res(i).P_mech_max*1e-6, res(i).P_export_max*1e-6, ...
        res(i).pitch_max, res(i).pitch_final, res(i).E_export_MJ);
end

% Compute pairwise differences
fprintf('\n--- Écarts entre pas de discrétisation ---\n');
fprintf('Delta(0.5ms - 1.0ms):\n');
fprintf('  dOmega_max   = %+.6e rad/s\n', res(2).w_max - res(1).w_max);
fprintf('  dP_exp_max   = %+.6e W\n', res(2).P_export_max - res(1).P_export_max);
fprintf('  dPitch_max   = %+.6e deg\n', res(2).pitch_max - res(1).pitch_max);
fprintf('  dPitch(10s)  = %+.6e deg\n', res(2).pitch_final - res(1).pitch_final);
fprintf('  dE_exp       = %+.6e MJ\n', res(2).E_export_MJ - res(1).E_export_MJ);

fprintf('\nDelta(0.2ms - 0.5ms):\n');
fprintf('  dOmega_max   = %+.6e rad/s\n', res(3).w_max - res(2).w_max);
fprintf('  dP_exp_max   = %+.6e W\n', res(3).P_export_max - res(2).P_export_max);
fprintf('  dPitch_max   = %+.6e deg\n', res(3).pitch_max - res(2).pitch_max);
fprintf('  dPitch(10s)  = %+.6e deg\n', res(3).pitch_final - res(2).pitch_final);
fprintf('  dE_exp       = %+.6e MJ\n', res(3).E_export_MJ - res(2).E_export_MJ);

% Save to json
out_file = fullfile(folder, 'audit_convergence_results.json');
fid = fopen(out_file, 'w');
fwrite(fid, jsonencode(res, 'PrettyPrint', true), 'char');
fclose(fid);
fprintf('\nRésultats sauvegardés dans: %s\n', out_file);
end
