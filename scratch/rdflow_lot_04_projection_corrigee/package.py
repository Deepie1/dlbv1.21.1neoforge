from pathlib import Path
import json,re,shutil,zipfile
root=Path('deliverables/rdflow_lot_04_projection_corrigee');src=Path('deliverables/rdflow_lot_04_projection_corrigee_full')
assets=['reference_livre_64.png','couverture_aplatie_64_estimee.png','masques_livre_couverture_bande_boucle.png','masques_pages_ombres_aura.png']
for f in assets:shutil.copyfile(src/f,root/f)
index=json.loads(Path('scratch/rdflow_lot_04_projection_corrigee/index.json').read_text());items=json.loads(Path('scratch/rdflow_lot_04_projection_corrigee/ordre_lot_04.json').read_text())
choices=[('vein_miner','Pioche et minerai turquoise'),('extracting','Même base familiale : pioche et minerai turquoise'),('core_harvesting','Bloc de roche noire à cœur violet'),('molten','Lingot doré et bord fondu'),('burrowing','Entrée de tunnel'),('shovel_halberd','Pelle-hallebarde'),('heavy_hit','Lourde tête de pelle frappant vers le bas'),('armor_pry','Plastron fendu'),('shovel_blade','Pelle à tranchant affûté'),('scooping','Pelle contenant une pépite'),('snow_remover','Flocon traversé par une pelle'),('phasing_bolts','Flèche traversant une plaque translucide'),('storm_strike','Pointe de flèche à éclair'),('delay','Horloge et pointe de flèche'),('sniper','Lunette de visée'),('fan_volley','Trois flèches en éventail'),('chaos','Spirale chaotique'),('chaos_entropy','Spirale violette brisée'),('chaos_nexus','Orbe et ramifications'),('chaos_rupture','Disque violet déchiré'),('prismatic_brand','Prisme multicolore'),('timber_arrow','Flèche en bois aux racines'),('miasma_arrow','Flèche et volute toxique verte'),('cinder_volley','Pointe de flèche enflammée'),('sandburst_shot','Pointe de flèche et éclat de sable'),('piercing_barb','Grand fer de flèche barbelé'),('riptide_barb','Fer de flèche et vague bleue'),('voltaic_shot','Pointe de flèche à éclair ramifié'),('radiant_bolt','Pointe de flèche dorée et croix de soin'),('bloodletting_bolt','Pointe de flèche et goutte de sang')]
assert [n for n,_ in choices]==[e['enchantment'] for e in items]
byname={e['enchantment']:e for e in items}
summary='# Lot 04 — logos et dimensions par enchantement\n\nLes pourcentages sont les valeurs configurées, relatives à **chaque côté** de la couverture à plat. La boîte finale est arrondie à une grille de 64 cases et le dessin réel peut être plus petit. Dans le JSON, modifier le nœud `taille du logo (% de chaque côté, 40 à 90)` pour ajuster les niveaux de cet enchantement. Les prompts complets sont dans `PROMPTS_ET_EFFETS.md`.\n\n| Enchantement | Grand logo demandé | Valeur | Boîte sur 64 |\n|---|---|---:|---:|\n'+''.join(f"| `{n}` | {c} | {byname[n]['logo_percent']} % | {byname[n]['logo_size']} × {byname[n]['logo_size']} |\n" for n,c in choices)

(root/'CHOIX_DES_LOGOS.md').write_text(summary)
prompts='# Effets de référence et prompts RD Flow 64 — lot 04\n\nLes effets viennent des textes anglais du jeu. Le grand emblème et le sprite complémentaire ont chacun un calcul RD Flow séparé. Les membres de la famille Vein Miner / Extracting partagent les mêmes deux bases. Les prompts ne garantissent pas le résultat du modèle.\n'
for e in items:
 desc=re.sub('§.','',e['effect_description'])
 prompts+=f"\n## {e['index']:03d} — {e['enchantment']}\n\n**Effet dans le jeu :** {desc}\n\n**Grand emblème :** {e['central_prompt']}\n\n**Petit sprite :** {e['minor_prompt']}\n"
(root/'PROMPTS_ET_EFFETS.md').write_text(prompts)
diagnostic='''# Diagnostic des logos du lot précédent

Ce diagnostic est **statique** : nous n’avons ni les PNG issus de tes générations RD Flow ni les textures finales correspondantes. Les causes ci-dessous sont plausibles et, pour les deux premières, observables dans la construction du workflow ; on ne peut pas attribuer un logo précis sans comparer ses deux images.

1. **Palette fortement limitée.** Le workflow précédent envoyait trois couleurs à `RDFlow64Generate` pour les logos et petits motifs. Le nœud officiel indique qu’une palette fournie verrouille chaque pixel à ces couleurs. Cela peut priver un visage ou un objet de nuances distinctes ; ce n’est pas une preuve que chaque dessin raté vient de là. Dans le lot 04, les deux générateurs laissent `palette` vide : le modèle choisit ses couleurs à partir du prompt, tandis que la couleur unie de couverture reste réglée séparément.
2. **Éléments protégés au milieu.** Le bandeau et la boucle sont volontairement dessinés au-dessus et masquent les motifs à leur emplacement. Avec un grand visage centré, cela peut cacher les yeux ou le nez. Dans cette version, la taille varie selon l’enchantement : une boîte plus grande peut augmenter le risque que le bandeau masque un détail central, tandis qu’une petite boîte risque de perdre des détails après projection nearest. Le résultat réel n’a pas été rendu ni évalué visuellement.
3. **Recadrage sensible à un pixel parasite.** L’ancien recadrage utilisait toute la boîte opaque, donc un point isolé pouvait agrandir artificiellement la boîte et réduire le sujet. Le nouveau recadrage ignore les pixels isolés pour calculer la boîte quand un groupe connecté existe, tout en gardant un repli pour un sujet réduit à un pixel. Un groupe parasite connecté peut encore influencer le recadrage, et des détails isolés extérieurs peuvent être coupés. Si RD Flow renvoie une image vide, le montage ne peut pas inventer un logo.
4. **Prompts et déformation.** Les anciens prompts mêlaient des instructions et de nombreuses interdictions. Les nouveaux décrivent les objets au présent, leurs formes, couleurs et matières, sur fond transparent, avec 120–200 mots selon les indications du nœud officiel. Cela ne garantit pas que RD Flow suivra le texte ni qu’un objet restera reconnaissable après projection isométrique.
5. **Correspondance des masques.** Les fichiers Cloud nommés par hash dans le JSON d’origine ne sont pas disponibles ici. Les quatre PNG fournis sont les ressources locales utilisées jusque-là, mais leur identité avec les fichiers Cloud hachés n’est pas prouvée. Une mauvaise association image/masque peut fausser ou supprimer une partie du motif.

La projection actuelle échantillonne directement les deux sprites normalisés, sans rasteriser le montage à plat avant projection. Le recadrage/normalisation reste une étape distincte 64×64 : un redimensionnement nearest peut encore perdre des détails. La transformation de la couverture reste approximative, sans validation sur une mire réelle.

La sortie `rgba` (slot 3) de RD Flow est bien celle qui alimente chaque branche de logo et de petit sprite : le calcul du logo n’est pas remplacé par une forme inventée par le shader. Les shaders font le recadrage et le montage. Le format et la syntaxe ont été vérifiés hors ligne, **pas le GPU, RD Flow ni Cloud**.

Pour identifier un cas réel, comparer dans l’interface l’image RGBA sortant du nœud `sprite motif` à la texture finale du même enchantement et niveau : si le motif est déjà absent ou mal formé en sortie RD, le problème est avant le montage ; s’il est bon en sortie RD mais coupé ensuite, inspecter recadrage, bandeau et masques. Les aperçus GLSL sont temporaires ; aucune sauvegarde d’image intermédiaire n’a été ajoutée au workflow.

Sources du comportement étudié : [nœud RD Flow 64](https://github.com/Retro-Diffusion/rd-flow-64/blob/5ba5abdb5f07f8fe0c5a292c25b36a18a984d85b/comfy_nodes.py), [règles de description RD Flow](https://github.com/Retro-Diffusion/rd-flow-64/blob/5ba5abdb5f07f8fe0c5a292c25b36a18a984d85b/rdflow/prompting.py), [nœud GLSL ComfyUI examiné](https://github.com/Comfy-Org/ComfyUI/blob/ef507153a6b96c22e0ba98ceec824682c61d70fb/comfy_extras/nodes_glsl.py).
'''
(root/'DIAGNOSTIC.md').write_text(diagnostic)
text='''# Lot 04 — projection directe et taille de logo réglable

## Importer

Exécute **séparément** les deux JSON. Les deux réunis couvrent les enchantements 091–120 et produisent **84 textures finales PNG 64×64**. Aucun upscale ni image intermédiaire n’est enregistré ; le nœud GLSL peut toutefois rapporter des aperçus temporaires. Les six enchantements déclarés à un seul niveau n’ont pas de progression entre niveaux.

| Partie | JSON | Enchantements | PNG finaux | Générations RD Flow | Liens UI estimés |
|---|---|---:|---:|---:|---:|
'''
for p in index:text+=f"| {p['part']:02} | `{p['file']}` | {len(p['names'])} | {p['levels']} | {p['generators']} | {p['estimated_ui_links']} / 1000 |\n"
text+='''
L’estimation compte chaque image d’entrée et de sortie UI de chaque shader, plus les PNG finaux, batch 1, selon la version du nœud GLSL étudiée. **Le comptage réel et la vitesse Cloud n’ont pas été testés.**

## Comment sont obtenus les logos

Le grand sujet est dessiné par **un nœud RD Flow 64 dédié**, à partir de son prompt détaillé ; un **autre nœud RD Flow** génère son petit sprite thématique. Ensuite seulement, les shaders recentrent les deux puis les échantillonnent directement sur la couverture, sans image intermédiaire de montage à plat. La famille `vein_miner` / `extracting` partage les mêmes deux générateurs, prompt et seed, pour conserver sa base commune ; leurs sorties et paramètres restent distincts.

Une valeur de **40 à 90 % par côté**, définie pour chaque enchantement, règle la boîte de son grand logo ; cette valeur reste identique d’un niveau à l’autre. Elle est modifiable dans le nœud `taille du logo (% de chaque côté, 40 à 90)` de l’enchantement concerné. Le shader borne la valeur entre 40 et 90, puis l’arrondit à 26–57 cases sur 64. Le pourcentage concerne la boîte, pas la surface effectivement dessinée. Le bandeau reste protégé et peut masquer des détails. Le nœud `décalage vertical du logo` est partagé par tous les niveaux : il vaut -4 par défaut, 0 centre la boîte et les valeurs négatives la remontent, entre -12 et +12. Les bords contraignent le déplacement pour garder la boîte dans la grille. Deux à trois petits sprites sont placés asymétriquement, jamais en cadre de quatre coins. D’un niveau à l’autre, ce sont les petits sprites, leur placement, la luminosité, les ombres et certaines auras qui évoluent ; la taille du grand logo ne change pas. Les auras sont fixes, pas animées.

Seed **1002**, RD Flow 64 natif, batch 1, 16 étapes. Les champs palette des logos et petits sprites sont vides afin que RD Flow choisisse des nuances ; le fond de couverture reste uni et sa couleur est réglée séparément. `CHOIX_DES_LOGOS.md` résume les sujets, `PROMPTS_ET_EFFETS.md` donne les prompts complets, et `DIAGNOSTIC.md` explique les causes possibles des logos précédents.

## Coût, ressources et limites

Il y a **64 générations RD Flow potentiellement payantes** : 29 logos, 29 petits sprites et 6 auras. Le coût réel est inconnu ; vérifie-le avant chaque exécution. Les deux jobs peuvent aussi entraîner plusieurs chargements de modèle. Aucune dépense ni exécution Cloud n’a été engagée ici.

Les trois images nécessaires sont le livre original et les deux masques RGB ; si Cloud ne retrouve pas les noms hachés des `LoadImage`, recharge les PNG correspondants. Les ressources locales fournies ne sont pas nécessairement identiques aux fichiers Cloud d’origine : leur identité n’a pas été démontrée. La quatrième image de couverture à plat est incluse à titre de référence seulement, elle n’est plus utilisée par le workflow.

Liaisons, familles, sorties, génération séparée, alpha RGBA et masques ont été contrôlés statiquement ; le recadrage et les placements ont été testés sur des données synthétiques. Les shaders ont été compilés après adaptation GLSL ES 3.10. **Aucune inférence RD Flow, exécution GPU ni validation visuelle ou Cloud n’a été effectuée.** La lisibilité réelle, les couleurs, la progression et le décompte exact restent à vérifier ; un logo vide en sortie RD reste vide.

## Répartition
'''
for p in index:text+=f"\n### Partie {p['part']:02}\n\n"+''.join(f'- `{n}`\n' for n in p['names'])
(root/'LISEZ-MOI.md').write_text(text)
zpath=Path('deliverables/rdflow_lot_04_projection_corrigee_emblemes.zip')
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in ['LISEZ-MOI.md','DIAGNOSTIC.md','CHOIX_DES_LOGOS.md','PROMPTS_ET_EFFETS.md']+[p['file'] for p in index]+assets:z.write(root/f,'lot_04/'+f)
with zipfile.ZipFile(zpath) as z:
 assert z.testzip() is None and len(z.namelist())==10
 for p in index:assert json.loads(z.read('lot_04/'+p['file']))==json.loads((root/p['file']).read_text())
print('PASS archive',zpath,zpath.stat().st_size,'bytes',len(z.namelist()),'files')
