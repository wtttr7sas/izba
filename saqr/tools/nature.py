import bpy,bmesh,math,random,sys
import numpy as np
from PIL import Image
from mathutils import Vector,noise
T,OUT=sys.argv[1],sys.argv[2];bpy.ops.wm.read_factory_settings(use_empty=True);R=random.Random(5)
# leaf cluster card
S=256;im=np.zeros((S,S,4));Y,X=np.mgrid[0:S,0:S]
for k in range(230):
    a=R.random()*6.28;r=R.random()**.6*104;cx,cy=128+r*math.cos(a),128+r*math.sin(a);t=a+R.uniform(-.9,.9);L=R.uniform(11,19);w=L*.33;u=(X-cx)*math.cos(t)+(Y-cy)*math.sin(t);v=-(X-cx)*math.sin(t)+(Y-cy)*math.cos(t)
    m=(np.abs(u)<L)&(np.abs(v)<w*np.sqrt(np.clip(1-(u/L)**2,0,1)));g=R.uniform(.72,1.15);c=np.array([88,112,52])*g*(1+.18*np.sin(u[...,None]*.0+v[...,None]*.5));im[m,:3]=c[m] if c.shape==im[...,:3].shape else np.array([88,112,52])*g;im[m,3]=255
q=im[...,3]==0;im[q,:3]=(78,100,46);Image.fromarray(im.clip(0,255).astype(np.uint8)).save(T+'/leaf.png')
def mat(n,tex=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.8
    if tex:i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(tex);nt.links.new(i.outputs[0],p.inputs[0]);nt.links.new(i.outputs[1],p.inputs['Alpha'])
    else:i=nt.nodes.new('ShaderNodeVertexColor');i.layer_name='Color';nt.links.new(i.outputs[0],p.inputs[0])
    return m
VC,LF=mat('vc'),mat('leaf',T+'/leaf.png')
class B:
    def __init__(s,n):s.n=n;s.v=[];s.f=[];s.c=[];s.u=[];s.m=[];s.s=[]
    def add(s,v,f,c,uv=None,m=0,sm=False):
        o=len(s.v);s.v+=[tuple(x) for x in v]
        for q in f:s.f.append([o+i for i in q]);s.c.append(c);s.u.append([uv[i] if uv else(0,0) for i in q]);s.m.append(m);s.s.append(sm)
    def box(s,x0,x1,y0,y1,z0,z1,c):s.add([(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],c)
    def tube(s,P,r,c,n=7):
        P=[Vector(p) for p in P];v=[]
        for i,p in enumerate(P):d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=d.cross(Vector((0,1,.01))).normalized();w=u.cross(d);v+=[p+(u*math.cos(j/n*6.2832)+w*math.sin(j/n*6.2832))*r[i] for j in range(n)]
        s.add(v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)],c,sm=True)
    def done(s,norm=None):
        me=bpy.data.meshes.new(s.n);me.from_pydata(s.v,[],s.f);u=me.uv_layers.new(name='UVMap');k=me.color_attributes.new('Color','FLOAT_COLOR','CORNER');i=0
        for q,c in zip(s.u,s.c):
            for a in q:u.data[i].uv=a;k.data[i].color=(*c,1);i+=1
        for p,m,sm in zip(me.polygons,s.m,s.s):p.material_index=m;p.use_smooth=sm
        me.materials.append(VC)
        if max(s.m):me.materials.append(LF)
        if norm:me.normals_split_custom_set_from_vertices([norm(v.co) if True else v.normal for v in me.vertices])
        o=bpy.data.objects.new(s.n,me);bpy.context.collection.objects.link(o);print(s.n,len(s.f));return o
def tree(n,H,spread,trunk,cards,flat,sz):
    b=B(n);BR=(.23,.17,.12);tips=[]
    def grow(p,d,l,r,k):
        q=p+d*l*.5+Vector((R.uniform(-1,1),R.uniform(-1,1),0))*l*.06;e=p+d*l;b.tube([p,q,e],[r,r*.8,r*.6],BR,6 if k<2 else 4)
        if k>=2:tips.append(e);tips.append(q)
        if k==3:return
        for i in range(3):
            a=R.random()*6.28+i*2.1;t=(d*(.75-flat*.3)+Vector((math.cos(a),math.sin(a),.25+.2*R.random()))*spread).normalized();grow(e,t,l*(.62+.15*R.random()),r*.6,k+1)
    grow(Vector((0,0,-.3)),Vector((.04,.02,1)).normalized(),trunk,H*.028,0);C=sum(tips,Vector())/len(tips)
    for i in range(cards):
        t=tips[i%len(tips)]+Vector((R.gauss(0,.45),R.gauss(0,.45),R.gauss(0,.28)));w=sz*R.uniform(.75,1.2);a=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.55))).normalized();u=a.cross(Vector((0,0,1)));u=u.normalized() if u.length>.1 else Vector((1,0,0));v=u.cross(a)
        b.add([t+(-u-v)*w,t+(u-v)*w,t+(u+v)*w,t+(-u+v)*w],[(0,1,2,3)],(1,1,1),[(0,0),(1,0),(1,1),(0,1)],1,True)
    top=max(v[2] for v in b.v);b.v=[(x*H/top,y*H/top,z*H/top if z>0 else z) for x,y,z in b.v];C=C*(H/top)
    b.done(lambda c:((Vector(c)-C*.85).normalized() if (Vector(c)-Vector((0,0,c[2]))).length>.5 or c[2]>H*.45 else Vector((c[0],c[1],.01)).normalized()))
tree('neem',7.2,.62,2.0,210,.0,.85);tree('ghaf',5.6,1.05,1.7,190,.5,.80);tree('bush',1.5,1.1,.25,70,.3,1.0)
# cat: skin modifier over a stick skeleton. UV: x = leg phase, y = swing weight
J=[(0,.17,.235,.040),(0,.09,.222,.058),(0,-.02,.215,.064),(0,-.13,.225,.048),(0,-.18,.24,.030),(0,-.25,.29,.013),(0,-.31,.36,.011),(0,-.33,.44,.010),(0,-.30,.50,.007),(0,.215,.285,.030),(0,.255,.325,.044),(0,.298,.318,.025),(0,.318,.312,.013)];E=[(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(0,9),(9,10),(10,11),(11,12)]
for sx in(1,-1):
    k=len(J);J+=[(sx*.040,.155,.17,.024),(sx*.044,.150,.09,.013),(sx*.044,.152,.022,.011),(sx*.044,.178,.012,.011)];E+=[(0,k),(k,k+1),(k+1,k+2),(k+2,k+3)]
    k=len(J);J+=[(sx*.040,-.135,.175,.031),(sx*.046,-.115,.115,.018),(sx*.046,-.165,.065,.011),(sx*.046,-.150,.020,.010),(sx*.046,-.122,.012,.011)];E+=[(3,k),(k,k+1),(k+1,k+2),(k+2,k+3),(k+3,k+4)]
    k=len(J);J+=[(sx*.022,.250,.362,.012),(sx*.027,.246,.392,.003)];E+=[(10,k),(k,k+1)]
me=bpy.data.meshes.new('cat');me.from_pydata([j[:3] for j in J],E,[]);o=bpy.data.objects.new('cat',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o
md=o.modifiers.new('s','SKIN');md.use_smooth_shade=True
for d,j in zip(me.skin_vertices[0].data,J):d.radius=(j[3],j[3])
me.skin_vertices[0].data[2].use_root=True;sb=o.modifiers.new('u','SUBSURF');sb.levels=2;bpy.ops.object.modifier_apply(modifier='s');bpy.ops.object.modifier_apply(modifier='u');me=o.data
dc=o.modifiers.new('d','DECIMATE');dc.ratio=min(1,1700/max(1,2*len(me.polygons)));bpy.ops.object.modifier_apply(modifier='d');me=o.data
u=me.uv_layers.new(name='UVMap');k=me.color_attributes.new('Color','FLOAT_COLOR','CORNER')
for p in me.polygons:
    p.use_smooth=True
    for l in p.loop_indices:
        c=me.vertices[me.loops[l].vertex_index].co;leg=c.z<.165 and abs(c.x)>.008 and c.y>-.2;ph=(0 if c.y>0 else .5)+(.5 if c.x>0 else 0);u.data[l].uv=(ph%1+.01,1-(min(1,(.185-c.z)/.17) if leg else 0))
        s=.5+.5*math.sin(c.y*75+noise.noise(c*18)*3.5);w=1-.42*(s>.62)*(c.z>.15)*(1 if c.y<.24 else .5);
        if c.z<.03 or (c.y>.285 and c.z<.325) or (c.z<.18 and abs(c.x)<.02):w=1.35
        k.data[l].color=(w,w*.97,w*.93,1)
b=B('cateye')
for sx in(1,-1):
    N=8;b.add([(sx*.0205+.006*math.cos(i/N*6.28),.2885-.4*abs(sx*.006*math.cos(i/N*6.28))*0,.336+.006*math.sin(i/N*6.28)) for i in range(N)]+[(sx*.0215,.2945,.336)],[(i,(i+1)%N,N) for i in range(N)],(.55,.62,.10));b.box(sx*.0215-.0012,sx*.0215+.0012,.2925,.2955,.331,.341,(.01,.01,.01))
b.box(-.005,.005,.312,.321,.313,.320,(.55,.25,.22));b.done()
o.data.materials.append(VC);bpy.ops.object.select_all(action='DESELECT');e=bpy.data.objects['cateye'];e.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join();print('cat',len(o.data.polygons))
# birds, wings flat in x for the flap shader
def bird(n,S,c,wing,tip,span,chord,tail,beak,back=None):
    b=B(n);v=[];m=8
    for y,r,z in S:v+=[(r*math.cos(j/m*6.2832),y,z+r*.92*math.sin(j/m*6.2832)) for j in range(m)]
    for i in range(len(S)-1):
        for j in range(m):b.add([v[i*m+j],v[i*m+(j+1)%m],v[(i+1)*m+(j+1)%m],v[(i+1)*m+j]],[(0,1,2,3)],(back or c) if j in(0,1,2,3) and i>0 else c,sm=True)
    y=S[0][0];b.add([(-.006*beak,y,S[0][2]),(.006*beak,y,S[0][2]),(0,y+.022*beak,S[0][2]-.004),(0,y,S[0][2]+.008*beak)],[(0,1,2),(1,3,2),(3,0,2)],(.75,.45,.08) if n=='gull' else(.18,.15,.12));t=S[-1]
    b.add([(-.012*tail,t[0]+.03,t[2]),(.012*tail,t[0]+.03,t[2]),(.032*tail,t[0]-.05*tail,t[2]),(-.032*tail,t[0]-.05*tail,t[2])],[(0,1,2,3)],back or c)
    for s in(1,-1):b.add([(s*.02,chord*.55,.012),(s*span*.45,chord*.62,.014),(s*span*.45,-chord*.38,.014),(s*.02,-chord*.5,.012)],[(0,1,2,3)],wing);b.add([(s*span*.45,chord*.62,.014),(s*span*.86,chord*.10,.014),(s*span,-chord*.35,.014),(s*span*.7,-chord*.42,.014),(s*span*.45,-chord*.38,.014)],[(0,1,2,3,4)],tip)
    b.done()
bird('sparrow',[(.062,.004,.018),(.055,.012,.020),(.042,.016,.021),(.028,.017,.013),(.0,.023,.004),(-.03,.018,.004),(-.055,.007,.008)],(.55,.48,.40),(.32,.21,.13),(.22,.15,.10),.115,.055,.75,.6,(.36,.24,.15))
bird('gull',[(.24,.010,.03),(.215,.030,.034),(.17,.037,.030),(.11,.052,.012),(0,.072,0),(-.12,.05,.005),(-.21,.018,.014)],(.88,.88,.86),(.60,.63,.67),(.40,.43,.47),.66,.17,2.2,2.2)
# street lamp
b=B('lamp');M=(.42,.43,.44);b.tube([(0,0,0),(0,0,4),(0,0,9.2)],[.11,.085,.06],M,8);b.tube([(0,0,9.0),(0,.7,9.7),(0,1.9,9.9)],[.05,.045,.04],M,6);b.box(-.14,.14,1.7,2.4,9.83,9.94,(.7,.7,.66));b.box(-.17,.17,-.17,.17,0,.35,(.35,.35,.35));b.done()
# airport: terminal 170 x 38, tower, hangar
W=(.80,.77,.70);G=(.05,.09,.12);C=(.62,.60,.55);b=B('terminal');b.box(-85,85,-19,19,-1,1,C)
for x in range(-84,84,6):
    for y in(-17.6,17.6):b.box(x+.25,x+5.75,y-.15,y+.15,1,10.5,G);b.box(x-.2,x+.2,y-.35,y+.35,1,11.2,W);b.box(x,x+6,y-.25,y+.25,5.4,5.8,W)
b.box(-85,-84,-18,18,1,12,W);b.box(84,85,-18,18,1,12,W);n=22;v=[]
for i in range(n+1):
    y=-24+48*i/n;z=11.4+5.2*math.sin(i/n*math.pi)**.8
    for x in(-90,90):v+=[(x,y,z),(x,y,z-.7)]
b.add(v,[f for i in range(n) for f in((i*4,i*4+2,i*4+6,i*4+4),(i*4+1,i*4+5,i*4+7,i*4+3),(i*4,i*4+4,i*4+5,i*4+1),(i*4+2,i*4+3,i*4+7,i*4+6))],(.86,.85,.82));b.add([v[0],v[1],v[3],v[2]],[(0,1,2,3)],W);b.add([v[-4],v[-3],v[-1],v[-2]],[(0,1,2,3)],W)
for x in range(-78,90,26):
    for y in(-23,23):b.tube([(x,y,0),(x,y,11.6)],[.4,.3],W,8)
b.done();b=B('tower')
def lathe(P,n,c,b=b):
    v=[(r*math.cos(j/n*6.2832),r*math.sin(j/n*6.2832),z) for r,z in P for j in range(n)]
    for i in range(len(P)-1):b.add([v[i*n+j] for j in range(n)]+[v[(i+1)*n+j] for j in range(n)],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],c[min(i,len(c)-1)])
lathe([(5,-1),(3.4,6),(2.8,30),(5.6,34),(5.8,35),(6.6,38.6),(7.0,38.8),(7.0,39.6),(4,40.6),(.1,41)],12,[W,W,(.72,.60,.42),W,G,W,W,W,W],b);b.tube([(0,0,41),(0,0,47)],[.12,.04],(.75,.1,.08),6);b.done()
b=B('hangar');n=16;v=[]
for i in range(n+1):a=i/n*math.pi;v+=[(-17*math.cos(a),-16,11*math.sin(a)**.8),(-17*math.cos(a),16,11*math.sin(a)**.8)]
b.add(v,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(n)],(.60,.63,.66));b.add([v[i*2+1] for i in range(n+1)],[tuple(range(n+1))],(.52,.55,.58));b.box(-13,-12.4,-16.2,-15.8,0,7.5,(.1,.25,.5));b.box(12.4,13,-16.2,-15.8,0,7.5,(.1,.25,.5));b.done()
bpy.ops.export_scene.gltf(filepath=OUT+'/nature.glb',export_format='GLB',export_animations=False,export_vertex_color='ACTIVE')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=False;sc.render.resolution_x=480;sc.render.resolution_y=380;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.7,.95,1);su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3;su.rotation_euler=(.7,.5,.3);sc.collection.objects.link(su);cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=42
sh=Image.new('RGB',(1920,760));L=[('neem',(11,8,4),3.6),('ghaf',(10,8,4),3),('cat',(.75,.65,.4),.2),('cat',(-.1,1.0,.45),.22),('sparrow',(.22,.2,.12),.0),('gull',(1,.9,.6),0),('terminal',(120,-150,60),2),('tower',(60,60,25),20)]
for i,(n,c,z) in enumerate(L):
    for o in bpy.data.objects:o.hide_render=o.type=='MESH' and o.name!=n
    cam.location=c;cam.rotation_euler=(Vector((0,0,z))-Vector(c)).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/t.png';bpy.ops.render.render(write_still=True);sh.paste(Image.open('/tmp/t.png').convert('RGB'),(i%4*480,i//4*380))
sh.save('/tmp/n.jpg')
