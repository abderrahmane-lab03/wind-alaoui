# Traçabilité des Graphiques et Données Chiffrées

Ce document relie chaque graphique généré et chaque valeur quantitative citée dans la présentation à son fichier source exact dans le dépôt figé (aucune simulation relancée, aucune donnée synthétique inventée).

**Script générateur des 11 figures PNG (palette unifiée bleu nuit `#0F2744` / gris ardoise / cuivre `#C2410C`, 300 DPI) :** [`generate_redesign_charts.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/scratch/generate_redesign_charts.py)  
**Générateur local unifié PPTX + PDF vectoriels (24 diapositives) :** [`build_all.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/scratch/deck_builder/build_all.py) utilisant `python-pptx`, `ReportLab` (`Segoe UI` / `Consolas` UTF-8) et les 11 figures PNG ci-dessous.  
**Copies archivées pour la soutenance :** [`07_PRESENTATION_SOUTENANCE/figures_presentation/`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/figures_presentation/).

---

## 1. Inventaire complet des 11 graphiques CSV / JSON

| ID | Fichier PNG | Diapo | Sources exactes sur disque | Variables tracées et faits observés |
| :--- | :--- | :--- | :--- | :--- |
| **Chart 0** | `chart0_hero_overview.png` | Dia 01 | `phase55b2_t7_timeseries_s4.csv`<br>`phase55b2_t8_timeseries_tau02.csv` | Courbes réelles `omega_g_rad_s` sur $[2; 18]\text{ s}$ (S4) : pic T7 causal `130.6334 rad/s` (`+6.2842%`, `3.6179°/s`) vs T8 idéal $\tau=0.2\text{ s}$ `123.0486 rad/s` (`+0.1131%`). |
| **Chart 0b** | `chart0b_operating_regimes.png` | Dia 02 | `Cp_NREL5MW_ROSCO_extended.csv`<br>`nrel5mw_dfig_config.m` | Courbe stationnaire continue $P_{\text{export}}(v)$, $P_{\text{aero}}(\theta=0^\circ)$ et $\theta_{\text{eq}}(v)$ de $3$ à $25\text{ m/s}$ calculée sur `ROSCO_extended` (plafond $5.00\text{ MW}$, $\theta_{\text{eq}}(15\text{ m/s}) = 10.53^\circ$). |
| **Chart 1** | `chart1_cp_tables.png` | Dia 05 | `simulation/Cp_NREL5MW_WT_Perf_corrected.csv` (1419 lignes)<br>`Cp_NREL5MW_ROSCO_extended.csv` (936 lignes) | Colonnes `lambda`, `beta_deg`, `Cp`. Max `WT_Perf`: `0.486800` à $\lambda = 7.6896$, $\beta = 0^\circ$ ($\beta \in [-5, +5]^\circ$). Max `ROSCO_ext`: `0.465861` à $\lambda = 7.50$, $\beta = 0^\circ$ ($\beta \in [-5, +30]^\circ$). |
| **Chart 2** | `chart2_inertia_impact.png` | Dia 06 | `phase55b2_timeseries_s4.csv`<br>`phase55b2r_timeseries_s4.csv` | Colonnes `time_s`, `omega_g_rad_s`, `pitch_dot_deg_s`. Comparaison directe S4 avant (`Jeq=546.44`, `+17.79%`, saturation $\pm 8^\circ/\text{s}$) et après correction inertie rotor complet (`Jeq=4653.49`, `+11.52%`, pic $\pm 2.25^\circ/\text{s}$). |
| **Chart 3** | `chart3_dfig_phase55b.png` | Dia 07 | `phase55b_simulink_timeseries_variable.csv` (5001 lignes) | Colonnes `time_s`, `P_stator`, `P_rotor`, `P_export`, `ids`, `iqs`, `idr`, `iqr`, `vdr`, `vqr`. Échelon Zone 2 ($10.6 \to 11.5\text{ m/s}$ à $t=2\text{ s}$) avec toutes les grandeurs DFIG $dq$ exportées. |
| **Chart 4** | `chart4_progression_t0_t8.png` | Dia 11 | `phase55b2_simulink_results.json`, `phase55b2r_simulink_results.json`, `phase55b2_tuning_t{1,2,3,4,5,7}_results.json`, `phase55b2_t8_feasibility_results.json` | Clés `S4.overshoot_pct` (et `sweep_data[0..1].overshoot_pct` pour T8). Montre la trajectoire $+17.79\% \to +11.52\% \to +6.28\%$ (T7) et $+0.28\% / +0.11\%$ (T8 idéal). |
| **Chart 5** | `chart5_zone2_p_vs_pi.png` | Dia 12 | `phase55_simulink_timeseries.csv`<br>`phase55b_simulink_timeseries_variable.csv`<br>`phase55b_simulink_timeseries_subnominal.csv` | Colonnes `time_s`, `omega_g`, `P_export` sur $[0; 5]\text{ s}$. Démontre la suppression du statisme Zone 2 par le régulateur PI anti-windup vs Phase 5.5 proportionnelle seule. |
| **Chart 6** | `chart6_t7_aero_meca_s4.png` | Dia 12 | `phase55b2_t7_timeseries_s4.csv` (30 001 lignes, 14 col., $\Delta t = 1\text{ ms}$) | Colonnes `time_s`, `Cp`, `lambda`, `Tem_Nm`, `Tem_ref_Nm`, `P_export_W` sur $[0; 25]\text{ s}$. Export final stabilisé à $5.0000\text{ MW}$ (seule puissance électrique archivée en T7). |
| **Chart 7** | `chart7_t7_s4_analysis.png` | Dia 13 | `phase55b2_t7_timeseries_s4.csv` (zoom $[2; 16]\text{ s}$) | Colonnes `time_s`, `omega_g_rad_s` (pic `130.6334` à `7.619s`), `pitch_deg` (max `11.6204°`), `pitch_dot_deg_s` (max `3.6179°/s`), `P_aero_W` (`7.0358 MW`), `P_mech_W` (`6.4337 MW`). Zone remplie = `E_clip = 0.8555 MJ` sur `2.228 s`. |
| **Chart 8** | `chart8_t7_vs_t8_common.png` | Dia 14 | `phase55b2_t7_timeseries_s4.csv` (14 col.)<br>`phase55b2_t8_timeseries_tau00.csv` (6 col.)<br>`phase55b2_t8_timeseries_tau02.csv` (9 col.)<br>`phase55b2_t8_timeseries_tau12.csv` (6 col.) | Intersection stricte des colonnes communes : `time_s`, `omega_g_rad_s`, `pitch_deg`, `pitch_dot_deg_s`, `P_aero_W`. T8 $\tau=0.2\text{ s}$ atteint `123.0486 rad/s` (`+0.1131%`, `6.7310°/s`, `5.2811 MW`, `E_clip=0`). |
| **Chart 9** | `chart9_t8_sensitivity.png` | Dia 14 | `05_DONNEES_RESULTATS/phase55b2_t8_feasibility_results.json` | Tableaux `sweep_data` ($\tau_{\text{lead}} \in [0; 2.0]\text{ s}$, minimum à `0.2 s` = `+0.1131%`) et `timing_data` (erreur temporelle $\Delta t$ autour de $\tau_{\text{nom}} = 1.2\text{ s}$, creux $|\Delta\Omega|$). |

---

## 2. Schémas vectoriels d'ingénierie natifs (Dia 1 – Dia 16)

Tous les schémas sont des objets vectoriels natifs éditables (dans PowerPoint `.pptx` et en rendu vectoriel ReportLab `.pdf`), sans icônes décoratives ni cartes arrondies répétitives :

| Schéma | Diapo | Description technique | Sources de vérification |
| :--- | :--- | :--- | :--- |
| **Schéma 1** | Dia 04 | Chaîne directe de conversion (Vent → Rotor → Multiplicateur → DFIG → Convertisseurs → Réseau) + boucles Zone 2/Zone 3 | `build_nrel5mw_dfig_pitch_corrected.m`, `.slx` T7/T8 |
| **Schéma 2** | Dia 05 | Sous-système aérodynamique exact (`TipSpeedRatio`, `DomainGuard`, `CpLookup 2D`, `AeroPowerTorque`) | `build_nrel5mw_dfig_pitch_corrected.m` |
| **Schéma 3** | Dia 06 | Chaîne LSS → HSS ($N = 97$) et topologie mécanique Simulink (`TorqueLimiter`, sommateur `++`, `1/Jeq`, `SpeedIntegrator`) | `nrel5mw_dfig_pitch_config_corrected.m`, `.slx` |
| **Schéma 4** | Dia 07 | Schéma électrique équivalent DFIG d-q (4 états de flux), convertisseur RSC, bus DC idéal et raccordement PCC | `DFIG_Generator_dq (.slx)`, `phase55_simulink_results.json` |
| **Schéma 5** | Dia 08 | Chaîne stationnaire des flux de puissance DFIG à $t = 5\text{ s}$ ($P_{\text{mech}}, P_{\text{ag}}, P_{\text{cu}}, P_s, P_r, P_{\text{export}}$) | `phase55_simulink_results.json`, `phase55_simulink_timeseries.csv` (`t=5s`) |
| **Schéma 6** | Dia 09 | Architecture régulateur PI DFIG + raccordement Hermite $C^1$ + PID T7 & voie feedforward T8 | `chart_105.xml`, `chart_131.xml`, `build_nrel5mw_dfig_pitch_corrected.m` |
| **Schéma 7** | Dia 10 | Pipeline logiciel `.m` $\to$ `.slx` (6 sous-systèmes `ode4`) et audit des 26 blocs `ToWorkspace` | Audit XML des 16 `.slx` & `audit_convergence_results.json` |
| **Schéma 8** | Dia 11 | Chronologie d'évolution T0 $\to$ T8 et protocole S1–S5 | `run_phase55b2_tuning_candidate.m`, `run_phase55b2_t8_feasibility.m` |
| **Schéma 9** | Dia 15 | Matrice de validation critique (5 axes audités + échelle épistémique à 3 niveaux) | Audit croisé `rapport_final`, `.slx`, CSV, JSON et `NREL5MW.py` |

---

## 3. Contrôles de cohérence documentés
- **Inertie $J_{\text{eq}}$ :** `546.436757 kg·m²` en Phase 5.5 / 5.5b / 55b2 pré-R ; `4653.494042 kg·m²` (`H = 7.03 s`) en Phase 5.5b2-R et T1–T8.
- **Équilibre DFIG $t = 5\text{ s}$ (Phase 5.5) :** $P_s = -5\,202\,489{,}88\text{ W}$, $P_r = +202\,489{,}96\text{ W}$, $P_{\text{export}} = 5\,000\,000{,}00\text{ W}$ (résidu $< 2\times 10^{-7}\text{ W}$), $T_{\text{em}} = -41\,875{,}87\text{ N}\cdot\text{m}$, $s = +0{,}021917$.
- **Anomalie de libellé `phase55b2_t9_results_table.csv` :** S1 simulé à `10.6 m/s` (et non `11.4 m/s`), S2 simulé à `11.4 -> 12.0 m/s` (et non `11.4 -> 13.0 m/s`).
- **Terminologie $E_{\text{clip}}$ :** Désigne exclusivement $\int \max(0, P_{\text{aero}} - P_{\text{mech}})\,\mathrm{d}t = 0{,}8555\text{ MJ}$ (et non l'énergie dissipée ni $\Delta E_c = 4{,}1433\text{ MJ}$).
