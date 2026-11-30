# Premier couplage expérimental turbine–DFIG

## Périmètre et interfaces réutilisées

Le prototype [turbine_dfig_coupling_experimental.py](./turbine_dfig_coupling_experimental.py)
réutilise :

- `NREL5MWBEM.power(V, n_rotor, pitch)` pour le Cp et la puissance
  aérodynamique, sans modifier le solveur BEM.
- `GEARBOX_RATIO=97` et `GEARBOX_EFFICIENCY=1.0` configurés dans
  `coupled_dfig_operating_point.py`.
- `solve_power_operating_point` et `simulate_power_step` de
  `dfig_power_control_experimental.py`, y compris l'équation mécanique, les
  équations électriques dq existantes et la commande P/Q. L'inertie DFIG
  existante reste côté génératrice; l'inertie rotorique configurable lui est
  ajoutée après réflexion par le rapport de boîte.

Les signes suivent le prototype DFIG : couple électromagnétique \(T_e<0\) en
génération, couple mécanique entrant \(T_m>0\). L'équation est donc
`J*domega_g/dt = T_m + T_e - B*omega_g`, équivalente à une soustraction d'un
couple de charge positif `T_load=-T_e`.

Avec \(G=97\), `omega_generator=G*omega_rotor`,
`P_generator_shaft=eta*P_aero`, et
`T_generator_shaft=eta*T_rotor/G`. L'inertie ramenée côté génératrice est
`J_eq=J_generator+J_rotor/G**2`; elle n'est pas ajoutée au `J_generator`
existant plus d'une fois. L'équation simulée est
`J_eq*domega_g/dt=T_generator_shaft+T_e-B*omega_g`, puisque `T_e<0` en
génération. La puissance dissipée par la boîte selon le modèle de rendement
est `(1-eta)*P_aero`; pour `eta=1`, les puissances d'entrée et de sortie sont
égales. L'équilibre initial choisit la consigne P par résolution du couple
électrique, avec Q statorique nul; aucun courant rotorique n'est fixé
arbitrairement.

## Cas étudié et hypothèses

- Vent initial uniforme : 8,0 m/s; BEM déjà utilisé dans les essais statiques.
- Rotor initial : 9,155 rpm, pitch collectif fixé à 0°, TSR 7,54984.
- Marche de vent uniforme de 8,0 à 8,2 m/s à 0,125 s; pitch et consignes
  électriques maintenus constants.
- Simulation : 0,25 s, RK4 `dt=10 us`; couple BEM réévalué toutes les 5 ms et
  maintenu constant entre deux évaluations. Ce maintien est un échantillonnage
  numérique, pas un modèle de commande de turbine.
- Inertie côté génératrice `J_g=2637,47 kg.m²` correspondant à l'hypothèse
  générique `H=2 s` convertie sur la base de 10 MVA et 1176 rpm
  ([rapport DFIG expérimental](./DFIG_POWER_CONTROL_EXPERIMENTAL_REPORT.md)).
  `B_g=0,1 N.m.s/rad` est également une hypothèse non identifiée. Ces valeurs
  ne sont pas des paramètres NREL validés. Le registre des
  [sources DFIG](./docs/DFIG_parameter_sources.md) et les rapports mécaniques
  présents dans le projet ne donnent pas de valeur traçable pour l'inertie du
  rotor turbine. `rotor_inertia_kg_m2` est donc un paramètre configurable,
  côté arbre lent, et vaut par défaut zéro pour conserver exactement le
  comportement antérieur. Une simulation physique avec inertie turbine doit
  fournir une valeur sourcée; aucune valeur de substitution NREL n'est
  introduite.
- L'inertie rotorique est réfléchie par `J_r,ref=J_r/97²`, puis ajoutée une
  seule fois à `J_g`. La somme de l'énergie cinétique côté génératrice et
  côté rotor, `0.5*J_g*omega_g² + 0.5*J_r*omega_r²`, est égale à
  `0.5*J_eq*omega_g²` lorsque `omega_g=97*omega_r`. Aucun amortissement côté
  rotor n'est modélisé.
- Rendement de boîte `eta=1.0`, valeur configurée dans le projet, donc pertes
  de boîte calculées nulles. Cela ne signifie pas que les pertes réelles sont
  nulles.

## Point initial stationnaire

Le BEM converge aux 17 sections dans le point sélectionné. Les puissances et
couples associés sont :

| Grandeur | Résultat |
|---|---:|
| \(C_p\) / TSR | 0,490952665 / 7,549836 |
| Puissance aérodynamique | 1 919 758,715 W |
| Couple aérodynamique rotor | 2 002 440,780 N·m |
| Vitesse rotor / génératrice | 9,155 / 888,035 rpm |
| Puissance arbre génératrice après boîte | 1 919 758,715 W |
| Couple arbre génératrice après boîte | 20 643,719 N·m |
| Consigne d'export électrique active | 1 904 441,044 W |
| Couple électromagnétique | -20 634,420 N·m |
| Couple visqueux initial | 9,299 N·m |
| Glissement / fréquence rotorique signée | +25,997 % / 15,598 Hz |
| Courants rotor dq référés stator | 4905,479 / 3892,043 A |
| Tension rotorique dq (module) | 129,868 V |
| Résidu d'équilibre du couple | \(-5,41e-6\) N·m |
| Résidu électrique flux / énergie | \(5,68e-14\) Wb/s / \(4,66e-10\) W |

Le résidu d'équilibre comprend `T_generator_shaft + T_e - B*omega`.
L'export électrique est inférieur à l'entrée mécanique, conformément aux
pertes cuivre calculées dans le modèle.

Avec l'inertie rotorique par défaut nulle, ce point reste inchangé. L'inertie
rotorique n'affecte pas le bilan de couple stationnaire; elle augmente
uniquement l'inertie dynamique équivalente et l'énergie cinétique rapportée.

## Transitoire couplé et référence découplée

La référence découplée conserve la même vitesse et la même consigne P/Q
initiales, mais maintient le couple d'entrée mécanique initial constant. Le
cas couplé réévalue le couple BEM en fonction du vent et de la vitesse rotorique.

| Temps | Vent | Vitesse génératrice couplée | Couple mécanique couplé | Couple électromagnétique | Export actif |
|---:|---:|---:|---:|---:|---:|
| 0 s | 8,0 m/s | 888,035 rpm | 20 643,719 N·m | -20 634,420 N·m | 1,904441 MW |
| 0,125 s | 8,2 m/s | 888,035 rpm | 22 203,006 N·m | -20 634,420 N·m | 1,904441 MW |
| 0,25 s | 8,2 m/s | 888,740910 rpm | 22 186,769 N·m | -20 617,890 N·m | 1,904447 MW |

À 0,25 s, la vitesse de la référence à couple constant est 888,035 rpm; le
cas couplé est donc plus rapide de 0,705910 rpm. La puissance BEM après la
marche vaut environ 2,0648 MW côté turbine/arbre génératrice. Le couple
aérodynamique transmis augmente à la marche, puis varie légèrement avec le TSR
à mesure que la vitesse évolue.

Sur l'ensemble des échantillons couplés :

- Vitesse génératrice : 888,035000 à 888,740910 rpm.
- Export actif : 1,904441044 à 1,904446713 MW; consigne maintenue par
  l'inversion stationnaire P/Q et le suivi de courant idéal.
- Export réactif statorique : entre -0,094 et +0,106 var pour la consigne
  nulle.
- Résidu mécanique maximal : \(2,28e-13\) N·m.
- Résidu du bilan électrique dynamique maximal : \(8,79e-10\) W.
- Résidu du bilan énergétique électromécanique maximal : \(8,75e-10\) W.
- Résidu maximal initial de couple BEM/DFIG : \(5,42e-6\) N·m.
- Une répétition courte jusqu'à 0,03 s avec `dt=5 us` donne
  888,119702181 rpm, contre 888,119702161 rpm avec `dt=10 us`; l'écart de
  puissance active est inférieur à 0,5 W. Cette vérification de pas courte
  n'est pas une convergence globale du modèle.

Ces petits résidus montrent la cohérence numérique des équations calculées,
pas leur validation expérimentale.

### Vérification de l'inertie rotorique (fixture de test, non physique)

Les tests utilisent délibérément `J_r=97²*1250=11 761 250 kg.m²`, valeur
construite uniquement pour obtenir une réflexion exacte de `1250 kg.m²`.
Ce nombre n'est ni une mesure, ni une estimation, ni une valeur attribuée à
NREL. Avec l'inertie génératrice existante, `J_eq=3887,473543 kg.m²`.

Sur un transitoire de 0,02 s avec la même marche de vent que le test,
la vitesse finale vaut `888,073308262 rpm` avec cette inertie de fixture et
`888,091467874 rpm` avec `J_r=0`. L'accélération maximale en valeur absolue
est respectivement `0,401199` et `0,591408 rad/s²`. Le résidu mécanique
maximal vaut `0 N.m` et le résidu d'énergie électromécanique maximal
`7,38e-10 W`. L'énergie cinétique initiale se décompose en
`11 404 480,790 J` côté génératrice et `5 405 021,416 J` côté rotor, soit
`16 809 502,206 J` au total.

Ces résultats vérifient l'implémentation et l'effet mathématique d'une valeur
de test; ils ne constituent pas une validation physique de l'inertie de la
turbine.

![Courbes de vitesse, couples et puissances comparant le cas couplé et la référence](./turbine_dfig_coupling_experimental.svg)

## Tests

- Avant modification, les tests ciblés existants : **7 réussis**.
- Après modification, tests DFIG et couplage ciblés :
  **11 réussis en 15,73 s**.
- Suite complète, hors sauvegarde historique :
  **121 réussis en 31,31 s**.
- Couverture ajoutée : réflexion d'inertie et somme côté génératrice,
  conservation de puissance pour boîte idéale, pertes et couple transmis
  pour `eta<1`, bilan dynamique avec `J_eq`, comparaison à inertie rotorique
  nulle et vérification de la cinématique échantillonnée des deux arbres.

## Limites et décision

Ce couplage reste un prototype numérique : paramètres électriques génériques
provisoires, inertie génératrice et amortissement génériques, inertie de rotor
inconnue et désactivée par défaut, boîte idéale dans le scénario de référence,
vitesse de turbine déduite par rapport fixe, pas de contrôleur de pas de pale,
pas de turbulence, cisaillement, lacet ou induction dynamique. Le BEM est
stationnaire et axisymétrique; son comportement est ici sondé autour d'un cas
convergent seulement. Le suivi P/Q demeure une inversion instantanée avec une
source moyenne idéale : aucune limite de tension/courant, dynamique de
convertisseur, bus DC ou délai n'est représenté. Les grandeurs électriques ne
valident donc pas la capacité d'une génératrice réelle.

L'essai préliminaire avec `dt=0,1 ms` a entraîné une divergence de
l'intégration électromagnétique explicite et une vitesse invalide; il n'a pas
été contourné par écrêtage. Les résultats rapportés utilisent `dt=10 us`,
stable dans la simulation principale et comparé à `dt=5 us` sur un intervalle
court.

**Décision : In progress — cohérence logicielle vérifiée, paramètre physique
manquant.** La réflexion `J_r/97²`, son addition à l'inertie génératrice
existante, les conventions de couple, les bilans de puissance de boîte et le
bilan dynamique sont couverts par des tests. La valeur de `J_r` côté rotor
reste à fournir depuis une source traçable avant de prétendre simuler
l'inertie de la turbine NREL. Aucune validation physique ou NREL DFIG n'est
revendiquée.

**Fichiers modifiés pour cette étape :**

- `turbine_dfig_coupling_experimental.py`
- `test_turbine_dfig_coupling_experimental.py`
- `TURBINE_DFIG_COUPLING_EXPERIMENTAL_REPORT.md`

**Prochaine étape concrète :** fournir une valeur d'inertie du rotor turbine
avec source primaire, unité et côté d'arbre clairement indiqués; ensuite
exécuter le scénario comparatif avec cette valeur et `J_r=0`.
