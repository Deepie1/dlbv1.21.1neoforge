# Reproduction statique — lots 13 et 14

Dans un répertoire de travail séparé, à partir du commit `f7b3567c49c333d36d245485991e4c000af87639` :

1. Extraire `deliverables/rdflow_revue_lots_12_a_15/lot_13/`, `lot_14/` et `ressources/` dans `source/`. Les deux `DETAILS_30.json` sont des inventaires, pas des workflows.
2. Extraire `scratch/rdflow_boucles_precieuses/plan_global_449.json`, `src/main/resources/assets/deep_lucky_block/lang/fr_fr.json` et `scratch/rdflow_30/check_shaders.cjs`. Copier `inventory.py` à la racine et les scripts `designs.py`, `build.py`, `test.py` dans `work/`.
3. Lancer `PYTHONPATH=work python3 work/build.py`, puis `PYTHONPATH=work python3 work/test.py`.
4. Contrôle syntaxique optionnel : installer `@webgpu/glslang` sous `/tmp/glsl-npm`, puis exécuter `node scratch/rdflow_30/check_shaders.cjs deliverables/rdflow_lots_13_14_revue_complete/lot_13/*.json deliverables/rdflow_lots_13_14_revue_complete/lot_14/*.json`. L’adaptation GLSL ES 3.10 n’est pas une exécution GPU.

La sortie est créée sous `deliverables/rdflow_lots_13_14_revue_complete/` et dans le ZIP voisin. Les dates internes du ZIP peuvent varier. Aucun script ne lance RD, Cloud, le jeu ni un rendu GPU.
