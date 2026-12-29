#!/usr/bin/env python3
"""Review lot 15, preserving shared families, without running RD or GPU."""
from pathlib import Path
import contextlib,io,runpy,json,csv,re,collections,shutil,zipfile
from designs import DESIGNS,COLORS,AURAS,OLD_MOTIFS,OLD_AURAS
with contextlib.redirect_stdout(io.StringIO()):env=runpy.run_path('inventory.py')
plan,inv,prev,cr=map(env.__getitem__,('plan','inv','prev','cr'))
src=Path('source');root=Path('deliverables');out=root/'rdflow_lot_15_revue_complete';out.mkdir(parents=True,exist_ok=True)
files=sorted(src.glob('lot_15/lot_15_partie_*.json'));wfs={str(p):json.loads(p.read_text()) for p in files}
families=()
canon=lambda i:i
assert len(files)==2 and set(inv)==set(range(421,450)) and set(DESIGNS)=={canon(i) for i in inv}
assert set(AURAS)=={i for i,e in inv.items() if e['aura']}
for f in families:assert len({inv[i]['main'] for i in f})==1 and len({inv[i]['minor'] for i in f})==1
FAMILY_CHOICES={}

lang=json.loads(Path('src/main/resources/assets/deep_lucky_block/lang/fr_fr.json').read_text())
# Static source observations supplement the language text and are not runtime tests.
CODE_NOTES={
421:'Le handler fait apparaître un calmar au niveau I, puis un Noyé ou un Gardien à partir du niveau II dans cette branche ; l’image ne montre que le calmar.',
422:'Le handler annule la prise sur un tirage de 12 % par niveau plafonné à 90 %, use la canne et joue un son ; aucune prise n’a été simulée.',
423:'Le handler crée un Noyé ou un Gardien selon une probabilité 6 × niveau + 2 %, plafonnée à 60 %.',
424:'Sous l’eau le handler retire de l’air ; sinon il enflamme le pêcheur. Ce sont deux branches exclusives, non deux effets simultanés.',
425:'Dans FishingTridentElytraHandler, la transmission générique écrit slb_homing alors que le guidage lit slb_homing_trident ; aucune écriture de cette dernière clé n’a été trouvée dans les sources Java du commit. Risque d’effet inactif à vérifier en jeu ; le dessin illustre l’intention déclarée.',
426:'Le choc s’applique à une cible dans l’eau, sous la pluie à sa position ou en feu ; l’éclair éventuel est conditionné à cette même branche.',
427:'Le handler rappelle le trident suivi à la position de l’œil lors du clic droit main vide ; le prompt distingue ce rappel du retour explosif.',
428:'Le handler enflamme la cible touchée pour trois secondes par niveau ; la flamme est placée sur la cible dans le motif.',
429:'Le handler applique une poussée aux entités proches de l’impact et produit des particules de vent ; cette branche ne détruit pas les blocs.',
430:'Le handler calcule la direction cible-vers-porteur et impose une vitesse à la cible touchée. La valeur annoncée de 20 blocs n’est pas déductible de cette seule formule de vitesse.',
431:'Deux branches de traction coexistent : une sur impact d’entité pour les voisins, et une branche générale ciblant les entités dans l’eau ; une entité aquatique peut être concernée par les deux. Interaction à tester en jeu.',
432:'La description annonce 2, 3 ou 5 monstres ; la boucle de ce handler plafonne à 1 + niveau, soit 2, 3 ou 4 aux niveaux I–III. La propagation exige la pluie ; aucune correction de code du jeu n’est incluse.',
433:'Le handler programme des dégâts de 2 à intervalles de 20 ticks tant que la cible est en vie ; les trois marques ne sont pas un chronomètre exact.',
434:'La branche bloc crée de l’eau seulement dans la case adjacente libre, puis programme son retrait si cette case contient encore de l’eau.',
435:'La branche exige un impact sur bloc et une distance de chute positive ; elle remet cette distance à zéro et propulse le porteur vers le haut.',
436:'Le traitement de retour vérifie la proximité du propriétaire, puis repousse les monstres alentour avec une onde de vent ; il ne détruit pas le terrain dans cette branche.',
437:'Le traitement de retour peut blesser le propriétaire près du trident avec une probabilité de 12 % par niveau plafonnée à 90 %.',
438:'La branche de création du trident teste la pluie et peut faire apparaître un éclair à la position du porteur.',
439:'La branche active sous l’eau ajoute une vitesse vers le bas et retire de l’air périodiquement lorsque le trident est tenu.',
440:'En vol plané et sous le seuil de vitesse du handler, celui-ci applique un léger multiplicateur et émet des particules de sillage.',
441:'Le handler multiplie la vitesse par 0,82 chaque tick de vol lorsque le porteur est accroupi ; le signe de frein ne représente pas séparément les axes.',
442:'Le déploiement exige quatre blocs de chute, des ailes utilisables, et que le joueur ne soit ni accroupi ni dans l’eau.',
443:'Le modificateur d’attribut ajoute trois points d’armure par niveau pour les élytres équipées ; les plaques ne chiffrent pas le bonus.',
444:'Pendant le vol, utiliser une fusée ajoute une poussée dans le regard et repousse les monstres proches dans le handler.',
445:'Le handler applique un multiplicateur selon le niveau tant que la vitesse est sous son seuil et émet un sillage ; les traînées ne chiffrent pas le bonus.',
446:'Le handler vérifie des blocs solides sous le joueur et applique une légère multiplication de vitesse selon le niveau.',
447:'Le handler ajoute une dérive horizontale aléatoire périodique, renforcée en cas d’orage.',
448:'Pendant le vol, le handler use les élytres toutes les 20 ticks de 1 + niveau ; la fissure ne montre pas le compteur.',
449:'Pendant le vol et sous l’orage, le handler effectue un tirage toutes les 100 ticks et peut faire apparaître la foudre sur le joueur.',
}

def clean(s):return re.sub(r'§.', '', s).replace('• ','',1)
def update(n,key,value):
 n['widgets_values'][0]=value
 if n.get('widgets_values_named') is not None:n['widgets_values_named'][key]=value
def caption(layout):
 return ('Single flat Minecraft inventory pixel-art icon on a transparent 64 by 64 canvas. '+layout+' '
 'Design as if on a 16 by 16 grid with chunky square-stepped 4 by 4 pixel blocks; important strokes and tool shafts are at least two grid cells thick. '
 'The listed shapes occupy most of the canvas, with a clear margin and no cropped tips. Use clear simple material colors, a thick dark outline and at most one simple highlight per object. '
 'Keep objects distinct even when they touch. Draw only the listed shapes. No scene, extra object, decorative dots, frame, labels, tiny textures, smooth gradients, blur or antialiasing.')
def aura_caption(i):
 colors,shape,_=AURAS[i]
 return ('Create one 64 by 64 Minecraft-like pixel-art magical energy effect on a transparent canvas around the empty silhouette of an isometric closed book; do not draw the book. '
 +shape+' Palette: '+colors+'. Place energy outside the empty central book area. Use square-stepped pixels and irregular natural silhouettes with transparent gaps; let wisps and particles fade by alpha toward the outside, leaving a fully transparent margin before every canvas edge. '
 'No opaque background, hard square frame, solid ring, blur, labels, extra emblem, creature, weapon or book. The output is energy, not an icon.')
sat_re=re.compile(r'(?m)^[ \t]*\{vec4 v=sampleBox\(u_image2,p,vec3\([^\n]*\}\n')
main_nodes={e['main']:canon(i) for i,e in inv.items()};assert len(main_nodes)==29
aura_nodes={e['auranode']:i for i,e in inv.items() if e['aura']};assert len(aura_nodes)==29
band_nodes={};oldprompt={};oldaura={}
for i,e in inv.items():
 f,g=e['main'];w=wfs[f];ns={n['id']:n for n in w['nodes']};ls={l[0]:l for l in w['links']};oldprompt[i]=ns[g]['widgets_values'][0]
 if i in AURAS:oldaura[i]=ns[e['auranode'][1]]['widgets_values'][0]
 if i in COLORS:
  sv=next(n for n in w['nodes'] if n['type']=='SaveImage' and int(n['title'][:3])==i);b=prev(prev(sv,'images',ns,ls),'images.image0',ns,ls);bn=prev(b,'ints.u_int1',ns,ls);band_nodes[(f,bn['id'])]=i
assert len(band_nodes)==len(COLORS)==29
stats=collections.Counter();parts=[]
for f,w in wfs.items():
 p=Path(f)
 for n in w['nodes']:
  key=(f,n['id']);title=n.get('title','');m=re.match(r'^(\d{3})\s',title);ix=int(m[1]) if m else None
  if key in main_nodes:update(n,'caption',caption(DESIGNS[main_nodes[key]][0]));stats['generateurs_motif']+=1
  if key in aura_nodes:update(n,'caption',aura_caption(aura_nodes[key]));stats['generateurs_aura']+=1
  if key in band_nodes:n['widgets_values'][0]=int(COLORS[band_nodes[key]][0][1:],16);stats['fils_recolores']+=1
  if n['type']=='GLSLShader' and 'composition couverture et livre' in title:
   old=n['widgets_values'][0];code,num=sat_re.subn('',old)
   if num:
    stats['compositions_epurees']+=1;stats['satellites_retires']+=num;update(n,'fragment_shader',code)
    assert old[old.index('vec2 mapflat('):]==code[code.index('vec2 mapflat('):]

 d=out/p.parent.name;d.mkdir(exist_ok=True);(d/p.name).write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
 cnt=collections.Counter(n['type'] for n in w['nodes']);est=cnt['SaveImage']+sum(1+sum(x['name'].startswith('images.image') and x.get('link') is not None for x in n.get('inputs',[])) for n in w['nodes'] if n['type']=='GLSLShader');assert est<=850
 parts.append({'fichier':str((d/p.name).relative_to(out)),'png':cnt['SaveImage'],'generateurs':cnt['RDFlow64Generate'],'liens_ui_estimes':est})
assert stats['generateurs_motif']==29 and stats['generateurs_aura']==29 and stats['fils_recolores']==29,stats
res=out/'ressources';res.mkdir(exist_ok=True)
for p in (src/'ressources').iterdir():shutil.copyfile(p,res/p.name)
rows=[]
for i,e in sorted(plan.items()):
 name=e['enchantment'];d=DESIGNS[canon(i)];choice,limit=FAMILY_CHOICES.get(i,(d[1],d[2]));old=inv[i]['band'];new=int(COLORS[i][0][1:],16) if i in COLORS else old
 mech=clean(lang.get(f'enchantment.deep_lucky_block.{name}.desc','DESCRIPTION ABSENTE'));assert mech!='DESCRIPTION ABSENTE',name
 rows.append(dict(index=i,lot=e['lot'],enchantement=name,mecanique_source=mech,note_code=CODE_NOTES.get(i,'Description de langue utilisée ; aucun écart particulier affirmé ici.'),motif_avant_resume=OLD_MOTIFS[i],motif_avant_prompt=oldprompt[i],motif_apres_prompt=caption(d[0]),choix=choice,limite=limit,base_commune=plan[canon(i)]['enchantment'],couverture=f"#{inv[i]['cover']:06X}",fil_avant=f'#{old:06X}',fil_apres=f'#{new:06X}',contraste_avant=f"{cr(inv[i]['cover'],old):.2f}",contraste_apres=f"{cr(inv[i]['cover'],new):.2f}",choix_fil=COLORS[i][1] if i in COLORS else 'fil conservé',aura_avant_resume=OLD_AURAS.get(i,'aucune aura active'),aura_avant_prompt=oldaura.get(i,'aucune aura active'),aura_apres_prompt=aura_caption(i) if i in AURAS else 'aucune aura active',aura_choix=AURAS[i][2] if i in AURAS else 'aucune aura active dans les niveaux fournis',niveaux_aura=','.join(map(str,sorted(inv[i]['aura']))),niveaux=len(inv[i]['levels'])))
with (out/'REVUE_29.csv').open('w',encoding='utf8',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
def shortprompt(s):
 # Preserve exact source prompt rather than claiming anything about rendered pixels.
 return s
lines=['# Revue complète — lot 15','','Cette revue compare les **consignes des workflows**, pas des images rendues. Les mécaniques sont les descriptions françaises du dépôt source, non un test en jeu. Les prompts avant et après exacts sont aussi dans `REVUE_29.csv`.','', 'Les 29 enchantements ont chacun leur générateur de motif propre dans la source. Les remarques de code identifient des écarts examinés, sans prétendre remplacer un test en jeu.','']
for r in rows:
 lines += [f"## {r['index']} — {r['enchantement']}",'',f"- **Mécanique déclarée :** {r['mecanique_source']}",f"- **Contrôle du code :** {r['note_code']}",f"- **Motif précédemment demandé :** {r['motif_avant_resume']}",f"- **Motif demandé maintenant :** {r['choix']} *Consigne exacte :* {DESIGNS[canon(int(r['index']))][0]}",f"- **Limite :** {r['limite']}",f"- **Fil :** {r['fil_avant']} → {r['fil_apres']} ({r['choix_fil']}) ; couverture {r['couverture']}, contraste nominal {r['contraste_avant']} → {r['contraste_apres']}."]
 if r['niveaux_aura']:
  lines += [f"- **Aura précédemment demandée :** {r['aura_avant_resume']}",f"- **Aura demandée maintenant :** {r['aura_choix']} Niveaux actifs : {r['niveaux_aura']}."]
 else:lines += ['- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été inventée.']
 lines+=['']
(out/'REVUE_29.md').write_text('\n'.join(lines))
index={'parties':parts,'stats':dict(stats),'niveaux':sum(len(e['levels']) for e in inv.values()),'enchantements_aura':len(AURAS),'niveaux_aura':sum(len(e['aura']) for e in inv.values())};(out/'INDEX_PARTIES.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
readme='''# Lot 15 — revue complète

Deux workflows, 29 enchantements et 83 niveaux : c’est le dernier lot du plan source de 449 enchantements. `REVUE_29.md` compare individuellement consignes précédentes et nouvelles, auras, fils, mécaniques et limites. Le CSV contient tous les prompts exacts avant/après. Il n’existe pas de lot 16 dans ce plan.

Les motifs comportent directement les éléments de chaque sujet ; les auras autour du livre restent séparées. Les 29 générateurs de base et les 29 générateurs d’aura sont propres à chaque enchantement dans la source. Les cannes, tridents et ailes utilisent chacun un vocabulaire de base commun dans les prompts, mais restent des générations séparées : ce n’est pas un sprite unique partagé. Leur orientation et leurs effets sont individualisés. Les 29 fils ont été recolorés avec onze teintes contrastantes. Les rapports sont nominaux avant ombres et projection.

Les 83 niveaux d’aura étaient déjà sans limite de distance ; leurs shaders sont inchangés intégralement, sans rétrécissement ni élargissement. Le fondu avant les bords, l’ajustement du contraste RGB avant alpha et les ombres, y compris sur le ruban, restent en place, sans garantie perceptive après transparence. Les paramètres existants de teinte peuvent modifier la palette effective. Les satellites visibles ont été retirés des compositions, mais leurs générateurs restent connectés et peuvent coûter du RD. Les modèles peuvent ignorer les prompts ou produire un alpha opaque.

La revue signale des points du code qui demandent un test, notamment une probable divergence de clé pour le guidage et le nombre de cibles d’Éclair en Chaîne. Aucun code du jeu n’est modifié.

## Fichiers des LoadImage

- `01 — Livre original` → `ressources/reference_livre_64.png`
- `03 — Masques couverture, bande, boucle RGB` → `ressources/masques_livre_couverture_bande_boucle.png`
- `04 — Masques pages, ombres, aura RGB` → `ressources/masques_pages_ombres_aura.png`

Recharger ces fichiers dans les nœuds. `couverture_aplatie_64_estimee.png` est une référence non requise.

| Partie | PNG | Générateurs RD possibles | Liens UI estimés |
|---|---:|---:|---:|
''' 
for p in parts:readme+=f"| `{p['fichier']}` | {p['png']} | {p['generateurs']} | {p['liens_ui_estimes']} |\n"
readme+='\n**Aucun rendu RD Flow, shader GPU, job Cloud ou test en jeu n’a été exécuté.** Les effets décrits sont des intentions, non des images observées. Tester en priorité les motifs de pêche, le sens des tractions, les ailes et les auras à bas et haut niveaux avant un lancement complet.\n'
(out/'LISEZ-MOI.md').write_text(readme)
archive=root/(out.name+'.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
print('PASS',json.dumps(index,ensure_ascii=False),'ZIP',archive.stat().st_size)
