"""Turns the OSM Dammam package into compact binaries + own ground map."""
import json,struct,sys,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as ndi
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union,polygonize
SRC,OUT=sys.argv[1],sys.argv[2]
CX,CZ,H=-500.,-1000.,20000.   # map square
J=lambda n:json.load(open(f'{SRC}/data/{n}.json'))
B=J('buildings')['buildings'];R=J('roads')['roads'];L=J('leisure')['leisure'];W=J('water')['water'];T=J('railway')['railway']
rng=np.random.default_rng(5)
# invented airport on the empty reclaimed land east of the city: centre, axis angle
AX,AZ,AT=6200.,-4500.,1.92
def ap(u,v):return [AX+u*math.cos(AT)-v*math.sin(AT),AZ+u*math.sin(AT)+v*math.cos(AT)]
_t=ap(0,-430);_b=min((math.dist(q,_t),q) for r in R if r['c'] in('primary','secondary','tertiary','residential','trunk','unclassified') for q in (r['p'][0],r['p'][-1]) if q[0]>_t[0])
print('access road',_b)
_n=max(2,int(_b[0]/90));R.append({'p':[[_t[0]+(_b[1][0]-_t[0])*k/_n,_t[1]+(_b[1][1]-_t[1])*k/_n] for k in range(_n+1)],'w':10,'c':'tertiary','n':'طريق المطار'});R.append({'p':[ap(u,-430) for u in range(-240,241,40)],'w':10,'c':'tertiary','n':'طريق المطار'})

# ---- land / sea from the OSM coastline (land is on the left)
bb=box(CX-H,CZ-H,CX+H,CZ+H)
cl=[LineString(w['p']) for w in W if w['t']=='coastline']
faces=list(polygonize(unary_union([bb.exterior]+[c.intersection(bb) for c in cl if c.intersects(bb)])))
from shapely.strtree import STRtree
tr=STRtree(faces);vote=np.zeros(len(faces))
for c in cl:
    p=list(c.coords)
    for a,b in zip(p,p[1:]):
        dx,dz=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dz)
        if l<1e-6:continue
        m=((a[0]+b[0])/2,(a[1]+b[1])/2)
        for s in(1,-1):
            q=Point(m[0]+s*dz/l*.4,m[1]-s*dx/l*.4)
            for i in tr.query(q):
                if faces[i].contains(q):vote[i]+=s*l
print('faces',[(round(f.area/1e6,2),round(v)) for f,v in zip(faces,vote)][:14])
N=8192
def px(p,n=N):return [((x-CX+H)/(2*H)*n,(z-CZ+H)/(2*H)*n) for x,z in p]
land=Image.new('L',(N,N),0);d=ImageDraw.Draw(land)
for f,v in sorted(zip(faces,vote),key=lambda t:-t[0].area):
    d.polygon(px(f.exterior.coords),fill=255 if v>0 else 0)
    for h in f.interiors:d.polygon(px(h.coords),fill=0 if v>0 else 255)
for f,v in sorted(zip(faces,vote),key=lambda t:-t[0].area)[1:]:
    d.polygon(px(f.exterior.coords),fill=255 if v>0 else 0)
for w in W:
    if w['t'] in('water','dock') and len(w['p'])>3:d.polygon(px(w['p']),fill=0)
M=2048
la=np.asarray(land.resize((4096,4096),Image.BOX))>127
mpp=2*H/4096
sdf=(ndi.distance_transform_edt(la)-ndi.distance_transform_edt(~la))*mpp
# ---- raster helpers
def noise(n,cells,seed,oct=5):
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32);a=1;t=0
    for k in range(oct):
        c=cells*2**k
        if c>n//2:break
        g=r.random((c+3,c+3)).astype(np.float32)
        o+=a*np.asarray(Image.fromarray(g).resize((n,n),Image.BICUBIC,box=(1,1,c+1,c+1)));t+=a;a*=.55
    o/=t;return (o-o.min())/(o.max()-o.min())
K=4096
n1=noise(K,10,1);n2=noise(K,60,2);n3=noise(K,400,3,4)
def lerp(a,b,t):return a+(b-a)*t[...,None]
C=lambda *c:np.array(c,np.float32)
bm=Image.new('L',(N,N),0);db=ImageDraw.Draw(bm);bs=Image.new('L',(N,N),0);ds=ImageDraw.Draw(bs)
bc=Image.new('RGB',(N,N));dc=ImageDraw.Draw(bc)
pal=[(222,210,188),(208,194,170),(232,225,210),(196,184,164),(214,200,182),(188,180,168),(226,214,196),(205,190,160)]
for i,b in enumerate(B):
    q=px(b['p']);h=b['h']
    ds.polygon([(x+h*.12,y+h*.12) for x,y in q],fill=255)
    col=pal[(i*7919)%len(pal)]
    if b['t'] in('warehouse','industrial'):col=(188,196,204)
    db.polygon(q,fill=255);dc.polygon(q,fill=col)
rm=Image.new('L',(N,N),0);dr=ImageDraw.Draw(rm);rl=Image.new('L',(N,N),0);dl=ImageDraw.Draw(rl)
big={'motorway','trunk','primary','secondary','motorway_link','trunk_link','primary_link'}
for r in R:
    if r['c'] in('footway','steps','path','corridor','construction'):continue
    w=max(1.6,r['w']/(2*H)*N);q=px(r['p'])
    dr.line(q,fill=255 if r['c'] in big else 190,width=max(1,round(w)),joint='curve')
    dl.line(q,fill=255 if r['c'] in big else 110,width=max(1,round(w)))
dr.polygon(px([ap(-780,-26),ap(780,-26),ap(780,26),ap(-780,26)]),fill=255);dr.polygon(px([ap(-230,-120),ap(230,-120),ap(230,-330),ap(-230,-330)]),fill=150)
gm=Image.new('L',(N,N),0);dg=ImageDraw.Draw(gm)
for l in L:
    if l['t'] in('park','grass','pitch','garden','golf_course','stadium','forest','recreation_ground','common') and len(l['p'])>2:
        dg.polygon(px(l['p']),fill=255 if l['t'] in('pitch','stadium') else 170)
f=lambda im:np.asarray(im.resize((K,K),Image.BOX),np.float32)/255
bmA,bsA,rmA,gmA=f(bm),f(bs),f(rm),f(gm);bcA=np.asarray(bc.resize((K,K),Image.BOX),np.float32)/np.maximum(bmA,.02)[...,None]
act=np.clip(ndi.gaussian_filter(np.maximum(bmA,rmA*.8),7)*3.2,0,1)
sand=lerp(C(206,180,138),C(226,206,170),n1);sand=lerp(sand,C(186,158,116),np.clip(n2*1.6-.75,0,1)*.6)
town=lerp(C(178,164,142),C(150,140,124),n2)
g=lerp(sand,town,act)
# Qatif oasis: palm farms west of the Qatif/Saihat coast (hand-drawn outline)
oas=Image.new('L',(K,K),0);ImageDraw.Draw(oas).polygon(px([(-9200,-21000),(-13800,-20500),(-13200,-17500),(-11500,-15200),(-10400,-12600),(-8800,-12300),(-7600,-14000),(-8200,-18000)],K),fill=255)
oas=ndi.gaussian_filter(np.asarray(oas,np.float32)/255,28)
veg=np.clip(oas*np.clip(n2*2.4-.6,0,1)*1.1,0,1)*(1-np.clip(bmA*2+rmA,0,1))
g=lerp(g,C(74,92,50),veg*.85)
g=lerp(g,lerp(C(92,122,58),C(112,134,70),n3),np.clip(gmA*1.2,0,1)*.9)
g*=(.86+.28*n3)[...,None]
g=lerp(g,g*.0+C(84,84,86),np.clip(rmA,0,1)*.9)
g=lerp(g,g*.42,np.clip(bsA-bmA,0,1))
g=lerp(g,bcA*(.86+.2*n3)[...,None],np.clip(bmA,0,1))
for a in(8,):
    beach=np.clip(1-np.abs(sdf-12)/30,0,1)*(1-act);g=lerp(g,C(232,216,182),beach*.8)
dep=np.clip(-sdf/2600+(n1-.5)*.9+(n2-.5)*.35,0,1)*np.clip(-sdf/300,0,1)
sea=lerp(C(92,178,168),C(28,118,128),np.clip(dep*2,0,1));sea=lerp(sea,C(10,58,82),np.clip(dep*2-1,0,1))
g=np.where((sdf>0)[...,None],g,sea)
Image.fromarray(np.clip(g,0,255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1,60,2)).save(f'{OUT}/ground.webp',quality=82,method=6)
Image.fromarray(np.clip(g,0,255).astype(np.uint8)).resize((1024,1024),Image.LANCZOS).save(f'{OUT}/map.webp',quality=82)
# data map: R=coast sdf  G=dune amplitude  B=night light
half=lambda a:a.reshape(M,2,M,2).mean((1,3))
S=half(sdf)
occ=half(np.maximum(bmA,rmA))>.03
dist=ndi.distance_transform_edt(~occ)*(2*H/M)
xs=np.linspace(CX-H,CX+H,M)[None];west=np.clip((-9000-xs)/5000,0,1)
dune=np.clip((dist-120)/650,0,1)**1.2*np.clip((S-150)/500,0,1)*(.25+.75*west)*(1-half(oas))
night=np.clip(ndi.gaussian_filter(half(f(rl)),.6)*1.3,0,1)
o=np.stack([np.clip(S/300*127+128,0,255),dune*255,night*255],-1).astype(np.uint8)
Image.fromarray(o).save(f'{OUT}/data.png',optimize=True)
# ---- buildings by 1 km cell
CS=1000;n0=40
cells={}
ty={'mosque':1,'warehouse':2,'industrial':2,'shed':2,'garage':2,'carport':3,'roof':3,'commercial':4,'retail':4,'supermarket':4,'office':5,'hotel':5,'hospital':5,'tower':5,'public':5,'apartments':6,'residential':6,'dormitory':6,'stadium':7,'school':8,'college':8,'university':8,'train_station':5}
mos=[]
for i,b in enumerate(B):
    P=Polygon(b['p']);
    if not P.is_valid or P.area<12:continue
    p=b['p'] if P.exterior.is_ccw else b['p'][::-1]
    if len(p)>1 and p[0]==p[-1]:p=p[:-1]
    c=P.representative_point();x,z=c.x,c.y;t=ty.get(b['t'],0);h=b['h'];A=P.area
    r=random.Random(i).random()
    if t==0:
        if b['t']=='yes' and A>1500:t=2 if (x>3500 and z>-3000 and z<3000) or x<-8000 or x>8300 and z<-1500 else 4
        elif h==16:t=6
    if h==10 and t in(0,6):h=[7.2,7.6,10.8,10.8,11.2,14][int(r*6)]
    elif h==16:h=[10.8,14.2,14.4,17.6,20.8,24][int(r*6)] if A>140 else 14.2
    if t==2:h=min(h,7+r*5)
    if t==3:h=min(h,4)
    if t==1:
        h=min(h,8);mr=P.minimum_rotated_rectangle.exterior.coords
        e=[(math.dist(mr[k],mr[k+1]),mr[k],mr[k+1]) for k in(0,1)];e.sort()
        ang=math.atan2(e[1][2][1]-e[1][1][1],e[1][2][0]-e[1][1][0])
        far=max(p,key=lambda q:math.dist(q,(x,z)))
        mos.append([round(x,1),round(z,1),round(h,1),round(e[0][0],1),round(ang,3),round(far[0]*.86+x*.14,1),round(far[1]*.86+z*.14,1)])
    ix,iz=int((x-CX+H)//CS),int((z-CZ+H)//CS)
    if 0<=ix<n0 and 0<=iz<n0 and len(p)<200:cells.setdefault((ix,iz),[]).append((t,h,p))
body=b'';idx=[]
nb=0
for (ix,iz),bl in sorted(cells.items()):
    x0,z0=CX-H+(ix+.5)*CS,CZ-H+(iz+.5)*CS;start=len(body);out=[]
    for t,h,p in bl:
        out.append(struct.pack('<HH',t|len(p)<<4,round(h*10)))
        for x,z in p:out.append(struct.pack('<hh',max(-32767,min(32767,round((x-x0)*10))),max(-32767,min(32767,round((z-z0)*10)))))
    body+=b''.join(out);idx+=[ix,iz,len(bl),start//2];nb+=len(bl)
open(f'{OUT}/buildings.bin','wb').write(struct.pack(f'<{1+len(idx)}i',len(idx)//4,*idx)+body)
print('buildings',nb,len(body)/1e6)
# ---- roads by cell (each polyline cut to cells by its segments)
cls={'motorway':0,'trunk':0,'primary':1,'secondary':1,'motorway_link':2,'trunk_link':2,'primary_link':2,'secondary_link':2,'tertiary':2,'tertiary_link':2,'residential':3,'living_street':3,'unclassified':3,'service':4,'rail':5}
rc={}
def addline(p,w,c):
    cur=None;run=[]
    for a,b in zip(p,p[1:]):
        k=(int(((a[0]+b[0])/2-CX+H)//CS),int(((a[1]+b[1])/2-CZ+H)//CS))
        if k!=cur:
            if len(run)>1:rc.setdefault(cur,[]).append((c,w,run))
            run=[a];cur=k
        run.append(b)
    if len(run)>1:rc.setdefault(cur,[]).append((c,w,run))
for r in R:
    if r['c'] in cls:addline(r['p'],r['w'],cls[r['c']])
for r in T:addline(r['p'],3.4,5)
body=b'';idx=[]
for (ix,iz),rl_ in sorted(rc.items()):
    if not(0<=ix<n0 and 0<=iz<n0):continue
    x0,z0=CX-H+(ix+.5)*CS,CZ-H+(iz+.5)*CS;start=len(body);out=[];cnt=0
    for c,w,p in rl_:
        for s in range(0,len(p)-1,60):
            q=p[s:s+61];cnt+=1;out.append(struct.pack('<HH',c|len(q)<<4,round(w*10)))
            for x,z in q:out.append(struct.pack('<hh',max(-32767,min(32767,round((x-x0)*5))),max(-32767,min(32767,round((z-z0)*5)))))
    body+=b''.join(out);idx+=[ix,iz,cnt,start//2]
open(f'{OUT}/roads.bin','wb').write(struct.pack(f'<{1+len(idx)}i',len(idx)//4,*idx)+body)
print('roads',len(body)/1e6)
# ---- palms: parks, main-road sides, oasis
pm=[];blocked=np.asarray(bm.resize((K,K),Image.BOX),np.float32)>40
roadA=rmA>.35
def ok(x,z):
    a,b=int((x-CX+H)/(2*H)*K),int((z-CZ+H)/(2*H)*K)
    return 0<=a<K and 0<=b<K and not blocked[b,a] and sdf[b,a]>8
rr=random.Random(3)
for l in L:
    if l['t'] in('park','garden','forest','golf_course','grass','recreation_ground') and len(l['p'])>3:
        P=Polygon(l['p']).buffer(0)
        if P.is_empty:continue
        n=min(int(P.area/650)+2,170);x0,z0,x1,z1=P.bounds
        for _ in range(n*2):
            x,z=rr.uniform(x0,x1),rr.uniform(z0,z1)
            if n>0 and P.contains(Point(x,z)) and ok(x,z):pm.append((x,z));n-=1
for r in R:
    if r['c'] in('primary','secondary','trunk'):
        ls=LineString(r['p']);s=12
        while s<ls.length:
            a=ls.interpolate(s);b=ls.interpolate(min(s+1,ls.length));dx,dz=b.x-a.x,b.y-a.y;l=math.hypot(dx,dz) or 1
            sd=rr.choice((-1,1));o=r['w']/2+3.5
            x,z=a.x-dz/l*o*sd,a.y+dx/l*o*sd
            if ok(x,z):pm.append((x,z))
            s+=34
va=np.argwhere(veg>.35);TREES_BASE=len(pm)
sel=va[rng.choice(len(va),min(26000,len(va)),replace=False)]
for a,b in sel:pm.append(((b+rr.random())/K*2*H+CX-H,(a+rr.random())/K*2*H+CZ-H))
cellp={}
for x,z in pm:
    if abs(x-CX)<H and abs(z-CZ)<H:cellp.setdefault((int((x-CX+H)//CS),int((z-CZ+H)//CS)),[]).append((x,z))
body=b'';idx=[]
for (ix,iz),pl in sorted(cellp.items()):
    x0,z0=CX-H+(ix+.5)*CS,CZ-H+(iz+.5)*CS;idx+=[ix,iz,len(pl),len(body)//2]
    body+=b''.join(struct.pack('<hh',round((x-x0)*10),round((z-z0)*10)) for x,z in pl)
open(f'{OUT}/palms.bin','wb').write(struct.pack(f'<{1+len(idx)}i',len(idx)//4,*idx)+body)
print('palms',len(pm),'mosques',len(mos))
st=[]
for l in L:
    if l['t']=='stadium':st.append({'n':l['n'],'p':l['p']})
old=json.load(open(OUT+'/../../build/extra_old.json'));old.update({'airport':[AX,AZ,AT]});json.dump({**old,'mosques':mos,'stadiums':st},open(f'{OUT}/extra.json','w'),ensure_ascii=False,separators=(',',':'))
