# Phase 55B.2 — Document de Conception de la Régulation de Pitch (Version 3.0 Consolidée)

**Date :** 21 novembre 2026  
**Projet :** NREL 5 MW DFIG Wind Turbine Modeling & Control  
**Emplacement :** [`simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/PHASE55B2_DESIGN.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/PHASE55B2_DESIGN.md)  
**Version :** 3.0 (Consolidation contractuelle suite aux revues [`PHASE55B2_DESIGN_REVIEW.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/PHASE55B2_DESIGN_REVIEW.md), [`PHASE55B2_SECOND_REVIEW.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/PHASE55B2_SECOND_REVIEW.md) et [`PHASE55B2_FINAL_REVIEW.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/PHASE55B2_FINAL_REVIEW.md))  
**Statut :** `DOCUMENT DE CONCEPTION CONSOLIDÉ — PRÊT POUR REVUE D'IMPLÉMENTATION (AUCUNE IMPLÉMENTATION EXÉCUTABLE)`

---

## 1. Objectifs & Périmètre de la Phase 55B.2

### 1.1. Motivation Physique & Problématique
En Phase 55B.1, la régulation PI de vitesse de la génératrice DFIG a été intégrée et stabilisée avec succès en régime sous-nominal ($10{,}6\text{ m/s}$, Région 2), avec suppression totale du statisme et synchronisation parfaite du modèle constructeur et de ses empreintes SHA-256. Toutefois, l'angle de calage des pales (pitch) y demeurait constant à $\theta = 0{,}0^\circ$.

Sous des vents supérieurs au vent nominal ($v > 11{,}4\text{ m/s}$, Région 3) :
- La puissance aérodynamique brute captée croît avec le cube de la vitesse du vent :
  $$P_{\text{aero}} = \frac{1}{2} \rho \pi R^2 v^3 C_p(\lambda, \theta)$$
- À $\theta = 0^\circ$ et $v = 15{,}0\text{ m/s}$, $P_{\text{aero}}$ dépasse $10{,}4\text{ MW}$ ; à $18{,}0\text{ m/s}$, elle atteindrait plus de $18\text{ MW}$.
- En l'absence d'effacement des pales, le limiteur mécanique de couple plafonne le couple transmis à $T_{\text{cap}} = P_{\text{limit}} / \Omega_g \approx 41875\text{ N}\cdot\text{m}$.
- Le couple aérodynamique excédentaire appliqué au rotor lent provoque une accélération non bornée et un emballement cinétique inacceptable.

**Objectif de la Phase 55B.2 :** Concevoir une régulation d'angle de calage des pales en boucle fermée pour moduler $C_p(\lambda, \theta)$ au-dessus du vent nominal, maintenant ainsi la puissance mécanique captée au niveau de la consigne nominale Variant B ($P_{\text{mech}} \le 5{,}146946\text{ MW}$) et stabilisant la vitesse génératrice ($\Omega_g \approx 122{,}9096\text{ rad/s}$) sans saturer artificiellement la sortie électrique.

### 1.2. Contraintes Strictes de Réalisation
1. **Préservation absolue des acquis** : Les Phases 55A (modèle P) et 55B.1 (modèle PI réconcilié) demeurent figées en lecture seule.
2. **Espace de travail isolé** : Tout le travail s'effectue dans `simulation/phase55_simulink_integrated_model/phase55b2_pitch_controller/`.
3. **Conservation du modèle DFIG et des conventions de signe** :
   - Équations d'état différentielles des flux $dq$ dans le repère statorique orienté tension.
   - Convention générateur : couple électromagnétique résistant $T_{\text{em}} \le 0$ en production ($T_{\text{base}} = -41875{,}8744\text{ N}\cdot\text{m}$).
   - Puissance exportée nette : $P_{\text{export}} = -(P_{\text{stator}} + P_{\text{rotor}})$.
4. **Pas d'écrêteur électrique artificiel** : Interdiction formelle de borner $P_{\text{export}}$ par un saturateur ou un filtre ad hoc ; la limitation à 5 MW doit émerger naturellement de la physique du rotor et de la machine.
5. **Standard Simulink uniquement** : Utilisation exclusive de blocs Simulink standard et de blocs MATLAB Function, sans Simscape ni toolbox additionnelle non souscrite.
6. **Engagement méthodologique** : Cette étape demeure strictement documentaire. **Aucune ligne de code, aucun script de simulation et aucun fichier `.slx` ou CSV ne sont générés à ce stade.**

---

## 2. Architecture Globale et Schéma de Commande Couplé

Le modèle Simulink intégré comportera six sous-systèmes fonctionnels :

```mermaid
flowchart LR
    Wind["Vent v_wind (m/s)"] --> Sub1["1. Aérodynamique & Rotor\n(Cp Lookup étendue)"]
    PitchAct["theta_act (deg)"] --> Sub1
    Sub1 -->|"T_aero_lss (N.m)"| Sub2["2. Transmission Mécanique\n(97:1, J_eq, Limiteur Variant B)"]
    Sub2 -->|"Omega_g (rad/s)"| Sub3["3. Génératrice DFIG dq\n(4 flux, P_export, Tem)"]
    Sub2 -->|"Omega_g (rad/s)"| Sub4["4. Régulateur PI DFIG\n(Coordination Région 2/3)"]
    Sub2 -->|"Omega_g (rad/s)"| Sub6["6. Régulateur de Pitch PI\n(GS + Anti-Windup)"]
    Sub6 -->|"theta_cmd (deg)"| SubAct["Actionneur de Pitch\n(tau_p, rate limiter, [0, 90°])"]
    SubAct -->|"theta_act (deg)"| PitchAct
    Sub4 -->|"V_rotor_dq (V)"| Sub3
    Sub3 -->|"Tem (N.m)"| Sub2
```

---

## 3. Convention d'Unités et Équations de Commande du Pitch

### 3.1. Tableau des Conventions d'Unités et Signaux

Pour éliminer toute ambiguïté dimensionnelle (risque de facteur parasite $180/\pi \approx 57{,}3$), les unités de chaque signal et interface sont contractuellement fixées comme suit :

| Signal / Grandeur | Symbole | Unité Contractuelle | Rôle dans l'Architecture |
| :--- | :---: | :---: | :--- |
| Vitesse génératrice brute | $\Omega_g$ | $\text{rad/s}$ | Mesure mécanique sur l'arbre rapide (HSS) |
| Vitesse génératrice filtrée | $\Omega_{g,f}$ | $\text{rad/s}$ | Sortie du filtre passe-bas $0{,}25\text{ Hz}$ |
| Consigne de vitesse nominale | $\Omega_{g,\text{ref}}$ | $\text{rad/s}$ | $122{,}909577\text{ rad/s}$ ($1173{,}7\text{ rpm}$) |
| Erreur de vitesse génératrice | $e_\Omega$ | $\text{rad/s}$ | Entrée du régulateur PI de pitch |
| État intégrateur de pitch | $x_{\text{int,pitch}}$ | $\text{rad}$ | Intégrale temporelle $\int e_\Omega dt$ (non mise à l'échelle) |
| Facteur d'échelle Gain Scheduling | $GK(\theta)$ | adimensionnel | $1 / (1 + \theta / \theta_k)$ |
| Terme proportionnel pitch | $u_p$ | **degrés ($^\circ$)** | $GK(\theta) \cdot K_{p0,\text{deg}} \cdot e_\Omega$ |
| Terme intégral pitch | $u_i$ | **degrés ($^\circ$)** | $GK(\theta) \cdot K_{i0,\text{deg}} \cdot x_{\text{int,pitch}}$ |
| Consigne brute de pitch | $\theta_{\text{raw}}$ | **degrés ($^\circ$)** | $u_p + u_i$ |
| Consigne bornée de pitch | $\theta_{\text{cmd}}$ | **degrés ($^\circ$)** | $\text{sat}_{[0, 90]}(\theta_{\text{raw}})$ |
| Angle d'échelle Gain Scheduling | $\theta_{k,\text{deg}}$ | **degrés ($^\circ$)** | $6{,}302336^\circ$ (Jonkman Table 7-1) |
| Angle mesuré / effectif | $\theta_{\text{act}}$ | **degrés ($^\circ$)** | Position de la pale envoyée à l'aérodynamique |
| Limites angulaires actionneur | $[\theta_{\min}, \theta_{\max}]$ | **degrés ($^\circ$)** | $[0{,}0^\circ, 90{,}0^\circ]$ |
| Vitesse maximale de rotation | $\dot{\theta}_{\max}$ | **degrés/s ($^\circ/\text{s}$)** | $\pm 8{,}0^\circ/\text{s}$ |
| Entrée port aérodynamique | `pitch_deg` | **degrés ($^\circ$)** | Port 3 du sous-système aérodynamique |

### 3.2. Filtrage de la Vitesse Génératrice
Pour immuniser la commande contre les harmoniques de passage des pales (fréquence 3P $\approx 3 \times 0{,}20\text{ Hz} = 0{,}60\text{ Hz}$), la vitesse est filtrée par un filtre récursif passe-bas du premier ordre conforme à DISCON.F90 :
$$\tau_f \frac{d\Omega_{g,f}}{dt} + \Omega_{g,f} = \Omega_g, \quad \tau_f = \frac{1}{2\pi f_c}$$
avec $f_c = 0{,}25\text{ Hz}$ ($\tau_f \approx 0{,}6366\text{ s}$).

L'erreur de vitesse génératrice s'écrit :
$$e_\Omega(t) = \Omega_{g,f}(t) - \Omega_{g,\text{ref}} \quad [\text{rad/s}]$$

### 3.3. Justification du Signe du Régulateur
- En cas de survitesse ($e_\Omega > 0$), la décélération du rotor exige une diminution du couple aérodynamique ($\Delta T_{\text{aero}} < 0$).
- En convention *pitch-to-feather*, l'augmentation de l'angle de calage ($\Delta \theta > 0$) diminue l'angle d'attaque apparent, réduisant le coefficient de puissance ($\partial C_p / \partial \theta < 0$ pour $\beta \ge \beta_{\text{opt}}$).
- Les gains proportionnel et intégral du régulateur de pitch doivent donc être **strictement positifs** :
  $$K_{p,\text{deg}} > 0, \quad K_{i,\text{deg}} > 0$$

### 3.4. Conversion des Gains NREL et Ordonnancement de Gain (Gain Scheduling)
Dans Jonkman (2009, Table 7-1), les gains sont fournis pour une sortie en radians :
$$K_{p0} = 0{,}01882681\text{ s} = 0{,}01882681\text{ rad}/(\text{rad/s}), \quad K_{i0} = 0{,}008068634\text{ rad}/\text{rad}$$

Afin de travailler avec une chaîne homogène en degrés dès l'entrée de l'actionneur, les gains sont formellement convertis en degrés dès l'initialisation :
$$K_{p0,\text{deg}} = K_{p0} \times \frac{180}{\pi} = 0{,}01882681 \times \frac{180}{\pi} = 1{,}0786884^\circ / (\text{rad/s})$$
$$K_{i0,\text{deg}} = K_{i0} \times \frac{180}{\pi} = 0{,}008068634 \times \frac{180}{\pi} = 0{,}4622976^\circ / \text{rad}$$

La fonction d'ordonnancement de gain s'exprime avec $\theta$ et $\theta_k$ tous deux en degrés :
$$GK(\theta) = \frac{1}{1 + \frac{\theta\text{ [deg]}}{\theta_{k,\text{deg}}\text{ [deg]}}}$$
avec $\theta_{k,\text{deg}} = 6{,}302336^\circ$. Le quotient $\frac{\theta}{\theta_k}$ est strictement adimensionnel, garantissant que $GK(0) = 1{,}0$ et $GK(\theta_k) = 0{,}50$.

Les composantes de commande s'expriment par :
$$u_p(t) = GK(\theta) \cdot K_{p0,\text{deg}} \cdot e_\Omega(t) \quad [^\circ]$$
$$u_i(t) = GK(\theta) \cdot K_{i0,\text{deg}} \cdot x_{\text{int,pitch}}(t) \quad [^\circ]$$
$$\theta_{\text{raw}}(t) = u_p(t) + u_i(t) \quad [^\circ]$$

*Vérification dimensionnelle :*
$$[\text{deg}/(\text{rad/s})] \times [\text{rad/s}] + [\text{deg}/\text{rad}] \times [\text{rad}] = \text{degrés} + \text{degrés} = \text{degrés} \quad \checkmark$$

---

## 4. Modélisation de l'Actionneur de Pitch

### 4.1. Dynamique du Premier Ordre et Butées
L'actionneur électro-hydraulique est représenté par une dynamique de premier ordre, bridée par un limiteur de vitesse angulaire et des butées mécaniques :

$$\frac{d\theta}{dt} = \text{sat}_{[-\dot{\theta}_{\max}, +\dot{\theta}_{\max}]} \left( \frac{\theta_{\text{cmd}} - \theta}{\tau_{\text{pitch}}} \right)$$
$$\theta(t) = \text{sat}_{[\theta_{\min}, \theta_{\max}]} (\theta(t))$$

### 4.2. Synthèse Paramétrique : Justifiés vs Provisoires

| Paramètre | Symbole | Valeur Retenue | Unité | Statut | Justification Source / Remarque |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Vitesse maximale de pitch | $\dot{\theta}_{\max}$ | $8{,}0$ | $^\circ/\text{s}$ | **JUSTIFIÉ** | Jonkman (2009) NREL/TP-500-38060, Section 7.0 |
| Butée minimale de calage | $\theta_{\min}$ | $0{,}0$ | $^\circ$ | **JUSTIFIÉ** | Position de portance maximale en Région 2 |
| Butée maximale de calage | $\theta_{\max}$ | $90{,}0$ | $^\circ$ | **JUSTIFIÉ** | Position de mise en drapeau complète |
| Angle d'échelle de gain | $\theta_{k,\text{deg}}$ | $6{,}302336$ | $^\circ$ | **JUSTIFIÉ** | Jonkman (2009) Table 7-1 |
| Gain proportionnel de base | $K_{p0,\text{deg}}$ | $1{,}0786884$ | $^\circ/(\text{rad/s})$ | **JUSTIFIÉ** | Conversion exacte de Jonkman ($\zeta = 0{,}60$) |
| Gain intégral de base | $K_{i0,\text{deg}}$ | $0{,}4622976$ | $^\circ/\text{rad}$ | **JUSTIFIÉ** | Conversion exacte de Jonkman ($\omega_n = 0{,}60\text{ rad/s}$) |
| Fréquence de coupure filtre | $f_c$ | $0{,}25$ | $\text{Hz}$ | **JUSTIFIÉ** | Jonkman DISCON.F90 (atténuation 3P) |
| Constante de temps actionneur | $\tau_{\text{pitch}}$ | $0{,}10$ | $\text{s}$ | *PROVISOIRE* | Standard FAST ($\omega_a \approx 10\text{ rad/s}$), à calibrer numériquement |
| Condition initiale intégrateur | $x_{\text{int0}}$ | conditionnel | $\text{rad}$ | **JUSTIFIÉ** | Formule DISCON exacte avec $GK(\theta_0)$ et terme proportionnel |

---

## 5. Gestion de l'Anti-Windup du Régulateur de Pitch

### 5.1. Suppression du Gel sur Saturation de Vitesse
Conformément aux principes de DISCON.F90, **le gel de l'intégrateur sur la saturation de vitesse ($|\dot{\theta}| \ge 8^\circ/\text{s}$) est formellement proscrit**. Lors d'une rafale violente, l'actionneur doit fonctionner à vitesse maximale ; figer l'intégrateur introduirait un déphasage retardateur qui aggraverait l'excursion de survitesse.

### 5.2. Architecture Anti-Windup Conforme à DISCON.F90
Dans [`DISCON.F90`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/OpenFAST-NREL-5MW-master/OpenFAST-NREL-5MW-master/controller/DISCON/DISCON.F90) (lignes 457-474), la saturation s'applique en deux étapes distinctes :

1. **Saturation dynamique du terme intégral $u_i$ :**  
   L'état de l'intégrateur $x_{\text{int,pitch}}$ (en radians) produit la contribution intégrale $u_i = GK(\theta) \cdot K_{i0,\text{deg}} \cdot x_{\text{int,pitch}}$.  
   La saturation physique impose $u_i \in [\theta_{\min}, \theta_{\max}] = [0{,}0^\circ, 90{,}0^\circ]$.  
   Ce qui correspond à borner dynamiquement l'intégrateur selon :
   $$x_{\text{int,pitch}} \in \left[ \frac{\theta_{\min}}{GK(\theta) \cdot K_{i0,\text{deg}}}, \, \frac{\theta_{\max}}{GK(\theta) \cdot K_{i0,\text{deg}}} \right]$$
   En temps continu, la dérivée temporelle de l'état intégrateur est régie par un clamping conditionnel :
   $$\dot{x}_{\text{int,pitch}} = \begin{cases} 
   0{,}0 & \text{si } (u_i \le \theta_{\min} \land e_\Omega < 0) \\
   0{,}0 & \text{si } (u_i \ge \theta_{\max} \land e_\Omega > 0) \\
   e_\Omega & \text{sinon}
   \end{cases}$$

2. **Saturation de la commande totale $\theta_{\text{raw}}$ :**  
   Après sommation des termes proportionnel et intégral saturé :
   $$\theta_{\text{raw}} = u_p + u_{i,\text{sat}}$$
   La commande totale envoyée à l'actionneur est à son tour bornée :
   $$\theta_{\text{cmd}} = \min\left(\max(\theta_{\text{raw}}, \, \theta_{\min}), \, \theta_{\max}\right)$$

> [!NOTE]
> **Distinction essentielle :** Si $u_p$ est positif et élevé (forte survitesse instantanée), la commande totale $\theta_{\text{raw}}$ peut atteindre $90^\circ$ alors que $u_i$ vaut par exemple $60^\circ$. Dans ce cas, la sortie totale sature à $90^\circ$, mais l'intégrateur continue d'intégrer tant que $u_i < 90^\circ$. Ce comportement est strictement conforme à la routine NREL `DISCON.F90`.

### 5.3. Conditions Initiales Rigoureuses en Région 2 et Région 3

Pour garantir un démarrage sans à-coup ($t = 0$) quel que soit le vent initial $v_0$ :
- **Démarrage en Région 2 ($v_0 \le 11{,}4\text{ m/s}$)** :  
  L'angle d'équilibre est $\theta_0 = 0{,}0^\circ$.  
  Puisque $GK(0) = 1{,}0$, on a :
  $$x_{\text{int0}} = 0{,}0\text{ rad}$$
- **Démarrage en Région 3 ($v_0 > 11{,}4\text{ m/s}$)** :  
  L'angle d'équilibre permanent théorique est $\theta_0 = \theta_{\text{ss}}(v_0) > 0^\circ$.  
  À $t = 0$, la consigne totale doit reproduire exactement $\theta_0$. En tenant compte d'une éventuelle erreur de vitesse initiale $e_\Omega(0)$, la contribution proportionnelle initiale est $u_p(0) = GK(\theta_0) \cdot K_{p0,\text{deg}} \cdot e_\Omega(0)$.  
  Le terme intégral doit alors compenser le reliquat : $u_i(0) = \theta_0 - u_p(0)$.  
  La condition initiale exacte de l'intégrateur est donc :
  $$\boxed{x_{\text{int0}} = \frac{\theta_0 - GK(\theta_0) \cdot K_{p0,\text{deg}} \cdot e_\Omega(0)}{GK(\theta_0) \cdot K_{i0,\text{deg}}}}$$
  En conditions nominales parfaites ($e_\Omega(0) = 0$), cette formule se réduit à :
  $$x_{\text{int0}} = \frac{\theta_0}{GK(\theta_0) \cdot K_{i0,\text{deg}}}$$
  bornée dans $\left[ 0{,}0, \, \frac{\theta_{\max}}{GK(\theta_0) K_{i0,\text{deg}}} \right]$.

*(L'omission de $GK(\theta_0)$ au dénominateur, présente dans la version 2.0, aurait divisé la commande initiale par un facteur $\approx 2{,}7$ à $15\text{ m/s}$, injectant une perturbation artificielle destructrice au premier pas de temps).*

---

## 6. Coordination DFIG–Pitch Continue et Tracking Anti-Windup

### 6.1. Transition Continue Pondérée Hermite $C^1$
Pour supprimer toute discontinuité de pente dans la référence de couple, le raccordement entre la régulation de vitesse DFIG (Région 2) et la consigne fixe nominale (Région 3) s'effectue via un polynôme cubique d'Hermite (smoothstep) $w(\theta) \in [0, 1]$ :

$$w(\theta) = \begin{cases} 
0{,}0 & \text{si } \theta \le \theta_1 \\
3\bar{\theta}^2 - 2\bar{\theta}^3 & \text{si } \theta_1 < \theta < \theta_2 \\
1{,}0 & \text{si } \theta \ge \theta_2
\end{cases} \quad \text{avec} \quad \bar{\theta} = \frac{\theta - \theta_1}{\theta_2 - \theta_1}$$

Paramètres de calage provisoires :
- $\theta_1 = 0{,}20^\circ$ (seuil de début d'effacement)
- $\theta_2 = 1{,}20^\circ$ (largeur de transition $\Delta \theta = 1{,}00^\circ$)

La consigne de couple électromagnétique DFIG coordonnée s'écrit :
$$T_{\text{em,ref}}(t) = (1 - w(\theta)) \cdot T_{\text{em,PI}}(t) + w(\theta) \cdot T_{\text{base}}$$
où $T_{\text{base}} = -41875{,}8744\text{ N}\cdot\text{m}$.

### 6.2. Continuité Mathématique vs Dynamique Électromécanique Réelle

- **Vérification aux frontières :**
  - En $\theta = \theta_1$ ($\bar{\theta} = 0$) : $w = 0{,}0$ et $\left.\frac{dw}{d\theta}\right|_{\theta_1} = 0{,}0$.
  - En $\theta = \theta_2$ ($\bar{\theta} = 1$) : $w = 1{,}0$ et $\left.\frac{dw}{d\theta}\right|_{\theta_2} = 0{,}0$.  
  La fonction $w(\theta)$ et sa dérivée $\frac{dw}{d\theta}$ sont rigoureusement continues sur tout $\mathbb{R}$ ($w \in C^1$).
- **Distinction physique impérative :**
  1. *Continuité de consigne :* La régularité $C^1$ de $w(\theta)$ garantit que la consigne de couple $T_{\text{em,ref}}(t)$ ne présente aucune rupture de pente ($\dot{T}_{\text{em,ref}}$ continu) imputable à la coordination.
  2. *Filtrage par la machine :* Le couple électromagnétique réel $T_{\text{em}}(t)$ ne saute jamais instantanément car il est filtré par la constante de temps des flux rotoriques ($\tau_r \approx 30\text{ ms}$).
  3. *Limites de l'allégation sur le jerk mécanique :*  
     L'accélération mécanique est $\dot{\Omega}_g = \frac{T_{\text{drive,hss}} + T_{\text{em}}}{J_{\text{eq}}}$ et le jerk mécanique est $\ddot{\Omega}_g = \frac{\dot{T}_{\text{drive,hss}} + \dot{T}_{\text{em}}}{J_{\text{eq}}}$.  
     **La fonction $w \in C^1$ ne garantit pas à elle seule la continuité du jerk mécanique $\ddot{\Omega}_g$.**  
     Des discontinuités de jerk peuvent encore être générées par :
     - La commutation anguleuse du limiteur de puissance mécanique Variant B ($\min(T_{\text{aero}}, P_{\text{limit}}/\Omega_g)$) ;
     - La saturation en vitesse de l'actionneur de pitch ($\pm 8^\circ/\text{s}$, introduisant un saut sur $\ddot{\theta}$) ;
     - Les échelons raides de vitesse de vent.

### 6.3. Tracking Anti-Windup de l'Intégrateur DFIG

Lorsque $w(\theta) > 0$, la référence de couple s'écarte de la sortie brute du régulateur PI. Pour empêcher la dérive de l'état intégral DFIG $x_{\text{int,dfig}}$, une boucle de poursuite (tracking back-calculation) est introduite :

$$\boxed{\dot{x}_{\text{int,dfig}} = e_{\Omega,\text{dfig}} - \frac{1}{T_{t,\text{dfig}} K_{i,\text{dfig}}} \left( T_{\text{em,ref}} - T_{\text{em,raw}} \right)}$$

avec :
- $K_{i,\text{dfig}} = 14274{,}817\text{ N}\cdot\text{m/rad}$ ;
- $T_{t,\text{dfig}} = \frac{K_{p,\text{dfig}}}{K_{i,\text{dfig}}} \approx 0{,}3522\text{ s}$ (paramètre de poursuite nominal).

**Hypothèses et dérivation développée :**
Sous l'hypothèse où le couple calculé ne sature pas la butée physique de la génératrice ($T_{\text{em,PI}} = T_{\text{em,raw}} \ge T_{\text{em,min}}$), l'écart s'écrit :
$$T_{\text{em,ref}} - T_{\text{em,raw}} = w(\theta) \left( T_{\text{base}} - T_{\text{em,raw}} \right) = w(\theta) \left( K_{p,\text{dfig}} e_\Omega + K_{i,\text{dfig}} x_{\text{int,dfig}} \right)$$
En développant l'équation d'état :
$$\dot{x}_{\text{int,dfig}} = \left( 1 - w(\theta) \frac{K_{p,\text{dfig}}}{T_{t,\text{dfig}} K_{i,\text{dfig}}} \right) e_{\Omega,\text{dfig}} - \frac{w(\theta)}{T_{t,\text{dfig}}} x_{\text{int,dfig}}$$

- **Stabilité locale du sous-système intégrateur :**  
  Pour $\theta$ figé ($w > 0$), le pôle isolé de l'intégrateur est $s = -w(\theta)/T_{t,\text{dfig}} < 0$. Le sous-système intégrateur est donc asymptotiquement stable. En Région 3 ($w = 1$) avec $T_t = K_p/K_i$, l'état se découple totalement de la vitesse ($\dot{x}_{\text{int}} = -x_{\text{int}}/T_t$) et converge exponentiellement vers zéro.
- **Distinction avec la stabilité globale en boucle fermée :**  
  En Région 3 ($w = 1$), le régulateur DFIG ne contrôle plus la vitesse ($\partial T_{\text{em}} / \partial \Omega = 0$). La stabilité de la vitesse de la turbine dépend alors intégralement de la boucle de pitch. Si le pitch est inactif, l'arbre mécanique présente un pôle instable lié à la caractéristique aérodynamique sous vent fort. La stabilité globale est donc une propriété aéro-servo-mécanique couplée, non déductible du seul pôle interne de l'intégrateur.

---

## 7. Problématique de la Table $C_p$ et Critères de Validation par Point

### 7.1. Limites Démontrées des Outils BEM Existants
L'audit technique a mis en évidence que :
1. `bem_aerodynamics.py` repose sur une itération à point fixe classique sans modèle empirique d'état de moulinet turbulent ($a > 0{,}4$) et diverge numériquement hors de la zone nominale.
2. Le prototype expérimental [`simulation/bem_scalar_phi_experimental.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/bem_scalar_phi_experimental.py) intègre la correction de Buhl (2005) assurant la convergence mathématique à fort calage, mais constitue un prototype numérique nécessitant une vérification indépendante.

### 7.2. Statut des Données Historiques (`Cp_NREL5MW_WT_Perf_corrected.csv`)
L'analyse des 1419 points historiques a établi les faits contractuels suivants :
1. **Domaine restreint couvert :** La table historique ne couvre que $\beta \in [-5{,}0^\circ, +5{,}0^\circ]$ (avec un pas uniforme de $1{,}0^\circ$) et $\lambda \in [0{,}41, 30{,}76]$ (81 valeurs de vitesse réduite). **Aucune donnée n'existe dans ce fichier pour $\beta > 5{,}0^\circ$.**
2. **Absence d'établissement du comportement pour $\beta > 5{,}0^\circ$ :**  
   Le comportement aérodynamique pour $\beta > 5{,}0^\circ$ n'est pas établi dans les données actuelles. Toute extrapolation mathématique (linéaire, polynomiale ou spline) au-delà de $+5{,}0^\circ$ est formellement proscrite comme preuve physique. La pleine Région 3 ($\beta \in [5^\circ, 30^\circ]$) devra être couverte par une table étendue générée par un modèle BEM fermé physiquement résolu ou extraite de jeux officiels FAST/AeroDyn, soumise à un protocole de test dédié.
3. **Définition rigoureuse et univoque de $\beta_{\text{opt}}(\lambda)$ sur les points de la table :**  
   Pour chaque valeur discrète de $\lambda$ présente dans la table, l'angle de calage optimal $\beta_{\text{opt}}(\lambda)$ est défini de manière univoque en retenant le plus grand angle de calage parmi les points d'échantillonnage maximisant $C_p$ :
   $$\beta_{\text{opt}}(\lambda) = \max \left\{ \beta \in \mathcal{B}_{\text{table}} \;\Big|\; C_p(\lambda, \beta) = \max_{\beta' \in \mathcal{B}_{\text{table}}} C_p(\lambda, \beta') \right\}$$
   avec $\mathcal{B}_{\text{table}} = \{-5{,}0^\circ, -4{,}0^\circ, \dots, +5{,}0^\circ\}$.  
   Cette définition traite rigoureusement les cas particuliers :
   - *Maximum à la borne supérieure ($\beta_{\text{opt}} = +5{,}0^\circ$) :* Pour $\lambda \le 4{,}237$, le coefficient $C_p$ croît de façon monotone sur l'ensemble du domaine tabulé $[-5^\circ, +5^\circ]$, de sorte que $\beta_{\text{opt}}(\lambda) = +5{,}0^\circ$. L'intervalle $[\beta_{\text{opt}}(\lambda), \, 5{,}0^\circ]$ est alors dégénéré au singleton $\{5{,}0^\circ\}$ ; la phase de décroissance post-optimale n'existe pas dans le domaine tabulé historique.
   - *Maximums multiples (plateaux de rendement) :* Lorsque plusieurs calages partagent la valeur maximale (observé dans les données NREL à $\lambda = 4{,}9433$ où $C_p = 0{,}3603$ pour $\beta \in \{1^\circ, 2^\circ\}$, et à $\lambda = 5{,}4926$ où $C_p = 0{,}4168$ pour $\beta \in \{-1^\circ, 0^\circ\}$), la convention univoque retient le calage le plus élevé ($\beta_{\text{opt}} = 2^\circ$ et $0^\circ$ respectivement), fixant le début de la décroissance stricte immédiatement après le plateau.
4. **Valeurs effectives observées de $\beta_{\text{opt}}(\lambda)$ dans le domaine couvert :**  
   L'audit numérique des données officielles NREL établit que $\beta_{\text{opt}}(\lambda)$ évolue selon les régimes d'écoulement du rotor :
   - Pour $\lambda \in [0{,}41, 4{,}24]$ : $\beta_{\text{opt}}(\lambda) = +5{,}0^\circ$ (maximum atteint à la borne supérieure de la table) ;
   - Pour $\lambda \in [4{,}39, 5{,}18]$ : $\beta_{\text{opt}}(\lambda) \in [2{,}0^\circ, 4{,}0^\circ]$ ;
   - Pour $\lambda \in [5{,}27, 8{,}39]$ : $\beta_{\text{opt}}(\lambda) \in [-1{,}0^\circ, 0{,}0^\circ]$ (zone optimale classique au voisinage du point de rendement maximal $\lambda \approx 7{,}55, \beta = 0^\circ$, où $C_{p,\max} \approx 0{,}482$) ;
   - Pour $\lambda \in [8{,}47, 19{,}77]$ : $\beta_{\text{opt}}(\lambda) \in [1{,}0^\circ, 2{,}0^\circ]$ (30 points NREL présentent un calage optimal légèrement positif car les angles d'afflux apparents $\phi$ deviennent très faibles à fort $\lambda$) ;
   - Pour $\lambda \ge 21{,}42$ : $\beta_{\text{opt}}(\lambda) \le 0{,}0^\circ$.  
   *Note épistémique sur le décollement :* L'augmentation de $C_p$ avec $\beta$ à faible $\lambda$ est classiquement interprétée comme un recollement d'écoulement sur un profil à forte incidence. Toutefois, le fichier CSV ne contenant aucune mesure locale d'angle d'attaque $\alpha(r)$ ou de coefficients de section $C_L, C_D$, cette explication demeure une hypothèse physique plausible et non une grandeur mesurée.
5. **Vérification numérique impérative de la monotonie :**  
   La propriété de monotonie décroissante ne se déduit pas de la seule existence de $\beta_{\text{opt}}(\lambda)$ ; elle doit être obligatoirement vérifiée numériquement sur chaque intervalle :
   - *Sur les données tabulées :* Décroissance discrète $C_p(\lambda, \beta_{k+1}) \le C_p(\lambda, \beta_k)$ pour tout $\beta_k \in \mathcal{B}_{\text{table}}$ tel que $\beta_{\text{opt}}(\lambda) \le \beta_k < \beta_{k+1} \le 5{,}0^\circ$.
   - *Sur l'interpolant continu PCHIP :* Si un interpolant de type PCHIP (Piecewise Cubic Hermite Interpolating Polynomial) est utilisé dans les blocs de recherche Simulink, la dérivée partielle dans chaque sous-intervalle doit être explicitement évaluée pour confirmer que :
     $$\frac{\partial C_{p,\text{pchip}}}{\partial \beta}(\lambda, \beta) \le 0 \quad \forall \beta \in [\beta_k, \beta_{k+1}] \subset [\beta_{\text{opt}}(\lambda), \, 5{,}0^\circ]$$

### 7.3. Critères d'Acceptation Numériques pour Toute Table Aérodynamique Étendue

Aucune table étendue $C_p(\lambda, \beta)$ couvrant $\beta \in [-5^\circ, +30^\circ]$ ne sera admise sans satisfaire l'ensemble des critères suivants :
1. **Convergence mathématique :** Résidu de fermeture $< 1{,}0 \times 10^{-6}$ sans arrêt par dépassement d'itérations.
2. **Finitude absolue :** Absence stricte de `NaN` ou `Inf` sur toute la grille étendue.
3. **Plafond physique de Betz :** $C_p(\lambda, \beta) \le 16/27 \approx 0{,}5926$.
4. **Critère de monotonie restreint au domaine tabulé couvert :**  
   Pour chaque $\lambda$ où $\beta_{\text{opt}}(\lambda) < 5{,}0^\circ$, la décroissance monotone doit être vérifiée sur les points de données et sur la dérivée de l'interpolant PCHIP dans chaque sous-intervalle :
   $$\boxed{\frac{\partial C_p}{\partial \beta}(\lambda, \beta) \le 0 \quad \forall \beta \in [\beta_{\text{opt}}(\lambda), \, 5{,}0^\circ]}$$
   Lorsque $\beta_{\text{opt}}(\lambda) = 5{,}0^\circ$ (maximum à la borne supérieure), l'intervalle est dégénéré au singleton $\{5{,}0^\circ\}$ et la condition de décroissance est vacante sur le domaine tabulé.  
   **Aucune affirmation de monotonie n'est formulée pour $\beta > 5{,}0^\circ$ sur la base des données historiques.**
5. **Non-régression sur le domaine historique :**  
   Sur le sous-espace historique $\beta \in [0^\circ, 5^\circ]$, $|C_{p,\text{étendu}} - C_{p,\text{historique}}| \le 1{,}0 \times 10^{-4}$.
6. **Comportement asymptotique attendu de la future table étendue ($\beta \to 30^\circ$) :**  
   Pour la future table étendue (spécification de conception pour le solveur BEM étendu, et non propriété démontrée des données historiques), $C_p$ devra décroître continûment au-delà de la zone de production et tendre vers des valeurs résiduelles très faibles ($< 0{,}03$) ou négatives (traînée pure).

---

## 8. Scénarios de Test et Critères d'Acceptation Hiérarchisés

### 8.1. Définition des Scénarios d'Épreuve

| N° | Scénario | Profil de Vent $v(t)$ | Durée | Objectif Spécifique |
| :---: | :--- | :--- | :---: | :--- |
| **S1** | **Sous-nominal pur** | $v(t) = 10{,}6\text{ m/s}$ constant | $10\text{ s}$ | Vérifier que $\theta(t) \equiv 0{,}0^\circ$, pitch inactif, statisme nul |
| **S2** | **Échelon modéré** | $11{,}4 \to 12{,}0\text{ m/s}$ à $t = 3\text{ s}$ | $15\text{ s}$ | Transition Région 2/3 douce ($\theta \approx 4{,}7^\circ$), raccordement du couple |
| **S3** | **Échelon sévère** | $11{,}4 \to 15{,}0\text{ m/s}$ à $t = 3\text{ s}$ | $20\text{ s}$ | Test de pleine Région 3 ($\theta \approx 10{,}8^\circ$), saturation de vitesse à $8^\circ/\text{s}$ |
| **S4** | **Rampe continue** | $11{,}4 \to 15{,}0\text{ m/s}$ à $1{,}0\text{ m/s/s}$ | $20\text{ s}$ | Suivi dynamique sans à-coup lors d'une variation continue réaliste |
| **S5** | **Épreuve Anti-Windup** | $9{,}0\text{ m/s}$ ($5\text{ s}$) $\to 15{,}0\text{ m/s}$ | $20\text{ s}$ | Dé-saturation immédiate : vérification de l'absence de latence de réaction |

### 8.2. Critères d'Acceptation Hiérarchisés (Conception vs Résultats Validés)

#### A. Critères Physiques en Régime Permanent
1. **Limitation de puissance mécanique établie :**
   $$P_{\text{mech,ss}} \le 5146946\text{ W} \pm 0{,}5\% \quad (5{,}147\text{ MW} \pm 25{,}7\text{ kW})$$
2. **Puissance électrique exportée établie :**
   $$P_{\text{export,ss}} = 5{,}000\text{ MW} \pm 0{,}5\% \quad (5{,}000\text{ MW} \pm 25{,}0\text{ kW})$$
3. **Erreur statique de vitesse génératrice :**
   $$|\Omega_{g,\text{ss}} - \Omega_{\text{ref}}| \le 0{,}05\text{ rad/s} \quad (< 0{,}04\%)$$
4. **Cinématique de pale :**
   $$|\dot{\theta}(t)| \le 8{,}00^\circ/\text{s} \quad \forall t, \quad 0{,}0^\circ \le \theta(t) \le 90{,}0^\circ \quad \forall t$$

#### B. Critères Dynamiques Transitoires (Qualification Épistémique)
5. **Dépassement de survitesse transitoire :**
   - **S1 ($10{,}6\text{ m/s}$) :** $0{,}00\%$ — **Résultat de simulation mesuré et validé** (Phase 55B.1).
   - **S2 ($11{,}4 \to 12{,}0\text{ m/s}$) :** Seuil de conception proposé : $\le 2{,}0\%$ ($\le 2{,}46\text{ rad/s}$) — *Critère théorique à démontrer*.
   - **S3 ($11{,}4 \to 15{,}0\text{ m/s}$) :** Seuil de conception proposé : $\le 7{,}0\%$ ($\le 8{,}60\text{ rad/s}$) — *Critère théorique fondé sur le calcul simplifié NREL à $+6{,}01\%$, non mesuré sur le modèle complet*.
   - **S4 (rampe $1{,}0\text{ m/s/s}$) :** Seuil de conception proposé : $\le 3{,}0\%$ — *Critère théorique à démontrer*.

> [!WARNING]
> Aucun chiffre estimé ou calculé sur modèle simplifié ne doit être qualifié de résultat validé avant l'exécution de la campagne de simulation complète de la Phase 55B.2.

#### C. Bilan Énergétique Dynamique Instantané
6. **Formulation analytique exacte du résidu :**
   $$\boxed{P_{\text{residual}}(t) = \left| P_{\text{mech}}(t) - \left( J_{\text{eq}} \Omega_g(t) \dot{\Omega}_g(t) + P_{\text{export}}(t) + P_{\text{cu}}(t) + \frac{dW_{\text{mag}}}{dt}(t) \right) \right|}$$
   avec le terme de stockage magnétique dérivé dans la convention de Park non conservatrice ($1{,}5 = \frac{3}{2}$) :
   $$\frac{dW_{\text{mag}}}{dt}(t) = \frac{3}{2} \left( i_{ds} \frac{d\psi_{ds}}{dt} + i_{qs} \frac{d\psi_{qs}}{dt} + i_{dr} \frac{d\psi_{dr}}{dt} + i_{qr} \frac{d\psi_{qr}}{dt} \right)$$
   - *Méthode d'extraction :* Les dérivées $\dot{\Omega}_g$ et $\dot{\psi}$ doivent obligatoirement provenir des signaux continus du solveur ODE4.
   - *Statut du seuil $P_{\text{residual}} \le 1{,}0\text{ W}$ :* Ce seuil constitue un **critère d'audit de synchronisation et de convergence numérique** qui devra être démontré expérimentalement par étude de raffinement de pas ($1\text{ ms} \to 0{,}5\text{ ms} \to 0{,}1\text{ ms}$), et non une garantie préalable de l'algorithme Runge-Kutta.

---

## 9. Synthèse des Éléments Provisoires Restant à Démontrer Numériquement

Les éléments suivants sont formellement répertoriés comme provisoires et nécessiteront une démonstration par simulation :
1. *Largeur de transition de couple* : $\theta_1 = 0{,}20^\circ, \theta_2 = 1{,}20^\circ$ (optimisation fine du compromis entre à-coup de couple et réactivité).
2. *Constante de temps de tracking DFIG* : $T_{t,\text{dfig}} \approx 0{,}3522\text{ s}$ (validation du retour en Région 2 lors d'une chute de vent).
3. *Génération et validation de la table $C_p$ étendue* : épreuves d'admissibilité par point avant couplage.
4. *Validation du seuil énergétique de $1{,}0\text{ W}$* : preuve de synchronisation des états sous solveur ODE4.

---

## 10. Conclusion & Statut Contractuel

Le présent document de conception Version 3.0 consolide l'ensemble des exigences analytiques, dimensionnelles et physiques établies par les revues documentaires successives :
- Erreur de signe et instabilité de poursuite DFIG corrigées ;
- Initialisation et double saturation DISCON formalisées ;
- Critères de table $C_p$ réconciliés avec les données historiques sans seuil arbitraire ;
- Continuité $C^1$ et dynamique du jerk mécanique clarifiées ;
- Bilan énergétique formulé avec les facteurs de Park réels du modèle.

$$\boxed{\textbf{STATUT : PRÊT POUR REVUE D'IMPLÉMENTATION}}$$
