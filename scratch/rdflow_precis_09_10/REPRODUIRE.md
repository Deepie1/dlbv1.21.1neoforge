# Reproduction statique — lots 9 et 10

Dans un répertoire de travail séparé, à partir du commit `df6887e47cde51df2f70995bc557e670cfd8f76a` :

1. Extraire `deliverables/rdflow_lots_01_11_revue.zip`, `scratch/rdflow_boucles_precieuses/plan_global_449.json`, `src/main/resources/assets/deep_lucky_block/lang/fr_fr.json` et `scratch/rdflow_30/check_shaders.cjs`. Décompresser l’archive dans `source/` ; les scripts ne lisent que `lot_09/`, `lot_10/`, `ressources/` et `REVUE_330.csv`.
2. Copier `inventory.py` à la racine du répertoire de travail et `designs.py`, `build.py`, `test.py` dans `work/`. Exécuter `PYTHONPATH=work python3 work/build.py`, puis `PYTHONPATH=work python3 work/test.py`.
3. Contrôle de syntaxe facultatif : installer `@webgpu/glslang` sous `/tmp/glsl-npm`, puis lancer `node scratch/rdflow_30/check_shaders.cjs deliverables/rdflow_lots_09_10_revue_complete/lot_09/*.json deliverables/rdflow_lots_09_10_revue_complete/lot_10/*.json`. Ce script adapte les shaders en GLSL ES 3.10 ; il ne les exécute pas sur GPU.

La sortie est créée sous `deliverables/rdflow_lots_09_10_revue_complete/` avec un ZIP voisin. Le ZIP peut différer en octets selon les dates des fichiers et la version de Python. Aucun de ces scripts ne lance RD, le jeu, Cloud ou un rendu GPU.
