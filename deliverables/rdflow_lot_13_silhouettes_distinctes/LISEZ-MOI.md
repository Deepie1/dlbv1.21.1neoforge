# Lot 13 — 30 silhouettes distinctes

Deux workflows à importer séparément : 30 enchantements, 85 niveaux. Les 30 prompts de motifs, 30 prompts secondaires et 28 prompts d’aura active ont été repris individuellement. Les formes centrales ont été changées au lieu de recolorer une série de bottes, cœurs ou épées identiques. Les générateurs secondaires restent reliés mais ne sont pas prélevés visuellement par les shaders ; leur génération peut tout de même coûter du temps.

`REVUE_30.md` explique chaque motif, son aura et ses limites. `REVUE_30.csv` contient les prompts complets avant/après, la palette nominale et les niveaux. La consigne de contraste est approximative : les couleurs générées, les ombres, le ruban et la projection peuvent changer le résultat. Les auras conservent leurs masques, transparences et niveaux d’activation. Le cerveau de Mental Clarity garde ses rayons intégrés, sans ajout d’aura ; la lampe de mineur de Miner’s Eye est un œil fixé au bandeau du casque.

Recharger les images dans les nœuds LoadImage :
- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Pas de rendu RD Flow, GPU ou Cloud, ni de test en jeu. Les prompts décrivent 30 compositions différentes mais ne garantissent pas des images uniques ou lisibles après génération. Vérifier les vrais rendus, particulièrement l’œil du casque et le triptyque dimensionnel.
