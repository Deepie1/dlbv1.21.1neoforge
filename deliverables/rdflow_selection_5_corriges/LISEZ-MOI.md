# Sélection de 5 enchantements corrigés — workflow unique

Importer `rdflow_selection_5_corriges.json`. Ce workflow contient **uniquement** les cinq enchantements demandés et leurs 36 sorties disponibles : Sandpile Critical (3), Horizon Gate (3), Giant Slayer (10), Titan Slayer (10), Extension (10). Les 5 groupes et leurs 36 sauvegardes sont séparés. Les deux tueurs ont chacun leur propre générateur et ne partagent plus le sprite de Promising Blade.

## Avant de lancer

Installer/ouvrir l’environnement avec les nœuds RD Flow 64 et GLSL Shader utilisés par les workflows précédents. Il faut charger les trois images du dossier `ressources/` dans les trois nœuds `LoadImage` :

- `01 — Livre original` → `reference_livre_64.png` ;
- `03 — Masques couverture, bande, boucle RGB` → `masques_livre_couverture_bande_boucle.png` ;
- `04 — Masques pages, ombres, aura RGB` → `masques_pages_ombres_aura.png`.

Le JSON ne peut pas inclure automatiquement ces images dans le stockage de votre installation : il faut les importer/sélectionner dans votre session. Un seul loader RD Flow et trois nœuds LoadImage sont partagés. Les petits générateurs secondaires restent connectés mais leurs sprites ne sont pas échantillonnés visuellement par les shaders : ils peuvent consommer du temps ou des crédits. Vérifier le coût avant de lancer les 36 images.

## Modifications

- **Sandpile Critical** : couverture sable `#DCC08B`, bandeau orange `#E86B18`, monticule ocre et coulée claire ; taille 84.
- **Horizon Gate** : portail d’énergie violet en ovale vertical haut, brume en pixels et crâne humain frontal à deux cornes blanches ; aucun cadre rectangulaire en obsidienne ; taille 90.
- **Giant Slayer** : grande tête humanoïde couleur chair, cheveux bruns, deux grands X rouge foncé aux yeux ; taille 90.
- **Titan Slayer** : grande tête de colosse de pierre gris clair, fissures, deux grands X rouge foncé aux yeux ; taille 90. Les deux teintes de motif automatiques ont été désactivées pour ne pas recolorer ces croix ; la couverture, le bandeau, les ombres et les auras restent ceux de chaque enchantement.
- **Extension** : couverture bleu acier `#183C59`, bandeau argent-cyan `#CAE8EE` ; épée large prolongée par une flèche cyan pour évoquer la portée accrue ; taille 90. La portée d’interaction avec les blocs est implicite dans le motif.

Les auras, leur activation et les shaders d’ombre sont conservés. Les anciens masques peuvent restreindre les auras ; le ruban peut recouvrir une partie des motifs et les couleurs finales changent avec les ombres. Les prompts sont des demandes au générateur : les cornes, les yeux en X, le style du portail et le contraste ne sont pas garantis. Aucun rendu RD Flow, Cloud, GPU ni essai en jeu n’a été exécuté. Tester quelques niveaux avant de lancer l’ensemble.
