# Auras : transparence, bords et diversité

## Modifications

- Les 46 générateurs d'aura gardent leur seed 1002 et leur palette ; leurs prompts ont chacun une direction décrite spécifiquement (silhouette, sens et caractère), détaillée dans `PROMPTS_AURAS.md`.
- Les 139 compositions aux niveaux avec aura utilisent directement le sprite RD aux coordonnées du pixel. L'ancien profil sinusoïdal récurrent et la recherche radiale du premier pixel ont été supprimés : ils pouvaient imposer des motifs répétés et déformer le dessin. Les niveaux sans aura ne changent pas.
- L'alpha du sprite est multiplié par un fondu progressif selon la distance au livre et par un fondu vers les limites du 64×64. Les trois rangées/colonnes les plus proches de chaque bord ne contiennent pas d'aura. Cette marge ne s'applique pas au livre lui-même, qui touche parfois les bords. Les contours des motifs restent en pixels ; le fondu est une vraie variation d'alpha, pas un flou RGB.
- Les niveaux, rayons, teintes et masques d'origine sont conservés, comme les autres nœuds, le partage familial et les ombres d'origine, y compris sur le ruban. Aucun générateur ou nœud de sortie n'a été ajouté.

## Limites importantes

La lecture directe respecte mieux la forme générée mais peut rendre l'aura invisible si RD dessine toute l'énergie sous le livre, ou si son sprite est vide. La consigne de transparence du prompt reste une intention ; c'est surtout le shader qui calcule l'alpha. Les couleurs et les formes générées ne sont pas garanties. Le dégradé peut être modifié ou seuillé par le moteur de rendu Minecraft selon la couche utilisée : une vérification en jeu est indispensable.

Tests statiques et simulations de sprites artificiels seulement ; pas de rendu RD Flow, d'exécution GLSL GPU, de job Cloud ni de validation en jeu. Le coût Cloud réel reste inconnu ; demander confirmation avant toute dépense. La limite de liens reste estimative et dépend de la version des nœuds.
