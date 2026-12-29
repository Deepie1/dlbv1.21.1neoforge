# Reproduction statique — lots 11 et 12

Dans un répertoire de travail séparé, depuis le commit source `4b902cb7ccc09bb4b00971f7216241eb5fac38b1` :

1. Extraire `deliverables/rdflow_lots_01_11_revue.zip` et en décompresser `lot_11/`, `ressources/` et `REVUE_330.csv` dans `source/`. Depuis `deliverables/rdflow_revue_lots_12_a_15/`, extraire `lot_12/` dans `source/lot_12/`. `DETAILS_30.json` est un inventaire et ne doit pas être traité comme workflow.
2. Extraire aussi `scratch/rdflow_boucles_precieuses/plan_global_449.json`, `src/main/resources/assets/deep_lucky_block/lang/fr_fr.json` et, pour le contrôle GLSL, `scratch/rdflow_30/check_shaders.cjs`. Copier `inventory.py` à la racine et les trois scripts Python dans `work/`.
3. Exécuter `PYTHONPATH=work python3 work/build.py`, puis `PYTHONPATH=work python3 work/test.py`.
4. Pour le contrôle syntaxique facultatif, installer `@webgpu/glslang` sous `/tmp/glsl-npm`, puis exécuter `node scratch/rdflow_30/check_shaders.cjs deliverables/rdflow_lots_11_12_revue_complete/lot_11/*.json deliverables/rdflow_lots_11_12_revue_complete/lot_12/*.json`. L’adaptation GLSL ES 3.10 est une compilation syntaxique, pas une exécution GPU.

La sortie est créée sous `deliverables/rdflow_lots_11_12_revue_complete/` et dans le ZIP voisin. Les dates internes du ZIP peuvent changer. Aucun script ne lance RD, Cloud, le jeu ou un rendu GPU.
