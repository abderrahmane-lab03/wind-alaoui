# Synthèse Globale de Compréhension du Projet Wind MATLAB / DFIG

**Guide de Présentation & de Soutenance pour Étudiant / Ingénieur**  
**Projet :** Modélisation, Contrôle et Optimisation de l'Éolienne Offshore NREL 5 MW / DFIG  
**Workspace :** `C:\Users\hakuna\Documents\Codex\wind alaoui\simulation`  
**Date :** 21 novembre 2026  
**Document :** [`simulation/project_audit/PROJECT_UNDERSTANDING_SUMMARY.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/project_audit/PROJECT_UNDERSTANDING_SUMMARY.md)  

---

## 1. Résumé Exécutif : L'Histoire du Projet en 3 Minutes

Le projet **Wind MATLAB / DFIG** vise à concevoir, modéliser, simuler et optimiser la chaîne complète de régulation d'une éolienne offshore géante de **5 mégawatts (NREL 5 MW)** équipée d'une **génératrice asynchrone à double alimentation (DFIG / MADA)**.

### Le Problème d'Ingénierie Traité
Une éolienne moderne fonctionne en deux régimes fondamentaux :
1. **Sous le vent nominal ($v < 11{,}4	ext{ m/s}$, Zone 2) :** Les pales restent fixes à calage optimal ($	heta = 0^\circ$). On régule le couple de la génératrice pour faire varier la vitesse du rotor et extraire le maximum d'énergie du vent ($C_{p,\max}$).
2. **Au-dessus du vent nominal ($v \ge 11{,}4	ext{ m/s}$, Zone 3) :** Le vent transporte une puissance qui dépasserait les capacités mécaniques et électriques de la machine ($> 18	ext{ MW}$ à $18	ext{ m/s}$). On doit pivoter les pales sur leur axe longitudinal (**calage de pas ou pitch control**) pour dégrader volontairement le rendement aérodynamique et maintenir la puissance à exactement 5 MW et la vitesse à sa valeur nominale ($1173{,}7	ext{ rpm}$).

### Le Défi Physique Majeur Découvert
Les pales de 61,5 mètres pèsent plus de 17 tonnes chacune. Leurs servomoteurs hydrauliques ou électriques ne peuvent pas pivoter instantanément : la norme NREL 5 MW impose une vitesse maximale de rotation de **$8^\circ/	ext{s}$**.
Lors d'une rafale violente et rapide (rampe de $11{,}4$ à $15	ext{ m/s}$ en 3,6 secondes, Scénario S4), la puissance du vent explose beaucoup plus vite que les pales ne peuvent tourner pour l'évacuer. Avec un régulateur classique dit « causal » (qui attend de mesurer une survitesse pour commencer à tourner les pales), la turbine subit une survitesse inévitable de **$6{,}56\%$**.
Pour vaincre cette barrière physique, le projet a exploré l'intégration d'un **système LIDAR de prévisualisation du vent (feedforward preview)** qui mesure le vent $200	ext{ ms}$ en amont, permettant d'entamer le pivotement des pales avant même que la rafale n'atteigne le rotor, écrasant la survitesse à **$0{,}28\%$**.

---

## 2. Fiche Technique Clé : Les Chiffres à Connaître par Cœur

```
========================================================================================================
FICHE TECHNIQUE SYNTHÉTIQUE — NREL 5 MW DFIG
========================================================================================================
AÉRODYNAMIQUE & ROTOR
- Diamètre du rotor             : 126.0 m (Rayon R = 63.0 m, Hauteur de moyeu = 90.0 m)
- Nombre de pales               : 3 pales (profils aérodynamiques DU21 à DU40 et NACA64)
- Vent de démarrage (Cut-in)    : 3.0 m/s
- Vent nominal (Rated wind)     : 11.4 m/s
- Vent d'arrêt (Cut-out)        : 25.0 m/s
- Vitesse rotor nominale (LSS)  : 12.10 rpm (1.2671 rad/s)
- Coefficient de puissance max  : Cp_max = 0.482 à lambda_opt = 7.55 et pitch = 0.0°

LIGNE D'ARBRE & TRANSMISSION
- Multiplicateur de vitesse     : 97.0:1 (LSS 12.1 rpm -> HSS 1173.7 rpm)
- Vitesse nominale génératrice  : 1173.7 rpm (Omega_ref = 122.909577 rad/s)
- Inertie totale assemblée HSS  : J_eq = 4653.494 kg*m^2 (Inertie rotor 38.76x10^6 kg*m^2)
- Constante de temps mécanique  : tau_mec = 13.6 s

GÉNÉRATRICE DFIG (MADA)
- Puissance nominale exportée   : 5.000 MW (P_stator ~ 5.20 MW, P_rotor ~ -0.20 MW)
- Limite puissance mécanique    : 5.146946 MW (Variant B : 5.0 MW nets + 146.9 kW pertes Joule)
- Tension statorique            : 690 V L-L RMS, Triphasé 60 Hz, 3 paires de pôles (p = 3)
- Vitesse synchrone             : 1200.0 rpm (125.66 rad/s)
- Glissement nominal            : s = +0.0219 (Légèrement hypo-synchrone à 1173.7 rpm)

ACTIONNEUR DE PITCH & COMMANDE
- Course angulaire              : 0.0° (pleine puissance) à 90.0° (mise en drapeau)
- Vitesse maximale de calage    : +/- 8.0 deg/s
- Régulateur de pitch causal T7 : PID filtré (Kp = 2.95, Ki = 0.55, Kd = 1.20, fc = 0.40 Hz)
- Gain scheduling               : 1 / (1 + theta / 6.302°)
========================================================================================================
```

---

## 3. Guide de Démonstration & Scripts à Exécuter

Pour démontrer le fonctionnement du projet lors d'une soutenance ou d'un audit technique :

### 1. Comment construire le modèle Simulink unifié (Phase 55A)
Ouvrir MATLAB dans `simulation/phase55_simulink_integrated_model/` et lancer :
```matlab
build_nrel5mw_dfig_integrated
```
*Effet :* Construit programmatiquement `nrel5mw_dfig_integrated.slx` bloc par bloc sans aucune licence Simscape.

### 2. Comment exécuter le modèle de pitch causal de référence (Candidat T7)
Ouvrir MATLAB dans `simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/` et exécuter :
```matlab
run_phase55b2_t7_evaluation
```
*Effet :* Exécute les 5 scénarios réglementaires S1 à S5 et génère les graphiques comparatifs `phase55b2_t7_comparative_plots.png`.

### 3. Comment lancer le visualiseur 3D interactif avec télémétrie SCADA
Double-cliquer simplement dans un navigateur moderne (Chrome, Edge, Firefox) sur :
[`simulation/phase52_dfig_telemetry/interactive_cutaway_dfig.html`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase52_dfig_telemetry/interactive_cutaway_dfig.html)
*Effet :* Ouvre la maquette 3D animée en écorché de la nacelle avec rejeu temps réel de la puissance, des couples HSS/LSS, des courants stator/rotor et du panneau de commande SCADA.

---

## 4. Questions Pièges de Présentation & Réponses Préparées

### Q1 : « Pourquoi avez-vous choisi une DFIG (MADA) plutôt qu'une PMSG (aimants permanents) à entraînement direct ? »
> **Réponse :** « Historiquement et industriellement, la DFIG est la technologie dominante sur la majorité du parc mondial terrestre et offshore de 1,5 à 5 MW (ex. Senvion 5M, REpower 5M) car son convertisseur de fréquence ne traite que la puissance de glissement rotorique ($pprox 25$ à $30\%$ de la puissance nominale), ce qui réduit drastiquement le coût, la taille et les pertes des semi-conducteurs par rapport à un convertisseur pleine échelle (Full Converter 100%) requis pour une PMSG. »

### Q2 : « Votre modèle CAO 3D dans le visualiseur montre une PMSG avec un rotor de 54 mètres, alors que votre simulation porte sur une DFIG de 126 mètres. N'est-ce pas une erreur ? »
> **Réponse :** « C'est une excellente observation qui a fait l'objet d'un audit complet en Phase 42. Les fichiers CAO fournis en entrée représentaient une maquette PMSG d'écolage. Plutôt que de falsifier la géométrie pour masquer l'écart ou d'abandonner la visualisation, nous avons fait le choix scientifique d'une transparence totale : la CAO sert de support didactique à l'explication des flux mécaniques internes (cutaway), tandis que le modèle dynamique Simulink utilise à 100 % les véritables équations et dimensions NREL 5 MW DFIG. »

### Q3 : « Pourquoi le régulateur causal T7 n'a-t-il pas réussi à atteindre le seuil de 3 % de survitesse sur le scénario S4 ? »
> **Réponse :** « Parce que la contrainte physique de vitesse de calage de l'actionneur ($8^\circ/	ext{s}$) impose un goulot d'étranglement cinématique. Sur une rampe de vent de $11{,}4$ à $15	ext{ m/s}$ grimpant à $1	ext{ m/s}^2$, la puissance aérodynamique transmise au rotor s'envole en moins d'une seconde. Même avec un gain proportionnel très agressif et une action dérivée (T7), les pales ne peuvent physiquement pas s'effacer assez vite. L'audit Phase T8 a démontré que le seuil de 3 % était mathématiquement hors de portée en commande causale, justifiant le recours à la prévisualisation anticipée par LIDAR (T8/T10). »

### Q4 : « Quels sont les éléments qui restent à accomplir ? »
> **Réponse :** « Le cadrage technique de la Phase 56 / T10 est finalisé. L'étape suivante consistera à simuler la robustesse de la prévisualisation lorsque le signal de vent comporte un retard réaliste ($\Delta 	au \in [0, 400	ext{ ms}]$) afin de déterminer le retard critique au-delà duquel l'anticipation devient contre-productive. »
