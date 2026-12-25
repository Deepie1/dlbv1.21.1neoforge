# Reproduction — lots 3 et 4

Dans un dossier de travail distinct, avec Python 3, NumPy et Pillow installés :

```sh
mkdir -p travail/source travail/work
cp scratch/rdflow_precis_03_04/*.py travail/work/
cp -r deliverables/rdflow_revue_lots_03_04/. travail/source/
cp scratch/rdflow_boucles_precieuses/plan_global_449.json travail/plan.json
cd travail
python3 work/projection_demo.py
python3 work/build.py
python3 work/test.py
```

La démonstration est un dessin synthétique et une simulation CPU, pas un rendu RD ou GPU. Le contrôle GLSL est séparé et utilise `scratch/rdflow_30/check_shaders.cjs` ainsi que `@webgpu/glslang` ; il adapte la syntaxe en ES 3.10 et n’exécute pas le shader.
