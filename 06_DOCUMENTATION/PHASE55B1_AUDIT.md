# PHASE 55B.1 — Audit technique indépendant et conformité (Lecture Seule)

**Date :** 20 novembre 2026  
**Auditeur :** Antigravity (Auditeur Technique Indépendant)  
**Projet audité :** `simulation/phase55_simulink_integrated_model/phase55b_pi_controller/`  
**Statut de l'audit :** **`CORRECTION NÉCESSAIRE`**

---

## 1. Périmètre et Méthodologie d'Audit

Conformément aux instructions :
1. **Audit strictement en lecture seule :** aucun fichier source, modèle `.slx`, paramètre, série temporelle CSV ou rapport existant n'a été modifié, écrasé ou déplacé.
2. **Aucune régénération aveugle :** les artefacts et signaux réellement présents sur le disque ont été inspectés, recalculés et comparés aux affirmations du rapport [`PHASE55B1_PI_REPORT.md`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/PHASE55B1_PI_REPORT.md) et des fichiers JSON/CSV.
3. **Périmètre des vérifications :**
   - Limite de puissance (mécanique vs électrique, transitoires, dépassement de 5 MW) ;
   - Découplage tension-couple DFIG (Jacobien local, inversion $2\times 2$, terme croisé, métrique de suivi) ;
   - Régulateur PI et anti-windup (signes, unités, bornes, continuité à $t=0$, stabilité) ;
   - Bilan énergétique (transitoire vs stationnaire, énergie cinétique, énergie magnétique) ;
   - Intégrité des tests et empreintes SHA-256.

---

## 2. Chemins et Lignes de Code Examinés

| Fichier / Artefact | Lignes / Sections | Rôle / Élément audité |
| :--- | :--- | :--- |
| [`nrel5mw_dfig_config.m`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/nrel5mw_dfig_config.m) | Lignes 57–59, 70–71, 98–134 | Paramètres cinématiques, électriques, gains PI et consigne nominale |
| [`build_nrel5mw_dfig_pi_integrated.m`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/build_nrel5mw_dfig_pi_integrated.m) | Lignes 155–167 | Sous-système 2 : Limiteur de couple mécanique `TorqueLimiter` |
| | Lignes 247–276 | Sous-système 3 : Équations de flux dq et puissances `FluxDerivsAndPowers` |
| | Lignes 321–347 | Sous-système 4 : Régulateur PI, anti-windup et loi de tension rotorique |
| | Lignes 384–420 | Sous-système 5 : Ports de mesure et export vers workspace |
| | Lignes 427–454 | Routage top-level entre sous-systèmes |
| [`nrel5mw_dfig_pi_integrated.slx`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/nrel5mw_dfig_pi_integrated.slx) | `simulink/stateflow/chart_74.xml`<br>`simulink/systems/system_47.xml`<br>`simulink/systems/system_55.xml`<br>`simulink/modelDictionary.xml` | Structure interne XML compilée du modèle Simulink et script Stateflow exécuté |
| [`run_phase55b_simulation.m`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/run_phase55b_simulation.m) | Lignes 33–141, 146–169, 178–212, 216–267 | Pilote de simulation des 3 scénarios et génération du fichier JSON |
| [`phase55b_simulink_timeseries_variable.csv`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/phase55b_simulink_timeseries_variable.csv) | 5001 lignes, 28 colonnes | Séries temporelles du scénario 1 (échelon 10.6 $\to$ 11.5 m/s à $t=2.0\text{ s}$) |
| [`phase55b_simulink_timeseries_subnominal.csv`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/phase55b_simulink_timeseries_subnominal.csv) | 5001 lignes, 28 colonnes | Séries temporelles du scénario 2 (vent sous-nominal constant 10.6 m/s) |
| [`phase55b_simulink_timeseries_nominal.csv`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/phase55b_simulink_timeseries_nominal.csv) | 5001 lignes, 28 colonnes | Séries temporelles du scénario 3 (vent nominal constant 11.5 m/s) |
| [`phase55b_simulink_results.json`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/phase55b_simulink_results.json) | Lignes 1–49 | Métriques résumées enregistrées |
| [`test_phase55b1_pi_controller.py`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/test_phase55b1_pi_controller.py) | Lignes 1–135 (8 tests) | Suite de tests automatisés pytest |
| [`test_phase55b1_matlab.m`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/test_phase55b1_matlab.m) | Lignes 1–76 (18 assertions) | Suite de tests natifs MATLAB |
| [`phase55b_SHA256SUMS.txt`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/phase55b_SHA256SUMS.txt) | 17 lignes | Manifeste des empreintes SHA-256 de Phase 55B |
| [`phase55_SHA256SUMS.txt`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55_SHA256SUMS.txt) | 20 lignes | Manifeste de référence de Phase 55A |

---

## 3. Équations et Calculs Reproductibles

### 3.1 Limite de Puissance Mécanique vs Puissance Électrique Exportée

Dans le bloc `Mechanical_Drivetrain/TorqueLimiter` (lignes 157–166 de `build_nrel5mw_dfig_pi_integrated.m`) :
```matlab
function [T_drive_hss, P_mech] = fcn(T_aero_lss, P_limit, omega_g)
N = 97.0;
T_aero_hss = T_aero_lss / N;
omega_safe = max(abs(omega_g), 0.1);
T_cap = P_limit / omega_safe;
T_drive_hss = min(T_aero_hss, T_cap);
P_mech = T_drive_hss * omega_g;
end
```
La limite de puissance $P_{\text{mech,limit}} = 5\,146\,945.995336\text{ W}$ s'applique **exclusivement** au couple mécanique moteur $T_{\text{drive,hss}}$.
La puissance électrique exportée au réseau est définie dans `DFIG_Generator_dq/FluxDerivsAndPowers` (lignes 270–272) :
$$P_{\text{stator}} = 1.5 (v_{ds} i_{ds} + v_{qs} i_{qs})$$
$$P_{\text{rotor}} = 1.5 (v_{dr} i_{dr} + v_{qr} i_{qr})$$
$$P_{\text{export}} = -(P_{\text{stator}} + P_{\text{rotor}})$$

**Analyse quantitative des séries temporelles CSV brutes :**

| Scénario | $P_{\text{mech}}$ Max [MW] | $P_{\text{mech}}$ Fin [MW] | $P_{\text{export}}$ Max [MW] | $P_{\text{export}}$ Fin [MW] | Dépassement de 5 MW ($P_{\text{export}} > 5.0\text{ MW}$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Scénario 1 (Variable)** | $5.146946$ | $5.146946$ | **$5.145019$** | $5.001123$ | **Durée : $2.879\text{ s}$** (57.6% du temps), Pic : **$+145.02\text{ kW}$** ($+2.90\%$) à $t=2.082\text{ s}$ |
| **Scénario 2 (Sous-nominal)** | $4.427013$ | $4.426987$ | $5.000000$ | $4.315933$ | $1$ échantillon à $t=0$ ($+0.45\text{ W}$), puis $0\text{ s}$ |
| **Scénario 3 (Nominal constant)** | $5.146946$ | $5.146946$ | $5.000003$ | **$4.99999991$** | Transitoire initial ($1.521\text{ s}$, max $+3.13\text{ W}$), Fin : **$5.000000\text{ MW}$** ($< 0.1\text{ W}$) |

**Observations critiques :**
1. **Origine du chiffre `5.001123 MW` :** Dans `PHASE55B1_PI_REPORT.md` (section 6), `5.001123 MW` est présenté comme la performance nominale établie. L'audit révèle que cette valeur provient de `scen1.P_export(end)` (Scénario 1, échelon à $t=2\text{ s}$) où le système est encore dans la queue du transitoire de stabilisation ($3\text{ s}$ après l'échelon). Dans le Scénario 3 (vent nominal constant pendant $5\text{ s}$), la puissance stabilisée est de **$4\,999\,999.91\text{ W}$** (exactement 5.000 MW).
2. **Nature du limiteur :** Le limiteur ne garantit **aucun plafond électrique absolu** de 5.0 MW pendant les transitoires. Lors de l'échelon de vent, la puissance électrique exportée atteint $5.145\text{ MW}$ ($+2.90\%$ au-dessus de 5 MW) pendant près de 3 secondes, car la décélération mécanique du rotor injecte de la puissance cinétique dans la génératrice. Le plafond de 5 MW n'est garanti **qu'à l'état stationnaire**.

---

### 3.2 Recalcul de la Matrice Jacobienne et du Découplage DFIG

Le modèle DFIG en régime permanent ($\dot{\psi} = 0$) résout le système linéaire $4\times 4$ :
$$\begin{bmatrix} 
-R_s \mathbf{M}_{11} & \omega_s - R_s \mathbf{M}_{12} & -R_s \mathbf{M}_{13} & -R_s \mathbf{M}_{14} \\
-\omega_s - R_s \mathbf{M}_{21} & -R_s \mathbf{M}_{22} & -R_s \mathbf{M}_{23} & -R_s \mathbf{M}_{24} \\
-R_r \mathbf{M}_{31} & -R_r \mathbf{M}_{32} & -R_r \mathbf{M}_{33} & \omega_{\text{slip}} - R_r \mathbf{M}_{34} \\
-R_r \mathbf{M}_{41} & -R_r \mathbf{M}_{42} & -\omega_{\text{slip}} - R_r \mathbf{M}_{43} & -R_r \mathbf{M}_{44}
\end{bmatrix} \begin{bmatrix} \psi_{ds} \\ \psi_{qs} \\ \psi_{dr} \\ \psi_{qr} \end{bmatrix} = \begin{bmatrix} -v_{ds} \\ -v_{qs} \\ -v_{dr} \\ -v_{qr} \end{bmatrix}$$

Au point de fonctionnement Sonde 0 ($\Omega_{g0} = 122.909577\text{ rad/s}$, $v_{dr0} = 21.273913\text{ V}$, $v_{qr0} = 1.519723\text{ V}$, $v_{ds} = 563.3826\text{ V}$, $v_{qs} = 0$) :
$$T_{\text{em}0} = -41\,875.73\text{ N}\cdot\text{m}, \quad Q_{s0} = 1\,681\,631.42\text{ var}$$

**Jacobien calculé par différences finies ($\epsilon = 10^{-5}\text{ V}$) :**
$$\mathbf{J} = \begin{bmatrix} \frac{\partial T_{\text{em}}}{\partial v_{dr}} & \frac{\partial T_{\text{em}}}{\partial v_{qr}} \\ \frac{\partial Q_s}{\partial v_{dr}} & \frac{\partial Q_s}{\partial v_{qr}} \end{bmatrix} = \begin{bmatrix} -4\,387.9396\text{ N}\cdot\text{m/V} & -944.3982\text{ N}\cdot\text{m/V} \\ -112\,693.0252\text{ var/V} & +540\,906.5749\text{ var/V} \end{bmatrix}$$
Déterminant : $\det(\mathbf{J}) = -2.479383 \times 10^9\text{ N}\cdot\text{m}\cdot\text{var/V}^2 \ne 0$.

**Matrice inverse $\mathbf{J}^{-1}$ :**
$$\mathbf{J}^{-1} = \begin{bmatrix} -2.181169 \times 10^{-4}\text{ V/(N}\cdot\text{m)} & -3.808223 \times 10^{-7}\text{ V/var} \\ -4.544271 \times 10^{-5}\text{ V/(N}\cdot\text{m)} & +1.769407 \times 10^{-6}\text{ V/var} \end{bmatrix}$$

**Sous contrainte de puissance réactive statorique constante ($dQ_s = 0$) :**
$$K_{v,dr} = \mathbf{J}^{-1}_{11} = \mathbf{-2.181169 \times 10^{-4}\text{ V/(N}\cdot\text{m)}}$$
$$K_{v,qr} = \mathbf{J}^{-1}_{21} = \mathbf{-4.544271 \times 10^{-5}\text{ V/(N}\cdot\text{m)}}$$

**Pourquoi les inverses scalaires directs $1/(\partial T/\partial v)$ ne s'appliquent pas :**
- L'inverse direct donnerait $1 / (\partial T_{\text{em}}/\partial v_{dr}) = -2.27897 \times 10^{-4}\text{ V/(N}\cdot\text{m)}$ (écart de $4.48\%$).
- Pour l'axe q, $1 / (\partial T_{\text{em}}/\partial v_{qr}) = -1.05888 \times 10^{-3}\text{ V/(N}\cdot\text{m)}$ (écart de $2\,230\%$).
- **Explication mathématique :** La machine est un système MIMO $2\times 2$ fortement couplé. Toute variation de $v_{dr}$ modifie à la fois le couple et la puissance réactive. Pour imposer une consigne de couple pur sans perturber $Q_s$, il est obligatoire d'actionner simultanément $v_{dr}$ et $v_{qr}$ selon la première colonne de $\mathbf{J}^{-1}$.

**Vérification de la métrique "Suivi instantané supérieur à 99.98 %" :**
En régime permanent, le test de poursuite statique avec ces coefficients donne :
- À $T_{\text{target}} = -41\,875.87\text{ N}\cdot\text{m}$ : $T_{\text{actual}} = -41\,875.73\text{ N}\cdot\text{m}$, erreur relative $= 0.0003\% \implies \text{Précision} = 99.9997\%$.
- À $T_{\text{target}} = -36\,018.45\text{ N}\cdot\text{m}$ : $T_{\text{actual}} = -36\,026.58\text{ N}\cdot\text{m}$, erreur relative $= 0.0226\% \implies \text{Précision} = 99.9774\%$.
- **Anomalie de qualification :** Cette métrique de $99.98\%$ est une **précision statique de linéarisation**, et non un suivi dynamique instantané. Pendant un échelon rapide, les 4 intégrateurs de flux introduisent un temps de réponse électromagnétique ($\tau \approx 25\text{ ms}$) qui décale transitoirement le couple réel par rapport à la consigne.

---

### 3.3 Régulateur PI, Anti-Windup et Stabilité

1. **Loi de commande et signe :**
   $$\text{speed\_error} = \Omega_g - \Omega_{\text{ref}}$$
   $$u_p = -K_p \cdot \text{speed\_error}, \quad u_i = -K_i \cdot x_{\text{int}}$$
   $$T_{\text{em,raw}} = T_{\text{base}} + u_p + u_i$$
   Quand $\Omega_g > \Omega_{\text{ref}}$, $\text{speed\_error} > 0 \implies u_p < 0 \implies T_{\text{em,raw}}$ devient plus négatif (plus de freinage). Le signe assure une rétroaction négative stable.
2. **Unités physiques :**
   - $J_{\text{eq}} = 546.4368\text{ kg}\cdot\text{m}^2 = \text{N}\cdot\text{m}/(\text{rad/s}^2)$
   - $\text{speed\_error} \in [\text{rad/s}]$
   - $x_{\text{int}} = \int (\Omega_g - \Omega_{\text{ref}}) dt \in [\text{rad}]$
   - $K_p = 5\,027.218162\text{ N}\cdot\text{m}/(\text{rad/s})$
   - $K_i = 14\,274.817003\text{ N}\cdot\text{m}/\text{rad}$
   Les unités sont dimensionnellement homogènes et exactes.
3. **Anti-windup et bornes $[-50, +50]\text{ rad}$ :**
   - L'algorithme de clamping conditionnel gèle l'intégration ($\dot{x}_{\text{int}} = 0$) dès que $T_{\text{em,raw}} \le T_{\text{min}}$ (avec $e > 0$) ou $T_{\text{em,raw}} \ge T_{\text{max}}$ (avec $e < 0$).
   - Dans les 3 scénarios simulés, $T_{\text{em}}$ est resté compris entre $-42\,800$ et $-36\,000\text{ N}\cdot\text{m}$.
   - **Conséquence :** Les bornes $[-47\,402.9, 0.0]\text{ N}\cdot\text{m}$ n'ont été atteintes à aucun instant. L'état d'intégration $x_{\text{int}}$ est resté borné à $[-0.387, 0.000]\text{ rad}$. Le mécanisme d'anti-windup est formellement codé mais **n'a pas été sollicité par les scénarios testés**.
4. **Saut initial à $t=0$ :**
   $e(0) = 0$, $x_{\text{int}}(0) = 0 \implies \Delta T_{\text{jump}}(0) = 3.05 \times 10^{-5}\text{ N}\cdot\text{m}$. La continuité est confirmée.

---

### 3.4 Bilan Énergétique : Stationnaire vs Dynamique

L'équation bilan dynamique rigoureuse reliant mécanique, inertie, pertes et conversion s'écrit :
$$P_{\text{mech}} = P_{\text{accel,mech}} + P_{\text{export}} + P_{\text{cu}} + \frac{d W_{\text{mag}}}{dt}$$
avec :
- $P_{\text{mech}} = T_{\text{drive}} \cdot \Omega_g$
- $P_{\text{accel,mech}} = J_{\text{eq}} \Omega_g \dot{\Omega}_g = (T_{\text{drive}} + T_{\text{em}}) \Omega_g$
- $P_{\text{em}} = -T_{\text{em}} \cdot \Omega_g = P_{\text{export}} + P_{\text{cu}} + \frac{d W_{\text{mag}}}{dt}$
- $P_{\text{cu}} = 1.5 [R_s (i_{ds}^2 + i_{qs}^2) + R_r (i_{dr}^2 + i_{qr}^2)]$
- $\frac{d W_{\text{mag}}}{dt} = 1.5 [i_{ds}\dot{\psi}_{ds} + i_{qs}\dot{\psi}_{qs} + i_{dr}\dot{\psi}_{dr} + i_{qr}\dot{\psi}_{qr}]$

**Résultats du calcul sur les séries temporelles :**

| Grandeur | Régime Stationnaire (Nominal $t=5\text{ s}$) | Régime Transitoire (Démarrage sous-nominal $t=0$) |
| :--- | :---: | :---: |
| $P_{\text{mech}}$ | $5\,146\,945.995\text{ W}$ | $4\,427\,012.60\text{ W}$ |
| $P_{\text{export}}$ | $4\,999\,999.912\text{ W}$ | $5\,000\,000.45\text{ W}$ |
| $P_{\text{cu}}$ | $146\,946.098\text{ W}$ | $146\,945.95\text{ W}$ |
| $P_{\text{accel,mech}}$ | $-0.015\text{ W}$ | **$-719\,933.80\text{ W}$** |
| $\frac{d W_{\text{mag}}}{dt}$ | $0.000\text{ W}$ | $0.000\text{ W}$ |
| **Résidu stationnaire $P_{\text{mech}} - (P_{\text{exp}} + P_{\text{cu}})$** | **$-0.015\text{ W}$** | **$-719\,933.80\text{ W}$** |
| **Résidu dynamique complet** | **$0.000\text{ W}$** | **$0.000\text{ W}$** ($< 10^{-6}\text{ W}$) |

**Diagnostic :**
L'affirmation du rapport annonçant un résidu de `0.34 W` n'est valable **qu'à l'état stationnaire établi**. Pendant les transitoires, la variation de l'énergie cinétique du rotor échange jusqu'à **$720\text{ kW}$**, expliquant mathématiquement pourquoi $P_{\text{export}} + P_{\text{cu}}$ dépasse $P_{\text{mech}}$ lorsque la turbine décélère.

---

## 4. Tableau Synthétique « Affirmation / Preuve / Résultat / Anomalie »

| # | Affirmation du Rapport 55B.1 | Preuve inspectée | Résultat vérifié | Anomalie / Écart détecté |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Puissance exportée nominale stabilisée à $5.001123\text{ MW}$. | `phase55b_simulink_timeseries_nominal.csv` vs `variable.csv`. | Scénario nominal : $4\,999\,999.91\text{ W}$ ($5.000000\text{ MW}$). Scénario variable à $t=5\text{ s}$ : $5\,001\,123.30\text{ W}$. | **Mineur :** La valeur $5.001123\text{ MW}$ est un état transitoire du scénario 1, non la valeur établie du scénario 3 ($5.000000\text{ MW}$). |
| **2** | Limiteur de puissance plafonnant à 5 MW. | Code `TorqueLimiter` et `P_export` transitoire. | $P_{\text{mech}} \le 5.147\text{ MW}$ respecté. $P_{\text{export}}$ atteint $5.145\text{ MW}$ ($+2.90\%$) pendant $2.88\text{ s}$. | **Majeur :** Le limiteur est uniquement mécanique sur l'arbre. Aucun écrêteur électrique n'empêche un dépassement de 5 MW pendant les rafales. |
| **3** | Découplage $K_{v,dr} = -2.181169 \times 10^{-4}$ et $K_{v,qr} = -4.544270 \times 10^{-5}\text{ V/(N}\cdot\text{m)}$. | Inversion de la matrice Jacobienne $2\times 2$ sous $dQ_s = 0$. | Coefficients exacts à $10^{-6}$ près. | **Conforme.** Inversion multivariable démontrée. |
| **4** | "Suivi instantané du couple supérieur à 99.98 %". | Recalcul statique vs séries temporelles dynamiques. | Erreur statique de linéarisation : $0.0003\%$ à $0.0226\%$. Dynamique : retard électromagnétique présent. | **Mineur :** Qualification abusive : il s'agit d'une précision statique de découplage, non d'un suivi dynamique instantané. |
| **5** | Gains PI analytiques $K_p = 5027.22$, $K_i = 14274.82$. | Placement de pôles $\zeta = 0.90, \omega_n = 5.1111$, $J_{\text{eq}} = 546.437$. | $2\zeta\omega_n J_{\text{eq}} = 5027.218$, $\omega_n^2 J_{\text{eq}} = 14274.817$. | **Conforme.** Formules et unités rigoureusement exactes. |
| **6** | Saut de couple nul à $t=0$. | Ligne 0 des 3 fichiers CSV. | $\Delta T_{\text{jump}} = 3.05 \times 10^{-5}\text{ N}\cdot\text{m}$. | **Conforme.** Continuité parfaite. |
| **7** | Réduction du statisme de $95.47\%$ à $10.6\text{ m/s}$. | Comparaison Phase 55A ($-0.2961\text{ rad/s}$) vs Phase 55B ($-0.0134\text{ rad/s}$). | Réduction effective de $95.47\%$ à $t=5\text{ s}$, tendant vers $100\%$. | **Conforme.** Le statisme est éliminé par l'intégrateur. |
| **8** | Anti-windup clamping fonctionnel. | Lignes d'état `int_state` et `Tem`. | $T_{\text{em}}$ est resté entre $-42.8$ et $-36.0\text{ kNm}$ (saturation non atteinte). | **Observation :** L'anti-windup est programmé mais non éprouvé en saturation par les 3 scénarios. |
| **9** | Bilan énergétique résiduel de $0.34\text{ W}$. | Bilan instantané complet sur 5001 pas. | Résidu stationnaire : $-0.015\text{ W}$. Résidu transitoire instantané : jusqu'à $-720\text{ kW}$ (inertie). | **Mineur :** Le bilan $P_{\text{mech}} \approx P_{\text{exp}} + P_{\text{cu}}$ n'est vrai qu'en régime stationnaire. |
| **10** | Reproductibilité du modèle et conformité SHA-256. | Calcul des empreintes SHA-256 sur les fichiers du répertoire. | 3 fichiers présentent une divergence de hash dans `phase55b_SHA256SUMS.txt`. | **Majeur :** `build_nrel5mw_dfig_pi_integrated.m` sur disque ne contient pas `Kv_dr`/`Kv_qr`. Une recompilation écraserait le modèle fonctionnel. |

---

## 5. Classification des Anomalies par Gravité

### 5.1 Anomalies Majeures (Bloquantes pour la Phase 55B.2)

1. **Désynchronisation entre le script constructeur et le modèle `.slx` (Reproductibilité compromise) :**
   - **Constat :** Sur le disque, le fichier [`build_nrel5mw_dfig_pi_integrated.m`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/build_nrel5mw_dfig_pi_integrated.m) contient l'ancienne loi affine empirique (`vdr = vdr_nom + 0.00010 * delta_T;`), alors que le modèle binaire [`nrel5mw_dfig_pi_integrated.slx`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/nrel5mw_dfig_pi_integrated.slx) contient bien la loi découplée avec `Kv_dr` et `Kv_qr`.
   - **Impact :** Si un utilisateur ou un script d'extension réexécute `build_nrel5mw_dfig_pi_integrated()`, le modèle `.slx` sera réécrit sans les gains découplés et la simulation deviendra instable. De plus, 3 fichiers (`build_nrel5mw_dfig_pi_integrated.m`, `nrel5mw_dfig_config.m`, `run_phase55b_simulation.m`) présentent une non-concordance SHA-256 avec `phase55b_SHA256SUMS.txt`.
   - **Action corrective exigée :** Mettre à jour `build_nrel5mw_dfig_pi_integrated.m` et `nrel5mw_dfig_config.m` pour refléter exactement le modèle compilé et régénérer un manifeste SHA-256 rigoureusement vérifié.

2. **Absence d'écrêteur électrique de puissance en transitoire :**
   - **Constat :** Le limiteur ne sature que le couple mécanique ($P_{\text{mech}} \le 5.147\text{ MW}$). Lors d'un échelon de vent de $10.6$ à $11.5\text{ m/s}$, la puissance électrique exportée atteint $5.145\text{ MW}$ pendant $2.88\text{ s}$ avant de redescendre à $5.000\text{ MW}$.
   - **Impact :** Le modèle ne garantit pas contractuellement une injection réseau bornée à 5.0 MW crête en dynamique.
   - **Action corrective exigée :** Documenter explicitement dans le cahier des charges que le seuil de 5.0 MW est une puissance nominale électrique stationnaire, et qu'en Phase 55B.2 la régulation de pitch devra intervenir activement pour limiter ces excursions transitoires.

---

### 5.2 Anomalies Mineures

1. **Confusion entre état transitoire et état stationnaire pour $P_{\text{export}}$ :**
   - La valeur annoncée de $5.001123\text{ MW}$ correspond à la fin de l'échelon du scénario 1, et non au régime établi permanent (qui est de $4\,999\,999.91\text{ W}$).
2. **Formulation abusive sur le "suivi instantané supérieur à 99.98 %" :**
   - Cette métrique mesure l'erreur statique de la linéarisation autour de la Sonde 0, et non la poursuite dynamique haute fréquence en présence des flux différentiels.
3. **Omission des termes inertiels dans l'énoncé du bilan d'énergie :**
   - Le résidu de $0.34\text{ W}$ n'est vérifié qu'à $\dot{\Omega}_g = 0$. Durant les variations de vitesse, la puissance cinétique $J_{\text{eq}} \Omega_g \dot{\Omega}_g$ transfère jusqu'à $720\text{ kW}$.

---

### 5.3 Observations

1. **Test anti-windup non sollicité :**
   - L'algorithme de clamping de l'intégrateur est correctement écrit, mais aucun des 3 scénarios n'a poussé le couple jusqu'aux butées ($-47\,402.9\text{ N}\cdot\text{m}$ ou $0\text{ N}\cdot\text{m}$). Il conviendra d'ajouter un scénario de grand échelon (ex. rafale à 15 m/s ou creux de tension) en Phase 55B.2 pour éprouver le déclenchement effectif du clamping.

---

## 6. Limites Restant Non Démontrées

1. **Actionneur de pas de pale (Pitch) :** Actuellement absent (angle calé à $0.0^\circ$). Les puissances au-delà de $11.4\text{ m/s}$ ne sont régulées que par la saturation mécanique de couple, ce qui entraîne une survitesse potentielle sous vent extrême.
2. **Convertisseur côté réseau (GSC) et bus continu :** Non modélisés (hypothèse exploratoire standard Simulink standard).
3. **Poursuite en défaillance réseau :** Le modèle n'a pas été testé sous creux de tension (LVRT).

---

## 7. Décision de l'Audit

Les performances physiques du modèle compilé `nrel5mw_dfig_pi_integrated.slx` (suppression du statisme, continuité à $t=0$, amortissement $\zeta=0.90$, équilibre énergétique) sont remarquables et confirmées par les séries temporelles brutes.

Cependant, **l'incohérence entre les fichiers sources `.m` présents sur le disque et le modèle binaire `.slx`** empêche la reproductibilité de la chaîne de compilation et invalide le manifeste SHA-256.

Par conséquent, avant d'engager la Phase 55B.2 (pitch), la décision formelle est :

> [!WARNING]
> ### Décision : **`CORRECTION NÉCESSAIRE`**
>
> **Actions préalables requises avant la Phase 55B.2 :**
> 1. Harmoniser le fichier [`build_nrel5mw_dfig_pi_integrated.m`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/build_nrel5mw_dfig_pi_integrated.m) et [`nrel5mw_dfig_config.m`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/nrel5mw_dfig_config.m) pour y intégrer les coefficients de découplage effectifs (`Kv_dr`, `Kv_qr`) utilisés par le modèle `.slx`.
> 2. Mettre à jour [`phase55b_SHA256SUMS.txt`](file:///C:/Users/hakuna/Documents/Codex/wind%20alaoui/simulation/phase55_simulink_integrated_model/phase55b_pi_controller/phase55b_SHA256SUMS.txt) pour rétablir une intégrité à 100% des empreintes.
> 3. Corriger les imprécisions rédactionnelles dans le rapport (distinction entre plafond mécanique et électrique, bilan d'énergie dynamique).
