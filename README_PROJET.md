# MODÉLISATION ÉLECTROMÉCANIQUE D'UNE TURBINE DE RÉFÉRENCE NREL 5 MW COUPLÉE À UNE DFIG ÉQUIVALENTE : COMMANDE CAUSALE ET ANTICIPATIVE

## Dossier de Livraison Finale — Projet de Modélisation et Simulation

---

### Résumé Exécutif du Projet

Ce projet présente l'étude complète, le dimensionnement, la modélisation multi-physique et le contrôle-commande d'une éolienne offshore de référence **NREL 5 MW** couplée à une **génératrice asynchrone à double alimentation (DFIG) équivalente de 5 MW**.

L'objectif central est d'évaluer l'apport d'une commande de calage de pas (*pitch control*) **anticipative assistée par LiDAR (T8)** par rapport à une régulation industrielle classique **causale Gain-Scheduled PI (T7)** lors d'événements transitoires de vent extrêmes (rafales d'exploitation et de direction sous turbulence IEC 61400-1).

Le présent dossier de livraison regroupe l'intégralité des modèles Simulink, scripts MATLAB, bancs de test Python, séries temporelles haute résolution, documentation de conception et le mémoire technique final de 21 pages.

---

## 1. Organisation du Dossier de Livraison

L'arborescence est structurée en 6 modules autonomes et transparents :

```text
LIVRAISON_FINALE_NREL5MW_DFIG/
├── README_PROJET.md                                   # Présentation, architecture, prérequis et guide d'exécution
├── MANIFESTE_FICHIERS.md                              # Inventaire exhaustif, tailles, empreintes MD5 et statuts
├── 01_RAPPORT_FINAL/                                  # Mémoire technique consolidé (21 pages) et figures HD
│   ├── rapport_final_nrel5mw_dfig_final.pdf           # Rapport PDF prêt pour la soutenance (pdfTeX)
│   ├── rapport_final_nrel5mw_dfig_final.tex           # Code source LaTeX complet
│   └── figures/                                       # Figures HD (PNG 300 DPI et PDF vectoriels)
│       ├── generate_figures_s4.py                     # Script autonome de régénération des figures
│       ├── comparatif_complet_s4_t7_t8.png (.pdf)     # Figure 6.1 (6 graphiques synoptiques S4)
│       └── zoom_transitoire_s4_soutenance.png (.pdf)  # Figure 6.2 (Zoom sur la rafale critique [175s-200s])
├── 02_MODELES_SIMULINK/                               # Schémas bloc électromécaniques Simulink (.slx)
│   ├── nrel5mw_dfig_integrated.slx                    # Modèle de base Phase 5.5 (MPPT standard)
│   ├── nrel5mw_dfig_pi_integrated.slx                 # Modèle Phase 5.5b (avec régulateur PI de couple)
│   ├── nrel5mw_dfig_pitch_t7.slx                      # Régulation de pitch causale T7 (GSPI standard)
│   ├── nrel5mw_dfig_pitch_t8_preview.slx              # Régulation anticipative T8 (LiDAR feedforward)
│   └── nrel5mw_dfig_pitch_corrected.slx               # Schéma de référence avec actionneur réaliste
├── 03_PARAMETRES_MATLAB/                              # Paramétrage, dimensionnement et constructeurs (.m)
│   ├── nrel5mw_dfig_config.m                          # Paramètres turbine NREL 5 MW et DFIG équivalente
│   ├── nrel5mw_dfig_config_pi.m                       # Paramètres avec gains PI de couple
│   ├── nrel5mw_dfig_pitch_config_corrected.m          # Configuration aérodynamique et calage de pas
│   ├── nrel5mw_dfig_pitch_config_t7.m                 # Synthèse du régulateur causal T7
│   ├── nrel5mw_dfig_pitch_config_t5.m                 # Variante comparative de calage
│   ├── build_*.m                                      # Constructeurs programmatiques d'arborescence Simulink
│   ├── run_*.m                                        # Scripts d'exécution et extraction des résultats
│   ├── audit_temporal_convergence.m                   # Contrôle de convergence et pas des solveurs
│   └── Cp_NREL5MW_ROSCO_extended.csv                  # Table 2D Cp(lambda, theta) requise par MATLAB
├── 04_SCRIPTS_PYTHON/                                 # Bancs de tests unitaires, validation et BEM
│   ├── test_phase55_simulink.py                       # Validation des résultats Phase 5.5 (pytest)
│   ├── test_phase55a2_coherence.py                    # Contrôle des fermetures algébriques d'énergie
│   ├── test_phase55a3_power_limit.py                  # Validation du plafond de couple (6,43 MW)
│   ├── test_phase55a4_harmonization.py                # Contrôle des formats de données et unités
│   ├── test_phase55b1_pi_controller.py                # Vérification de la boucle PI de couple
│   ├── test_phase55b2_unit_blocks.py                  # Validation unitaire des blocs de pitch
│   ├── test_phase55b2_t7_evaluation.py                # Évaluation quantitative des performances T7
│   ├── test_phase55b2r_diagnostic.py                  # Diagnostic approfondi T7 vs T8 et indicateur Eclip
│   ├── dfig_dq_python_reference.py                    # Modèle d-q analytique Python de référence
│   └── bem_aerodynamics.py                            # Calcul BEM et interpolation aérodynamique
├── 05_DONNEES_RESULTATS/                              # Données sources brutes, séries temporelles (.csv, .json)
│   ├── phase55_simulink_timeseries.csv                # Série temporelle Phase 5.5
│   ├── phase55_simulink_results.json                  # Indicateurs scalaires Phase 5.5
│   ├── phase55b_simulink_timeseries.csv               # Série temporelle Phase 5.5b (PI)
│   ├── phase55b_simulink_results.json                 # Indicateurs scalaires Phase 5.5b
│   ├── phase55b2_t7_timeseries_s4.csv                 # Série temporelle T7 scénario S4 (source Fig 6.1 et 6.2)
│   ├── phase55b2_t8_timeseries_tau00.csv              # Série temporelle T8 tau=0.0s
│   ├── phase55b2_t8_timeseries_tau02.csv              # Série temporelle T8 tau=0.2s (source Fig 6.1 et 6.2)
│   ├── phase55b2_tuning_t7_results.json               # Résultats d'optimisation T7
│   ├── phase55b2_t8_feasibility_results.json          # Balayage paramétrique de l'horizon LiDAR
│   ├── phase55b2r_simulink_results.json               # Synthèse statistique multi-critères T7 vs T8
│   └── Cp_NREL5MW_ROSCO_extended.csv                  # Table 2D source ROSCO
└── 06_DOCUMENTATION/                                  # Dossiers de conception et rapports d'audit
    ├── PROJECT_UNDERSTANDING_SUMMARY.md               # Cadrage et historique du projet
    ├── PROJECT_ARCHITECTURE_AND_DEPENDENCIES.md       # Cartographie détaillée et graphe d'appels
    ├── TURBINE_DFIG_COUPLING_EXPERIMENTAL_REPORT.md   # Étude d'intégration électromécanique
    ├── PHASE55B1_AUDIT.md                             # Audit de la commande vectorielle statorique
    ├── PHASE55B1_PI_REPORT.md                         # Rapport de synthèse du régulateur de couple PI
    └── PHASE55B2_DESIGN.md                            # Dossier de conception détaillé de la commande pitch
```

---

## 2. Prérequis Logiciels et Environnement d'Exécution

Pour exécuter, simuler et reproduire l'ensemble des résultats du projet, les environnements suivants sont requis :

### 2.1 Environnement MATLAB / Simulink
- **Version recommandée :** MATLAB R2024b (ou R2023b minimum).
- **Toolboxes obligatoires :**
  - *Simulink* (moteur d'intégration et solveurs différentiels)
  - *Simscape Electrical* (ou composants d'électrotechnique standard)
  - *Control System Toolbox* (calcul des marges de stabilité, dimensionnement PI)
  - *Optimization Toolbox* (recherche de gains optimaux)

### 2.2 Environnement Python
- **Version recommandée :** Python 3.10 à 3.12 (64-bit).
- **Bibliothèques requises :**
  ```bash
  pip install numpy scipy pandas matplotlib pytest
  ```
  *(Optionnel pour inspection directe des PDF)* : `pip install pymupdf`

### 2.3 Environnement LaTeX (Compilation du Mémoire)
- **Moteur :** pdfTeX (inclus dans TinyTeX, TeX Live ou MiKTeX).
- **Paquets standard :** `geometry`, `amsmath`, `amssymb`, `booktabs`, `graphicx`, `microtype`, `hyperref`, `xcolor`.

---

## 3. Traitement Rigoureux des Points Critiques du Contrôle Ultime

Lors de la phase finale d'audit et de consolidation, trois points scientifiques et techniques majeurs ont été rigoureusement réconciliés et harmonisés entre le code, les données et le mémoire final :

### Point 1 : Convention de Signe et Formulation du Bilan Rotorique DFIG
- **Problématique initiale :** Une ambiguïté subsistait sur le signe de la puissance entrefer rotorique $P_{\mathrm{ag},r}$ en mode génératrice hypo-synchrone.
- **Formulation physique exacte retenue :**
  - La pulsation de glissement s'écrit $\omega_r = \omega_s - \Omega_g = s \omega_s$.
  - En mode hypo-synchrone à vent partiel (ici $V=10{,}5\text{ m/s}$, $\Omega_g = 120{,}25\text{ rad/s} < \omega_s = 122{,}94\text{ rad/s}$ pour $p=2$), le glissement est strictement positif :
    $$s = \frac{\omega_s - \Omega_g}{\omega_s} = \frac{122{,}94 - 120{,}25}{122{,}94} = +2{,}19\%$$
  - En convention génératrice pour le réseau mais avec couple électromagnétique orienté résistant sur l'arbre mécanique ($T_{\mathrm{em}} < 0$, soit nominalement $-41\,875{,}87\text{ N}\cdot\text{m}$), la puissance transmise au rotor s'exprime rigoureusement par :
    $$P_{\mathrm{ag},r} = -s \omega_s T_{\mathrm{em}} = (\Omega_g - \omega_s) T_{\mathrm{em}}$$
  - Comme $s > 0$ et $T_{\mathrm{em}} < 0$, le produit $-s \omega_s T_{\mathrm{em}}$ est **strictement positif** :
    $$P_{\mathrm{ag},r} = - (0{,}0219) \times (122{,}94\text{ rad/s}) \times (-41\,875{,}87\text{ N}\cdot\text{m}) = +115\,331{,}22\text{ W}$$
  - Le rotor **absorbe** cette fraction de puissance mécanique depuis l'entrefer, puissance qui est réinjectée au bus continu via les convertisseurs RSC/GSC. L'équation (4.9) du mémoire a été formellement alignée sur cette relation.

### Point 2 : Hiérarchie des Puissances et Plafond de Couple à 6,43 MW
- **Distinction des trois grandeurs de puissance dans le projet :**
  1. **$P_{\mathrm{export}} = 5{,}0\text{ MW}$** : Puissance électrique active nominale garantie au point de raccordement réseau (PCC).
  2. **$P_{\mathrm{mech,nom}} = 5{,}147\text{ MW}$** : Puissance mécanique nominale développée sur l'arbre rapide pour compenser les pertes Joule et fer de la génératrice ($\eta \approx 97{,}14\%$).
  3. **$P_{\mathrm{mech,limit}} = 6{,}434\text{ MW}$** : Plafond de puissance de protection mécanique transitoire.
- **Rôle du limiteur de couple (`TorqueLimiter`) :**
  - Le bloc limiteur applique une saturation haute sur le couple résistant : $T_{\mathrm{em,max}} = 1{,}25 \times |T_{\mathrm{base}}| = 1{,}25 \times 41\,875{,}87\text{ N}\cdot\text{m} = 52\,344{,}84\text{ N}\cdot\text{m}$.
  - À la vitesse nominale $\Omega_g = 122{,}94\text{ rad/s}$, ce couple maximal correspond à une puissance transitoire maximale de $6{,}434\text{ MW}$ ($+25\%$).
  - Ce mécanisme protège le train de transmission contre des à-coups destructeurs lors de violentes rafales, tout en évitant que la génératrice n'écrête artificiellement le vent avant que le système de calage de pas n'ait eu le temps d'entrer en action.

### Point 3 : Loi de Commande PI du Couple Électromagnétique en Zone 2
- **Formulation mathématique corrigée :**
  - L'erreur de vitesse génératrice est définie par : $e(t) = \Omega_g(t) - \Omega_{\mathrm{ref}}$.
  - Lorsque la génératrice accélère au-dessus de sa consigne ($e > 0$), la commande doit appliquer un couple de freinage résistant **plus négatif** pour ralentir le rotor.
  - La loi de commande implantée s'écrit donc rigoureusement :
    $$T_{\mathrm{em,ref}}(t) = T_{\mathrm{base}} - K_p (\Omega_g(t) - \Omega_{\mathrm{ref}}) - K_i \int_0^t (\Omega_g(\tau) - \Omega_{\mathrm{ref}})\,d\tau$$
    avec $T_{\mathrm{base}} = -41\,875{,}87\text{ N}\cdot\text{m} \le 0$, $K_p > 0$ et $K_i > 0$.
  - L'équation (5.1) du rapport a été rectifiée pour refléter sans ambiguïté ce signe soustractif.

---

## 4. Hypothèses et Limites Physiques Reconnues du Modèle

Afin de garantir une honnêteté scientifique totale, les limites suivantes doivent être soulignées lors de l'exploitation des résultats :

1. **Parité Dynamique Python / Simulink NON VALIDÉE :**
   - La cohérence statique en régime permanent est démontrée à $< 0{,}1\%$ d'écart.
   - En revanche, la parité dynamique temporelle pas-à-pas entre le script Python simplifié et le solveur Simulink n'est pas validée, en raison des différences de formulations d'intégrateurs et de représentation du convertisseur de puissance.
2. **Ligne d'Arbre Équivalente à 1 Masse :**
   - L'inertie totale ($J_{\mathrm{eq}} = 4653{,}494\text{ kg}\cdot\text{m}^2$) est intégralement ramenée à l'arbre rapide avec un ratio $N = 97$.
   - La première fréquence de torsion de l'arbre lent n'est pas modélisée (modèle 2 masses non activé dans cette phase).
3. **Bus DC et Onduleurs Moyennés :**
   - Le bus continu est supposé idéalement régulé ($V_{\mathrm{dc}} = 1200\text{ V}$).
   - Les convertisseurs côté rotor (RSC) et côté réseau (GSC) sont modélisés par des sources de tension commandées équivalentes en valeur moyenne (aucune commutation PWM HF).
4. **Horizon de Prévision LiDAR Déterministe :**
   - Le signal de vent amont utilisé pour l'anticipation T8 ($	au = 0{,}2\text{ s}$) est extrait directement du profil de vent simulé en amont sans modélisation de l'atténuation de turbulence ni du bruit de mesure laser Doppler.

---

## 5. Procédure Pas à Pas de Reproduction

### 5.1 Vérification des Tests Unitaires Python
Ouvrez un terminal dans `04_SCRIPTS_PYTHON/` et exécutez la suite de tests :
```bash
cd LIVRAISON_FINALE_NREL5MW_DFIG/04_SCRIPTS_PYTHON
pytest -v
```
*Résultat attendu :* 8/8 suites de tests doivent s'exécuter et réussir sans erreur.

### 5.2 Régénération des Figures du Mémoire
Pour régénérer les Figures 6.1 et 6.2 à partir des séries temporelles brutes :
```bash
cd LIVRAISON_FINALE_NREL5MW_DFIG/01_RAPPORT_FINAL/figures
python generate_figures_s4.py
```
*Résultat attendu :* Les fichiers `comparatif_complet_s4_t7_t8.png` et `zoom_transitoire_s4_soutenance.png` sont régénérés avec une fidélité graphique absolue.

### 5.3 Recompilation du Mémoire LaTeX
Pour recompiler le mémoire final de 21 pages :
```bash
cd LIVRAISON_FINALE_NREL5MW_DFIG/01_RAPPORT_FINAL
pdflatex -interaction=nonstopmode rapport_final_nrel5mw_dfig_final.tex
pdflatex -interaction=nonstopmode rapport_final_nrel5mw_dfig_final.tex
```
*Résultat attendu :* Sortie code 0, 21 pages générées, 0 erreur, 0 `Overfull \hbox`.

### 5.4 Exécution d'une Simulation Simulink Complète
1. Lancez **MATLAB R2024b**.
2. Définissez le dossier de travail courant sur :
   `LIVRAISON_FINALE_NREL5MW_DFIG/03_PARAMETRES_MATLAB/`
3. Chargez les paramètres de pitch et de turbine dans le Workspace :
   ```matlab
   nrel5mw_dfig_pitch_config_corrected;
   ```
4. Ouvrez et exécutez le modèle Simulink souhaité depuis `02_MODELES_SIMULINK/` :
   ```matlab
   open('../02_MODELES_SIMULINK/nrel5mw_dfig_pitch_t8_preview.slx');
   sim('nrel5mw_dfig_pitch_t8_preview');
   ```

---

## 6. Synthèse Comparative des Résultats Clés (Scénario S4)

| Métrique de Performance | Commande Causale T7 | Commande Anticipative T8 ($	au=0{,}2\text{ s}$) | Gain Relatif |
| :--- | :---: | :---: | :---: |
| **Vitesse génératrice maximale** $\Omega_{g,\mathrm{max}}$ | $142{,}40\text{ rad/s}$ ($+15{,}8\%$) | $127{,}61\text{ rad/s}$ ($+3{,}8\%$) | **$-75{,}9\%$ de dépassement** |
| **Vitesse de calage maximale** $|\dot{\theta}|_{\mathrm{max}}$ | $3{,}62^\circ/\text{s}$ | $2{,}86^\circ/\text{s}$ | **Sollicitation cinématique réduite** |
| **Indicateur d'écrêtage** $E_{\mathrm{clip}}$ | $2{,}20\times 10^7\text{ J}$ | $0{,}76\times 10^7\text{ J}$ | **$-65{,}5\%$ d'excès énergétique** |
| **Écart de couple transitoire** $\Delta T_{\mathrm{em}}$ | $10{,}47\text{ kN}\cdot\text{m}$ (saturation) | $4{,}12\text{ kN}\cdot\text{m}$ | **Protection du train d'engrenages** |

*Conclusion :* L'anticipation LiDAR permet de débuter le braquage des pales $200\text{ ms}$ avant l'arrivée de la rafale sur le plan du rotor, annihilant ainsi la quasi-totalité de la survitesse sans jamais saturer les actionneurs électro-hydrauliques de calage ($\pm 8^\circ/\text{s}$).
