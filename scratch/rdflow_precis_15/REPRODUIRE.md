# Reproduction statique — lot 15

Dans un répertoire séparé, à partir du commit `a246147685cfec012a6ac14394f5764f79d665c2` :

1. Extraire `deliverables/rdflow_revue_lots_12_a_15/lot_15/` et `ressources/` dans `source/`. `DETAILS_29.json` est un inventaire, pas un workflow.
2. Extraire `scratch/rdflow_boucles_precieuses/plan_global_449.json`, `src/main/resources/assets/deep_lucky_block/lang/fr_fr.json` et `scratch/rdflow_30/check_shaders.cjs`. Copier `inventory.py` à la racine et `designs.py`, `build.py`, `test.py` dans `work/`.
3. Exécuter `PYTHONPATH=work python3 work/build.py` puis `PYTHONPATH=work python3 work/test.py`.
4. Contrôle syntaxique optionnel : installer `@webgpu/glslang` sous `/tmp/glsl-npm`, puis exécuter `node scratch/rdflow_30/check_shaders.cjs deliverables/rdflow_lot_15_revue_complete/lot_15/*.json`. L’adaptation GLSL ES 3.10 ne constitue pas une exécution GPU.

La sortie est créée sous `deliverables/rdflow_lot_15_revue_complete/` et dans le ZIP voisin. Les dates internes du ZIP peuvent varier. Aucun script ne lance RD, Cloud, le jeu ou un rendu GPU.

## Archive d’ensemble 1–15

Pour reproduire aussi `rdflow_lots_01_a_15_revues.zip`, préparer `ensemble_sources/` en extrayant du même commit les sept répertoires `deliverables/rdflow_lots_01_02_symboles_precis`, `rdflow_lots_03_04_symboles_precis`, `rdflow_lots_05_06_symboles_precis`, `rdflow_lots_07_08_revue_complete`, `rdflow_lots_09_10_revue_complete`, `rdflow_lots_11_12_revue_complete`, `rdflow_lots_13_14_revue_complete`, puis y copier le répertoire `deliverables/rdflow_lot_15_revue_complete/` construit ci-dessus. Copier `ensemble.py` dans `work/` et lancer `python3 work/ensemble.py`. Le script vérifie les doublons, la présence des 449 enchantements, l’identité des ressources et les octets de l’archive ; les dates ZIP peuvent varier.
