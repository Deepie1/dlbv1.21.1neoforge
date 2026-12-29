# Lots 5 et 6 — motifs et couleurs revus

Le complément `AVANT_APRES_60.md` compare chaque ancien et nouveau prompt de motif et d’aura, avec la mécanique déclarée et les limites. Les JSON n’ont pas changé depuis la livraison initiale.

Quatre workflows à importer séparément. Les 60 enchantements et les 167 niveaux fournis sont conservés. `REVUE_60.md` décrit les 60 motifs et leurs limites ; le CSV donne aussi chaque fil, contraste nominal, aura et niveaux actifs.

Les 57 générateurs de motifs sont réécrits avec une composition simple et épaisse. Les 3 familles d’amélioration gardent chacune leur générateur partagé. Les sept cœurs élémentaires, auparavant séparés, reçoivent un **même prompt de cœur** et leurs générateurs individuels gardent les mêmes réglages et graine ; ce n’est pas un unique sprite connecté en commun et le résultat effectif peut varier. Un masque GLSL ajoute ensuite leur petit signe coloré dans le cœur généré ; il ne s’affiche que là où ce cœur possède de l’alpha et peut être masqué par le ruban. Ces signes ont une résolution finale potentiellement insuffisante.

Les satellites secondaires sont retirés de la composition visible, mais leurs nœuds restent raccordés et peuvent coûter une génération. Les 23 prompts d’aura actifs sont individualisés ; seules les instructions de génération changent : masques, portée, opacité, seuils et niveaux d’activation restent identiques. **Les shaders existants limitent la plupart des auras à quelques pixels autour du livre et selon le masque bleu : les rayons et formes demandés peuvent donc être coupés, imperceptibles ou différents.** La progression préexistante est en opacité, pas nécessairement en étendue. Les ombres, y compris sur le ruban, sont conservées.

55 fils ont été recolorés selon le thème ; 5 restent inchangés. Les rapports du CSV utilisent les couleurs sRGB nominales avant ombres, masques, transparence et projection ; ce ne sont pas des mesures de contraste à l’écran et ils ne garantissent pas la lisibilité ni le respect d’une norme WCAG pour un rendu d’icône.

## Images à associer aux LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png` ;
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png` ;
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`.

Recharger ces fichiers dans les nœuds : les anciens noms hachés peuvent ne pas correspondre à votre session. `couverture_aplatie_64_estimee.png` est une référence non requise.

## Parties

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
| `lot_05/lot_05_partie_01.json` | 51 | 48 | 832 |
| `lot_05/lot_05_partie_02.json` | 21 | 15 | 312 |
| `lot_06/lot_06_partie_01.json` | 59 | 32 | 848 |
| `lot_06/lot_06_partie_02.json` | 36 | 27 | 507 |

**Aucun rendu RD Flow, shader GPU, job Cloud ni test en jeu n’a été exécuté.** La qualité réelle, le bon suivi des prompts, la lisibilité des signes, le contraste sur fond réel et l’apparence des auras restent à vérifier. Tester quelques familles et niveaux avant un lancement complet ; si les auras restent illisibles, leur découpe devra être revue après observation de vrais rendus.
