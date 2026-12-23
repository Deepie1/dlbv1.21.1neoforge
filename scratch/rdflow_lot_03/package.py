from pathlib import Path
import json,shutil,zipfile,re
root=Path('deliverables/rdflow_lot_03');src=Path('deliverables/rdflow_lot_03_full')
assets=['reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']
for f in assets:shutil.copyfile(src/f,root/f)
index=json.loads(Path('scratch/rdflow_lot_03/index.json').read_text());items=json.loads(Path('scratch/rdflow_lot_03/ordre_lot_03.json').read_text())
text='''# Lot 03 — 30 enchantements, grands emblèmes et petits sprites

## Utilisation

Importe et exécute **séparément** chacun des trois JSON, un job à la fois. Les familles restent ensemble. Ce lot continue l’ordre des deux premiers : enchantements 061 à 090. Il produit 121 textures finales PNG 64 × 64 (aucun upscale enregistré). Des aperçus temporaires internes aux nœuds GLSL peuvent néanmoins être rapportés par Cloud.

| Partie | JSON | Enchantements | PNG finaux | Générations RD Flow | Liens UI estimés |
|---|---|---:|---:|---:|---:|
'''
for p in index:text+=f"| {p['part']:02d} | `{p['file']}` | {len(p['names'])} | {p['levels']} | {p['generators']} | {p['estimated_ui_links']} / 1000 |\n"
text+='''
Les liens estimés comptent une image par entrée et une image de sortie pour chaque shader, plus les PNG finaux, avec batch 1. C’est un calcul d’après le code ComfyUI GLSL consulté : **Cloud n’a pas été exécuté**, et le décompte réel peut dépendre de sa version. Les graphes restent volumineux et peuvent être lents à ouvrir ou à exécuter.

## Emblèmes et niveaux

Chaque enchantement possède un prompt dédié au **grand emblème central**, inspiré de son effet décrit dans le jeu, et un autre prompt pour un **petit sprite complémentaire** répété autour. `PROMPTS_ET_EFFETS.md` rassemble les descriptions de référence et les prompts complets en anglais utilisés par RD Flow. Les nœuds RD Flow permettent de les modifier avant exécution. Tree Felling et Lumberjack partagent la même base de famille, le même prompt et la seed ; la coloration et la progression diffèrent.

La position du grand emblème et l’ordre des petits sprites varient selon le livre. En montant de niveau, l’emblème s’agrandit, les petits sprites augmentent en taille et passent de deux jusqu’à quatre, leur luminosité et les ombres évoluent ; des auras progressives sont prévues pour certains enchantements. **Blaze Sanctuary n’a qu’un niveau** dans le registre et n’a donc pas de progression entre niveaux. Les auras sont des images fixes, pas des animations.

Projection derrière les masques de couverture, bandeau, boucle et pages ; ces éléments sont protégés. Le recadrage et la projection nearest peuvent faire perdre des petits détails. La couverture redressée est approximative : 195 cases sur 256 observées et 61 estimées.

## Coût et configuration

RD Flow 64 natif, seed **1002**, 16 étapes, batch 1, images transparentes. Il y a **64 générations RD Flow** au total : 29 grands emblèmes et 29 petits sprites (la famille Tree Felling/Lumberjack partage sa base), plus 6 sprites d’aura. Ces générations sont potentiellement payantes ; les jobs séparés peuvent entraîner plusieurs chargements et démarrages. Vérifie le coût Cloud avant de les lancer : le coût réel n’est pas connu ici.

Les quatre PNG joints sont les ressources utilisées auparavant. Les noms hachés du workflow Cloud d’origine restent dans les nœuds `LoadImage`. Si les images ne sont pas retrouvées, recharge et sélectionne les PNG correspondants ; leur identité avec les fichiers hachés du Cloud n’a pas été démontrée.

## Contrôles et limites

Liaisons, couverture des niveaux, paramètres et conservation des familles ont été vérifiés hors ligne. Les placements ont été testés avec des formes synthétiques, et la syntaxe des shaders après adaptation GLSL ES 3.10. **Aucune inférence RD Flow, exécution GPU ni validation Cloud ou visuelle n’a été effectuée.** Les prompts ne garantissent pas que l’IA dessinera fidèlement les emblèmes ni que les petits sprites ou auras resteront visibles après projection : un vrai rendu devra le confirmer.

## Contenu par partie
'''
for p in index:
 text+=f"\n### Partie {p['part']:02d}\n\n"+''.join(f'- `{n}`\n' for n in p['names'])
(root/'LISEZ-MOI.md').write_text(text)
prompts='# Effets de référence et prompts complets — lot 03\n\nDescriptions reprises des textes anglais du jeu ; les prompts sont ceux placés dans les nœuds RD Flow. Les variantes d’une même famille peuvent partager le même générateur.\n'
for e in items:
 desc=re.sub('§.','',e['effect_description'])
 prompts+=f"\n## {e['index']:03d} — {e['enchantment']}\n\n**Effet dans le jeu :** {desc}\n\n**Grand emblème :** {e['central_prompt']}\n\n**Petit sprite :** {e['minor_prompt']}\n"
(root/'PROMPTS_ET_EFFETS.md').write_text(prompts)
zpath=Path('deliverables/rdflow_lot_03_emblemes.zip')
with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in ['LISEZ-MOI.md','PROMPTS_ET_EFFETS.md']+[p['file'] for p in index]+assets:z.write(root/f,'lot_03/'+f)
with zipfile.ZipFile(zpath) as z:
 assert z.testzip() is None and len(z.namelist())==9
 for p in index:assert json.loads(z.read('lot_03/'+p['file']))==json.loads((root/p['file']).read_text())
print('PASS archive',zpath,zpath.stat().st_size,'bytes',len(z.namelist()),'files')
