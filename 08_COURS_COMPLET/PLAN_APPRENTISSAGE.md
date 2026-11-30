# Plan d'Apprentissage Personnalisé — Projet NREL 5 MW + DFIG

Ce parcours progressif en **6 étapes** suit l'ordre logique **Physique $\to$ Équations $\to$ Code $\to$ Architecture $\to$ Résultats $\to$ Critique scientifique**. Chaque étape ne doit être franchie qu'après validation des critères de maîtrise (sans durée artificielle).

---

## Étape 1 — Physique fondamentale et chaîne énergétique NREL 5 MW
- **Notions :** conversion vent $\to$ rotor $\to$ multiplicateur $\to$ DFIG $\to$ réseau PCC ; distinction $P_a$, $P_{\text{méca}}$, $P_{\text{export}}$ ; rendement Jonkman ($94{,}4\%$) vs pertes Joule explicites ($97{,}145\%$) ; Zone 2 vs Zone 3.
- **Prérequis :** mécanique de base ($P = T\Omega$).
- **Équations :** $P_{\text{vent}} = \frac{1}{2}\rho A v^3$, $P_{\text{export}} = -(P_s + P_r)$, $\Omega_g = N\Omega_{\text{rot}}$.
- **Fichiers :** Partie I de `COURS_COMPLET_NREL5MW_DFIG.pdf`, `README_PROJET.md`, `nrel5mw_dfig_pitch_config_corrected.m` (lignes 18–61).
- **Exercice numérique :** calculer $P_{\text{vent}}$ à $v = 11{,}4\text{ m/s}$ ($R = 63\text{ m}$, $\rho = 1{,}225\text{ kg/m}^3$) et le rapport $P_{\text{export}}/P_{\text{vent}}$ à $5{,}0\text{ MW}$ *(réponse : $11{,}313\text{ MW}$ et $44{,}2\%$)*.
- **Autoévaluation :** quelle est la différence entre $5{,}000\text{ MW}$, $5{,}1469\text{ MW}$ et $5{,}2966\text{ MW}$ ?
- **Test pratique :** redessiner de mémoire la chaîne énergétique à 5 blocs avec vitesses ($12{,}1\text{ rpm}$ et $1\,173{,}7\text{ rpm}$) et pertes.
- **Critère de passage :** expliquer clairement à quoi se rapporte la puissance nominale de « 5 MW ».

## Étape 2 — Aérodynamique et dynamique mécanique
- **Notions :** limite de Betz ($16/27$), $\lambda$, surfaces $C_p(\lambda,\beta)$, réflexion d'inertie $J_{\text{eq}}$, équation mécanique $J_{\text{eq}}\dot{\Omega}_g = T_{\text{drive}} + T_{\text{em}}$, actionneur pitch ($\tau_p = 0{,}10\text{ s}$, $\pm 8^\circ/\text{s}$).
- **Prérequis :** Étape 1 ; dérivation et énergie cinétique $E_c = \frac{1}{2}J\Omega^2$.
- **Équations :** $\lambda = \frac{\omega_r R}{v}$, $T_{\text{aero,LSS}} = \frac{P_a}{\omega_r}$, $J_{\text{eq}} = J_{\text{gen}} + \frac{J_{\text{rotor}}}{N^2}$.
- **Fichiers :** Parties II–III du cours, `bem_aerodynamics.py`, `Cp_NREL5MW_ROSCO_extended.csv`.
- **Exercice numérique :** retrouver $J_{\text{eq}} = 546{,}437$ (moyeu seul) vs $4\,653{,}494\text{ kg}\cdot\text{m}^2$ (rotor complet) et $H = 7{,}03\text{ s}$.
- **Autoévaluation :** pourquoi `WT_Perf_corrected.csv` est-il inutilisable en Zone 3 à $15\text{ m/s}$ ?
- **Test pratique :** lire `Cp_NREL5MW_ROSCO_extended.csv` en Python et extraire $C_{p,\max} = 0{,}465861$ à $\lambda = 7{,}50, \beta = 0^\circ$.
- **Critère de passage :** démontrer la réflexion en $1/N^2$ et expliquer pourquoi $J_{\text{eq}}$ erroné saturait le pitch en S4.

## Étape 3 — Théorie et équations $d$-$q$ de la DFIG
- **Notions :** champ tournant ($\Omega_s = 1200\text{ rpm}$), glissement $s$, régimes hyposynchrone/hypersynchrone, repère SVO vs SFOC, couple $T_{\text{em}}$, puissances $(P_s, P_r, Q_s)$, base per-unit Phase 25.
- **Prérequis :** Étape 2 ; circuits triphasés.
- **Équations :** $s = \frac{\Omega_s - \Omega_g}{\Omega_s}$, 4 ODE de flux $\dot{\psi}_{dq}$, $\delta = L_s L_r - L_m^2$, $T_{\text{em}} = \frac{3}{2}p(\psi_{ds}i_{qs} - \psi_{qs}i_{ds})$, $P_{\text{ag},r} = -s\Omega_s T_{\text{em}}$.
- **Fichiers :** Partie IV du cours, `nrel5mw_dfig_config_pi.m` (lignes 63–96), `dfig_dq_python_reference.py`, `phase55_simulink_results.json`.
- **Exercice numérique :** recalculer $Z_b = 0{,}07935\ \Omega$, $L_b = 0{,}21048\text{ mH}$ et vérifier $P_r = P_{\text{ag},r} + P_{\text{cu},r} = +202{,}49\text{ kW}$ à $t = 5\text{ s}$.
- **Autoévaluation :** pourquoi $P_{\text{ag},r} > 0$ lorsque $s > 0$ et $T_{\text{em}} < 0$ ?
- **Test pratique :** écrire de mémoire la convention de signe de $P_{\text{export}} = -(P_s + P_r)$.
- **Critère de passage :** savoir justifier le facteur $1{,}5$, le sens du flux rotorique et l'origine Phase 25 des paramètres $R_s, R_r, L$.

## Étape 4 — Code MATLAB/Simulink, Python et couplage réel
- **Notions :** construction programmatique des `.slx`, 6 sous-systèmes, 9 intégrateurs continus, `ode4` ($1\text{ ms}$), séparation entre ce qui est couplé dynamiquement et ce qui est idéalisé (bus DC, GSC, arbre 1-masse).
- **Prérequis :** Étapes 1–3 ; bases MATLAB/Python.
- **Équations :** `TorqueLimiter`, raccordement Hermite $C^1$, tracking anti-windup, gain scheduling $G_K(\theta)$.
- **Fichiers :** Parties V–VI du cours, `build_nrel5mw_dfig_pitch_corrected.m`, `run_phase55b2_t8_feasibility.m`, `test_phase55b2_t7_evaluation.py`.
- **Exercice numérique :** calculer $G_K(10{,}53^\circ) = 0{,}3744$ et le poids Hermite $w(0{,}70^\circ) = 0{,}500$.
- **Autoévaluation :** quel est le seul CSV du projet contenant toutes les variables $d$-$q$ internes ?
- **Test pratique :** tracer de mémoire l'architecture à 6 sous-systèmes et localiser les 9 intégrateurs.
- **Critère de passage :** distinguer nettement les composants codés dans `.slx` des composants absents.

## Étape 5 — Simulations S1–S5 et analyse critique T7 vs T8
- **Notions :** PI Zone 2, campagne T0 $\to$ T7 $\to$ T8, cause réelle de la survitesse T7 ($3{,}6179^\circ/\text{s} < 8^\circ/\text{s}$), $\Delta E_c$ vs $E_{\text{clip}}$, rôle de $\tau = 0{,}2\text{ s}$ et limites de $v(t+\tau)$.
- **Prérequis :** Étape 4.
- **Équations :** $E_{\text{clip}} = \int \max(0, P_a - P_{\text{mech}})\,\mathrm{d}t$, $\Delta E_c = \frac{1}{2}J_{\text{eq}}(\Omega_{\text{peak}}^2 - \Omega_0^2)$.
- **Fichiers :** Partie VII du cours, `phase55b2_t7_timeseries_s4.csv`, `phase55b2_t8_feasibility_results.json`.
- **Exercice numérique :** vérifier sur `phase55b2_t7_timeseries_s4.csv` que $\Delta E_c = 4{,}1433\text{ MJ}$ (à $0{,}020\text{ J}$ de $W_{\text{net}}$) alors que $E_{\text{clip}} = 0{,}8555\text{ MJ}$.
- **Autoévaluation :** pourquoi $\tau = 1{,}2\text{ s}$ dégrade-t-il la vitesse avant le front à $t = 3\text{ s}$ ?
- **Test pratique :** présenter en 60 s le tableau T7 (`+6,2842 %`) vs T8 (`+0,1131 %`) avec ses limites.
- **Critère de passage :** expliquer sans confusion le sens physique de $E_{\text{clip}}$ et l'hypothèse idéale de T8.

## Étape 6 — Validité scientifique et préparation à la soutenance
- **Notions :** vérification numérique vs validation modèle vs validation expérimentale ; parité Python/Simulink `NON VALIDÉE` ; anomalie S1/S2 ; exclusion CAO $54\text{ m}$ PMSG ; perspectives Phase 56 / T10.
- **Prérequis :** Étapes 1–5.
- **Équations :** retard LiDAR $v_{\text{preview}}(t) = v_{\text{ideal}}(t + \tau_{\text{lead}} - \Delta\tau)$.
- **Fichiers :** Parties VIII–IX du cours, `AUDIT_PRESENTATION.md`, `rapport_final_nrel5mw_dfig_final.tex` (§7).
- **Test pratique :** répondre oralement en moins de 90 s à 5 questions tirées au hasard de la Partie IX.
- **Critère final de maîtrise :** défendre le projet avec rigueur et transparence devant un jury spécialisé sans réciter un script.
