from pathlib import Path
s=Path('scratch/rdflow_aura_variee/build.py').read_text()
def swap(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b,1)
swap("root=Path('deliverables/rdflow_aura_variee_full')", "root=Path('deliverables/rdflow_lot_05_auras_vision_full')")
swap("['git','show','FETCH_HEAD:'+p]", "['git','show','3cd31540eb719a0adf561030d397f93d68566302:'+p]")
swap('for part in range(2):','for part in range(5):')
swap('assert len(selected)==len(set(selected))==60','assert len(selected)==len(set(selected))==150\nconcepts=json.loads(Path("scratch/rdflow_lot_05_auras_vision/concepts.json").read_text())\nassert set(batches[4])==set(concepts)\nlang=json.loads(git("src/main/resources/assets/deep_lucky_block/lang/en_us.json"))')
swap("theme=custom_themes[name]", "theme=custom_themes.get(name,name.replace('_',' '))")
swap("def family_key(name):\n g=member.get(name,(name,))", "def family_key(name):\n if name in ('tree_felling','lumberjack'):return 'tree_felling'\n if name in ('vein_miner','extracting'):return 'vein_miner'\n if name in ('echolocation','omniscient_perception'):return 'echolocation'\n if name in ('basic_leap_power','leap_power'):return 'basic_leap_power'\n g=member.get(name,(name,))")
swap("else:tint=colors[2]\n records[name]", "else:tint=colors[2]\n if name in concepts:\n  theme=concepts[name][0];colors=concepts[name][2];band=colors[1];tint=colors[2]\n records[name]")
swap("def pal(e):return e['palette'],e['band']", """# Six reproducible progressive aura selections, while other books remain without aura.
third=batches[4]
logo_percents=json.loads(Path('scratch/rdflow_lot_05_auras_vision/pourcentages_logos.json').read_text())
assert set(logo_percents)==set(third) and all(40<=v<=90 for v in logo_percents.values())
candidates=[n for n in third if records[n]['levels']>=3]
third_auras=set(random.Random(1002).sample(candidates,6)) | {'leap_power'}
ribbon_colors=json.loads(Path('scratch/rdflow_lot_05_auras_vision/couleurs_rubans.json').read_text())
assert set(ribbon_colors)==set(third)
for name in third:
 r=records[name];r['band']=ribbon_colors[name];r['logo_percent']=logo_percents[name];r['logo_size']=max(26,min(57,(r['logo_percent']*64+50)//100));r['aura_levels']=list(range(2 if r['levels']==3 else 3,r['levels']+1)) if name in third_auras else []
 r['progressive_selected']=name in third_auras;r['advanced_last_only']=False
 r['show_minors']=name not in {'scatter','torch','warp','commander','illager_commander','undead_commander','echolocation','omniscient_perception','veil','mystic_mind','assimilation','inner_fear','amphibious'}
 r['effect_description']=lang.get('enchantment.deep_lucky_block.'+name+'.desc','')
 assert r['effect_description'],name

def pal(e):return e['palette'],e['band']""")
a=s.index('def boxes(e,lv):');b=s.index('\ndef active(e,lv):',a)
s=s[:a]+'''def boxes(e,lv):
 # One adjustable size per enchantment, fixed across its levels.
 t=lv/e['levels'];w=e['logo_size']
 offsets=[-1.5,-0.5,0.0,0.5,1.5]
 x=(64.0-w)*0.5+offsets[e['index']%len(offsets)]
 y=max(0,(64-w)*0.5+(-8 if e['enchantment'] in ('echolocation','omniscient_perception') else -4));central=(x,y,w)
 z=round(9+3*t)
 layouts=[[(5,40),(26,49),(51,25)],[(50,15),(30,50),(6,35)],
          [(6,39),(12,48),(38,48)],[(51,25),(34,49),(8,41)],[(7,42),(38,48),(50,15)]]
 choices=layouts[e['index']%len(layouts)]
 count=2+(t>=0.60)
 sat=[(x,y,z) for x,y in choices[:count]]
 # Let a small motif travel toward the center as levels evolve, without corner studs.
 shift=2*((lv-1)%3)
 x0,y0,_=sat[0];sat[0]=(x0+(shift if x0<32 else -shift),y0,z)
 return [central]+(sat if e['show_minors'] else [])
''' +s[b:]
swap("assert n in AURA_STYLE or not e['aura_levels'], f'missing aura style: {n}'", "if n in concepts:return concepts[n][3]\n assert n in AURA_STYLE or not e['aura_levels'], f'missing aura style: {n}'")
swap(" if kind=='motif' and e['enchantment'] in sharp:return SWORD_CAPTION", """ if e['enchantment'] in concepts and kind in ('motif','minor'):
  c=concepts[e['enchantment']]
  subject=c[0] if kind=='motif' else c[1]
  return (subject+' The complete subject is centered and fills most of the frame, with its main form broad and clearly separated from its edges. '
   'Its silhouette has a thick continuous outline and a few unmistakable features. The major surfaces are distinct and easy to read. '
   'The whole subject is visible with a clear margin on every side and nothing cut off. The background is transparent. '
   'Dark colored edges define the outer shape. Broad clusters of adjacent colors describe solid planes and hard stepped contours. '
   'The lighting comes from the upper left, with deeper shadow on the lower right. Small intentional highlights brighten the most prominent surfaces. '
   'Several related tones show the material while keeping the dominant silhouette clear.')
 if kind=='motif' and e['enchantment'] in sharp:return SWORD_CAPTION""")
swap("cols=NEUTRAL if kind=='motif' and family else e['palette']", "cols=[] if kind in ('motif','minor') else e['palette']")
swap(" for batch_i,names in enumerate(batches,1):", " for batch_i,names in enumerate(batches,1):") if False else None
swap('for batch_i,names in enumerate(batches,1):','for batch_i,names in enumerate(batches[4:],5):')
swap("msg=(f'Lot {batch_i} : 30 enchantements", "msg=(f'Lot {batch_i} : 30 enchantements") if False else None
swap("draw='\\n'.join(' {vec4 v=sampleBox(u_image1,p,vec3(%.2f,%.2f,%.2f));if(v.a>0.5)o=v;}'%b for b in boxes(e,lv))", "draw=' {vec4 v=sampleBox(u_image1,p,vec3(0.0,0.0,64.0));if(v.a>0.5)o=v;}'")
# Keep the shared tree sprite green and brown instead of turning it monochrome.
swap(" return header+('uniform int u_int4;\\n' if family else '')+", " if e['family']=='vein_miner':\n  tint=(\" if(u_int4!=16777216){float l=dot(motif.rgb,vec3(0.2126,0.7152,0.0722));motif.rgb=clamp(mix(motif.rgb,colorInt(u_int4)*(0.32+0.95*l),0.18)*%.5f,0.0,1.0);}\\n\"%(.65+.35*t))\n return header+('uniform int u_int4;\\n' if family else '')+")
# Stage central and independently generated companion sprites in a flat transparent canvas.
pos=s.index('\ndef aurashader(e,lv):')
s=s[:pos]+'''
def emblem_shader(e,lv):
 central,*small=boxes(e,lv); t=lv/e['levels']
 draws='\\n'.join(' {vec4 v=sampleBox(u_image1,p,vec3(%.2f,%.2f,%.2f));if(v.a>0.5)o=v;}'%b for b in small)
 # Central logo is rendered last and cannot be obscured by the small satellites.
 return header+"""uniform int u_int0;
void main(){
 vec2 p=vec2(floor(gl_FragCoord.x),63.0-floor(gl_FragCoord.y))+vec2(0.5);
 vec4 o=vec4(0.0);
 """+draws+"""
 float logoSize=clamp(floor(clamp(float(u_int0),40.0,90.0)*0.64+0.5),26.0,57.0);
 float logoX=(64.0-logoSize)*0.5+%.2f;
 float logoY=max(0.0,floor((48.0-logoSize)*0.5));
 {vec4 v=sampleBox(u_image0,p,vec3(logoX,logoY,logoSize));if(v.a>0.5)o=v;}
 o.rgb=clamp(o.rgb*%.5f,0.0,1.0);
 fragColor0=o;fragColor1=o;fragColor2=o;
 }
 """%([-1.5,-0.5,0.0,0.5,1.5][e['index']%5],0.72+0.4*t)
''' +s[pos:]
swap("if shared and family in family_cache:g,fixed=family_cache[family]", "if shared and family in family_cache:g,fixed,minor_g,minor_fixed=family_cache[family]")
swap("   if shared:family_cache[family]=(g,fixed)", """   minor_g=generator(e,'minor',loader,y+450)
   minor_bounds=glsl(f'{ix:03d} — détecter la zone opaque du petit sprite',row_bounds_shader,[480,y+400],[(minor_g,3)],[])
   minor_fixed=glsl(f'{ix:03d} — recentrer le petit sprite',normalize_shader,[480,y+600],[(minor_g,3),(minor_bounds,0)],[])
   if shared:family_cache[family]=(g,fixed,minor_g,minor_fixed)""")
swap("  for lv in range(1,maxlevel+1):", "  logo_size_setting=integer(f'{ix:03d} — taille du logo (% de chaque côté, 40 à 90)',e['logo_percent'],[2780,y])\n  for lv in range(1,maxlevel+1):")
swap("   bs=glsl(title+' — composition couverture et livre',bookshader(e,lv),[0,yy],[(ref,0),(fixed,0),(flatnode,0),(amask,0),(bmask,0)]", "   em=glsl(title+' — grand logo et petits sprites',emblem_shader(e,lv),[-540,yy],[(fixed,0),(minor_fixed,0)],[logo_size_setting])\n   bs=glsl(title+' — composition couverture et livre',bookshader(e,lv),[0,yy],[(ref,0),(em,0),(flatnode,0),(amask,0),(bmask,0)]")
swap("(Path('scratch/rdflow_aura_variee')/f'ordre_lot_{batch_i:02d}.json')", "(Path('scratch/rdflow_lot_05_auras_vision')/f'ordre_lot_{batch_i:02d}.json')")
swap("rdflow-30-auras-distinctes-lot-{batch_i}-v1", "rdflow-lot-05-auras-vision-v3")
swap("rdflow_30_lot_{batch_i}/", "rdflow_lot_{batch_i:02d}_auras_vision/")
swap("'aura_style':aura_style(e) if e['aura_levels'] else None", "'aura_style':aura_style(e) if e['aura_levels'] else None,'central_prompt':text(e,'motif'),'minor_prompt':text(e,'minor')")
a=s.index('row_bounds_shader=header+');b=s.index('\nnodes={};links=[];groups=[]',a)
s=s[:a]+Path('scratch/rdflow_lot_05_auras_vision/sprite_shaders.py.txt').read_text()+s[b:]
# Advanced tiers receive a stronger colored treatment of the shared sprites;
# basic tiers keep the original output. The tint remains an editable setting.
s=s.replace("int(e['motif_tint'][1:],16),[2460,y]", "(int(e['motif_tint'][1:],16) if name in ('omniscient_perception','leap_power') else 16777216),[2460,y]")
# Replace the intermediary motif canvas with direct projection from both normalized sprites.
a=s.index('def bookshader(e,lv):');b=s.index('\ndef aurashader(e,lv):',a)
s=s[:a]+Path('scratch/rdflow_lot_05_auras_vision/projection_shader.py.txt').read_text()+s[b:]
a=s.index('def aurashader(e,lv):');b=s.index('\ndef generator(e,kind,loader,y):',a)
s=s[:a]+Path('scratch/rdflow_lot_05_auras_vision/aura_shader.py.txt').read_text()+s[b:]
a="  logo_size_setting=integer(f'{ix:03d} — taille du logo (% de chaque côté, 40 à 90)',e['logo_percent'],[2780,y])"
b=a+"\n  logo_y_setting=integer(f'{ix:03d} — décalage vertical du logo (-12 à +12 cases)',(-8 if name in ('echolocation','omniscient_perception') else -4),[3100,y])"
assert s.count(a)==1;s=s.replace(a,b)
a="   em=glsl(title+' — grand logo et petits sprites',emblem_shader(e,lv),[-540,yy],[(fixed,0),(minor_fixed,0)],[logo_size_setting])\n   bs=glsl(title+' — composition couverture et livre',bookshader(e,lv),[0,yy],[(ref,0),(em,0),(flatnode,0),(amask,0),(bmask,0)],settings[:4]+([settings[5]] if shared else []))"
b="   bs=glsl(title+' — composition couverture et livre',bookshader(e,lv),[0,yy],[(ref,0),(fixed,0),(minor_fixed,0),(amask,0),(bmask,0)],settings[:4]+([settings[5]] if shared else [])+[logo_size_setting,logo_y_setting])"
assert s.count(a)==1;s=s.replace(a,b)
Path('scratch/rdflow_lot_05_auras_vision/build.py').write_text(s)
