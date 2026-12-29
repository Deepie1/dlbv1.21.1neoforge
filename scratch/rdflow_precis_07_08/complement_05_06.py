#!/usr/bin/env python3
"""Add a prompt-level before/after review to the published lots 5-6; no JSON changes."""
import contextlib,io,runpy,json,csv,re,zipfile
from pathlib import Path
from avant_05_06 import OLD_MOTIFS,OLD_AURAS
# Selected concrete discrepancies observed in UniversalEnchantmentHandler.java.
CODE_NOTES={
135:'Le texte parle de zombies et squelettes ; le code d’invocation choisit plus précisément des husks et des wither skeletons. Le visage générique ne reproduit pas ces variantes.',
137:'La description annonce une détection toutes les deux secondes ; le handler applique l’effet toutes les 30 ticks, soit 1,5 seconde à 20 ticks/s, aux Mob dans une boîte de 24 blocs.',
145:'La description annonce +8 % par niveau ; la constante utilisée par applyLateralSpeedBonuses vaut 1,0 par niveau avant le facteur d’intention. Le comportement réel n’a pas été testé en jeu.',
160:'La description annonce 0,5 % toutes les six secondes ; le handler calcule 0,6 % × niveau avec un minimum en points de durabilité toutes les 120 ticks.',
161:'Le handler répare toutes les 60 ticks : 1,5 % de durabilité maximale par niveau, avec un minimum de deux points ; les arrondis ne sont pas représentés.',
}
# Run from the original 5-6 work directory, preserving its source and outputs.
with contextlib.redirect_stdout(io.StringIO()):d=runpy.run_path('inventory.py')
plan,inv,prev=map(d.__getitem__,('plan','inv','prev'))
out=Path('deliverables/rdflow_lots_05_06_symboles_precis')
prior={int(r['index']):r for r in csv.DictReader((out/'REVUE_60.csv').open(encoding='utf8',newline=''))}
lang=json.loads(Path('src/main/resources/assets/deep_lucky_block/lang/fr_fr.json').read_text())
def clean(s):return re.sub(r'§.','',s).replace('• ','',1)
rows=[]
for i,e in sorted(plan.items()):
 inv_e=inv[i];f,g=inv_e['main'];old=json.load(open(f));new=json.load(open(out/Path(f).parent.name/Path(f).name));ons={n['id']:n for n in old['nodes']};ns={n['id']:n for n in new['nodes']};r=prior[i];name=e['enchantment']
 desc=clean(lang.get(f'enchantment.deep_lucky_block.{name}.desc','DESCRIPTION ABSENTE'));assert desc!='DESCRIPTION ABSENTE',name
 b={'index':i,'lot':e['lot'],'enchantement':name,'mecanique_source':desc,'note_code':CODE_NOTES.get(i,'Description de langue utilisée ; aucun écart particulier affirmé ici.'),'motif_avant_resume':OLD_MOTIFS[i],'motif_avant_prompt':ons[g]['widgets_values'][0],'motif_apres_prompt':ns[g]['widgets_values'][0],'choix':r['choix'],'limite':r['limite'],'coeur_symbole':r['coeur_symbole'],'couverture':r['couverture'],'fil_avant':r['fil_avant'],'fil_apres':r['fil_apres'],'choix_fil':r['choix_fil'],'niveaux_aura':r['niveaux_aura'],'aura_choix':r['aura'],'aura_avant_resume':OLD_AURAS.get(i,'aucune aura active')}
 if inv_e['aura']:
  assert inv_e['auranode'][0]==f;an=inv_e['auranode'][1];b['aura_avant_prompt']=ons[an]['widgets_values'][0];b['aura_apres_prompt']=ns[an]['widgets_values'][0]
 else:b['aura_avant_prompt']=b['aura_apres_prompt']='aucune aura active dans les niveaux fournis'
 rows.append(b)
with (out/'AVANT_APRES_60.csv').open('w',encoding='utf8',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
lines=['# Complément de revue avant / après — lots 5 et 6','','Cette comparaison décrit les consignes présentes dans les JSON, **pas des rendus observés**. La mécanique citée vient des descriptions françaises du dépôt source ; les prompts exacts en anglais figurent dans le CSV pour permettre la vérification. La revue courte d’origine est conservée dans `REVUE_60.md`.','', 'Les symboles des sept cœurs sont aussi ajoutés par masque GLSL après génération : le prompt du cœur commun seul ne contient pas le signe. La présence et la lisibilité de ce signe restent à vérifier. Les shaders d’aura sont ceux de la livraison précédente, avec leur découpe près du livre.','']
for r in rows:
 lines += [f"## {r['index']} — {r['enchantement']}",'',f"- **Mécanique déclarée :** {r['mecanique_source']}",f"- **Contrôle du code :** {r['note_code']}",f"- **Motif précédemment demandé :** {r['motif_avant_resume']}",f"- **Motif demandé maintenant :** {r['choix']}"]
 if r['coeur_symbole']:lines.append(f"- **Signe du cœur ajouté par GLSL :** {r['coeur_symbole']}.")
 lines += [f"- **Limite :** {r['limite']}",f"- **Fil :** {r['fil_avant']} → {r['fil_apres']} ({r['choix_fil']}) ; couverture {r['couverture']}."]
 if r['niveaux_aura']:
  lines += [f"- **Aura précédemment demandée :** {r['aura_avant_resume']}",f"- **Aura demandée maintenant :** {r['aura_choix']} Niveaux actifs : {r['niveaux_aura']}."]
 else:lines += ['- **Aura :** aucune aura active dans les niveaux fournis ; aucune n’a été ajoutée.']
 lines+=['']
(out/'AVANT_APRES_60.md').write_text('\n'.join(lines))
p=out/'LISEZ-MOI.md';text=p.read_text();anchor='Quatre workflows à importer séparément.';assert anchor in text
if 'Le complément `AVANT_APRES_60.md`' not in text:text=text.replace(anchor,'Le complément `AVANT_APRES_60.md` compare chaque ancien et nouveau prompt de motif et d’aura, avec la mécanique déclarée et les limites. Les JSON n’ont pas changé depuis la livraison initiale.\n\n'+anchor,1);p.write_text(text)
archive=out.parent/(out.name+'.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
assert len(rows)==60 and sum(bool(r['niveaux_aura']) for r in rows)==23
print('PASS',len(rows),'entrées',sum(bool(r['niveaux_aura']) for r in rows),'auras actives; JSON unchanged')
