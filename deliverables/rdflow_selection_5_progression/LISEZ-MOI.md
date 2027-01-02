# Progression de couverture — 5 enchantements

Importer `rdflow_selection_5_progression.json`, qui contient uniquement Sandpile Critical, Horizon Gate, Giant Slayer, Titan Slayer et Extension : **36 niveaux** au total.

Le workflow précédent utilisait une seule couleur de couverture par enchantement et augmentait les ombres avec les niveaux. Cette version donne à chaque niveau **sa propre couleur réglable et des marques de couverture progressives liées à son thème**, derrière le motif principal :

- **Sandpile Critical** : sable beige vers ocre doré, 2/4/6 marques de dunes ; bandeau orange conservé.
- **Horizon Gate** : bleu nuit vers violet dimensionnel, 2/4/6 éclats ; portail ovale, brume et crâne cornu conservés.
- **Giant Slayer** : terre brune vers bronze, une entaille de terre supplémentaire par niveau ; tête de géant et X rouge foncé conservés.
- **Titan Slayer** : pierre violacée vers ardoise claire, une fissure anguleuse supplémentaire par niveau ; tête de titan et X rouge foncé conservés.
- **Extension** : bleu acier vers bleu-cyan, une marque de portée supplémentaire par niveau ; épée et flèche d’extension conservées.

Les marques sont placées sur les parties de couverture et **sous le motif** : elles ne dessinent ni sur le ruban ni par-dessus le crâne ou les yeux. Elles restent soumises au masque et peuvent être partiellement masquées par le motif généré. `PROGRESSION_36.csv` détaille les couleurs nominales et les nombres de marques pour chaque niveau ; les couleurs finales dépendent des ombres et du rendu.

L’intensité de l’ombre du livre est maintenant **fixe** à tous les niveaux : l’ombre reste active, y compris sur le ruban et les autres zones concernées. L’ombre portée du motif est également constante, et la luminosité du motif ne varie plus artificiellement avec le niveau. Les auras et leurs niveaux d’activation restent ceux du workflow précédent. Les générateurs et leurs prompts sont inchangés.

## Avant lancement

Dans les trois nœuds LoadImage, charger les images du dossier `ressources` : `reference_livre_64.png`, `masques_livre_couverture_bande_boucle.png` et `masques_pages_ombres_aura.png`. Les nœuds RD Flow 64 et GLSL Shader doivent être disponibles. Vérifier les coûts avant de lancer les 36 sorties ; les générateurs secondaires peuvent aussi consommer des crédits sans être visibles.

Les graphes et les shaders ont été contrôlés statiquement ; aucun rendu RD Flow, GPU, Cloud ni test en jeu n’a été exécuté. La visibilité des détails et le contraste réel restent à vérifier sur des images générées.
