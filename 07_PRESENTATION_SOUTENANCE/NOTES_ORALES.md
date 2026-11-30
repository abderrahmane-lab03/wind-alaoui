# Notes Orales de Soutenance — NREL 5 MW + DFIG (20 min 00 s)

**Support principal livré :** [`PRESENTATION_NREL5MW_DFIG.pptx`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/PRESENTATION_NREL5MW_DFIG.pptx) (24 diapositives éditables) & [`PRESENTATION_NREL5MW_DFIG.pdf`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/PRESENTATION_NREL5MW_DFIG.pdf) (16 pages) · **Maquette Figma Slides préservée :** [IBzaRYYgpehyPSsF7R3VdN](https://www.figma.com/slides/IBzaRYYgpehyPSsF7R3VdN)
**Structure chronométrée :** 16 diapositives principales = **1200 secondes (20 min 00 s)** + 8 annexes (`A1` à `A8` dans `ANNEXES_TECHNIQUES.pdf` et diapositives 17–24 du PPTX).

| Partie | Diapositives | Temps cumulé | Durée |
| :--- | :--- | :--- | :--- |
| **I · Introduction & Architecture** | 01 – 04 | 00:00 → 04:30 | 4 min 30 s |
| **II · Modélisation Physique** | 05 – 08 | 04:30 → 09:45 | 5 min 15 s |
| **III · Commande & Simulink** | 09 – 11 | 09:45 → 13:45 | 4 min 00 s |
| **IV · Résultats, Audit & Bilan** | 12 – 16 | 13:45 → 20:00 | 6 min 15 s |

---

## Partie I · Introduction & Architecture (4 min 30 s)

### Diapositive 01 · Page de titre (0 min 45 s · Cumul 00:45)
- **Objectif :** Poser immédiatement le cadre scientifique d'une modélisation sans boîte noire de l'éolienne NREL 5 MW associée à une machine asynchrone à double alimentation (DFIG) équivalente.
- **Discours clé :**
  - Bonjour à tous. Ce projet porte sur la modélisation électromécanique complète et la commande d'une éolienne offshore de référence NREL 5 MW couplée à une génératrice DFIG sous MATLAB/Simulink (`ode4`, pas fixe 1 ms).
  - Dès l'introduction, j'annonce une exigence méthodologique centrale de ce mémoire : la séparation stricte entre les grandeurs officielles NREL et les paramètres électriques équivalents retenus pour le dimensionnement de la DFIG, ainsi qu'un audit transparent du périmètre réel de nos simulations.
- **Transition :** Pourquoi la régulation d'une turbine de 5 MW entre 3 et 25 m/s impose-t-elle deux stratégies de commande distinctes ?

### Diapositive 02 · Contexte offshore et régimes multi-zones (1 min 00 s · Cumul 01:45)
- **Objectif :** Justifier la courbe puissance-vitesse vent et la transition Zone 2 / Zone 3 autour de $v_{\text{nom}} = 11{,}4\text{ m/s}$ (et régime nominal DFIG à $11{,}5\text{ m/s}$).
- **Discours clé :**
  - En Zone 2 ($3$ à $11{,}4\text{ m/s}$), le calage $\theta$ reste nul et la génératrice régule la vitesse rapide autour de $\Omega_{\text{ref}} = 122{,}91\text{ rad/s}$ pour maximiser le coefficient $C_p(\lambda, 0)$.
  - En Zone 3 ($v \ge 11{,}4\text{ m/s}$), l'actionneur de calage ($\pm 8^\circ/\text{s}$) prend le relais pour maintenir $5{,}00\text{ MW}$ exportés au réseau et contenir la survitesse rotorique.
- **Transition :** Voyons précisément d'où provient chaque grandeur physique implémentée dans nos scripts.

### Diapositive 03 · Référence NREL 5 MW et traçabilité des paramètres (1 min 15 s · Cumul 03:00)
- **Objectif :** Établir la séparation nette entre spécifications NREL (Jonkman et al., 2009) et modèle équivalent DFIG.
- **Discours clé :**
  - La géométrie ($R = 63\text{ m}$, $N = 97{:}1$) et les inerties ($J_{\text{rotor}} = 38\,759\,228\text{ kg}\cdot\text{m}^2$, $J_{\text{gen}} = 534{,}116\text{ kg}\cdot\text{m}^2$) sont issues directement de NREL.
  - À l'inverse, les résistances et inductances de la DFIG ($690\text{ V} / 60\text{ Hz}$, $p = 3$, vitesse de synchronisme $1200\text{ tr/min}$) proviennent du modèle équivalent de dimensionnement retenu dans le projet : aucune fiche officielle NREL n'impose ces valeurs d'enroulements.
  - Soulignons aussi l'existence de trois niveaux de puissance : $5{,}000\text{ MW}$ nets réseau, $5{,}147\text{ MW}$ nominaux mécaniques (Variante B) et un plafond protecteur transitoire de $6{,}434\text{ MW}$ ($+25\%$) en T1–T8.
- **Transition :** Comment ces sous-systèmes s'articulent-ils dans la boucle complète de simulation ?

### Diapositive 04 · Schéma 1 · Architecture globale de conversion (1 min 30 s · Cumul 04:30)
- **Objectif :** Décrire le flux physique direct et les boucles de rétroaction sans boucle algébrique.
- **Discours clé :**
  - De gauche à droite : profil de vent $v(t)$, aérodynamique via tables 2D $C_p(\lambda, \theta)$, arbre rigide 1-masse ramené à l'arbre rapide (HSS) via $N = 97$, modèle DFIG à 4 états de flux $dq$, convertisseurs moyennés RSC+GSC sans bus DC dynamique résolu, et bilan réseau $P_{\text{export}} = -(P_s + P_r)$.
  - Toutes les dérivées sont cassées par des intégrateurs continus explicites, sans aucun bloc boîte noire Simscape.
  - Deux boucles opèrent en parallèle : la coordination de couple DFIG en Zone 2 et le calage pitch en Zone 3 (complété par $v(t+\tau)$ uniquement en T8).
- **Transition :** Entrons maintenant dans les équations physiques de chaque maillon en commençant par l'aérodynamique.

---

## Partie II · Modélisation Physique (5 min 15 s)

### Diapositive 05 · Modélisation aérodynamique : $C_p(\lambda, \theta)$ (1 min 15 s · Cumul 05:45)
- **Objectif :** Comparer les deux tables $C_p$ utilisées entre la Phase 5.5/5.5b et les campagnes T1–T8.
- **Discours clé :**
  - Deux tables coexistent dans le dépôt : `WT_Perf_corrected` (Zone 2, $\theta \in [-5^\circ, +5^\circ]$, $C_{p,\max} = 0{,}4868$ à $\lambda = 7{,}69$) et `ROSCO_extended` pour T1–T8 ($\theta \in [-5^\circ, +30^\circ]$, $C_{p,\max} = 0{,}4659$ à $\lambda = 7{,}50$).
  - Ce point est crucial lors de l'audit : on ne peut comparer directement la dynamique Zone 3 entre des modèles utilisant deux surfaces aérodynamiques distinctes.
- **Transition :** Cette puissance captée entraîne le rotor, dont l'inertie équivalente a nécessité une correction majeure.

### Diapositive 06 · Modèle mécanique 1-masse et correction d'inertie $J_{\text{eq}}$ (1 min 30 s · Cumul 07:15)
- **Objectif :** Expliquer pourquoi la Phase 5.5b2-R corrige l'inertie HSS d'un facteur $\sim 8{,}5$.
- **Discours clé :**
  - En Phase 5.5, 5.5b et 5.5b2 pré-R, seule l'inertie du moyeu ($115\,926\text{ kg}\cdot\text{m}^2$) était réfléchie par $N^2$, donnant $J_{\text{eq}} = 546{,}44\text{ kg}\cdot\text{m}^2$ : un rotor artificiellement léger qui saturait immédiatement l'actionneur de pitch à $\pm 8^\circ/\text{s}$ sur S4 avec $+17{,}79\%$ de survitesse.
  - La Phase 5.5b2-R rétablit l'inertie complète du rotor ($38\,759\,228\text{ kg}\cdot\text{m}^2$), portant $J_{\text{eq}}$ à $4\,653{,}494\text{ kg}\cdot\text{m}^2$ ($H = 7{,}03\text{ s}$, constante mécanique $\tau_{\text{méc}} = 13{,}66\text{ s}$). Le pic chute alors à $+11{,}52\%$ sans saturation de vitesse de pitch ($\pm 2{,}25^\circ/\text{s}$).
- **Transition :** Voyons comment cette vitesse mécanique se couple aux équations électriques $dq$ de la DFIG.

### Diapositive 07 · Modélisation DFIG dans le repère $d$-$q$ (1 min 30 s · Cumul 08:45)
- **Objectif :** Présenter le système différentiel à 4 flux et assumer la réconciliation SVO vs SFOC.
- **Discours clé :**
  - Le modèle Simulink résout 4 intégrateurs de flux ($\psi_{ds}, \psi_{qs}, \psi_{dr}, \psi_{qr}$) dans un repère synchrone orienté sur la tension statorique **SVO** ($v_{ds} = 563{,}38\text{ V}$, $v_{qs} = 0$), et non selon la simplification académique SFOC ($\psi_{qs} = 0$) écrite par endroits dans le mémoire.
  - L'audit montre que les équations complètes du couple $T_{\text{em}} = 1{,}5\,p(\psi_{ds} i_{qs} - \psi_{qs} i_{ds})$ et les dynamiques de la Phase 5.5b sont cohérentes car aucun terme croisé n'est omis dans le solveur.
- **Transition :** Comment se vérifie le bilan complet de puissance entre arbre mécanique et réseau 60 Hz ?

### Diapositive 08 · Couplage électromécanique et fermeture des puissances (1 min 15 s · Cumul 09:45)
- **Objectif :** Vérifier la conservation algébrique exacte à l'équilibre nominal ($t = 0$ et $t = 5\text{ s}$).
- **Discours clé :**
  - En régime hyposynchrone ($1173{,}7\text{ tr/min}$ contre $1200\text{ tr/min}$, glissement $s = +2{,}192\%$), le couple électromagnétique est négatif en convention génératrice ($T_{\text{em}} = -41\,875{,}87\text{ N}\cdot\text{m}$).
  - La puissance d'entrefer rotorique $P_{\text{ag},r} = -s\Omega_s T_{\text{em}} = +115\,331{,}22\text{ W}$ est **positive** : en hyposynchrone, le rotor absorbe $202{,}49\text{ kW}$ via les convertisseurs ($+115{,}3\text{ kW}$ transmis à l'entrefer et pertes cuivre) tandis que le stator fournit $-5\,202{,}49\text{ kW}$ au réseau.
  - Résultat net : $P_{\text{export}} = 5{,}000000\text{ MW}$ avec un résidu numérique de fermeture de $1{,}66 \times 10^{-7}\text{ W}$.
- **Transition :** Passons à la synthèse des régulateurs et à l'architecture logicielle Simulink.

---

## Partie III · Commande & Simulink (4 min 00 s)

### Diapositive 09 · Schéma 6 · Commandes PI Zone 2 et Pitch Zone 3 (1 min 30 s · Cumul 11:15)
- **Objectif :** Détailler la loi PI avec anti-windup, l'interpolation Hermite $C^1$ et les contrôleurs T7 vs T8.
- **Discours clé :**
  - En haut : la boucle de couple maintient $\Omega_{\text{ref}} = 122{,}91\text{ rad/s}$ via $K_p = 5\,027{,}22$ et $K_i = 14\,274{,}82$ (notons en transparence que ces gains issus de Phase 5.5b1 à $J_{\text{eq}} = 546{,}4$ ont été conservés tels quels après passage à $4\,653{,}5\text{ kg}\cdot\text{m}^2$), suivis d'un raccordement lisse Hermite $C^1$ entre $\theta = 0{,}2^\circ$ et $1{,}2^\circ$.
  - En bas : en T7, le PID gain-scheduled ($K_{p0} = 2{,}95$, $K_{i0} = 0{,}55$, $K_{d0} = 1{,}1738$) travaille sur une mesure filtrée à $f_c = 0{,}40\text{ Hz}$. En T8 exploratoire, une voie feedforward $\theta_{\text{ff}}(v(t+\tau))$ s'ajoute avant l'actionneur.
- **Transition :** Voyons comment tout ce modèle est assemblé et exécuté de manière reproductible sous Simulink.

### Diapositive 10 · Schéma 7 · Architecture logicielle et audit des exports (1 min 15 s · Cumul 12:30)
- **Objectif :** Prouver la traçabilité du build programmatique et exposer les limites d'export détectées.
- **Discours clé :**
  - Tous les modèles `.slx` sont construits par script `.m` en 6 sous-systèmes explicites, résolus par `ode4` à pas fixe $\Delta t = 1\text{ ms}$ (convergence vérifiée sous S3 à $0{,}5\text{ ms}$ et $0{,}2\text{ ms}$ avec un écart inférieur à $5 \times 10^{-6}\text{ rad/s}$).
  - Notre audit XML des 16 `.slx` révèle toutefois une asymétrie importante : bien que 26 blocs `ToWorkspace` soient câblés dans T7 et T8, aucun `.mat` n'a été archivé sur disque et les CSV de T7/T8 n'ont sauvegardé que 6 à 14 grandeurs aéro-mécaniques.
- **Transition :** Examinons la campagne de scénarios et l'évolution quantitative de T0 jusqu'à T8.

### Diapositive 11 · Scénarios S1–S5 et progression du réglage T0 → T8 (1 min 15 s · Cumul 13:45)
- **Objectif :** Expliquer le cheminement d'ingénierie sur la rampe S4 et documenter l'anomalie de libellé S1/S2.
- **Discours clé :**
  - Le scénario dimensionnant S4 est une rampe $11{,}4 \to 15{,}0\text{ m/s}$ (soit $+3{,}6\text{ m/s}$ à $1\text{ m/s}^2$ depuis $t = 3\text{ s}$).
  - La survitesse décroît de $+17{,}79\%$ (55b2 pré-R) à $+11{,}52\%$ après correction d'inertie, puis à $+6{,}77\%$ en T5 par réglage PI et $f_c = 0{,}40\text{ Hz}$, et enfin à $+6{,}284\%$ en T7 grâce au terme dérivé filtré. T8 abaisse ce pic jusqu'à $+0{,}113\%$.
  - À noter en audit documentaire : le CSV synthétique `t9_results_table.csv` attribue à tort les libellés `11.4 m/s` / `11.4->13.0` aux cas S1/S2 alors que le script d'exécution simule `10.6 m/s` constant et `11.4->12.0 m/s`.
- **Transition :** Analysons maintenant les séries temporelles complètes Zone 2 puis Zone 3.

---

## Partie IV · Résultats, Audit & Bilan (6 min 15 s)

### Diapositive 12 · Résultats aéro-mécaniques : Zone 2 (PI) et Zone 3 (T7) (1 min 15 s · Cumul 15:00)
- **Objectif :** Valider la suppression du statisme en Zone 2 et le comportement global de T7 sur S4.
- **Discours clé :**
  - À gauche, le passage au régulateur PI (Phase 5.5b) supprime le statisme de vitesse et converge proprement vers $5{,}00\text{ MW}$ lors d'un échelon $10{,}6 \to 11{,}5\text{ m/s}$.
  - À droite sur S4, T7 réduit $C_p(\lambda, \theta)$ au-delà de la rafale et stabilise l'export électrique exactement à $5{,}00\text{ MW}$ avec $t_{2\%} = 13{,}11\text{ s}$ ($t_{1\%} = 15{,}15\text{ s}$).
- **Transition :** Zoomons sur T7 pour répondre à la question centrale : pourquoi un régulateur causal conserve-t-il $+6{,}28\%$ de survitesse ?

### Diapositive 13 · Analyse causale T7 S4 et clarification exacte de $E_{\text{clip}}$ (1 min 15 s · Cumul 16:15)
- **Objectif :** Démonter l'attribution erronée à la saturation $\pm 8^\circ/\text{s}$ et clarifier $E_{\text{clip}}$ vs $\Delta E_c$.
- **Discours clé :**
  - **Premier verdict causal :** $|d\theta/dt|_{\max} = 3{,}6179^\circ/\text{s}$, soit seulement $45{,}2\%$ de la butée à $\pm 8^\circ/\text{s}$. La survitesse à $+6{,}284\%$ ($130{,}63\text{ rad/s}$ à $t = 7{,}619\text{ s}$) ne vient donc **pas** d'une saturation cinématique de l'actionneur, mais du déphasage causal du filtre $0{,}40\text{ Hz}$ et du temps d'accumulation de l'erreur PID.
  - **Seconde clarification :** $W_{\text{net}} \approx \Delta E_c = 4{,}1433\text{ MJ}$ (vérifié à $0{,}020\text{ J}$ près) représente l'énergie mécanique stockée en accélération. Les $0{,}8555\text{ MJ}$ d'$E_{\text{clip}}$ sur $2{,}228\text{ s}$ sont uniquement l'intégrale algébrique de l'excès de $P_{\text{aero}}$ (pic $7{,}036\text{ MW}$) au-dessus du plafond $P_{\text{mech}} = 6{,}434\text{ MW}$ — et non de la chaleur dissipée.
- **Transition :** Évaluons maintenant ce qu'apporte l'anticipation exploratoire T8 face à ce retard causal.

### Diapositive 14 · Contrôle anticipatif T8 (feedforward idéal) : gains et réserves (1 min 15 s · Cumul 17:30)
- **Objectif :** Présenter la réduction de $-98{,}2\%$ de survitesse sous ses hypothèses strictes et réserves CSV.
- **Discours clé :**
  - Sur les seules colonnes CSV communes à T7 et T8, un horizon $\tau = 0{,}2\text{ s}$ réduit le pic de survitesse de $+6{,}284\%$ à $+0{,}1131\%$ ($123{,}05\text{ rad/s}$), annule $E_{\text{clip}}$ et reste à $6{,}731^\circ/\text{s} < 8^\circ/\text{s}$.
  - Au-delà ($\tau = 1{,}2\text{ s}$), la pale pré-braque dès $t = 1{,}8\text{ s}$ avant le front de vent à $t = 3\text{ s}$, créant un creux de vitesse transitoire inutile.
  - **Réserve indispensable :** T8 repose sur un vent déterministe parfait $v(t+\tau)$ sans bruit LiDAR ni erreur de propagation de Taylor ; de plus, les fichiers `tau00` et `tau12` n'exportent que 6 colonnes (sans $T_{\text{em}}$ ni $P_{\text{export}}$).
- **Transition :** Synthétisons l'ensemble des faits prouvés et des limites non levées dans notre matrice d'audit.

### Diapositive 15 · Schéma 9 · Matrice critique de validation et traçabilité (1 min 15 s · Cumul 18:45)
- **Objectif :** Tracer une ligne franche entre vérification numérique acquise et validation expérimentale absente.
- **Discours clé :**
  - Cinq axes audités : équilibre statique DFIG validé à $10^{-7}\text{ W}$ (avec paramètres équivalents), dynamique S4 simulée mais sans export électrique DFIG pour T7/T8, et parité dynamique Python/Simulink **non validée** à ce stade.
  - Le dossier `cad_3d/` (concept PMSG $54\text{ m}$) est explicitement exclu du modèle aéromécanique NREL $126\text{ m}$.
  - Je distingue donc clairement vérification mathématique du solveur et validation expérimentale (OpenFAST / banc réel), qui sort du périmètre exécuté ici.
- **Transition :** Terminons sur les acquis consolidés et la feuille de route Phase 56.

### Diapositive 16 · Conclusion & perspectives Phase 56 / T10 (1 min 00 s · Cumul 19:45 → 20:00)
- **Objectif :** Clôturer à 20 min 00 s exactes sur trois acquis chiffrés et quatre suites concrètes.
- **Discours clé :**
  - En résumé : (1) un modèle NREL 5 MW + DFIG sans boîte noire, fermé algébriquement à $10^{-7}\text{ W}$ et corrigé en inertie à $4\,653{,}49\text{ kg}\cdot\text{m}^2$ ; (2) un diagnostic causal rigoureux de T7 ($+6{,}28\%$, $3{,}62^\circ/\text{s} < 8^\circ/\text{s}$, $E_{\text{clip}} = 0{,}8555\text{ MJ}$) ; (3) un gain théorique $-98{,}2\%$ démontré sous T8 idéal ($\tau = 0{,}2\text{ s}$).
  - La suite logique en Phase 56 / T10 : archiver les 26 signaux DFIG de T7/T8, modéliser un LiDAR bruité avec critère d'arbitrage $\Delta\tau_{\text{crit}}$, établir la parité croisée Python–Simulink–OpenFAST et passer à un arbre flexible 2-masses avec défauts LVRT.
  - Merci de votre attention. Je suis prêt pour vos questions avec huit annexes techniques prêtes à l'appui.

---

## Annexes Techniques A1 – A8 (Diapositives 17–24 du PPTX & `ANNEXES_TECHNIQUES.pdf`)

*Disponibles en format PDF vectoriel (`ANNEXES_TECHNIQUES.pdf`, 8 pages) et intégrées en diapositives éditables 17–24 dans `PRESENTATION_NREL5MW_DFIG.pptx` pour l'appui direct aux questions du jury (import cloud Figma bloqué par quota MCP Starter).*

- **A1 · Paramètres complets & Nomenclature NREL / DFIG équivalente :** Tableau complet des sources Jonkman (2009) vs modèle équivalent DFIG ($V_{\text{LL}} = 690\text{ V}$, $f = 60\text{ Hz}$, $p = 3$, $R_s, R_r, L_s, L_r, L_m$, $J_{\text{gen}} = 534{,}116\text{ kg}\cdot\text{m}^2$, $J_{\text{rotor}} = 38\,759\,228\text{ kg}\cdot\text{m}^2$, $N = 97$).
- **A2 · Équations $dq$ complètes et réconciliation SVO vs SFOC :** Détail des 4 équations d'état de flux $(\psi_{ds}, \psi_{qs}, \psi_{dr}, \psi_{qr})$, matrice de couplage, loi de tension rotorique par sensibilité Jacobienne et comparaison avec la notation SFOC du mémoire.
- **A3 · Réflexion d'inertie, constante $H = 7{,}03\text{ s}$ et bilan $\Delta E_c$ vs $E_{\text{clip}}$ :** Dérivation de $J_{\text{eq}} = J_{\text{gen}} + J_{\text{rotor}}/N^2 = 4\,653{,}494042\text{ kg}\cdot\text{m}^2$, énergie cinétique stockée $\Delta E_c = 4{,}1433\text{ MJ}$ vs excès aérodynamique $E_{\text{clip}} = 0{,}8555\text{ MJ}$ (écart bilan $0{,}020\text{ J}$).
- **A4 · Topologie détaillée Simulink et bris des boucles algébriques :** Liste des 6 sous-systèmes dans `build_nrel5mw_dfig_pitch_corrected.m`, intégrateurs d'état, rôle du `TorqueLimiter` à $6{,}4337\text{ MW}$ et vérification `audit_convergence_results.json` ($h \in \{1{,}0;\ 0{,}5;\ 0{,}2\}\text{ ms}$, écart $< 5\times 10^{-6}\text{ rad/s}$).
- **A5 · Tableau complet des campagnes T0 à T7 (S1–S5) :** Synthèse complète des gains $(K_{p0}, K_{i0}, K_{d0}, f_c)$ et métriques de dépassement / $E_{\text{clip}}$ sur S1–S5 avec correction documentaire de S1 (`10.6 m/s`) et S2 (`11.4->12.0 m/s`).
- **A6 · Formulation du feedforward exploratoire T8 :** Interpolation $\theta_{\text{ff}}(v(t+\tau))$ sur la courbe d'équilibre ROSCO, balayage complet $\tau \in [0{,}0;\ 2{,}0]\text{ s}$ (`phase55b2_t8_feasibility_results.json`) et sensibilité à l'erreur de datation $\Delta t$.
- **A7 · Inventaire d'audit des fichiers `.slx`, CSV et variables non exportées :** Récapitulatif des 26 variables `ToWorkspace` présentes dans les `.slx` T7/T8 vs colonnes réellement archivées sur disque (14 col. T7, 9 col. `tau02`, 6 col. `tau00/12`, zéro `.mat`).
- **A8 · Parité dynamique Python/Simulink et périmètre CAO `cad_3d/` :** Écarts architecturaux identifiés dans `NREL5MW.py` (tables $C_p$, solveur, gains) justifiant le statut `NON VALIDÉE`, et clarification sur le dossier CAO concept PMSG $54\text{ m}$ hors périmètre NREL $126\text{ m}$.
