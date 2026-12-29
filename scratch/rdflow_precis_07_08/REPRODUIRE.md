# Reproduire les lots 7–8 et le complément 5–6

Reproduction statique depuis le dépôt et le commit source `ae19df32b0e7bc3014711afd2c81ee333c2ca0a8`. Les commandes ci-dessous utilisent un répertoire de travail **séparé**, car le script écrit dans `deliverables/`.

1. Extraire à partir du commit : `deliverables/rdflow_lots_01_11_revue.zip`, `deliverables/rdflow_revue_lots_12_a_15/correctif_king_lot_08/lot_08_partie_01_king_corrige.json`, `scratch/rdflow_boucles_precieuses/plan_global_449.json`, `src/main/resources/assets/deep_lucky_block/lang/fr_fr.json` et `scratch/rdflow_30/check_shaders.cjs`. Décompresser le premier ZIP dans `source/`, puis remplacer `source/lot_08/lot_08_partie_01.json` par le JSON du correctif King.
2. Copier `inventory.py` à la racine du répertoire de travail et `designs.py`, `build.py`, `test.py` dans `work/`. Lancer `PYTHONPATH=work python3 work/build.py` puis `PYTHONPATH=work python3 work/test.py`.
3. Contrôle de syntaxe optionnel : installer `@webgpu/glslang` sous `/tmp/glsl-npm` puis appeler `node scratch/rdflow_30/check_shaders.cjs deliverables/rdflow_lots_07_08_revue_complete/lot_07/*.json deliverables/rdflow_lots_07_08_revue_complete/lot_08/*.json`. Il adapte les shaders en GLSL ES 3.10, sans les exécuter.

Pour le complément 5–6, utiliser un **autre** répertoire de travail : décompresser la même archive dans `source/`, extraire le plan et la langue française aux mêmes chemins, et extraire le dossier `deliverables/rdflow_lots_05_06_symboles_precis/` du commit source. Placer l’ancien `scratch/rdflow_precis_05_06/inventory.py` à la racine et les fichiers `complement_05_06.py` et `avant_05_06.py` dans `work/`, puis lancer `PYTHONPATH=work python3 work/complement_05_06.py`. Cela ajoute les deux rapports et reconstruit le ZIP sans modifier les JSON.

Aucun de ces scripts ne lance RD, un shader GPU, le jeu ou Cloud. Les ZIP peuvent différer en octets selon les dates des fichiers et la version de Python.
