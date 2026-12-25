# Reproduction statique — lots 1 et 2

Dans un dossier de travail distinct, depuis le dépôt et avec Python 3 :

```sh
mkdir -p travail/work travail/deliverables/rdflow_lots_01_02_soin_vert travail/scratch/rdflow_boucles_precieuses
cp scratch/rdflow_precis_01_02/*.py travail/work/
cp -r deliverables/rdflow_lots_01_02_soin_vert/. travail/deliverables/rdflow_lots_01_02_soin_vert/
cp scratch/rdflow_boucles_precieuses/plan_global_449.json travail/scratch/rdflow_boucles_precieuses/
cd travail
python3 work/build.py
python3 work/test.py
```

Le test compare les graphes, le correctif Blood Transfusion isolé, les niveaux présents, les couleurs et les fichiers ZIP ; il ne lance ni RD, ni GPU, ni Cloud. La syntaxe GLSL est vérifiée séparément avec `scratch/rdflow_30/check_shaders.cjs` et le paquet npm `@webgpu/glslang`, après adaptation vers ES 3.10 ; cela ne constitue pas une exécution des shaders.
