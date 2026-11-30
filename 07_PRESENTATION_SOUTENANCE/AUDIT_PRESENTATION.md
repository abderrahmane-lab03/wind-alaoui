# Audit Final de Conformité — Présentation de Soutenance NREL 5 MW + DFIG (Refonte visuelle)

**Dossier de livraison :** [`07_PRESENTATION_SOUTENANCE/`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/)  
**Maquette Figma Slides conservée intacte (16 slides) :** https://www.figma.com/slides/IBzaRYYgpehyPSsF7R3VdN  
**Statut global :** **REFONTE VISUELLE COMPLÈTE LIVRÉE ET VÉRIFIÉE (PPTX ÉDITABLE 24 DIAPOS + PDF VECTORIELS 16p & 8p)**

---

## 1. Note de provenance et méthode de génération

- **Document d'entrée :** le fichier nommé `PRESENTATION_NREL5MW_DFIG(1).pdf` n'était pas présent sur le poste (ni dans le workspace, ni sur le Bureau, ni dans Téléchargements). La refonte visuelle a donc repris intégralement la progression et le contenu scientifique vérifié de la présentation archivée [`PRESENTATION_NREL5MW_DFIG.pdf`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/PRESENTATION_NREL5MW_DFIG.pdf) (16 diapositives + 8 annexes A1–A8) ainsi que les données CSV/JSON/SLX d'origine du projet.
- **Chaîne d'export locale :** ni Microsoft PowerPoint (`POWERPNT.EXE` / COM), ni LibreOffice (`soffice.exe`), ni WPS/OnlyOffice ne sont installés sur la machine Windows hôte. Le fichier [`PRESENTATION_NREL5MW_DFIG.pptx`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/PRESENTATION_NREL5MW_DFIG.pptx) et les PDF vectoriels [`PRESENTATION_NREL5MW_DFIG.pdf`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/PRESENTATION_NREL5MW_DFIG.pdf) / [`ANNEXES_TECHNIQUES.pdf`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/ANNEXES_TECHNIQUES.pdf) sont donc générés simultanément à partir du même graphe de scène déclaratif `SlideSpec` (`1920 × 1080` → `13,333 × 7,5 in` / `960 × 540 pt`) par [`build_all.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/scratch/deck_builder/build_all.py).

---

## 2. Direction artistique appliquée lors du redesign

1. **Fond clair éditorial & système chromatique restreint (4 familles) :** fond blanc (`#FFFFFF`), bleu nuit technique (`#0F2744`), neutres gris/ardoise (`#1F2933`, `#334E68`, `#627D98`, `#CBD5E1`, `#F4F7FA`) et **un unique accent cuivre technique** (`#C2410C`, teinte pâle `#FFF7ED`). Suppression de toutes les couvertures sombres décoratives, badges pilules, icônes superflues et cartes arrondies répétitives.
2. **Typographie authentique & lisibilité mathématique :** polices système Windows `Segoe UI` (Regular/Bold/Italic) et `Consolas` (Regular/Bold) embarquées dans les PDF vectoriels ; tableaux de style *Booktabs* à filets horizontaux fins ; filets d'ancrage verticaux `3–4 px`.
3. **Graphiques scientifiques réels intégrés dès l'ouverture :** génération de **11 figures PNG 300 DPI** strictement alimentées par les CSV/JSON non modifiés dans cette même palette unifiée (`chart0_hero_overview.png` en Dia 01, `chart0b_operating_regimes.png` en Dia 02, plus `chart1` à `chart9`).

---

## 3. Contrôles effectués sur les fichiers finaux réels

| Livrable généré | Format & Structure | Poids vérifié | Vérifications techniques & visuelles réussies |
| :--- | :--- | :--- | :--- |
| [`PRESENTATION_NREL5MW_DFIG.pptx`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/PRESENTATION_NREL5MW_DFIG.pptx) | PowerPoint 16:9 éditable (`24` diapos : 16 principales + 8 annexes A1–A8) | `2 493 871` o | Relu par `python-pptx` : `24` diapos, `11` médias PNG intégrés (`chart0, chart0b, chart1..9`), `28` tableaux natifs éditables, `24/24` notes orales attachées, `0` contenu hors cadre (`OOB = []`). |
| [`PRESENTATION_NREL5MW_DFIG.pdf`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/PRESENTATION_NREL5MW_DFIG.pdf) | PDF vectoriel ReportLab `960×540 pt` (`16` pages) | `2 885 294` o | Relu par `PyMuPDF` : `16` pages exactes, `11` images intégrées `[1,1,0,0,1,1,1,0,0,0,1,2,1,2,0,0]`, `bad_glyphs = 0`, `overflows = []`. Contrôle visuel intégral pages `1..16` via PNG. |
| [`ANNEXES_TECHNIQUES.pdf`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/ANNEXES_TECHNIQUES.pdf) | PDF vectoriel ReportLab `960×540 pt` (`8` pages A1–A8) | `127 290` o | Relu par `PyMuPDF` : `8` pages exactes, `bad_glyphs = 0`, `overflows = []`. Contrôle visuel intégral pages `A1..A8` via PNG. |
| [`figures_presentation/`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/figures_presentation/) | `11` graphiques PNG 300 DPI (`chart0, chart0b, chart1..9`) | `2 453 611` o | Tous issus des CSV/JSON réels via [`generate_redesign_charts.py`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/scratch/generate_redesign_charts.py). |
| [`NOTES_ORALES.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/NOTES_ORALES.md) | Script oral horodaté (`16` diapos = `20 min 00 s`) + `A1–A8` | `19 930` o | Durée totale exacte `1200 s` (`45+60+75+90+75+90+90+75+90+75+75+75+75+75+75+60`). |
| [`SOURCES_GRAPHIQUES.md`](file:///c:/Users/hakuna/Documents/Codex/wind%20alaoui/LIVRAISON_FINALE_NREL5MW_DFIG/07_PRESENTATION_SOUTENANCE/SOURCES_GRAPHIQUES.md) | Traçabilité 11 graphiques + 9 schémas + audit | `8 280` o | Correspondance exacte CSV/JSON/SLX sans donnée extrapolée. |

### Correctifs visuels vérifiés après inspection PNG page par page
1. **Chart 0 (`chart0_hero_overview.png` / Dia 01) :** appel de texte `Pic T7 : 130.63 rad/s (+6,28 %)` déplacé dans la zone libre sous le pic (`(8.8, 128.0)`) avec halo blanc pour supprimer le recouvrement par la légende en haut à droite.
2. **Chart 0b (`chart0b_operating_regimes.png` / Dia 02) :** tracé continu de la Zone 2 à vitesse variable bornée $[6{,}9 ; 12{,}1]\text{ rpm}$ dans la table `ROSCO_extended`, éliminant le décrochement artificiel autour de $v = 5{,}5\text{ m/s}$ à la sortie $\lambda = 14{,}5$.
3. **Charts 1, 5, 7, 8 & 9 :** ajout d'un halo blanc sous `Cp,max = 0.4868` (`Chart 1`), repositionnement de la légende `P_export` dans la bande libre centrale (`Chart 5`), élargissement des bornes verticales `ylim` pour dégager les légendes (`Charts 7 & 8`), et explicitation de l'ordonnée `Creux sous-vitesse |ΔΩ| [%]` (`Chart 9`).
4. **Dia 04 & Dia 09 :** repositionnement de l'en-tête `2 · BOUCLES DE RÉGULATION (ZONE 2 & ZONE 3)` et passage direct vertical `θ_act [°]` hors intersection sur Dia 04 ; notation `w(θ) sur [0,2° ; 1,2°] → [0 ; 1]` clarifiée sur Dia 09.
5. **Annexes A1–A8 :** refonte complète en style éditorial blanc / Booktabs cohérent avec les 16 diapositives principales.

### Vérification typographique & glyphes
Les polices système TrueType embarquées (`Segoe UI`, `Segoe UI Bold`, `Segoe UI Italic`, `Consolas`, `Consolas Bold`) ont été vérifiées par inspection `cmap` avant compilation (`0` glyphe manquant pour toutes les lettres grecques, opérateurs, flèches et accents retenus) et `bad_glyphs = 0` à l'extraction `PyMuPDF` sur l'ensemble des 24 pages.

---

## 4. Engagements scientifiques strictement respectés

- Aucune simulation MATLAB/Simulink ou Python relancée ; fichiers `simulation/` et `02..06` non modifiés.
- Séparation explicite Phase 5.5/5.5b (`J_eq = 546,44 kg·m²`) vs Phase 5.5b2-R/T1–T8 (`J_eq = 4 653,49 kg·m²`) ; paramètres `(Rs, Rr, L)` attribués au modèle équivalent 6 MVA ; vitesse pitch T7 (`3,6179°/s < 8°/s`) et `E_clip = 0,8555 MJ` clarifiés ; absence de grandeurs DFIG internes T7/T8 dans les CSV (`14 / 9 / 6` colonnes) signalée ; hypothèses idéales de T8 (vent déterministe parfait, aucun bruit LiDAR) explicitées ; parité dynamique Python/Simulink maintenue `NON VALIDÉE` ; CAO externe exclue des simulations.
