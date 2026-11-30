# MANIFESTE OFFICIEL DES FICHIERS DE LIVRAISON
## Projet NREL 5 MW + DFIG — Consolidation et Traçabilité

> **Statut du projet :** CONSOLIDÉ, REPRODUCIBLE ET GÉLÉ  
> **Date d'inventaire :** Novembre 2026  
> **Emplacement racine de livraison :** `LIVRAISON_FINALE_NREL5MW_DFIG/`  

Le présent manifeste répertorie l'exhaustivité des 51 fichiers constitutifs du dossier de livraison finale.
Chaque fichier a été copié en lecture seule depuis l'arborescence de travail `simulation/`, son intégrité a été validée par calcul d'empreinte MD5, et son niveau de validation scientifique est explicité ci-dessous.

### Légende des statuts de validation :
- **`VALIDÉ`** : Donnée, modèle ou script formellement vérifié, testé numériquement et en parfaite adéquation avec le mémoire final.
- **`PARTIELLEMENT VALIDÉ`** : Modèle validé sur un sous-domaine spécifique (par ex. validation statique en régime permanent), mais présentant des réserves connues en dynamique.
- **`NON VALIDÉ`** : Hypothèse ou couplage non démontré dans le périmètre actuel (ex. parité dynamique transitoire Python / Simulink).

---

## 01. Rapport Final et Figures Haute Définition

| Fichier | Taille | Empreinte MD5 | Rôle précis & Modèle parent | Statut |
| :--- | :---: | :---: | :--- | :---: |
| `01_RAPPORT_FINAL/rapport_final_nrel5mw_dfig_final.pdf` | 1.24 Mo | `e81caa943b59e33c92be85f728a97c37` | Mémoire technique final consolidé (21 pages, PDF/A compatible, compilation pdfTeX) | **VALIDÉ** |
| `01_RAPPORT_FINAL/rapport_final_nrel5mw_dfig_final.tex` | 43.5 ko | `5a19386464090ba805e26f2c3201f341` | Source LaTeX complète du mémoire technique final | **VALIDÉ** |
| `01_RAPPORT_FINAL/figures/comparatif_complet_s4_t7_t8.pdf` | 51.0 ko | `bcc43690c37bb2af47003b0e8cdc1015` | Figure 6.1 vectorielle pour inclusion haute fidélité | **VALIDÉ** |
| `01_RAPPORT_FINAL/figures/comparatif_complet_s4_t7_t8.png` | 522.2 ko | `4578c2037e7cf42adf271157931f5d38` | Figure 6.1 du rapport : Comparatif global 6 sous-graphiques (Vent, Vitesse, Pitch, Puissances, Bilan, Couple) scénario S4 | **VALIDÉ** |
| `01_RAPPORT_FINAL/figures/generate_figures_s4.py` | 7.6 ko | `952d9da59004c512fa7328ac08cd0c76` | Script Python autonome de régénération des figures comparatives S4 | **VALIDÉ** |
| `01_RAPPORT_FINAL/figures/zoom_transitoire_s4_soutenance.pdf` | 131.6 ko | `b08e4fb44d86dc7518fd55a6293f514c` | Figure 6.2 vectorielle pour inclusion haute fidélité | **VALIDÉ** |
| `01_RAPPORT_FINAL/figures/zoom_transitoire_s4_soutenance.png` | 320.3 ko | `5db4f84d75da4b3f440031a510ae16f8` | Figure 6.2 du rapport : Zoom haute résolution sur le transitoire de rafale [175s - 200s] (Soutenance) | **VALIDÉ** |

## 02. Modèles Simulink Électromécaniques (.slx)

| Fichier | Taille | Empreinte MD5 | Rôle précis & Modèle parent | Statut |
| :--- | :---: | :---: | :--- | :---: |
| `02_MODELES_SIMULINK/nrel5mw_dfig_integrated.slx` | 208.1 ko | `15e05b59d1cbee2146230f37446a2830` | Modèle Simulink électromécanique complet Phase 5.5 (couplage turbine + DFIG + commande MPPT $K\omega^2$) | **VALIDÉ** |
| `02_MODELES_SIMULINK/nrel5mw_dfig_pi_integrated.slx` | 224.4 ko | `f1493888db56d7df0f1ca1599f224a37` | Modèle Simulink Phase 5.5b intégrant le régulateur PI de couple électromagnétique | **VALIDÉ** |
| `02_MODELES_SIMULINK/nrel5mw_dfig_pitch_corrected.slx` | 305.6 ko | `8b21ceba4d3c1e8449a7118081430461` | Modèle Simulink de référence corrigé intégrant les saturations physiques réalistes de l'actionneur de pitch | **VALIDÉ** |
| `02_MODELES_SIMULINK/nrel5mw_dfig_pitch_t7.slx` | 305.4 ko | `c4cc8f86e8b116ced1b2510b71fa2786` | Modèle Simulink Phase 5.5b2 avec régulation de pitch causale T7 (GSPI standard sans anticipation) | **VALIDÉ** |
| `02_MODELES_SIMULINK/nrel5mw_dfig_pitch_t8_preview.slx` | 307.0 ko | `ee4c15d0c1334cf2d3b45dc8ba555349` | Modèle Simulink Phase 5.5b2 avec régulation de pitch anticipative T8 (LiDAR preview avec horizon tau) | **VALIDÉ** |

## 03. Scripts de Configuration et Paramètres MATLAB (.m)

| Fichier | Taille | Empreinte MD5 | Rôle précis & Modèle parent | Statut |
| :--- | :---: | :---: | :--- | :---: |
| `03_PARAMETRES_MATLAB/Cp_NREL5MW_ROSCO_extended.csv` | 27.1 ko | `0e14f01a5db480d64b6af7d303c67776` | Table de coefficients de puissance Cp(lambda, theta) étendue (ROSCO / OpenFAST) | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/audit_temporal_convergence.m` | 3.5 ko | `da59157f20ad7c129eda6474f4e19068` | Script d'audit de la convergence temporelle et de stabilité numérique des solveurs | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/build_nrel5mw_dfig_integrated.m` | 22.3 ko | `d27ea363ce35ae5dfedb3063b4101034` | Script de construction programmatique du schéma Simulink Phase 5.5 | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/build_nrel5mw_dfig_pi_integrated.m` | 25.3 ko | `c392ac2a403a0cd3ad25b540b4383ef0` | Script de construction programmatique du schéma Simulink Phase 5.5b (PI) | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/build_nrel5mw_dfig_pitch_corrected.m` | 40.9 ko | `c7fb97cafd0aad59359cf67c0a642d19` | Script de construction du modèle Simulink de pitch complet | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/nrel5mw_dfig_config.m` | 5.8 ko | `f9059171d21096defc23d94f18ead21d` | Script de paramétrage de la turbine NREL 5 MW et de la DFIG équivalente (Phase 5.5) | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/nrel5mw_dfig_config_pi.m` | 7.1 ko | `5cabcef25eee7641d817e2ee06068fcd` | Script de paramétrage incluant les gains PI de couple (Phase 5.5b) | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/nrel5mw_dfig_pitch_config_corrected.m` | 7.6 ko | `0cdfdc7984874152c287e1d78f6a3403` | Script de paramétrage complet pour la régulation de calage (Phase 5.5b2) | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/nrel5mw_dfig_pitch_config_t5.m` | 1.1 ko | `67403dd3f8b085e851028301e84217d9` | Script de configuration de la variante T5 de commande de pitch | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/nrel5mw_dfig_pitch_config_t7.m` | 1.2 ko | `bdb61f5a5765923bfe300782ebd936e4` | Script de configuration spécifique du régulateur causal T7 | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/run_phase55_simulation.m` | 8.3 ko | `ba4c7360b81571bc0e024ee097a9e61d` | Script d'exécution et d'extraction temporelle de la simulation Phase 5.5 | **VALIDÉ** |
| `03_PARAMETRES_MATLAB/run_phase55b_simulation.m` | 11.5 ko | `a409931beca7f7f929c2d6001bd9d805` | Script d'exécution de la simulation Phase 5.5b | **VALIDÉ** |

## 04. Scripts Python, Bancs de Tests Unitaires et Validation

| Fichier | Taille | Empreinte MD5 | Rôle précis & Modèle parent | Statut |
| :--- | :---: | :---: | :--- | :---: |
| `04_SCRIPTS_PYTHON/bem_aerodynamics.py` | 11.1 ko | `21633ffc7357aa074e1426083d5ff20d` | Module aérodynamique BEM (Blade Element Momentum) en Python | **VALIDÉ** |
| `04_SCRIPTS_PYTHON/dfig_dq_python_reference.py` | 3.7 ko | `740af2c250247efa6fee6a248d15e578` | Modèle Python analytique de référence de la DFIG en repère d-q synchrone | **PARTIELLEMENT VALIDÉ** |
| `04_SCRIPTS_PYTHON/test_phase55_simulink.py` | 6.8 ko | `6d52d4af71f340790a18486bad65ec70` | Suite de tests unitaires et de validation des résultats de la Phase 5.5 | **VALIDÉ** |
| `04_SCRIPTS_PYTHON/test_phase55a2_coherence.py` | 11.6 ko | `6d89f5c887215c7580d90e853f9269f0` | Audit de cohérence physique et algébrique des sorties Simulink Phase 5.5 | **VALIDÉ** |
| `04_SCRIPTS_PYTHON/test_phase55a3_power_limit.py` | 6.5 ko | `53812c6d640d3a14638af4e3079fe7ba` | Vérification des limites de puissance et du comportement du limiteur de couple (6,43 MW) | **VALIDÉ** |
| `04_SCRIPTS_PYTHON/test_phase55a4_harmonization.py` | 4.8 ko | `33264a4226e791160e602e25a1455d9e` | Tests d'harmonisation des formats de données et conventions d'axes | **VALIDÉ** |
| `04_SCRIPTS_PYTHON/test_phase55b1_pi_controller.py` | 6.0 ko | `a230f59334b19ea919730b7ee27c6134` | Vérification unitaire de la boucle de régulation PI de couple (Phase 5.5b) | **VALIDÉ** |
| `04_SCRIPTS_PYTHON/test_phase55b2_t7_evaluation.py` | 4.1 ko | `4da104bd275b5d8e469d052d1489abec` | Évaluation quantitative des performances de la régulation causale T7 | **VALIDÉ** |
| `04_SCRIPTS_PYTHON/test_phase55b2_unit_blocks.py` | 10.7 ko | `51691046dcc964177e1166746beee341` | Tests unitaires des blocs aérodynamiques, cinématiques et actionneurs de pitch | **VALIDÉ** |
| `04_SCRIPTS_PYTHON/test_phase55b2r_diagnostic.py` | 8.0 ko | `c4809ed3e736e619f8fe316b4145b563` | Script de diagnostic approfondi sur les transitoires critiques et l'indicateur d'écrêtage Eclip | **VALIDÉ** |

## 05. Données Sources, Séries Temporelles et Résultats Bruts (.csv, .json)

| Fichier | Taille | Empreinte MD5 | Rôle précis & Modèle parent | Statut |
| :--- | :---: | :---: | :--- | :---: |
| `05_DONNEES_RESULTATS/Cp_NREL5MW_ROSCO_extended.csv` | 27.1 ko | `0e14f01a5db480d64b6af7d303c67776` | Fichier source de la cartographie Cp(lambda, theta) de la turbine NREL 5 MW | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55_simulink_results.json` | 1.1 ko | `610a8b4de76ee7a482fe078fcf6bc7e8` | Indicateurs statistiques et scalaires synthétiques Phase 5.5 | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55_simulink_timeseries.csv` | 2.05 Mo | `12c8c8043d4941e027c5b503162e6112` | Série temporelle complète de simulation Phase 5.5 (échelon de vent 8 à 11.4 m/s) | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55b2_t7_timeseries_s4.csv` | 6.01 Mo | `67cee2e72fb765d3274985294000d252` | Série temporelle haute résolution de la régulation causale T7 sur le scénario S4 | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55b2_t8_feasibility_results.json` | 7.7 ko | `6e47b5e1e5de83f77fe0a461b634172f` | Étude de faisabilité et balayage paramétrique de l'horizon d'anticipation tau pour T8 | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55b2_t8_timeseries_tau00.csv` | 2.27 Mo | `0d85007a13aebf41d44fa05a4dc49af1` | Série temporelle de la commande anticipative T8 avec horizon tau=0.0s (référence synchrone) | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55b2_t8_timeseries_tau02.csv` | 3.15 Mo | `f06e304859a933c5523b59bcbb26d64c` | Série temporelle haute résolution de la commande anticipative T8 avec horizon optimal tau=0.2s | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55b2_tuning_t7_results.json` | 4.0 ko | `c0444c83f0ef07689248730fcc367f37` | Résultats d'optimisation et synthèse des métriques du régulateur causal T7 | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55b2r_simulink_results.json` | 3.6 ko | `2ec70bd68f159d2b404affe3ba6da488` | Bilan comparatif multi-critères consolidé T7 vs T8 | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55b_simulink_results.json` | 1.4 ko | `f4e317af9f0cc34717b3587ced6552a4` | Résultats synthétiques Phase 5.5b (PI) | **VALIDÉ** |
| `05_DONNEES_RESULTATS/phase55b_simulink_timeseries.csv` | 2.23 Mo | `e4a7b793af8928c86f8d11fba2b0c467` | Série temporelle de simulation Phase 5.5b (régulateur PI de couple) | **VALIDÉ** |

## 06. Dossiers de Conception, Rapports d'Audit et Notes Techniques

| Fichier | Taille | Empreinte MD5 | Rôle précis & Modèle parent | Statut |
| :--- | :---: | :---: | :--- | :---: |
| `06_DOCUMENTATION/PHASE55B1_AUDIT.md` | 24.4 ko | `785bd79b75643decc7dc082e21fe26f4` | Rapport d'audit de la commande vectorielle statorique de la DFIG | **VALIDÉ** |
| `06_DOCUMENTATION/PHASE55B1_PI_REPORT.md` | 21.5 ko | `8a365a93bb005c16cbea4459476db108` | Rapport de dimensionnement et de synthèse du régulateur PI de couple | **VALIDÉ** |
| `06_DOCUMENTATION/PHASE55B2_DESIGN.md` | 33.7 ko | `f56bf9eaa0e9e4e5973a41cc21cfd2a8` | Dossier de conception détaillée de la commande de calage (pitch) causale T7 et anticipative T8 | **VALIDÉ** |
| `06_DOCUMENTATION/PROJECT_ARCHITECTURE_AND_DEPENDENCIES.md` | 14.0 ko | `6a1734f590fc71ae0b484b049517fd55` | Architecture logicielle détaillée, graphe de dépendances et cartographie des scripts | **VALIDÉ** |
| `06_DOCUMENTATION/PROJECT_UNDERSTANDING_SUMMARY.md` | 8.6 ko | `1807e07ffc3b8315c86d8683b1a7ec6c` | Synthèse de cadrage et compréhension globale du projet NREL 5 MW + DFIG | **VALIDÉ** |
| `06_DOCUMENTATION/TURBINE_DFIG_COUPLING_EXPERIMENTAL_REPORT.md` | 10.7 ko | `67dcee74452da4de81f99003ecf312d0` | Rapport technique d'investigation sur le couplage électromécanique turbine-génératrice | **VALIDÉ** |

---
## Synthèse des Contrôles d'Intégrité

1. **Absence totale de fichiers superflus :** Les environnements virtuels (`.venv`), caches Python (`__pycache__`), fichiers temporaires (`.asv`, `.slxc`, autosaves LaTeX) ont été rigoureusement exclus.
2. **Préservation des chemins relatifs :** Le fichier de données aérodynamiques `Cp_NREL5MW_ROSCO_extended.csv` a été copié dans `05_DONNEES_RESULTATS/` ainsi que dans `03_PARAMETRES_MATLAB/` pour permettre l'exécution directe des scripts MATLAB sans reconfiguration de chemin d'accès.
3. **Intégrité binaire vérifiée :** 100 % des fichiers livrés ont une empreinte MD5 strictement identique aux fichiers sources certifiés de l'arborescence `simulation/`.
