from pathlib import Path
import json,shutil,zipfile,re
root=Path('deliverables/rdflow_lot_03_sans_clous');src=Path('deliverables/rdflow_lot_03_sans_clous_full')
assets=['reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']
for f in assets:shutil.copyfile(src/f,root/f)
index=json.loads(Path('scratch/rdflow_lot_03_sans_clous/index.json').read_text());items=json.loads(Path('scratch/rdflow_lot_03_sans_clous/ordre_lot_03.json').read_text())
text='''# Lot 03 — logos lisibles sans décoration en quatre coins

## Utilisation

Importe et exécute **séparément** chacun des trois JSON, un job à la fois. Les familles restent ensemble. Ce lot continue l’ordre des deux premiers : enchantements 061 à 090. Il produit 121 textures finales PNG 64 × 64 (aucun upscale enregistré). Des aperçus temporaires internes aux nœuds GLSL peuvent néanmoins être rapportés par Cloud.

| Partie | JSON | Enchantements | PNG finaux | Générations RD Flow | Liens UI estimés |
|---|---|---:|---:|---:|---:|
'''
for p in index:text+=f"| {p['part']:02d} | `{p['file']}` | {len(p['names'])} | {p['levels']} | {p['generators']} | {p['estimated_ui_links']} / 1000 |\n"
text+='''
Les liens estimés comptent une image par entrée et une image de sortie pour chaque shader, plus les PNG finaux, avec batch 1. C’est un calcul d’après le code ComfyUI GLSL consulté : **Cloud n’a pas été exécuté**, et le décompte réel peut dépendre de sa version. Les graphes restent volumineux et peuvent être lents à ouvrir ou à exécuter.

## Emblèmes et niveaux

Chaque grand emblème privilégie une **forme principale reconnaissable**, inspirée du nom ou de l’effet décrit dans le jeu, plutôt qu’une scène complexe. Par exemple, Lone Wolf demande une tête de loup blanc de face et Blaze Sanctuary une tête carrée de Blaze Minecraft. `CHOIX_DES_LOGOS.md` résume les 30 choix. Chaque enchantement a aussi un prompt pour un **petit sprite complémentaire** répété autour. `PROMPTS_ET_EFFETS.md` rassemble les descriptions de référence et les prompts complets en anglais utilisés par RD Flow. Les nœuds RD Flow permettent de les modifier avant exécution. Tree Felling et Lumberjack partagent la même base de famille, le même prompt et la seed ; la coloration et la progression diffèrent.

La position du grand emblème et des petits sprites varie selon le livre. Aucune disposition en cadre ou en clous aux quatre coins : les petits motifs forment des accents asymétriques. Conserver ce principe pour les lots suivants. En montant de niveau, l’emblème s’agrandit, les petits sprites augmentent en taille et passent de deux à trois, disposés asymétriquement hors des quatre coins, leur luminosité et les ombres évoluent ; des auras progressives sont prévues pour certains enchantements. **Blaze Sanctuary n’a qu’un niveau** dans le registre et n’a donc pas de progression entre niveaux. Les auras sont des images fixes, pas des animations.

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
choices=[
 ('brutal','Masse d’armes à pointes, massive'),('mighty_strike','Poing puissant de face'),
 ('sighing_strike','Épée spectrale au visage de fantôme'),('flint_strike','Silex et étincelle'),
 ('poison_scar','Trois griffures empoisonnées'),('predators_scent','Museau et truffe de prédateur'),
 ('sense','Œil de détection'),('desperate_kill','Cœur rouge brisé'),
 ('food_power_strike','Pilon de viande'),('devour','Mâchoire ouverte aux grandes dents'),
 ('experience_harvest','Orbe d’expérience vert'),('blaze_sanctuary','Tête carrée de Blaze Minecraft, de face'),
 ('straight_punch_gauntlet','Poing de gantelet de face'),('lone_wolf','Tête de loup blanc de face'),
 ('mass_slaughter','Crâne frontal marqué d’une entaille'),('sluggish_weakness','Horloge brisée et flèche vers le bas'),
 ('heavy_slow_hit','Marteau incliné vers le bas'),('duelists_mastery','Deux épées de duel croisées'),
 ('blazing_trauma','Blessure enflammée'),('blazing_soul_sweep','Grand croissant de feu des âmes bleu'),
 ('sweeping_strike','Épée et arc de frappe'),('sweeping_slash','Croissant de taille argenté'),
 ('agony_breaker','Bouclier fendu'),('focused_ambush','Cœur intact touché en son centre'),
 ('cavalier','Tête de cheval casquée'),('leader','Drapeau de commandement couronné'),
 ('peerless','Épée dorée à garde en couronne'),('poison_fang','Grand croc et goutte de venin'),
 ('tree_felling','Arbre au tronc entaillé'),('lumberjack','Même arbre familial au tronc entaillé')]
assert [n for n,_ in choices]==[e['enchantment'] for e in items]
choice_text='# Lot 03 corrigé — choix des logos\n\nUne silhouette dominante par grand emblème ; les petits sprites et les prompts complets sont décrits dans `PROMPTS_ET_EFFETS.md`. Le rendu final par RD Flow reste à vérifier.\n\n| Enchantement | Grand logo demandé |\n|---|---|\n'
choice_text+=''.join(f'| `{n}` | {c} |\n' for n,c in choices)
(root/'CHOIX_DES_LOGOS.md').write_text(choice_text)

zpath=Path('deliverables/rdflow_lot_03_sans_clous.zip')
with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in ['LISEZ-MOI.md','CHOIX_DES_LOGOS.md','PROMPTS_ET_EFFETS.md']+[p['file'] for p in index]+assets:z.write(root/f,'lot_03/'+f)
with zipfile.ZipFile(zpath) as z:
 assert z.testzip() is None and len(z.namelist())==10
 for p in index:assert json.loads(z.read('lot_03/'+p['file']))==json.loads((root/p['file']).read_text())
print('PASS archive',zpath,zpath.stat().st_size,'bytes',len(z.namelist()),'files')
