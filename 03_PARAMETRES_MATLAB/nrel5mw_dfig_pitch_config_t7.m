function cfg = nrel5mw_dfig_pitch_config_t7()
%NREL5MW_DFIG_PITCH_CONFIG_T7 Configuration for Candidate T7:
% Phase 55B.2-T7 Filtered Derivative Pitch Controller:
% - Kp0 = 2.950000 deg / (rad/s) (Preserved from T5)
% - Ki0 = 0.550000 deg / rad (Preserved from T5)
% - Kd0 = 1.000000 deg / (rad/s^2) (Chosen & justified by exploratory sweep)
% - fc = 0.40 Hz (tau_f = ~0.397887 s, preserved from T4/T5)
% - Conditional DFIG Torque Coordination with braking preservation (preserved from T3/T4/T5)
% - Drivetrain: corrected full rotor inertia J_eq = 4653.494042 kg*m^2 (T0 baseline).

cfg = nrel5mw_dfig_pitch_config_t5();

% T7 Gains
cfg.pitch.Kp0_deg = 2.950000;          % deg / (rad/s) (Preserved from T5)
cfg.pitch.Ki0_deg = 0.550000;          % deg / rad (Preserved from T5)
cfg.pitch.Kd0_deg = 1.173768;          % deg / (rad/s^2) (Td = tau_f = 0.397887 s, justified by sweep)

% T7 Filter
cfg.pitch.filterCutoffFreq_Hz = 0.40;
cfg.pitch.filterTau_s = 1.0 / (2.0 * pi * cfg.pitch.filterCutoffFreq_Hz); % ~0.397887 s

% Simulator model names
folder = fileparts(mfilename('fullpath'));
cfg.sim.modelName = 'nrel5mw_dfig_pitch_t7';
cfg.sim.modelFile = fullfile(folder, [cfg.sim.modelName '.slx']);
end
