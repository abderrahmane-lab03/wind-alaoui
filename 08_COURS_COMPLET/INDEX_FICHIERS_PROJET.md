# Index des Fichiers du Projet NREL 5 MW + DFIG

Cet inventaire relie les fichiers réellement présents dans [`LIVRAISON_FINALE_NREL5MW_DFIG/`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/) et [`simulation/`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/) à leur rôle exact dans la chaîne de calcul et dans le cours [`COURS_COMPLET_NREL5MW_DFIG.pdf`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/08_COURS_COMPLET/COURS_COMPLET_NREL5MW_DFIG.pdf).

---

## 1. Rapport final et cours complet

| Fichier | Rôle exact | Statut |
| :--- | :--- | :--- |
| [`01_RAPPORT_FINAL/rapport_final_nrel5mw_dfig_final.tex`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/01_RAPPORT_FINAL/rapport_final_nrel5mw_dfig_final.tex) | Source LaTeX du mémoire final (21 pages, équations, bibliographie, bilan $E_{\text{clip}}$ vs $\Delta E_c$) | Figé |
| [`01_RAPPORT_FINAL/rapport_final_nrel5mw_dfig_final.pdf`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/01_RAPPORT_FINAL/rapport_final_nrel5mw_dfig_final.pdf) | Version PDF compilée du mémoire | Figé |
| [`01_RAPPORT_FINAL/figures/generate_figures_s4.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/01_RAPPORT_FINAL/figures/generate_figures_s4.py) | Régénère les figures S4 du mémoire à partir des CSV existants | Reproductible |
| [`08_COURS_COMPLET/COURS_COMPLET_NREL5MW_DFIG.tex`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/08_COURS_COMPLET/COURS_COMPLET_NREL5MW_DFIG.tex) | Source LaTeX modulaire du cours complet (`chapters/part01.tex` à `part10.tex` + `biblio.tex`) | Nouveau livrable |
| [`08_COURS_COMPLET/COURS_COMPLET_NREL5MW_DFIG.pdf`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/08_COURS_COMPLET/COURS_COMPLET_NREL5MW_DFIG.pdf) | Cours complet autonome et illustré | Nouveau livrable |

---

## 2. Modèles Simulink (`02_MODELES_SIMULINK/`)

| Modèle `.slx` | Rôle | Sorties exportées sur disque |
| :--- | :--- | :--- |
| [`nrel5mw_dfig_integrated.slx`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/02_MODELES_SIMULINK/nrel5mw_dfig_integrated.slx) | Phase 5.5 : Zone 2, correcteur P seul, $J_{\text{eq}} = 546{,}44\text{ kg}\cdot\text{m}^2$ | CSV complet (`26–28` col. avec $i_{dq}, v_{dq}, P_s, P_r, Q_s$) |
| [`nrel5mw_dfig_pi_integrated.slx`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/02_MODELES_SIMULINK/nrel5mw_dfig_pi_integrated.slx) | Phase 5.5b : Zone 2, PI + tracking anti-windup, $J_{\text{eq}} = 546{,}44\text{ kg}\cdot\text{m}^2$ | CSV complet (`28` col.) |
| [`nrel5mw_dfig_pitch_corrected.slx`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/02_MODELES_SIMULINK/nrel5mw_dfig_pitch_corrected.slx) | Phase 5.5b2-R : inertie rotor complète $J_{\text{eq}} = 4\,653{,}49\text{ kg}\cdot\text{m}^2$, table `ROSCO_extended` | CSV mécaniques/pitch (`phase55b2r_timeseries_s4.csv`) |
| [`nrel5mw_dfig_pitch_t7.slx`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/02_MODELES_SIMULINK/nrel5mw_dfig_pitch_t7.slx) | Candidat causal T7 (PID filtré $f_c = 0{,}40\text{ Hz}$, $K_{d0}=1{,}1738$, Hermite $C^1$) | `14` col. CSV sur S4 (pas de $i_{dq}, P_s, P_r, Q_s$ archivés) |
| [`nrel5mw_dfig_pitch_t8_preview.slx`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/02_MODELES_SIMULINK/nrel5mw_dfig_pitch_t8_preview.slx) | Candidat exploratoire T8 (T7 + feedforward $\theta_{\text{ff}}(v(t+\tau))$ idéal) | `9` col. (`tau02`) ou `6` col. (`tau00`/`tau12`), sans $P_{\text{export}}$ |

---

## 3. Scripts MATLAB de configuration, construction et exécution

| Fichier | Rôle exact |
| :--- | :--- |
| [`03_PARAMETRES_MATLAB/nrel5mw_dfig_config.m`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/03_PARAMETRES_MATLAB/nrel5mw_dfig_config.m) | Paramètres Phase 5.5 (table `WT_Perf_corrected`, DFIG 6 MVA Phase 25, $J_{\text{eq}} = 546{,}44$) |
| [`03_PARAMETRES_MATLAB/nrel5mw_dfig_config_pi.m`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/03_PARAMETRES_MATLAB/nrel5mw_dfig_config_pi.m) | Paramètres Phase 55B.1 ($K_p = 5\,027{,}22$, $K_i = 14\,274{,}82$, loi Jacobienne) |
| [`03_PARAMETRES_MATLAB/nrel5mw_dfig_pitch_config_corrected.m`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/03_PARAMETRES_MATLAB/nrel5mw_dfig_pitch_config_corrected.m) | Paramètres Zone 3 corrigés ($J_{\text{eq}} = 4\,653{,}494$, plafond $6{,}4337\text{ MW}$, Hermite, DISCON) |
| [`03_PARAMETRES_MATLAB/nrel5mw_dfig_pitch_config_t7.m`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/03_PARAMETRES_MATLAB/nrel5mw_dfig_pitch_config_t7.m) | Gains finaux T7 ($K_{p0}=2{,}95$, $K_{i0}=0{,}55$, $K_{d0}=1{,}1738$, $f_c = 0{,}40\text{ Hz}$) |
| [`03_PARAMETRES_MATLAB/build_nrel5mw_dfig_pitch_corrected.m`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/03_PARAMETRES_MATLAB/build_nrel5mw_dfig_pitch_corrected.m) | Construit programmatiquement le modèle `.slx` (6 sous-systèmes, 9 intégrateurs, `ode4` $1\text{ ms}$) |
| [`03_PARAMETRES_MATLAB/audit_temporal_convergence.m`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/03_PARAMETRES_MATLAB/audit_temporal_convergence.m) | Teste la convergence numérique à $h \in \{1{,}0;\ 0{,}5;\ 0{,}2\}\text{ ms}$ |
| [`run_phase55b2_tuning_candidate.m`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/run_phase55b2_tuning_candidate.m) | Exécute S1–S5 pour T1–T7 (prouve que S1 = `10.6 m/s` et S2 = `11.4->12.0 m/s`) |
| [`run_phase55b2_t8_feasibility.m`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/run_phase55b2_t8_feasibility.m) | Balayage T8 ($\tau_{\text{lead}}$, $\Delta t$, $v_{\text{end}}$) par modification Stateflow `EMChart` |

---

## 4. Scripts Python (`04_SCRIPTS_PYTHON/`)

| Fichier | Rôle exact |
| :--- | :--- |
| [`bem_aerodynamics.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/04_SCRIPTS_PYTHON/bem_aerodynamics.py) | Solveur aérodynamique BEM stationnaire sur `Files(1).zip` (sans contrôleur ni dynamique) |
| [`dfig_dq_python_reference.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/04_SCRIPTS_PYTHON/dfig_dq_python_reference.py) | Point d'équilibre statique DFIG en Python et vérification des résidus algébriques |
| [`test_phase55_simulink.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/04_SCRIPTS_PYTHON/test_phase55_simulink.py) | Audit de cohérence statique/dynamique Phase 5.5 à partir des CSV/JSON |
| [`test_phase55b1_pi_controller.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/04_SCRIPTS_PYTHON/test_phase55b1_pi_controller.py) | Vérification des performances PI Zone 2 (suppression du statisme) |
| [`test_phase55b2_t7_evaluation.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/04_SCRIPTS_PYTHON/test_phase55b2_t7_evaluation.py) | Évaluation des seuils contractuels S1–S5 de T7 vs T5 |

---

## 5. Données, résultats et documentation (`05_DONNEES_RESULTATS/`, `06_DOCUMENTATION/`)

- **Tables aérodynamiques :** [`Cp_NREL5MW_ROSCO_extended.csv`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/05_DONNEES_RESULTATS/Cp_NREL5MW_ROSCO_extended.csv) (`936` lignes, $\beta \in [-5^\circ; +30^\circ]$) et `Cp_NREL5MW_WT_Perf_corrected.csv` (`1419` lignes, $\beta \in [-5^\circ; +5^\circ]$).
- **Séries temporelles & JSON vérifiés :** [`phase55_simulink_results.json`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/05_DONNEES_RESULTATS/phase55_simulink_results.json), [`phase55b_simulink_timeseries.csv`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/05_DONNEES_RESULTATS/phase55b_simulink_timeseries.csv), [`phase55b2_t7_timeseries_s4.csv`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/05_DONNEES_RESULTATS/phase55b2_t7_timeseries_s4.csv), [`phase55b2_t8_timeseries_tau02.csv`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/05_DONNEES_RESULTATS/phase55b2_t8_timeseries_tau02.csv), [`phase55b2_t8_feasibility_results.json`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/05_DONNEES_RESULTATS/phase55b2_t8_feasibility_results.json).
- **Rapports d'audit techniques :** [`PHASE55B1_AUDIT.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/06_DOCUMENTATION/PHASE55B1_AUDIT.md), [`PHASE55B2_DESIGN.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/06_DOCUMENTATION/PHASE55B2_DESIGN.md), [`PROJECT_ARCHITECTURE_AND_DEPENDENCIES.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/06_DOCUMENTATION/PROJECT_ARCHITECTURE_AND_DEPENDENCIES.md).
