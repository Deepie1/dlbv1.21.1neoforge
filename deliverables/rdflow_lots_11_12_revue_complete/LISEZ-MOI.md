# Lots 11 et 12 — revue complète

Quatre workflows, 60 enchantements, 163 niveaux. `REVUE_60.md` compare les consignes précédentes aux nouveaux motifs et auras, les changements de fil et les limites ; le CSV contient les prompts complets. Les motifs décrivent le sujet dans l’icône elle-même, indépendamment de l’aura autour du livre. Ce sont des consignes, pas des images observées.

Trois familles conservent leur générateur commun : les trois amplificateurs critiques, les deux tranchées et les deux pas. Variantes de taille, couleur, niveaux et effets restent séparées. 56 motifs et 56 auras ont été réécrits ; 44 fils ont été recolorés. Les contrastes sRGB du fil sont nominaux avant ombres et projection.

Les niveaux d’aura actifs du lot 11 ont une portée minimale portée à 5 pixels si elle était inférieure, sans changer l’activation. La portée reste bornée à 5–8 pixels et le masque bleu peut encore couper les formes ; le recalcul du fondu radial peut changer l’opacité finale. Les auras actives du lot 12 étaient déjà sans limite de distance : leur shader n’a pas été rétréci ni élargi. Les ombres, y compris sur le ruban, sont conservées. Le fondu vers les bords et l’ajustement de contraste sur RGB avant alpha sont conservés, sans garantie perceptive après transparence. Les satellites visibles ont été retirés des compositions, mais leurs générateurs restent connectés et peuvent entraîner un coût RD. Les modèles peuvent ignorer les prompts ou fournir un alpha opaque.

## Fichiers des LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Recharger ces fichiers dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
| `lot_11/lot_11_partie_01.json` | 47 | 70 | 804 |
| `lot_11/lot_11_partie_02.json` | 31 | 14 | 412 |
| `lot_12/lot_12_partie_01.json` | 54 | 56 | 838 |
| `lot_12/lot_12_partie_02.json` | 31 | 28 | 462 |

**Aucun rendu RD Flow, shader GPU, job Cloud ou test en jeu n’a été exécuté.** Les effets décrits sont des intentions, non des images observées. Tester en priorité les trois familles et les auras à bas et haut niveaux avant un lancement complet.
