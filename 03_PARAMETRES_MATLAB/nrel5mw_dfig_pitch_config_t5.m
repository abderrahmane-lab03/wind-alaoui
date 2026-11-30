function cfg = nrel5mw_dfig_pitch_config_t5()
%NREL5MW_DFIG_PITCH_CONFIG_T5 Configuration for Targeted Candidate T5:
% Phase 55B.2-T5 Targeted Pitch Tuning:
% - Kp0 = 2.950000 deg / (rad/s) (Targeted boost to achieve strict <= 7.00% overshoot on S3)
% - Ki0 = 0.550000 deg / rad (Preserved from T4)
% - fc = 0.40 Hz (tau_f = ~0.397887 s, preserved from T4)
% - Conditional DFIG Torque Coordination with braking preservation (preserved from T3/T4)
% - Drivetrain: corrected full rotor inertia J_eq = 4653.494042 kg*m^2 (T0 baseline).

cfg = nrel5mw_dfig_pitch_config_corrected();

% T5 Targeted Pitch Gains
cfg.pitch.Kp0_deg = 2.950000;          % deg / (rad/s)
cfg.pitch.Ki0_deg = 0.550000;          % deg / rad

% T5 Filter (Preserved from T4)
cfg.pitch.filterCutoffFreq_Hz = 0.40;
cfg.pitch.filterTau_s = 1.0 / (2.0 * pi * cfg.pitch.filterCutoffFreq_Hz); % ~0.397887 s

% T5 Conditional Coordination threshold (Preserved from T3/T4)
cfg.dfig.thetaHold_deg = 3.0;

% Simulator model names
folder = fileparts(mfilename('fullpath'));
cfg.sim.modelName = 'nrel5mw_dfig_pitch_t5';
cfg.sim.modelFile = fullfile(folder, [cfg.sim.modelName '.slx']);
end
