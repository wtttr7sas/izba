"""Ready-made CC0 vehicles (mint.gg originals): real size, wheels split off, two detail levels -> cars.glb"""
import bpy,bmesh,math,sys,numpy as np
from mathutils import Vector,Matrix
from PIL import Image,ImageDraw
BADGE={'suvB':(1.0,1.32,.17),'sedanB':(.60,.80,.11),'sedan':(.60,.80,.11),'suv':(.98,1.26,.16),'pickup':(1.18,1.46,.22)}
from scipy.optimize import least_squares
OUT=sys.argv[1];PREV=len(sys.argv)>2;S='/tmp/cars/'
# file, id, length m, front/rear axle %, radius %, whiten, triangles
L=[('Beige-Sedan-Car','sedan',4.85,19,78.5,7.8,1,9000),('Black-Sedan-Car','sedanB',4.85,19.5,78,7.7,0,8000),('Champagne-Luxury-Sedan','lux',5.2,17.5,78.8,7.4,0,8000),('Gold-SUV','suv',4.95,20,78.7,9.4,1,9500),('Black-SUV','suvB',4.95,18.5,78,9.3,0,8000),('Electric-Pickup-Truck','pickupE',5.6,17,79.5,8.6,0,8000),('Blue-Pickup-Truck','pickup',5.7,17.5,78.5,8.5,0,8500),('Four-Door-Soft-Top-4x4','jeep',4.4,18.5,81,11.9,0,9000),('Blue-Sports-Car','sport',4.5,22.5,82.5,8.7,0,8000),('Black-and-White-Police-Car','police',5.2,21,77,7.2,0,8500),
('Cafe-Racer-Motorcycle','moto0',2.08,16.5,84,16.5,0,9000),('Delivery-Motorcycle-With-Box','moto1',2.0,16.5,82.5,15.8,0,8500),('Blue-Motocross-Bike','moto2',2.02,17,83,17,0,8500),('Blue-Sport-Bike-Motorcycle','moto3',1.98,17,83.5,16.5,0,9000)]
bpy.ops.wm.read_factory_settings(use_empty=True);META={}
def link(o):bpy.context.collection.objects.link(o)
def dec(o,t):
    n=len(o.data.polygons)
    if n>t:
        bpy.context.view_layer.objects.active=o;m=o.modifiers.new('d','DECIMATE');m.ratio=t/n;bpy.ops.object.modifier_apply(modifier='d')
def sub(o,name,keep):
    me=o.data.copy();bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f,k in zip(bm.faces,keep) if not k],context='FACES');bm.to_mesh(me);bm.free();q=bpy.data.objects.new(name,me);link(q);return q
for f,n,ln,fp,rp,rr,wh,tri in L:
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=S+f+'.glb');o=next(x for x in bpy.data.objects if x not in old and x.type=='MESH');mw=o.matrix_world.copy();o.parent=None
    for x in list(bpy.data.objects):
        if x not in old and x is not o:bpy.data.objects.remove(x)
    v=np.array([(mw@q.co)[:] for q in o.data.vertices]);lo,hi=v.min(0),v.max(0);k=ln/(hi[1]-lo[1]);T=Matrix.Rotation(math.pi,4,'Z')@Matrix.Scale(k,4)@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))
    o.data.transform(T@mw);o.matrix_world=Matrix();o.data.normals_split_custom_set([(0,0,0)]*len(o.data.loops)) if 0 else None
    v=np.array([q.co[:] for q in o.data.vertices]);W=v[:,0].max();moto=n.startswith('moto');ax=[]
    for p in(fp,rp):
        y0,r0=ln*(.5-p/100),ln*rr/100
        def res(a):
            y,r=a[:2];zc=a[2] if moto else r;d=np.hypot(v[:,1]-y,v[:,2]-zc);an=np.degrees(np.arctan2(v[:,2]-zc,v[:,1]-y));e=[]
            nr=np.abs(v[:,0])<.10 if moto else np.ones(len(v),bool)
            for b in range(-150,-29,10):
                m=(np.abs(an-b)<6)&(d<r*1.12)&nr;e.append((d[m].max() if m.any() else r)-r)
            return e
        x0=[y0,r0]+([r0] if moto else []);lb=[y0-.12,r0*.88]+([r0*.8] if moto else []);ub=[y0+.12,r0*1.12]+([r0*1.45] if moto else [])
        s=least_squares(res,x0,diff_step=.004,bounds=(lb,ub));y,r=s.x[:2];ax.append((float(y),float(r),float(s.x[2] if moto else r)))
    if moto:   # stand hangs below the tyres: put the tyres on the ground
        dz=min(z-r for y,r,z in ax);v[:,2]-=dz;o.data.transform(Matrix.Translation((0,0,-dz)));ax=[(y,r,z-dz) for y,r,z in ax]
    fc=np.array([p.center[:] for p in o.data.polygons]);masks=[]
    for j,(y,r,zc) in enumerate(ax):
        d=np.hypot(fc[:,1]-y,fc[:,2]-zc);m=d<r*1.015
        if moto:xo=.075 if j==0 else .10;wd=xo*2;xc=0;m&=np.abs(fc[:,0])<(np.where(d>r*.62,xo,xo*.62))
        else:
            tr=v[(np.hypot(v[:,1]-y,v[:,2]-r)>r*.9)&(np.hypot(v[:,1]-y,v[:,2]-r)<r*1.05)&(v[:,2]<r*.4)];xo=np.percentile(np.abs(tr[:,0]),97);wd=min(.36,max(.22,r*.66));xc=xo-wd/2;m&=(np.abs(fc[:,0])>xo-wd-.03)&(np.abs(fc[:,0])<xo+.05)
        masks.append(m);META.setdefault(n,{}).setdefault('ax',[]).append([round(y,3),round(r,3),round(float(xc),3),round(float(wd),3),round(zc,3)])
    allw=masks[0]|masks[1];std=(fc[:,2]<.21)&(np.abs(fc[:,1])<.40)&~allw if moto else np.zeros(len(fc),bool);body=sub(o,n+'_body',~(allw|std));dec(body,tri);lod=sub(o,n+'_lod',~std);dec(lod,1300 if not moto else 1500)
    if moto:
        for i,m in enumerate(masks):w=sub(o,n+('_w' if i==0 else '_wr'),m);w.data.transform(Matrix.Translation((0,-ax[i][0],-ax[i][2])));dec(w,1400)
    else:
        y,r=ax[0][:2];w=sub(o,n+'_w',masks[0]&(fc[:,0]>0));w.data.transform(Matrix.Translation((-META[n]['ax'][0][2],-y,-r)));dec(w,1300)
        bk=bpy.data.materials.get('arch') or bpy.data.materials.new('arch');bk.use_nodes=True;bk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.008,.008,.009,1);vs=[];fs=[]
        for i in(0,1):
            y,r=ax[i][:2];xc,wd=META[n]['ax'][i][2:4]
            for sx in(1,-1):
                b=len(vs);N=14;R=r*1.07;a0=xc+wd*.42;a1=max(.12,xc-wd*.75)
                for j in range(N+1):a=math.pi*(j/N*1.16-.08);vs+=[(sx*a0,y+R*math.cos(a),r+R*math.sin(a)),(sx*a1,y+R*math.cos(a),r+R*math.sin(a))]
                fs+=[(b+j*2,b+j*2+1,b+j*2+3,b+j*2+2) for j in range(N)];fs.append(tuple(b+j*2+1 for j in range(N+1)))
        me=bpy.data.meshes.new('a');me.from_pydata(vs,[],fs);me.uv_layers.new(name=body.data.uv_layers.active.name);me.materials.append(bk);a=bpy.data.objects.new('a',me);link(a);bpy.ops.object.select_all(action='DESELECT');a.select_set(True);body.select_set(True);bpy.context.view_layer.objects.active=body;bpy.ops.object.join()
    mt=o.data.materials[0];mt.name=n
    for x in mt.node_tree.nodes:
        if x.type!='TEX_IMAGE' or not x.image:continue
        im=x.image;kind='col' if im.colorspace_settings.name=='sRGB' else ('nrm' if 'normal' in im.name else 'orm');W0,H0=im.size;a=np.empty(W0*H0*4,np.float32);im.pixels.foreach_get(a);a=(a.reshape(H0,W0,4)[::-1,:,:3]);P=Image.fromarray((a.clip(0,1)*255).astype(np.uint8))
        if kind=='col' and wh:
            h=np.asarray(P.convert('HSV')).astype(np.float32);b=np.asarray(P).astype(np.float32);st=lambda a,b_,x:np.clip((x-a)/(b_-a),0,1)
            t=(st(8,13,h[...,0])*(1-st(44,54,h[...,0]))*st(*((16,40) if n=='suv' else (6,16)),h[...,1])*st(45,85,h[...,2]))[...,None];g=b.max(-1,keepdims=True);g=np.clip(g*(1.38 if n=='suv' else 1.10),0,236);b=b*(1-t)+t*g*np.array([1,.995,.98]);P=Image.fromarray(b.clip(0,255).astype(np.uint8))
        if kind=='col' and n in BADGE:   # plain grille centre, no maker's badge
            z0,z1,hw=BADGE[n];dr=ImageDraw.Draw(P);uv=o.data.uv_layers.active.data
            for p_ in o.data.polygons:
                c=p_.center
                if abs(c.x)<hw and c.y>ln*.5-.42 and z0<c.z<z1 and p_.normal.y>.3:dr.polygon([(uv[l].uv[0]*W0,(1-uv[l].uv[1])*H0) for l in p_.loop_indices],fill=(22,22,24),outline=(22,22,24))
        q=1024 if kind=='col' else 512;P=P.resize((q,q),Image.LANCZOS);fn=f'/tmp/cars/{n}_{kind}.png';P.save(fn);ni=bpy.data.images.load(fn);ni.colorspace_settings.name=im.colorspace_settings.name;x.image=ni
    bpy.data.objects.remove(o)
    print(n,META[n]['ax'],'W',round(float(W),3),'H',round(float(v[:,2].max()),2),len(body.data.polygons),len(w.data.polygons));META[n].update(len=ln,wid=round(float(W),3),h=round(float(v[:,2].max()),3))
import json;json.dump(META,open('/tmp/cars/meta.json','w'))
bpy.ops.export_scene.gltf(filepath=OUT+'/cars.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=82,export_animations=False)
if PREV:
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=14;sc.cycles.use_denoising=False;sc.render.resolution_x=460;sc.render.resolution_y=290;sc.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.85,1);su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3;su.rotation_euler=(.8,.4,.5);link(su);cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));link(cam);sc.camera=cam;cam.data.lens=50
    sh=Image.new('RGB',(1840,290*4));ex=[]
    for i,(f,n,ln,*_) in enumerate(L):
        for o in bpy.data.objects:o.hide_render=o.type=='MESH' and o.name!=n+'_body'
        for e in ex:bpy.data.objects.remove(e)
        ex=[];A=META[n]['ax']
        for j,(y,r,xc,wd,zc) in enumerate(A):
            for sx in((0,) if n[0:4]=='moto' else (1,-1)):
                q=bpy.data.objects[n+('_wr' if j and not sx else '_w')].copy();q.hide_render=False;q.location=(sx*xc,y,zc);q.rotation_euler=(0,0,(math.pi if sx<0 else 0)+(.45 if j==0 else 0));link(q);ex.append(q)
        c=Vector((ln*.85,ln*1.05,ln*.42));cam.location=c;cam.rotation_euler=(Vector((0,0,ln*.14 if ln>3 else .5))-c).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/t.png';bpy.ops.render.render(write_still=True);sh.paste(Image.open('/tmp/t.png').convert('RGB'),(i%4*460,i//4*290))
    sh.save('/tmp/v.jpg',quality=92)
