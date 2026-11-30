# Architecture Système et Dépendances — NREL 5 MW / DFIG

**Workspace :** `C:\Users\hakuna\Documents\Codex\wind alaoui\simulation`  
**Date :** 21 novembre 2026  
**Document :** [`simulation/project_audit/PROJECT_ARCHITECTURE_AND_DEPENDENCIES.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/project_audit/PROJECT_ARCHITECTURE_AND_DEPENDENCIES.md)  

---

## 1. Schéma Fonctionnel Global de la Chaîne Éolienne

L'architecture du système modélisé dans Simulink (`nrel5mw_dfig_pitch_t7.slx` et `nrel5mw_dfig_integrated.slx`) reproduit l'intégralité de la chaîne de conversion d'énergie, de la masse d'air incidente jusqu'à l'injection réseau :

```
   +---------------------------------------------------------------------------------------------------------+
   |                                     PROFIL DE VENT TEMPOREL v(t)                                         |
   +----------------------------------------------------+----------------------------------------------------+
                                                        |
                                                        | v(t)
                                                        v
   +---------------------------------------------------------------------------------------------------------+
   | [SOUS-SYSTÈME 1] VENT & AÉRODYNAMIQUE ROTORIQUE                                                         |
   |                                                                                                         |
   | - Vitesse spécifique : lambda = (Omega_rot * R) / v                                                     |
   | - Coefficient de puissance : Cp = f(lambda, theta) via 2D Lookup Table (WT_Perf / ROSCO)                |
   | - Puissance captée : P_aero = 0.5 * rho * pi * R^2 * v^3 * Cp(lambda, theta)                           |
   | - Couple aérodynamique LSS : T_aero_lss = P_aero / Omega_rot                                            |
   +----------------------------------------------------+----------------------------------------------------+
                                                        |
                                                        | T_aero_lss
                                                        v
   +---------------------------------------------------------------------------------------------------------+
   | [SOUS-SYSTÈME 2] LIGNE D'ARBRE MÉCANIQUE & MULTIPLICATEUR                                               |
   |                                                                                                         |
   | - Rapport de transmission : N_gear = 97.0:1                                                             |
   | - Couple moteur ramené sur HSS : T_drive = T_aero_lss / N_gear                                          |
   | - Inertie équivalente HSS corrigée : J_eq = J_gen + J_rotor / N_gear^2 = 4653.494 kg*m^2                |
   | - Équation dynamique : d(Omega_g)/dt = (T_drive - T_mech_eff) / J_eq                                    |
   | - Vitesse rotor LSS : Omega_rot = Omega_g / N_gear                                                      |
   +----------------------------------------------------+----------------------------------------------------+
                                                        | Omega_g (HSS)
                            +---------------------------+---------------------------+
                            |                                                       |
                            v                                                       v
   +-----------------------------------------------+   +-----------------------------------------------------+
   | [SOUS-SYSTÈME 4.A] RÉGULATEUR DE CALAGE PITCH |   | [SOUS-SYSTÈME 4.B] RÉGULATEUR DE VITESSE & COUPLE   |
   | (Zone 3 : v >= 11.4 m/s)                      |   | (Zone 2 & Zone 3)                                   |
   |                                               |   |                                                     |
   | - Erreur filtrée : e = Omega_g - Omega_ref    |   | - Régulateur PI de vitesse génératrice              |
   | - Gain scheduling : 1 / (1 + theta / theta_k) |   | - Limiteur C1-smooth ou Hard-Cap sur couple         |
   | - Régulateur PID avec dérivée filtrée (T7)    |   | - Plafonnement : T_cap = P_limit / Omega_g          |
   | - Limiteur de vitesse de pas : +/- 8.0 deg/s  |   | - Calcul consigne couple : T_em_ref                 |
   | - Saturation d'angle : [0.0°, 90.0°]          |   | - Orientation flux statorique (SFOC) -> (v_dr,v_qr) |
   +-----------------------+-----------------------+   +--------------------------+--------------------------+
                           |                                                      |
                           | theta (Angle de pas)                                 | (v_dr, v_qr, T_em_ref)
                           v                                                      v
              (Rétroaction vers Aéro)                 +------------------------------------------------------+
                                                      | [SOUS-SYSTÈME 3] GÉNÉRATRICE DFIG (MADA)             |
                                                      |                                                      |
                                                      | - Modèle d'état d-q 4ème ordre (flux stator/rotor)  |
                                                      | - Tensions statoriques raccordées réseau (690V, 60Hz)|
                                                      | - Tensions rotoriques v_dr, v_qr appliquées          |
                                                      | - Couple électromagnétique T_em                      |
                                                      | - Puissance statorique P_s, rotorique P_r            |
                                                      | - Puissance électrique exportée P_export = P_s + P_r |
                                                      +------------------------------------------------------+
```

---

## 2. Équations Mathématiques & Paramètres de Référence

### 2.1 Aérodynamique & Rotor NREL 5 MW
- Rayon du rotor : $R = 63{,}0	ext{ m}$ (Diamètre $126{,}0	ext{ m}$, Surface balayée $A = 12\,469	ext{ m}^2$)
- Masse volumique de l'air : $ho = 1{,}225	ext{ kg/m}^3$
- Vitesse nominale du vent : $v_{	ext{rated}} = 11{,}4	ext{ m/s}$
- Angle de calage optimal sous le nominal : $	heta_{	ext{opt}} = 0{,}0^\circ$
- TSR optimal : $\lambda_{	ext{opt}} pprox 7{,}55$, avec $C_{p,\max} pprox 0{,}482$
- Vitesse rotorique nominale LSS : $\Omega_{	ext{rot,rated}} = 12{,}10	ext{ rpm} = 1{,}267109	ext{ rad/s}$

### 2.2 Ligne d'Arbre & Mécanique
- Rapport du multiplicateur : $N_{	ext{gear}} = 97{,}0:1$
- Vitesse nominale de la génératrice HSS :
  $$\Omega_{g,	ext{rated}} = N_{	ext{gear}} 	imes \Omega_{	ext{rot,rated}} = 97{,}0 	imes 1{,}267109 = 122{,}909577	ext{ rad/s} \quad (1173{,}7	ext{ rpm})$$
- Inerties physiques NREL 5 MW (Tableau 4-1 de Jonkman et al., 2009) :
  - Inertie génératrice HSS : $J_{	ext{gen}} = 534{,}116	ext{ kg}\cdot	ext{m}^2$
  - Inertie totale du rotor assemblé LSS (moyeu + 3 pales avec déport et cône) : $J_{	ext{rotor}} = 38\,759\,000	ext{ kg}\cdot	ext{m}^2$
  - Inertie équivalente totale ramenée sur HSS :
    $$J_{	ext{eq}} = J_{	ext{gen}} + rac{J_{	ext{rotor}}}{N_{	ext{gear}}^2} = 534{,}116 + rac{38\,759\,000}{97^2} = 534{,}116 + 4119{,}378 = \mathbf{4653{,}494	ext{ kg}\cdot	ext{m}^2}$$
  - *(Note : le modèle initial Phase 55B.2 omettait les pales et utilisait $546{,}4	ext{ kg}\cdot	ext{m}^2$, corrigé en Phase 55B.2-R)*.

### 2.3 Génératrice Asynchrone à Double Alimentation (DFIG / MADA)
Dimensionnement issu de la Phase 25 (`phase25_reference_design.py`) et harmonisé en Phase 55A :
- Puissance active nominale exportée : $P_{	ext{rated}} = 5{,}0000	ext{ MW}$
- Tension statorique nominale L-L RMS : $V_s = 690	ext{ V}$ (amplitude de phase $V_{sm} = 690 \sqrt{2/3} pprox 563{,}38	ext{ V}$)
- Fréquence électrique réseau : $f = 60{,}0	ext{ Hz}$ ($\omega_s = 2\pi f pprox 376{,}9911	ext{ rad/s}$)
- Nombre de paires de pôles : $p = 3$ (Vitesse synchrone $\Omega_s = \omega_s / p = 125{,}6637	ext{ rad/s} = 1200{,}0	ext{ rpm}$)
- Glissement au régime nominal :
  $$s = rac{\Omega_s - \Omega_g}{\Omega_s} = rac{125{,}6637 - 122{,}9096}{125{,}6637} = +0{,}02192 \quad (+2{,}19\%)$$
- Paramètres du circuit équivalent en $\Gamma$ ou en $T$ :
  - $R_s = 0{,}00111\ \Omega$ (résistance statorique)
  - $R_r = 0{,}00109\ \Omega$ (résistance rotorique ramenée)
  - $L_{ls} = 0{,}0739	ext{ mH}$, $L_{lr} = 0{,}0739	ext{ mH}$, $L_m = 2{,}538	ext{ mH}$
- Équations de flux d-q (repère synchrone statorique) :
  $$rac{\mathrm{d}\psi_{ds}}{\mathrm{d}t} = v_{ds} - R_s i_{ds} + \omega_s \psi_{qs}$$
  $$rac{\mathrm{d}\psi_{qs}}{\mathrm{d}t} = v_{qs} - R_s i_{qs} - \omega_s \psi_{ds}$$
  $$rac{\mathrm{d}\psi_{dr}}{\mathrm{d}t} = v_{dr} - R_r i_{dr} + (\omega_s - p\Omega_g) \psi_{qr}$$
  $$rac{\mathrm{d}\psi_{qr}}{\mathrm{d}t} = v_{qr} - R_r i_{qr} - (\omega_s - p\Omega_g) \psi_{dr}$$
- Couple électromagnétique :
  $$T_{	ext{em}} = rac{3}{2} p (\psi_{ds} i_{qs} - \psi_{qs} i_{ds}) = -41\,875{,}87	ext{ N}\cdot	ext{m}$$

### 2.4 Régulation de Pas (Pitch Controller)
- Plage angulaire : $	heta \in [0^\circ, 90^\circ]$
- Vitesse maximale de calage : $|\dot{	heta}| \le 8{,}0^\circ/	ext{s}$
- Facteur de gain scheduling (Jonkman 2009) :
  $$GS(	heta) = rac{1}{1 + rac{	heta}{	heta_k}} \quad 	ext{avec } 	heta_k = 6{,}302^\circ$$
- Candidat causal retenu T7 (`nrel5mw_dfig_pitch_t7.slx`) :
  - $K_{p0} = 2{,}95	ext{ deg/(rad/s)}$
  - $K_{i0} = 0{,}55	ext{ deg/rad}$
  - $K_{d0} = 1{,}20	ext{ deg}/(	ext{rad/s}^2)$ avec filtre dérivée $N_d = 10	ext{ rad/s}$
  - Filtrage passe-bas de consigne : $f_c = 0{,}40	ext{ Hz}$

---

## 3. Graphe de Dépendances des Fichiers

```mermaid
flowchart TD
    subgraph Sources ["1. Données Sources Externes"]
        FAST["CpVersusTSR&Pitch_FAST.xls<br/>(Table FAST brute)"]
        WTP["Cp_NREL5MW_WT_Perf_corrected.csv<br/>(Table WT_Perf 5 MW)"]
        CAD["Wind Turbine Assembly.stp<br/>(CAO didactique 54 m PMSG)"]
        JONKMAN["Jonkman 2009 (Rapport NREL)<br/>Paramètres turbine & aéro"]
    end

    subgraph PythonStack ["2. Cœur Numérique Python (Phases 19-39)"]
        P25["phase25_reference_design.py<br/>(Dimensionnement 5 MW DFIG)"]
        P26["phase26_dynamic_integration.py<br/>(Dynamique couplée 100 Hz)"]
        P32["phase32_characterization.py<br/>(Limiteur C1-smooth)"]
        P36["phase36_simulation_wrapper.py<br/>(14 profils temporels)"]
        CSV36["phase36_timeseries.csv<br/>(Référence Python)"]
    end

    subgraph SimulinkBuilders ["3. Génération Modèles Simulink (MATLAB)"]
        M_BLD["build_nrel5mw_dfig_integrated.m<br/>(Assemblage sans Simscape)"]
        M_RUN55["run_phase55_simulation.m<br/>(Exécution échelon 55A)"]
        M_RUN55B["run_phase55b_simulation.m<br/>(Régulation PI 55B)"]
    end

    subgraph SimulinkModels ["4. Modèles Simulink (.slx)"]
        SLX55A["nrel5mw_dfig_integrated.slx<br/>(Modèle initial 55A, régulateur P)"]
        SLX55B["nrel5mw_dfig_pi_integrated.slx<br/>(Modèle PI 55B, anti-windup)"]
        SLX55B2_CORR["nrel5mw_dfig_pitch_corrected.slx<br/>(Baseline T0 pitch, J=4653.5)"]
        SLXT7["nrel5mw_dfig_pitch_t7.slx<br/>(Baseline causale finale T7)"]
        SLXT8["nrel5mw_dfig_pitch_t8_preview.slx<br/>(Prototype feedforward T8)"]
    end

    subgraph TuningAndEval ["5. Évaluation & Tuning (Phase 55B.2)"]
        M_TUN["run_phase55b2_tuning_candidate.m<br/>(Campagne S1-S5)"]
        M_T7["run_phase55b2_t7_evaluation.m<br/>(Évaluation T7 S1-S5)"]
        M_T8["run_phase55b2_t8_feasibility.m<br/>(Évaluation T8 tau=0.2s)"]
        CSV_T7["phase55b2_t7_timeseries_s4.csv"]
        CSV_T8["phase55b2_t8_timeseries_s4_tau02.csv"]
        CSV_RES["phase55b2_t9_results_table.csv"]
    end

    subgraph Visualizer ["6. Visualiseur 3D SCADA (Phases 50 & 52)"]
        V_PRE["mesh_preprocessor.py<br/>(Extraction maillages .npz)"]
        HTML50["interactive_cutaway_viewer.html<br/>(Visualiseur éducatif 3D)"]
        HTML52["interactive_cutaway_dfig.html<br/>(Rejeu télémétrie Phase 36)"]
    end

    %% Relations
    WTP --> P25
    JONKMAN --> P25
    P25 --> P26 --> P32 --> P36 --> CSV36
    CSV36 --> HTML52
    CAD --> V_PRE --> HTML50

    WTP --> M_BLD
    P25 --> M_BLD
    M_BLD --> SLX55A
    SLX55A --> M_RUN55
    SLX55A --> SLX55B --> M_RUN55B
    SLX55B --> SLX55B2_CORR --> SLXT7 --> M_T7 --> CSV_T7
    SLXT7 --> SLXT8 --> M_T8 --> CSV_T8
    CSV_T7 --> CSV_RES
    CSV_T8 --> CSV_RES
```

---

## 4. Statut des Éléments du Référentiel

| Composant | Statut | Justification |
| :--- | :---: | :--- |
| `nrel5mw_dfig_pitch_t7.slx` | **Référence causale** | Modèle le plus avancé en commande causale fermée (PID + gain scheduling + limiteur C1). Valide S1, S2, S3, S5. |
| `nrel5mw_dfig_pitch_t8_preview.slx` | **Prototype feedforward** | Modèle de recherche intégrant la prévisualisation vent anticipée. Réduit l'overshoot S4 à 0,28 %. |
| `nrel5mw_dfig_pi_integrated.slx` | **Référence sous-nominale** | Modèle de référence pour les régimes sous-nominaux sans calage de pas ($	heta = 0^\circ$). |
| `phase36_timeseries.csv` | **Référence Python** | Base de données de validation croisée temporelle à 100 Hz. |
| `nrel5mw_dfig_pitch_t1.slx` à `t5.slx` | **Variantes exploratoires** | Modèles de jalon intermédiaires créés pour isoler l'effet des gains individuels. Intacts mais non retenus. |
| `dfig_petersson_dq.slx` | **Prototype historique** | Modèle 2 MW utilisé en Phase 12 pour valider la parité temporelle Python/Simulink. |
| `dfig_dq_flux_phase3.slx` | **Composant isolé** | Modèle préliminaire en flux sans ligne d'arbre ni aérodynamique. |
| `Wind Turbine Assembly.stp` | **Élément didactique décorrélé** | Modèle CAO 54 m PMSG conservé pour la visualisation 3D cutaway, non utilisable pour la simulation 5 MW DFIG. |
