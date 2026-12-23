# Workflow unique RD Flow — enchantements 11 à 20

Ce paquet contient **un seul JSON**, les quatre PNG requis et cette notice. Il est distinct du workflow des enchantements 1 à 10, qui est fourni séparément.

## Avant de lancer

L'exécution complète peut déclencher **14 générations RD Flow 64** : 8 sprites de couverture, dont une épée commune aux trois Sharpness, et 6 sprites d'aura. Chaque générateur utilise la **seed fixe 1002**, un batch de 1, 16 étapes et une image native 64 × 64. Le graphe contient **264 nœuds** et enregistre **58 PNG de textures finales 64 × 64**, soit un par niveau. Il ne sauvegarde plus les sprites, les couvertures à plat ni les aperçus ×4.

Vérifie le coût avant toute exécution Cloud. À titre indicatif seulement, au tarif précédemment affiché de **1,75 $/heure pour un worker**, 10 minutes facturées représenteraient environ **0,29 $ de GPU**, hors stockage et autres frais ; le tarif, la durée et le coût réels ne sont pas vérifiés ici. Le démarrage, le téléchargement éventuel des poids et le maintien allumé du worker peuvent compter. Évite les relances répétées en cas d'erreur.

**Ce workflow n'a pas été exécuté dans ComfyUI ou Comfy Cloud.** Les résultats visuels, la visibilité réelle des auras, la qualité des sprites, la compatibilité du nœud GLSL expérimental et la performance du grand graphe restent à vérifier. Aucune génération payante n'a été lancée.

Les PNG déjà enregistrés par un ancien workflow ne sont ni supprimés ni modifiés. Le nœud GLSL peut créer ses propres images temporaires internes pour l'interface, distinctes des textures sauvegardées en sortie.

## Chargement

1. Importe `workflow_unique_enchantements_11_20.json` dans ton environnement doté de RD Flow 64 et GLSL Shader.
2. Charge les quatre PNG fournis dans les nœuds correspondants :
   - 01 : `reference_livre_64.png` ;
   - 02 : `couverture_aplatie_64_estimee.png` ;
   - 03 : `masques_livre_couverture_bande_boucle.png` ;
   - 04 : `masques_pages_ombres_aura.png`.
3. Vérifie que toutes les images et les nœuds sont reconnus avant de lancer.

Les PNG 03 et 04 sont des atlas de masques RGB : chaque canal représente une partie. Les masques sont calés sur la référence du paquet ; leur identité exacte avec les anciens fichiers hachés du Cloud n'est pas établie.

## Compositions et progression

Les 58 niveaux couvrent : 011 Chain Collapse, 012 Sandstorm Dune, 013 Tempest, 014 Thorn Maw, 015 Verdant Sap Bloom, 016 Wildwood Awakening, 017 Advanced Sharpness, 018 Extreme Sharpness, 019 Ultra Sharpness et 020 Titan Slayer. Les six premiers ont 3 niveaux, les quatre derniers 10.

Le sujet principal a été agrandi par rapport au workflow précédent : sa boîte sur la couverture 2D varie selon le thème et le niveau, avec un plafond de **3 fois la boîte correspondante de l’ancienne version**, et de 64 pixels, soit la taille du canevas. Des fragments plus petits accompagnent certains thèmes et niveaux. Exception demandée : les épées Sharpness occupent le canevas 64 × 64 pour rester grandes et centrées de haut en bas. Il s'agit d'une limite de boîte, non d'une garantie que le sprite généré remplira toute cette boîte. Les motifs de couverture sont maintenant recentrés sur leur zone opaque, avec une petite marge et sans lissage, comme dans le workflow 1 à 10. Un pixel parasite opaque isolé peut rendre ce recadrage moins efficace. La projection isométrique et les masques protègent les parties du livre mais peuvent couper ou réduire des détails.

Pour chaque enchantement hors famille Sharpness, un même sprite est réutilisé et composé à différentes tailles et positions. La progression ne génère pas un dessin neuf à chaque niveau ; la lisibilité et la cohérence du motif dépendront de RD Flow. La couverture à plat utilise la référence extraite du livre, avec 61 cases estimées sur 256 car cachées ou hors cadre.

### Famille Sharpness

Advanced, Ultra et Extreme partagent **un seul sprite d’épée généré dans ce workflow** : même silhouette complète, verticale et centrée, sur toute la hauteur de la couverture 2D. Chacun a ses propres couleurs de couverture et un contrôle `INT` **couleur épée** pour son matériau ; la luminosité évolue selon le niveau sans modifier la forme. Ordre de puissance relevé dans le jeu : Avancé → Ultra → Extrême → Suprême.

Le workflow 1–10 emploie le même prompt, la même palette neutre et la seed **1002** pour Supreme Sharpness, avec épée et couverture dorées. Les deux workflows effectuent cependant des générations séparées : l’identité exacte de leur sprite n’est pas garantie. Les masques du bandeau, de la boucle et des pages peuvent cacher une partie de l’épée projetée.

Les autres familles explicites du jeu, par exemple Bloodthirst/Blood Drinkers Edge et Giant/Titan Slayer, serviront de base aux futurs workflows de leurs autres membres ; ce paquet ne génère pas les enchantements 21 à 50.

### Auras

Le tirage reproductible, seed 1002, a retenu **2 enchantements sur 10** pour une aura progressive à partir du niveau III :

- **017 Advanced Sharpness** : halo de lumière cyan progressif de III à X ;
- **020 Titan Slayer** : onde ocre progressive de III à X.

Parmi les quatre enchantements dont l'aura n'apparaissait auparavant qu'au dernier niveau, le tirage a retenu **013 Tempest** : légère au niveau II, plus développée au niveau III. Ce décalage au niveau II est nécessaire pour permettre une progression, puisque son niveau maximal est III. Les auras de 012, 015 et 016 restent limitées au dernier niveau ; 011, 014, 018 et 019 restent sans aura extérieure.

Les prompts demandent une véritable couronne d’énergie autour d’une ouverture centrale, avec des rayons ou des volutes propres au thème. Une seule aura générée est placée à l’échelle du livre et limitée au masque extérieur et à une bande suivant la silhouette. Cette bande s’élargit entre niveaux actifs, révélant les branches du sprite. La visibilité réelle dépend du sprite : un effet qui ne chevauche pas le contour peut rester faible ou absent. La progression a été contrôlée sur une forme synthétique, pas sur des sprites générés.

Références d’idées visuelles consultées, sans copier les images : [aura pixel art](https://particlefx.studio/effects/pixel-art-aura), [lumière sacrée](https://spritefusion.com/pixel-art-vfx/holy-light) et [effets de feu](https://craftpix.net/product/fire-magic-effects-pixel-art/).

## Couleurs

Chaque enchantement possède cinq nœuds `INT` : couverture, bandeau, boucle, pages et aura. Les trois Sharpness ont en plus un contrôle couleur épée indépendant. La couverture et le bandeau ont par défaut les couleurs de leur palette ; boucle, pages et couleur du sprite d'aura sont conservées par défaut.

Entre un entier RVB décimal entre 0 et 16 777 215. La valeur spéciale **16 777 216** conserve la couleur d'origine de la partie, y compris la couverture et le bandeau si tu le souhaites. Exemples : noir `0`, bleu `255`, vert `65280`, rouge `16711680`, blanc `16777215`. Pour `#RRGGBB`, calcule `R × 65536 + V × 256 + B`. Laisse le mode du nœud sur `fixed`.

Les couleurs des **sprites** se règlent aussi dans le champ `palette` des générateurs RD Flow : modifier la couleur de couverture ne modifie pas automatiquement le sprite. Le réglage INT d'aura peut imposer une couleur unique lors du collage.

## Tests effectués

Les liaisons, le recadrage sur une forme synthétique, les 14 seeds, les protections de masques, les 58 niveaux, le plafond des tailles et les règles d'aura ont été contrôlés hors Cloud. Les changements de couverture et la croissance des auras 013, 017 et 020 ont été vérifiés sur une forme synthétique. Les 132 shaders ont passé un contrôle syntaxique après adaptation GLSL ES 3.10 ; cela ne constitue pas un test réel de GLSL ES 3.00, de ComfyUI ou du modèle.
