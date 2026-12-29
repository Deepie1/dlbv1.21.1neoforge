# Lots 13 et 14 — revue complète

Quatre workflows, 60 enchantements et 171 niveaux. `REVUE_60.md` compare les consignes précédentes aux nouveaux motifs et auras, les fils et les limites ; le CSV contient les prompts exacts avant/après. Les motifs décrivent le sujet dans l’icône, indépendamment de l’aura autour du livre. Ce sont des consignes, pas des images observées.

Mental Clarity demande un cerveau rose avec quatre rayons directement dans l’icône et conserve l’absence d’aura active. Foresight demande un œil et une horloge, sans bouclier, croix ou coulure. Les 60 générateurs de motifs restent individuels comme dans la source ; 58 auras et 54 fils sont retravaillés. Les niveaux d’activation sont inchangés.

Les auras actives de ces lots étaient déjà sans limite de distance : leurs shaders sont conservés intégralement, pas rétrécis ni élargis. Les ombres y compris sur le ruban, le fondu avant les bords et l’ajustement du contraste RGB avant alpha sont conservés, sans garantie perceptive après transparence. Les rapports de contraste des fils sont nominaux avant ombres et projection. Les satellites visibles ont été retirés des compositions, mais leurs générateurs restent connectés et peuvent entraîner un coût RD. Les modèles peuvent ignorer les prompts ou fournir un alpha opaque ; les palettes effectives peuvent être modifiées par les paramètres de teinte des niveaux.

## Fichiers des LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Recharger ces fichiers dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
| `lot_13/lot_13_partie_01.json` | 54 | 55 | 838 |
| `lot_13/lot_13_partie_02.json` | 31 | 33 | 482 |
| `lot_14/lot_14_partie_01.json` | 54 | 57 | 838 |
| `lot_14/lot_14_partie_02.json` | 32 | 33 | 494 |

**Aucun rendu RD Flow, shader GPU, job Cloud ou test en jeu n’a été exécuté.** Les effets décrits sont des intentions, non des images observées. Tester en priorité Mental Clarity, Foresight, les motifs de pêche et les auras à bas et haut niveaux avant un lancement complet.
