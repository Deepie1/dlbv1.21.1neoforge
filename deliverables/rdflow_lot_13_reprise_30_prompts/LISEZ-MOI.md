# Lot 13 — reprise prompt par prompt

Deux workflows à importer séparément : 30 enchantements, 85 niveaux. Les **30 prompts principaux**, **30 prompts secondaires** et **28 prompts d’aura active** ont tous été réécrits individuellement. Aucune activation d’aura, aucun réglage de taille ou position, aucune couleur de livre, aucun shader, aucune ombre ni connexion n’a été modifié dans cette passe. La taille Miner’s Eye 90 provient du correctif précédent.

`REVUE_30.md` présente les 30 choix, auras, limites et palettes. `REVUE_30.csv` contient les prompts intégraux avant/après, y compris les secondaires. Les couleurs des motifs sont demandées au modèle, non imposées aux pixels générés ; les contrastes nominaux ne garantissent pas la lisibilité après ombrage, projection et ruban. Les secondaires restent raccordés mais ne sont pas échantillonnés visuellement ; ils peuvent coûter une génération.

Dans chaque workflow, recharger les images :
- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Le modèle peut ne pas respecter le prompt. Aucun rendu RD Flow, GPU, Cloud ni test en jeu n’a été exécuté. Tester les deux parties, en particulier Miner’s Eye aux cinq niveaux et les couleurs sur fond réel ; si l’œil ou la silhouette est masqué, ajuster après observation des résultats, pas à l’aveugle. Cette livraison ne constitue pas une revue des 14 autres lots.
