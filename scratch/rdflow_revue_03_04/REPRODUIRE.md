# Reproduction statique

À partir du dépôt, avec Python 3, `unzip`, NumPy et Pillow (et sans modifier le checkout), préparer un dossier de travail vide :

```sh
mkdir -p travail/source travail/work
cp scratch/rdflow_revue_03_04/*.py travail/work/
unzip deliverables/rdflow_lots_01_11_revue.zip -d travail/source
cp scratch/rdflow_boucles_precieuses/plan_global_449.json travail/plan.json
cd travail
python3 work/build.py
python3 work/test.py
```

Le test ne lance ni RD, ni GPU, ni Cloud. La syntaxe GLSL a aussi été vérifiée à l’aide de `scratch/rdflow_30/check_shaders.cjs` avec le paquet npm `@webgpu/glslang` ; le validateur adapte les shaders pour ES 3.10 et ne les exécute pas.
