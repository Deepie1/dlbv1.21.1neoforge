# Lots 7 et 8 — revue complète

Quatre workflows séparés, 60 enchantements et 172 niveaux. `REVUE_60.md` compare individuellement les anciennes consignes, la mécanique déclarée, le nouveau motif, l’aura et les limites ; le CSV contient les prompts exacts et couleurs.

Base : archive de revue des lots 1–11, avec `lot_08_partie_01` remplacé par le correctif King ultérieur (couverture violette et ruban doré). La flèche et le grand retour rouge-orange d’Inverted Arrows sont préservés dans le prompt. Tous les motifs et 35 auras actives ont des consignes individuelles. Les 39 fils modifiés gagnent en contraste nominal sRGB ; il ne s’agit ni d’un contraste mesuré après projection, ni d’une garantie visuelle.

Pour éviter de trop couper les formes, les shaders d’aura existants limités à 1–4 pixels ont une portée minimale portée à 5 pixels aux niveaux déjà actifs ; les portées 5–8 restent inchangées. Les niveaux d’activation, coefficient d’opacité, alpha de la génération, masque d’aura, contraste avec la couverture et fondu vers les bords restent inchangés ; le fondu radial est recalculé sur la nouvelle portée, ce qui peut changer l’opacité finale. Une même portée peut donc être partagée par plusieurs niveaux. King conserve le shader de son correctif sans cette limitation. Un rayon de 5–8 pixels reste faible et peut encore tronquer les formes ; le modèle peut produire un alpha opaque ou ne pas suivre le prompt. Les ombres, y compris sur le ruban, et les liens sont conservés.

Les satellites secondaires sont retirés des compositions visibles ; leurs nœuds restent connectés et peuvent entraîner des générations RD. Les familles explicitement partagées de l’entrée n’ont pas été scindées ; les 60 motifs de cette source sont indépendants.

## Fichiers des LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Recharger ces fichiers dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
| `lot_07/lot_07_partie_01.json` | 54 | 54 | 838 |
| `lot_07/lot_07_partie_02.json` | 23 | 15 | 336 |
| `lot_08/lot_08_partie_01.json` | 52 | 51 | 819 |
| `lot_08/lot_08_partie_02.json` | 43 | 17 | 581 |

**Aucun rendu RD Flow, shader GPU, job Cloud ou test en jeu n’a été exécuté.** Les effets décrits sont des intentions, non des images observées. Tester en priorité Inverted Arrows, King et les auras à bas et haut niveaux avant un lancement complet.
