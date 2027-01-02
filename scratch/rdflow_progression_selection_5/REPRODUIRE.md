# Reproduction — progression des cinq enchantements

Le builder part du ZIP publié au commit `8d185d44d47b65197fa15f9bf7a0a6ea7f8546a4`, ne modifie que son graphe extrait et écrit des sorties dans un répertoire de travail séparé. Depuis la racine du dépôt :

```sh
export RDFLOW_PROGRESSION_ROOT=/tmp/rdflow_repro_selection_5
mkdir -p "$RDFLOW_PROGRESSION_ROOT/source"
git show 8d185d44d47b65197fa15f9bf7a0a6ea7f8546a4:deliverables/rdflow_selection_5_corriges_avec_ressources.zip > "$RDFLOW_PROGRESSION_ROOT/source.zip"
unzip -q "$RDFLOW_PROGRESSION_ROOT/source.zip" -d "$RDFLOW_PROGRESSION_ROOT/source"
python3 scratch/rdflow_progression_selection_5/build.py
sha256sum "$RDFLOW_PROGRESSION_ROOT/result/rdflow_selection_5_progression.json" "$RDFLOW_PROGRESSION_ROOT/result/rdflow_selection_5_progression_avec_ressources.zip"
```

SHA-256 attendus : JSON `d0e5d68062ffa6fdf453c3079042488f996c69d479707b269ded0eea8642fb22`, ZIP `144b6cbef538023e4bb7c7bef88ca607d6978945f6a1ac62b3b27618893db702`.

Le contrôle `geometry.py` requiert Pillow ; il teste sur les masques fournis la présence des marques en supposant un rectangle opaque central hypothétique, pas un sprite RD réel. Le contrôle GLSL peut utiliser `scratch/rdflow_30/check_shaders.cjs` avec `@webgpu/glslang` installé au chemin qu’il attend ; il adapte le code à ES 3.10 et ne simule pas un GPU. Aucun rendu RD Flow ni test en jeu n’a été exécuté.
