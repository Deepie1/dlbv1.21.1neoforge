from PIL import Image
import math,os
R=os.path.join(os.environ.get('RDFLOW_PROGRESSION_ROOT','/tmp/prog5'),'source/ressources/')
book=Image.open(R+'reference_livre_64.png').convert('RGBA');mask=Image.open(R+'masques_livre_couverture_bande_boucle.png').convert('RGB');more=Image.open(R+'masques_pages_ombres_aura.png').convert('RGB')
centers=[(4,9),(59,9),(4,19),(59,19),(4,46),(59,46),(4,57),(59,57),(14,4),(49,4)]
def shape(t,dx,dy):
 if t==2:return (abs(dy)<=1 and abs(dx)<=3) or (dy==2 and 0<=dx<=2)
 if t==8:return (abs(dx)<=1 and abs(dy)<=3) or (abs(dy)<=1 and abs(dx)<=3)
 if t==23:return abs(dx+int(dy/2))<=1 and abs(dy)<=3
 if t==24:return (-3<=dy<=0 and abs(dx+dy)<=1) or (1<=dy<=3 and abs(dx-(dy-1))<=1)
 if t==26:return (abs(dy)<=1 and -3<=dx<=2) or (0<=dx<=3 and abs(dy)==3-dx)
def num(t,dxoffset,size,c):
 L=math.floor(size*.64+.5);ox=(64-L)*.5+dxoffset;oy=max(0,min(64-L,(64-L)*.5-4));s=0;all=0
 for y in range(64):
  for x in range(64):
   px=x+.5-36;py=y+.5-4;u=(20*px+40*py)/1440*64;v=(-20*px+32*py)/1440*64;dx=math.floor(u)-c[0];dy=math.floor(v)-c[1]
   if not shape(t,dx,dy):continue
   r,g,b=mask.getpixel((x,y));page=more.getpixel((x,y))[0]
   if not(book.getpixel((x,y))[3]>127 and r>127 and g<128 and b<128 and page<128):continue
   all+=1;qx=(u-ox)/L;qy=(v-oy)/L
   if not (.10<=qx<=.90 and .10<=qy<=.90):s+=1
 return all,s
if __name__=='__main__':
 for typ,dx,size in [(2,0,84),(8,.5,90),(23,.5,90),(24,1.5,90),(26,-.5,90)]:
  slots=6 if typ in (2,8) else 10
  result=[num(typ,dx,size,c) for c in centers[:slots]]
  assert all(total>0 and visible>0 for total,visible in result),(typ,result)
  print('PASS',typ,'cover and outside hypothetical opaque center:',result)
