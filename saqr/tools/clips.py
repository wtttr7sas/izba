"""Pull clips out of man.glb into a small quantised file (15 fps, body bones, root move) and strip them from the GLB."""
import json,struct,sys,numpy as np
p,out=sys.argv[1],sys.argv[2];d=open(p,'rb').read();n=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+n]);bn=d[20+n+8:]
def acc(i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']];return np.frombuffer(bn,'<f4',a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
N=[x.get('name','') for x in g['nodes']];face=(' M','Eye','Mouth','lip','Masseter','Caninus','Cheek')
bones=[i for i,x in enumerate(N) if x.startswith('Bip01') and not any(f in x for f in face) and 'Foot'+'steps' not in x]
root=next(i for i in bones if N[i]=='Bip01');meta={'bones':[N[i] for i in bones],'clips':{}};Q=[];T=[];k=0
for a in g['animations']:
    if a['name'].startswith('Bip01'):continue
    ch={(c['target']['node'],c['target']['path']):a['samplers'][c['sampler']] for c in a['channels']};end=max(float(acc(s['input'])[-1,0]) for s in ch.values());m=max(2,int(round(end*15))+1);t=np.linspace(0,end,m)
    F=np.zeros((m,len(bones),4))
    for j,b in enumerate(bones):
        s=ch.get((b,'rotation'))
        if not s:F[:,j]=g['nodes'][b].get('rotation',[0,0,0,1]);continue
        x,y=acc(s['input'])[:,0],acc(s['output']).copy()
        for i in range(1,len(y)):
            if np.dot(y[i],y[i-1])<0:y[i]*=-1
        q=np.stack([np.interp(t,x,y[:,c]) for c in range(4)],1);F[:,j]=q/np.linalg.norm(q,axis=1,keepdims=True)
    s=ch.get((root,'translation'));x,y=(acc(s['input'])[:,0],acc(s['output'])) if s else (np.array([0,1]),np.array([g['nodes'][root]['translation']]*2));T.append(np.stack([np.interp(t,x,y[:,c]) for c in range(3)],1))
    Q.append(F);meta['clips'][a['name']]=[k,m,round(end,4)];k+=m
q=np.round(np.concatenate(Q)*32767).astype('<i2');t=np.round(np.concatenate(T)*8000).astype('<i2');open(out+'/clips.bin','wb').write(q.tobytes()+t.tobytes());meta['frames']=k;json.dump(meta,open(out+'/clips.json','w'));print(k,len(bones),meta['clips'])
# rewrite the GLB without animations
use=set()
for m in g['meshes']:
    for r in m['primitives']:use|=set(r['attributes'].values())|{r['indices']}
for s in g['skins']:use.add(s['inverseBindMatrices'])
del g['animations'];nb=b'';vm={};nv=[];na=[];am={}
def view(i):
    global nb
    if i not in vm:
        v=dict(g['bufferViews'][i]);o=v.get('byteOffset',0);x=bn[o:o+v['byteLength']];nb+=b'\0'*(-len(nb)%4);v['byteOffset']=len(nb);nb+=x;vm[i]=len(nv);nv.append(v)
    return vm[i]
for i in sorted(use):a=dict(g['accessors'][i]);a['bufferView']=view(a['bufferView']);am[i]=len(na);na.append(a)
for m in g['meshes']:
    for r in m['primitives']:r['attributes']={k:am[v] for k,v in r['attributes'].items()};r['indices']=am[r['indices']]
for s in g['skins']:s['inverseBindMatrices']=am[s['inverseBindMatrices']]
for im in g['images']:im['bufferView']=view(im['bufferView'])
g['accessors']=na;g['bufferViews']=nv;nb+=b'\0'*(-len(nb)%4);g['buffers']=[{'byteLength':len(nb)}];j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(nb))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(nb),0x4E4942)+nb)
