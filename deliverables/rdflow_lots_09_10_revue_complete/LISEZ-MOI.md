# Lots 9 et 10 — revue complète

Quatre workflows séparés, 60 enchantements et 162 niveaux fournis. `REVUE_60.md` compare individuellement les anciennes consignes, la mécanique déclarée, le nouveau motif, l’aura, les choix de fil et les limites. Les prompts exacts avant/après et les valeurs nominales figurent dans le CSV. Certains écarts identifiés entre description et code sont signalés avec prudence ; aucune modification des mécaniques du jeu n’est incluse.

Les quatre paires **Rock Breaking / Diamond Glow**, **Basic Lightness / Lightness**, **Basic Swiftness / Swiftness** et **Stinky Feet / Super Stinky Feet** conservent chacune leur générateur partagé et leur prompt commun ; leurs tailles, couleurs, niveaux et effets propres restent en place. 56 générateurs de motif et 47 prompts d’aura ont été précisés. 35 fils ont été recolorés selon le thème. Les rapports sRGB sont nominaux, avant ombres et projection, sans garantie de contraste final.

Les shaders d’aura limités auparavant à 1–4 pixels ont une portée minimale de 5 pixels aux seuls niveaux déjà actifs ; les portées 5–8, niveaux d’activation, coefficient d’opacité, alpha de génération, masque, contraste avec la couverture et fondu vers les bords restent inchangés. Le fondu radial est recalculé sur la nouvelle portée, ce qui peut changer l’opacité finale ; plusieurs niveaux peuvent partager la même portée. La découpe de 5–8 pixels peut encore tronquer les formes, et le modèle peut ne pas suivre les prompts ou générer un alpha opaque. Les ombres, y compris sur le ruban, et les liens sont conservés.

Les petits motifs satellites sont retirés des compositions visibles pour éviter la surcharge ; leurs nœuds restent connectés et peuvent entraîner des générations RD et leur coût. **Campfire Heal** soigne passivement selon le code et ne nécessite pas de feu de camp ; son aura désormais verte n’en suggère plus un, même si le jeu produit une particule de fumée.

## Fichiers des LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Recharger ces fichiers dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
| `lot_09/lot_09_partie_01.json` | 57 | 45 | 844 |
| `lot_09/lot_09_partie_02.json` | 37 | 23 | 529 |
| `lot_10/lot_10_partie_01.json` | 52 | 60 | 824 |
| `lot_10/lot_10_partie_02.json` | 16 | 22 | 262 |

**Aucun rendu RD Flow, shader GPU, job Cloud ou test en jeu n’a été exécuté.** Les effets décrits sont des intentions, non des images observées. Tester en priorité Campfire Heal, les quatre familles et les auras à bas et haut niveaux avant un lancement complet.
