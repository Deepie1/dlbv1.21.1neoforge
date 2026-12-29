# Reproduction statique lots 5–6

Depuis la racine d'un répertoire de travail vide, à partir du commit source `4a22c83fe723d9952cd0d073c5b28d16ebf8a613` :

1. Décompresser `deliverables/rdflow_lots_01_11_revue.zip` dans `source/`.
2. Copier `scratch/rdflow_boucles_precieuses/plan_global_449.json` vers le même chemin relatif et copier `inventory.py` à la racine du répertoire de travail.
3. Copier `build.py`, `test.py`, `designs.py` dans `work/` et exécuter `PYTHONPATH=work python3 work/build.py` puis `PYTHONPATH=work python3 work/test.py`.
4. Pour contrôler facultativement la syntaxe GLSL ES 3.10 adaptée, installer `@webgpu/glslang` sous `/tmp/glsl-npm` et lancer le script `scratch/rdflow_30/check_shaders.cjs` avec les quatre JSON en arguments. Ce contrôle n'est pas un rendu WebGL/GPU et ne teste pas RD.

La sortie va dans `deliverables/rdflow_lots_05_06_symboles_precis/` et son ZIP associé. La compression ZIP peut dépendre de la version de Python et de la date des fichiers. Ces scripts ne lancent aucun modèle.
