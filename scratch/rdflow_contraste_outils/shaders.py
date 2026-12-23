"""Small pure GLSL edits for aura contrast and the Supreme sword material."""
import re

def aura_contrast(shader):
 m=re.search(r' if\((\d+)>0 && bookAlpha<0\.5\)',shader)
 assert m
 if int(m.group(1))==0:return shader,False
 old='uniform int u_int0;\n';new=old+'uniform int u_int1;\n'
 assert shader.count(old)==1;shader=shader.replace(old,new)
 old='vec3 c=u_int0!=16777216?colorInt(u_int0):v.rgb;'
 new='''vec3 c=clamp(u_int0!=16777216?colorInt(u_int0):v.rgb,0.0,1.0);
    // Use the live cover setting. The sentinel estimates the unmodified book
    // from its centre; appearance after alpha compositing depends on background.
    vec3 cover=u_int1!=16777216?colorInt(u_int1):top(u_image0,ivec2(32,27)).rgb;
    float coverLight=dot(cover,vec3(0.2126,0.7152,0.0722));
    float auraLight=dot(c,vec3(0.2126,0.7152,0.0722));
    if(coverLight<=0.70){
     float target=min(1.0,coverLight+0.26);
     if(auraLight<target)c=mix(c,vec3(1.0),clamp((target-auraLight)/max(1.0-auraLight,0.0001),0.0,1.0));
    }else{
     float target=max(0.0,coverLight-0.26);
     if(auraLight>target)c*=clamp(target/max(auraLight,0.0001),0.0,1.0);
    }'''
 assert shader.count(old)==1;shader=shader.replace(old,new)
 return shader,True

def supreme_gold(shader):
 # Sharpness minor sprites are masked; 'o' is the shared sword, alpha untouched.
 pattern=r' o\.rgb=clamp\(o\.rgb\*(\d+\.\d+),0\.0,1\.0\);'
 def repl(m):
  return (' float goldLight=dot(o.rgb,vec3(0.2126,0.7152,0.0722));\n'
          ' o.rgb=clamp(vec3(1.0,0.70,0.12)*(0.25+0.75*goldLight)*'+m.group(1)+',0.0,1.0);')
 shader,n=re.subn(pattern,repl,shader)
 assert n==1
 return shader
