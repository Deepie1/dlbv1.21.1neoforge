# Lot 15 — revue complète

Deux workflows, 29 enchantements et 83 niveaux : c’est le dernier lot du plan source de 449 enchantements. `REVUE_29.md` compare individuellement consignes précédentes et nouvelles, auras, fils, mécaniques et limites. Le CSV contient tous les prompts exacts avant/après. Il n’existe pas de lot 16 dans ce plan.

Les motifs comportent directement les éléments de chaque sujet ; les auras autour du livre restent séparées. Les 29 générateurs de base et les 29 générateurs d’aura sont propres à chaque enchantement dans la source. Les cannes, tridents et ailes utilisent chacun un vocabulaire de base commun dans les prompts, mais restent des générations séparées : ce n’est pas un sprite unique partagé. Leur orientation et leurs effets sont individualisés. Les 29 fils ont été recolorés avec onze teintes contrastantes. Les rapports sont nominaux avant ombres et projection.

Les 83 niveaux d’aura étaient déjà sans limite de distance ; leurs shaders sont inchangés intégralement, sans rétrécissement ni élargissement. Le fondu avant les bords, l’ajustement du contraste RGB avant alpha et les ombres, y compris sur le ruban, restent en place, sans garantie perceptive après transparence. Les paramètres existants de teinte peuvent modifier la palette effective. Les satellites visibles ont été retirés des compositions, mais leurs générateurs restent connectés et peuvent coûter du RD. Les modèles peuvent ignorer les prompts ou produire un alpha opaque.

La revue signale des points du code qui demandent un test, notamment une probable divergence de clé pour le guidage et le nombre de cibles d’Éclair en Chaîne. Aucun code du jeu n’est modifié.

## Fichiers des LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Recharger ces fichiers dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
| `lot_15/lot_15_partie_01.json` | 53 | 51 | 806 |
| `lot_15/lot_15_partie_02.json` | 30 | 36 | 480 |

**Aucun rendu RD Flow, shader GPU, job Cloud ou test en jeu n’a été exécuté.** Les effets décrits sont des intentions, non des images observées. Tester en priorité les motifs de pêche, le sens des tractions, les ailes et les auras à bas et haut niveaux avant un lancement complet.
