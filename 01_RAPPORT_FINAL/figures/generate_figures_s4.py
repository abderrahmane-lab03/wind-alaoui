#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Régénération des figures comparatives S4 pour le rapport final NREL 5 MW DFIG.
- Figure 1: comparatif_complet_s4_t7_t8 (png, pdf)
- Figure 2: zoom_transitoire_s4_soutenance (png, pdf)

Données sources (en lecture seule) :
- simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/phase55b2_t7_timeseries_s4.csv
- simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/phase55b2_t8_timeseries_tau00.csv
- simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/phase55b2_t8_timeseries_tau02.csv
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

script_dir = Path(__file__).resolve().parent
out_dir = script_dir

# Résolution robuste de la racine du projet
project_root = script_dir.parents[2]
data_dir = project_root / 'simulation' / 'phase55_simulink_integrated_model' / 'phase55b2_pitch_controller'

csv_t7 = data_dir / 'phase55b2_t7_timeseries_s4.csv'
csv_t8_00 = data_dir / 'phase55b2_t8_timeseries_tau00.csv'
csv_t8_02 = data_dir / 'phase55b2_t8_timeseries_tau02.csv'

for p in [csv_t7, csv_t8_00, csv_t8_02]:
    if not p.is_file():
        raise FileNotFoundError(f"Fichier de données source introuvable : {p}")

df_t7 = pd.read_csv(csv_t7)
df_t8_00 = pd.read_csv(csv_t8_00)
df_t8_02 = pd.read_csv(csv_t8_02)

# Truncate to common horizon 25s
t_max = 25.0
df_t7 = df_t7[df_t7['time_s'] <= t_max]
df_t8_00 = df_t8_00[df_t8_00['time_s'] <= t_max]
df_t8_02 = df_t8_02[df_t8_02['time_s'] <= t_max]

omega_ref = 122.90957658394468

# Reconstruct wind profile on S4
def wind_s4(t):
    v = np.full_like(t, 11.4)
    ramp_mask = (t >= 3.0) & (t <= 6.6)
    v[ramp_mask] = 11.4 + 1.0 * (t[ramp_mask] - 3.0)
    v[t > 6.6] = 15.0
    return v

t = df_t7['time_s'].values
v_wind = wind_s4(t)

# Style configuration
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['figure.titlesize'] = 14

# --- Figure 1: 5-panel comprehensive multi-plot ---
fig, axes = plt.subplots(5, 1, figsize=(11, 14), sharex=True, gridspec_kw={'hspace': 0.15})

# Panel 1: Wind
axes[0].plot(t, v_wind, 'k-', lw=2, label='Vent incident v(t) (S4 : 11.4 -> 15.0 m/s)')
axes[0].axvline(3.0, color='gray', ls='--', alpha=0.7)
axes[0].axvline(6.6, color='gray', ls='--', alpha=0.7)
axes[0].set_ylabel('Vent [m/s]')
axes[0].set_title('Scénario S4 (Rampe sévère 11.4 -> 15.0 m/s à 1.0 m/s²) — Comparaison T7 Causal vs T8 Anticipatif', fontweight='bold')
axes[0].grid(True, alpha=0.3)
axes[0].legend(loc='lower right')

# Panel 2: Speed
axes[1].plot(df_t7['time_s'], df_t7['omega_g_rad_s'], 'r-', lw=2, label='T7 : Causal (Feedback PID filtré) — Pic +6.28%')
axes[1].plot(df_t8_00['time_s'], df_t8_00['omega_g_rad_s'], 'b--', lw=1.8, label='T8 : Feedforward instantané (tau=0s) — Pic +0.28%')
axes[1].plot(df_t8_02['time_s'], df_t8_02['omega_g_rad_s'], 'g-.', lw=2, label='T8 : Anticipation LIDAR idéale (tau=0.2s) — Pic +0.11%')
axes[1].axhline(omega_ref, color='k', ls=':', lw=1.5, label=f'Consigne Omega_ref = {omega_ref:.2f} rad/s (1173.7 rpm)')
axes[1].axhline(omega_ref * 1.02, color='orange', ls='--', alpha=0.6, label='Bande +/- 2%')
axes[1].axhline(omega_ref * 0.98, color='orange', ls='--', alpha=0.6)
axes[1].axhline(omega_ref * 1.03, color='crimson', ls='-', alpha=0.4, label='Seuil arbitraire 3.0%')
axes[1].set_ylabel('Vitesse HSS [rad/s]')
axes[1].grid(True, alpha=0.3)
axes[1].legend(loc='upper right', framealpha=0.9)

# Panel 3: Pitch angle
axes[2].plot(df_t7['time_s'], df_t7['pitch_deg'], 'r-', lw=2, label='T7 (theta_max = 11.62°)')
axes[2].plot(df_t8_00['time_s'], df_t8_00['pitch_deg'], 'b--', lw=1.8, label='T8 tau=0s (theta_max = 10.72°)')
axes[2].plot(df_t8_02['time_s'], df_t8_02['pitch_deg'], 'g-.', lw=2, label='T8 tau=0.2s (theta_max = 10.55°)')
axes[2].set_ylabel('Angle pitch [deg]')
axes[2].grid(True, alpha=0.3)
axes[2].legend(loc='lower right')

# Panel 4: Pitch rate
axes[3].plot(df_t7['time_s'], df_t7['pitch_dot_deg_s'], 'r-', lw=2, label='T7 (max |dtheta/dt| = 3.62 °/s)')
axes[3].plot(df_t8_00['time_s'], df_t8_00['pitch_dot_deg_s'], 'b--', lw=1.8, label='T8 tau=0s (max |dtheta/dt| = 7.27 °/s)')
axes[3].plot(df_t8_02['time_s'], df_t8_02['pitch_dot_deg_s'], 'g-.', lw=2, label='T8 tau=0.2s (max |dtheta/dt| = 6.73 °/s)')
axes[3].axhline(8.0, color='k', ls='--', label='Plafond physique actionneur (+/- 8.0 °/s)')
axes[3].axhline(-8.0, color='k', ls='--')
axes[3].set_ylabel('Vitesse pitch [°/s]')
axes[3].grid(True, alpha=0.3)
axes[3].legend(loc='upper right')

# Panel 5: Mechanical and Aero Power
axes[4].plot(df_t7['time_s'], df_t7['P_aero_W'] * 1e-6, 'r-', lw=1.8, label='T7 : P_aero (pic 7.04 MW)')
axes[4].plot(df_t7['time_s'], df_t7['P_mech_W'] * 1e-6, 'm--', lw=1.8, label='T7 : P_mech transmis (écrêté à 6.43 MW)')
axes[4].plot(df_t8_02['time_s'], df_t8_02['P_aero_W'] * 1e-6, 'g-', lw=2, label='T8 tau=0.2s : P_aero = P_mech (pic 5.28 MW, zéro écrêtage)')
axes[4].set_ylabel('Puissance [MW]')
axes[4].set_xlabel('Temps [s]')
axes[4].grid(True, alpha=0.3)
axes[4].legend(loc='upper right')

plt.xlim(0, t_max)
fig.savefig(out_dir / 'comparatif_complet_s4_t7_t8.png', dpi=300, bbox_inches='tight')
fig.savefig(out_dir / 'comparatif_complet_s4_t7_t8.pdf', bbox_inches='tight')
plt.close(fig)
print('Figure 1 saved.')

# --- Figure 2: Zoom on the critical transient [2.5s, 12.0s] for defense slides ---
fig2, (ax_sp, ax_rt, ax_pw) = plt.subplots(3, 1, figsize=(10, 8), sharex=True, gridspec_kw={'hspace': 0.15})

t_zoom_mask = (df_t7['time_s'] >= 2.0) & (df_t7['time_s'] <= 12.0)
tz = df_t7.loc[t_zoom_mask, 'time_s']

# Zoom speed
ax_sp.plot(tz, df_t7.loc[t_zoom_mask, 'omega_g_rad_s'], 'r-', lw=2.2, label='T7 Causal : Survitesse +6.28% (130.63 rad/s à 7.62s)')
ax_sp.plot(tz, df_t8_02.loc[t_zoom_mask, 'omega_g_rad_s'], 'g-', lw=2.2, label='T8 Preview 200ms : Survitesse +0.11% (123.05 rad/s à 8.05s)')
ax_sp.axhline(omega_ref, color='k', ls=':', lw=1.5, label='Consigne Omega_ref = 122.91 rad/s')
ax_sp.axhline(omega_ref * 1.02, color='orange', ls='--', alpha=0.8, label='Bande nominale +/- 2%')
ax_sp.set_ylabel('Vitesse Omega_g [rad/s]')
ax_sp.set_title('Zoom Transitoire Critique Rafale S4 : Effet Déterminant de l\'Anticipation', fontweight='bold')
ax_sp.grid(True, alpha=0.3)
ax_sp.legend(loc='upper right')

# Zoom pitch rate
ax_rt.plot(tz, df_t7.loc[t_zoom_mask, 'pitch_dot_deg_s'], 'r-', lw=2, label='T7 : Réaction tardive (|dtheta/dt|_max = 3.62 °/s à 4.99s)')
ax_rt.plot(tz, df_t8_02.loc[t_zoom_mask, 'pitch_dot_deg_s'], 'g-', lw=2, label='T8 : Braquage immédiat (|dtheta/dt|_max = 6.73 °/s dès 3.00s)')
ax_rt.axhline(8.0, color='k', ls='--', label='Plafond d\'actionneur (8.0 °/s)')
ax_rt.set_ylabel('Vitesse pitch [°/s]')
ax_rt.grid(True, alpha=0.3)
ax_rt.legend(loc='upper right')

# Zoom power clipping
p_clip_t7 = np.maximum(0, df_t7.loc[t_zoom_mask, 'P_aero_W'] - df_t7.loc[t_zoom_mask, 'P_mech_W']) * 1e-6
ax_pw.fill_between(tz, 0, p_clip_t7, color='red', alpha=0.3, label='T7 : Énergie dissipée par écrêtage E_clip = 0.856 MJ (durée 2.23 s)')
ax_pw.plot(tz, p_clip_t7, 'r-', lw=1.5)
ax_pw.plot(tz, np.zeros_like(tz), 'g-', lw=2, label='T8 : Zéro écrêtage (E_clip = 0.000 MJ, 0 s)')
ax_pw.set_ylabel('Surpuissance écrêtée [MW]')
ax_pw.set_xlabel('Temps [s]')
ax_pw.grid(True, alpha=0.3)
ax_pw.legend(loc='upper right')

ax_sp.set_xlim(2.0, 12.0)
fig2.savefig(out_dir / 'zoom_transitoire_s4_soutenance.png', dpi=300, bbox_inches='tight')
fig2.savefig(out_dir / 'zoom_transitoire_s4_soutenance.pdf', bbox_inches='tight')
plt.close(fig2)
print('Figure 2 saved.')
