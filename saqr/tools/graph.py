"""Road graph (junctions stitched), street names, street trees."""
import json,sys,math,random,struct
import numpy as np
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
src=open(sys.argv[3]).read().split('# ---- land / sea')[0]
OUT=sys.argv[2];exec(src)   # B, R incl. the airport road
C={'motorway':0,'trunk':0,'primary':1,'secondary':1,'motorway_link':2,'trunk_link':2,'primary_link':2,'secondary_link':2,'tertiary':2,'tertiary_link':2,'residential':3,'living_street':3,'unclassified':3,'service':4}
L=[(r,LineString(r['p']).simplify(1.2)) for r in R if r['c'] in C and len(r['p'])>1]
L=[(r,l) for r,l in L if l.length>3];ls=[l for _,l in L];tr=STRtree(ls)
grid={};N=[]
def node(x,z,tol=3.):
    gx,gz=int(x//4),int(z//4)
    for a in(-1,0,1):
        for b in(-1,0,1):
            for i in grid.get((gx+a,gz+b),()):
                if math.hypot(N[i][0]-x,N[i][1]-z)<tol:return i
    N.append((x,z));grid.setdefault((gx,gz),[]).append(len(N)-1);return len(N)-1
cuts=[[] for _ in ls]
for i,l in enumerate(ls):
    for e,p in enumerate(l.coords):
        q=Point(p);end=e in(0,len(l.coords)-1);t=7 if end else 2.5
        for j in tr.query(q.buffer(t)):
            if j!=i and ls[j].distance(q)<t:cuts[j].append((ls[j].project(q),p))
E=[];W_=[];ang=0
for i,(r,l) in enumerate(L):
    pts=[(l.project(Point(p)),p) for p in l.coords]+[(d,p) for d,p in cuts[i]];pts[len(l.coords)-1]=(l.length,l.coords[-1]);pts.sort(key=lambda t:t[0]);prev=None
    for d,p in pts:
        k=node(*p)
        if prev is not None and k!=prev:E.append((prev,k,C[r['c']],max(5.5 if C[r['c']]!=4 else 4,r['w'] if C[r['c']]!=3 else max(7,r['w']))))
        prev=k
seen=set();E2=[]
for a,b,c,w in E:
    if (min(a,b),max(a,b)) in seen:continue
    seen.add((min(a,b),max(a,b)));E2.append((a,b,c,w))
par=list(range(len(N)))
def f(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
for a,b,*_ in E2:par[f(a)]=f(b)
from collections import Counter
cc=Counter(f(i) for i in range(len(N)));print('nodes',len(N),'edges',len(E2),'largest part',cc.most_common(1)[0][1]/len(N))
big=cc.most_common(1)[0][0]
with open(OUT+'/graph.bin','wb') as o:
    o.write(struct.pack('<ii',len(N),len(E2)));o.write(np.array([[round(x*5),round(z*5)] for x,z in N],np.int32).tobytes());o.write(np.array([[a,b] for a,b,*_ in E2],np.int32).tobytes());o.write(np.array([[c|(8 if f(a)==big else 0),min(255,round(w*4))] for a,b,c,w in E2],np.uint8).tobytes())
nm={}
for r,l in L:
    if r.get('n'):nm.setdefault(r['n'],[]).append([v for p in l.simplify(12).coords for v in(round(p[0]),round(p[1]))])
json.dump([[k,v] for k,v in nm.items()],open(OUT+'/names.json','w'),ensure_ascii=False,separators=(',',':'));print('names',len(nm))
# street trees on quieter roads
from PIL import Image,ImageDraw
rr=random.Random(8);K=8192;im=Image.new('L',(K,K),0);d=ImageDraw.Draw(im);px=lambda p:[((x-CX+H)/(2*H)*K,(z-CZ+H)/(2*H)*K) for x,z in p]
for b in B:d.polygon(px(b['p']),fill=255,outline=255)
for r in R:d.line(px(r['p']),fill=255,width=max(1,round(r['w']/4.9)))
bl=np.asarray(im)>0;T_=[]
for r,l in L:
    c=C[r['c']]
    if c not in(2,3) :continue
    s=rr.uniform(4,40)
    while s<l.length-4:
        if rr.random()<(.5 if c==3 else .7):
            a=l.interpolate(s);b=l.interpolate(s+1);dx,dz=b.x-a.x,b.y-a.y;q=math.hypot(dx,dz) or 1;o=(max(7,r['w']) if c==3 else r['w'])/2+1.5;sd=rr.choice((-1,1));x,z=a.x-dz/q*o*sd,a.y+dx/q*o*sd;u,v=px([(x,z)])[0]
            if 0<=u<K and 0<=v<K and not bl[int(v),int(u)]:T_.append((x,z))
        s+=rr.uniform(22,60)
cl={}
for x,z in T_:cl.setdefault((int((x-CX+H)//1000),int((z-CZ+H)//1000)),[]).append((x,z))
body=b'';idx=[]
for (ix,iz),pl in sorted(cl.items()):
    x0,z0=CX-H+(ix+.5)*1000,CZ-H+(iz+.5)*1000;idx+=[ix,iz,len(pl),len(body)//2];body+=b''.join(struct.pack('<hh',round((x-x0)*10),round((z-z0)*10)) for x,z in pl)
open(OUT+'/trees.bin','wb').write(struct.pack(f'<{1+len(idx)}i',len(idx)//4,*idx)+body);print('trees',len(T_))
