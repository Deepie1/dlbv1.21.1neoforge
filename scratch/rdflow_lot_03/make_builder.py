from pathlib import Path
s=Path('scratch/rdflow_aura_variee/build.py').read_text()
def swap(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b,1)
swap("root=Path('deliverables/rdflow_aura_variee_full')", "root=Path('deliverables/rdflow_lot_03_full')")
swap("['git','show','FETCH_HEAD:'+p]", "['git','show','3cd31540eb719a0adf561030d397f93d68566302:'+p]")
swap('for part in range(2):','for part in range(3):')
swap('assert len(selected)==len(set(selected))==60','assert len(selected)==len(set(selected))==90\nconcepts=json.loads(Path("scratch/rdflow_lot_03/concepts.json").read_text())\nassert set(batches[2])==set(concepts)\nlang=json.loads(git("src/main/resources/assets/deep_lucky_block/lang/en_us.json"))')
swap("theme=custom_themes[name]", "theme=custom_themes.get(name,name.replace('_',' '))")
swap("def family_key(name):\n g=member.get(name,(name,))", "def family_key(name):\n if name in ('tree_felling','lumberjack'):return 'tree_felling'\n g=member.get(name,(name,))")
swap("else:tint=colors[2]\n records[name]", "else:tint=colors[2]\n if name in concepts:\n  theme=concepts[name][0];colors=concepts[name][2];band=colors[1];tint=colors[2]\n records[name]")
swap("def pal(e):return e['palette'],e['band']", """# Six reproducible progressive aura selections, while other books remain without aura.
third=batches[2]
candidates=[n for n in third if records[n]['levels']>=3]
third_auras=set(random.Random(1002).sample(candidates,6))
for name in third:
 r=records[name];r['aura_levels']=list(range(2 if r['levels']==3 else 3,r['levels']+1)) if name in third_auras else []
 r['progressive_selected']=name in third_auras;r['advanced_last_only']=False
 r['effect_description']=lang.get('enchantment.deep_lucky_block.'+name+'.desc','')
 assert r['effect_description'],name

def pal(e):return e['palette'],e['band']""")
a=s.index('def boxes(e,lv):');b=s.index('\ndef active(e,lv):',a)
s=s[:a]+'''def boxes(e,lv):
 # Large central logo moves only slightly across books; satellites occupy corners.
 t=lv/e['levels'];w=round(43+15*t);off=[(-3,-2),(2,-3),(3,1),(-2,2),(0,0)][e['index']%5]
 cx=32+off[0];cy=31+off[1];central=(round(cx-w/2),round(cy-w/2),w)
 z=round(9+3*t);corners=[(1,1),(64-z-1,1),(1,64-z-1),(64-z-1,64-z-1)]
 turn=e['index']%4;corners=corners[turn:]+corners[:turn]
 count=2+min(2,int(3*t));sat=[(x,y,z) for x,y in corners[:count]]
 return [central]+sat
''' +s[b:]
swap("assert n in AURA_STYLE or not e['aura_levels'], f'missing aura style: {n}'", "if n in concepts:return concepts[n][3]\n assert n in AURA_STYLE or not e['aura_levels'], f'missing aura style: {n}'")
swap(" if kind=='motif' and e['enchantment'] in sharp:return SWORD_CAPTION", """ if e['enchantment'] in concepts and kind in ('motif','minor'):
  c=concepts[e['enchantment']]
  subject=c[0] if kind=='motif' else c[1]
  role=('one large, detailed, readable central enchanted-book emblem' if kind=='motif' else 'one small companion sprite, not the central emblem')
  return ('Single '+role+' in native 64 by 64 pixel art, transparent background. Depict '+subject+'. '
   'Build a coherent recognizable silhouette with a strong outer contour, deliberate thick pixel clusters, convincing overlapping parts, '
   'dark recesses, light-facing facets, a few intentional one-pixel highlights and a restrained readable palette. '
   'Fill most of the square with the complete single subject, leaving a narrow transparent margin. '
   'No book, cover, lettering, logo text, frame, photorealism, blurry edges, gradients, anti-aliasing, random noise or unrelated objects.')
 if kind=='motif' and e['enchantment'] in sharp:return SWORD_CAPTION""")
swap("cols=NEUTRAL if kind=='motif' and family else e['palette']", "cols=NEUTRAL if kind in ('motif','minor') and family else e['palette']")
swap(" for batch_i,names in enumerate(batches,1):", " for batch_i,names in enumerate(batches,1):") if False else None
swap('for batch_i,names in enumerate(batches,1):','for batch_i,names in enumerate(batches[2:],3):')
swap("msg=(f'Lot {batch_i} : 30 enchantements", "msg=(f'Lot {batch_i} : 30 enchantements") if False else None
swap("draw='\\n'.join(' {vec4 v=sampleBox(u_image1,p,vec3(%.2f,%.2f,%.2f));if(v.a>0.5)o=v;}'%b for b in boxes(e,lv))", "draw=' {vec4 v=sampleBox(u_image1,p,vec3(0.0,0.0,64.0));if(v.a>0.5)o=v;}'")
# Stage central and independently generated companion sprites in a flat transparent canvas.
pos=s.index('\ndef aurashader(e,lv):')
s=s[:pos]+'''
def emblem_shader(e,lv):
 central,*small=boxes(e,lv); t=lv/e['levels']
 draws='\\n'.join(' {vec4 v=sampleBox(u_image1,p,vec3(%.2f,%.2f,%.2f));if(v.a>0.5)o=v;}'%b for b in small)
 # Central logo is rendered last and cannot be obscured by the small satellites.
 return header+"""void main(){
 vec2 p=vec2(floor(gl_FragCoord.x),63.0-floor(gl_FragCoord.y))+vec2(0.5);
 vec4 o=vec4(0.0);
 """+draws+"""
 {vec4 v=sampleBox(u_image0,p,vec3(%.2f,%.2f,%.2f));if(v.a>0.5)o=v;}
 o.rgb=clamp(o.rgb*%.5f,0.0,1.0);
 fragColor0=o;fragColor1=o;fragColor2=o;
 }
 """%(central[0],central[1],central[2],0.72+0.4*t)
''' +s[pos:]
swap("if shared and family in family_cache:g,fixed=family_cache[family]", "if shared and family in family_cache:g,fixed,minor_g,minor_fixed=family_cache[family]")
swap("   if shared:family_cache[family]=(g,fixed)", """   minor_g=generator(e,'minor',loader,y+450)
   minor_bounds=glsl(f'{ix:03d} — détecter la zone opaque du petit sprite',row_bounds_shader,[480,y+400],[(minor_g,3)],[])
   minor_fixed=glsl(f'{ix:03d} — recentrer le petit sprite',normalize_shader,[480,y+600],[(minor_g,3),(minor_bounds,0)],[])
   if shared:family_cache[family]=(g,fixed,minor_g,minor_fixed)""")
swap("   bs=glsl(title+' — composition couverture et livre',bookshader(e,lv),[0,yy],[(ref,0),(fixed,0),(flatnode,0),(amask,0),(bmask,0)]", "   em=glsl(title+' — grand logo et petits sprites',emblem_shader(e,lv),[-540,yy],[(fixed,0),(minor_fixed,0)],[])\n   bs=glsl(title+' — composition couverture et livre',bookshader(e,lv),[0,yy],[(ref,0),(em,0),(flatnode,0),(amask,0),(bmask,0)]")
swap("(Path('scratch/rdflow_aura_variee')/f'ordre_lot_{batch_i:02d}.json')", "(Path('scratch/rdflow_lot_03')/f'ordre_lot_{batch_i:02d}.json')")
swap("rdflow-30-auras-distinctes-lot-{batch_i}-v1", "rdflow-lot-03-emblemes-progressifs-v1")
swap("rdflow_30_lot_{batch_i}/", "rdflow_lot_{batch_i:02d}_emblemes/")
swap("'aura_style':aura_style(e) if e['aura_levels'] else None", "'aura_style':aura_style(e) if e['aura_levels'] else None,'central_prompt':text(e,'motif'),'minor_prompt':text(e,'minor')")
Path('scratch/rdflow_lot_03/build.py').write_text(s)
