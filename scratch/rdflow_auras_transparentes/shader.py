"""Pure, testable shader transformation."""
import re

# One-to-one sampling retains the actual sprite silhouette and prevents the
# old profile/ray-search from imposing the same stripe or radial pattern.
def change_shader(shader):
 match=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)\{.*?\n \}\n if\(bookAlpha>0\.5\)',shader,re.S)
 assert match, 'missing composition block'
 radius=int(match.group(1))
 if radius==0:return shader,False
 old=match.group(0)
 levels=re.findall(r'float opacity=clamp\(v\.a\*\(0\.46\+0\.54\*profile\)\*\(0\.48\+0\.52\*fadeSteps\)\*(\d+\.\d+),0\.0,1\.0\);',old)
 assert len(levels)==1,(radius,levels)
 strength=levels[0]
 # 0,1,2 pixels from the outer canvas edge are completely aura-free;
 # 3..8 smoothly build opacity. The book's own pixels are never faded here.
 block=''' if(%d>0 && bookAlpha<0.5){
  int dist=distanceBook(xy);
  if(dist>0 && dist<=%d && (masks.b>0.5 || dist==1)){
   vec4 v=top(u_image1,xy);
   float edgeDistance=float(min(min(xy.x,63-xy.x),min(xy.y,63-xy.y)));
   float edgeFade=smoothstep(2.0,9.0,edgeDistance);
   float reach=float(%d+1-dist)/float(%d+1);
   float reachFade=smoothstep(0.0,1.0,reach);
   float opacity=clamp(v.a*edgeFade*reachFade*%s,0.0,1.0);
   if(opacity>0.0){
    vec3 c=u_int0!=16777216?colorInt(u_int0):v.rgb;
    result=vec4(c,opacity);
   }
  }
 }
 if(bookAlpha>0.5)'''%(radius,radius,radius,radius,strength)
 shader=shader[:match.start()]+block+shader[match.end():]
 # Remove the procedurally repeated profiles and the radial first-hit sampler.
 shader,n=re.subn(r'float auraProfile\(ivec2 pixel\)\{.*?\n\}\nvoid main\(\)\{','void main(){',shader,count=1,flags=re.S)
 assert n==1
 return shader,True

