# Kit simplifié — un seul workflow

**Le seul JSON à ouvrir dans Comfy est `workflow_livres_64.json`.** Il contient les 50 enchantements et leurs niveaux normaux prévus ; il n'y a pas d'autres JSON dans ce kit.

- `noeud_comfy_pixellab.zip` est le pack de nœuds personnalisés à ajouter à un Custom Build, **pas** un workflow à ouvrir.
- Le dossier `masques` contient les six PNG à charger dans les nœuds du même nom. L'aperçu est fourni pour examiner leurs zones ; il n'est pas un résultat généré.
- Le livre original 64 × 64 est inclus dans le pack de nœuds. Les niveaux utilisent l'original et le niveau précédent ; les effets possibles restent confinés au format 64 × 64.

## Attention avant de lancer

Ce workflow est un **prototype** : il n'a pas été importé ni exécuté sur Comfy Cloud. Le fonctionnement de la clé PixelLab comme variable d'environnement sécurisée du Custom Build Creator et son accès réseau à PixelLab ne sont pas confirmés : l'exécution Cloud reste bloquée tant que ces points ne sont pas résolus. La documentation complète est dans l'autre kit, `livres_progressifs_pixellab/LISEZ-MOI.md`.

Le nœud `APPELS PAYANTS — OFF PAR DÉFAUT` reste désactivé : un appel PixelLab par niveau peut être facturé séparément de Comfy. Le workflow global en prévoit jusqu'à **264**. Aucune génération n'a été lancée. Après un timeout, vérifier l'historique PixelLab et Comfy avant de relancer pour éviter les doublons.

## Si l'import échoue

Le format JSON est normal pour un workflow Comfy. Tu peux déposer dans le dépôt GitHub la sauvegarde JSON de ton workflow Comfy (ou une image PNG qui contient son workflow) et communiquer son chemin : je peux lire et modifier ces fichiers ici. Une capture d'écran de l'erreur peut aider. **Ne mets aucune clé API, aucun mot de passe ou secret dans la sauvegarde ni dans le dépôt.** Une sauvegarde de workflow n'embarque pas nécessairement les images d'entrée, modèles ou nœuds personnalisés : ils peuvent devoir être fournis séparément.
