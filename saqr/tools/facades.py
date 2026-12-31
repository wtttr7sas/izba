"""12 facade bays modelled in Blender, baked to albedo / normal / (rough,AO,glass)."""
import bpy,math,random,sys,numpy as np
from PIL import Image
OUT=sys.argv[1];PX=512
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
W,H=4.,3.3;random.seed(4)
mats={}
def mat(n,c,r=.8,g=0.,noise=0.,ns=6.,m=0.):
    if n in mats:return mats[n]['m']
    k=bpy.data.materials.new(n);k.use_nodes=True;mats[n]=dict(m=k,c=c,r=r,g=g,noise=noise,ns=ns);return k
def box(x0,x1,z0,z1,y0,y1,m,bev=.012):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=(x1-x0,y1-y0,z1-z0)
    bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=min(bev,min(x1-x0,z1-z0)/3);b.segments=2
    o.data.materials.append(m);return o
def cyl(x,z,y,r,l,m,ax='X',n=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=l,vertices=n,location=(x,y,z),rotation={'X':(0,math.pi/2,0),'Y':(math.pi/2,0,0),'Z':(0,0,0)}[ax]);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
WALL=mat('wall',(.86,.84,.80),.88,0,.10,3);WALL2=mat('wall2',(.74,.71,.66),.86,0,.08,5);STN=mat('stone',(.70,.62,.50),.8,0,.2,2.5)
GL=mat('glass',(.10,.15,.19),.06,1,.35,.7);GLD=mat('glassd',(.05,.07,.09),.08,1,.2,.7);AL=mat('alu',(.62,.62,.60),.35);BR=mat('bronze',(.20,.15,.11),.4);WH=mat('white',(.86,.86,.84),.5,0,.05,9)
DK=mat('dark',(.05,.05,.05),.7);WD=mat('wood',(.30,.17,.09),.55,0,.3,4);GN=mat('gold',(.66,.48,.22),.4);MT=mat('metal',(.66,.70,.73),.45,0,.12,2);RL=mat('roll',(.58,.60,.60),.45,0,.1,3)
SG=[mat('sg%d'%i,c,.45) for i,c in enumerate([(.62,.09,.07),(.06,.25,.45),(.05,.38,.20)])]
def wall(i,holes,m=None,y=0):
    """wall plane at y=0 facing -Y with rectangular holes"""
    m=m or WALL;X=i*(W+1)
    xs=sorted({0,W,*[h[0] for h in holes],*[h[1] for h in holes]});zs=sorted({0,H,*[h[2] for h in holes],*[h[3] for h in holes]})
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]):
            if any(h[0]<=a and b<=h[1] and h[2]<=c and d<=h[3] for h in holes):continue
            box(X+a-.001,X+b+.001,c-.001,d+.001,y,y+.35,m,0)
    return X
def win(X,x0,x1,z0,z1,fr=AL,mull=1,rec=.18,gl=None,tr=0):
    box(X+x0,X+x1,z0,z1,rec+.05,rec+.08,gl or GL,0)
    f=.055
    for a,b,c,d in((x0,x1,z0,z0+f),(x0,x1,z1-f,z1),(x0,x0+f,z0,z1),(x1-f,x1,z0,z1)):box(X+a,X+b,c,d,rec-.03,rec+.05,fr)
    for k in range(1,mull+1):
        x=x0+(x1-x0)*k/(mull+1);box(X+x-.03,X+x+.03,z0,z1,rec-.03,rec+.05,fr)
    if tr:z=z0+(z1-z0)*tr;box(X+x0,X+x1,z-.025,z+.025,rec-.03,rec+.05,fr)
def sill(X,x0,x1,z):box(X+x0-.1,X+x1+.1,z-.09,z,-.09,.05,WALL2)
def ac(X,x,z):
    box(X+x,X+x+.82,z,z+.56,-.34,-.03,WH,.02);cyl(X+x+.32,z+.28,-.345,.23,.02,DK,'Y',28)
    for k in range(7):box(X+x+.10,X+x+.54,z+.075+k*.065,z+.088+k*.065,-.365,-.35,WH,0)
    cyl(X+x+.32,z+.28,-.36,.06,.02,WH,'Y');box(X+x+.05,X+x+.12,z-.12,z,-.3,0,AL);box(X+x+.7,X+x+.77,z-.12,z,-.3,0,AL);cyl(X+x+.9,z-.3,-.03,.022,1.2,WH,'Z',8)
# 0 plain plaster
X=wall(0,[]);box(X,X+W,3.20,3.26,-.02,.01,WALL2);cyl(X+3.5,H/2,-.05,.05,H,WH,'Z',10)
# 1 villa window with stone surround
X=wall(1,[(1.1,2.9,.75,2.65)]);win(X,1.1,2.9,.75,2.65,BR,1,tr=.72)
for a in((.88,1.1,.6,2.85),(2.9,3.12,.6,2.85),(.88,3.12,2.65,2.87),(.8,3.2,.55,.75)):box(X+a[0],X+a[1],a[2],a[3],-.09,.06,STN,.02)
box(X+.75,X+3.25,2.87,3.0,-.16,.05,STN,.03);box(X+1.86,X+2.14,2.62,2.98,-.2,.02,STN,.03)
# 2 aluminium slider + split AC
X=wall(2,[(.7,2.3,.95,2.35)]);win(X,.7,2.3,.95,2.35,AL,1);sill(X,.7,2.3,.95);ac(X,2.75,1.0)
# 3 balcony
X=wall(3,[(.5,3.5,.12,2.65)]);box(X+.5,X+3.5,.12,2.65,1.0,1.1,WALL2,0);box(X+.45,X+.5,.1,2.65,0,1,WALL2,0);box(X+3.5,X+3.55,.1,2.65,0,1,WALL2,0);box(X+.5,X+3.5,2.65,2.7,0,1,WALL2,0);box(X+.5,X+3.5,.07,.12,0,1,WALL2,0)
win(X,1.0,3.0,.14,2.4,AL,2,rec=.92);box(X+.35,X+3.65,-.0,.16,-.28,.05,WALL2,.02);box(X+.35,X+3.65,1.02,1.09,-.27,-.2,BR)
for k in range(24):box(X+.42+k*.139,X+.445+k*.139,.16,1.02,-.25,-.225,BR,0)
# 4 shop front
X=wall(4,[(.12,3.88,.12,2.45)],WALL2);win(X,.12,3.88,.12,2.45,AL,3,rec=.12,tr=.86);box(X+.05,X+3.95,2.5,3.18,-.2,.02,SG[0],.02);box(X+1.0,X+1.9,.12,2.12,.02,.12,GLD,0)
for k,(a,b) in enumerate(((.5,.9),(1.0,1.15),(1.25,1.9),(2.0,2.2),(2.35,3.0),(3.1,3.4))):box(X+a,X+b,2.74+.05*(k%2),2.95-.03*(k%3),-.24,-.2,WH,.01)
# 5 shutter
X=wall(5,[(.3,3.7,.0,2.6)],WALL2)
for k in range(26):cyl(X+2,.05+k*.1,.12,.055,3.4,RL,'X',8)
box(X+.2,X+3.8,2.62,3.15,-.14,.02,SG[1],.02);box(X+.8,X+2.6,2.78,2.98,-.17,-.14,WH,.01)
# 6 villa entrance
X=wall(6,[(1.15,2.85,.0,2.7)]);box(X+1.15,X+2.85,0,2.7,.2,.26,WD,0)
for a in(1.2,2.02):
    for z in(.15,1.45):box(X+a+.08,X+a+.68,z,z+1.1,.14,.2,WD,.03);box(X+a+.2,X+a+.56,z+.14,z+.96,.11,.15,GN,.02)
for a in((.85,1.15,0,3.0),(2.85,3.15,0,3.0),(.75,3.25,2.7,3.05)):box(X+a[0],X+a[1],a[2],a[3],-.14,.05,STN,.03)
cyl(X+2.05,1.2,.08,.03,.4,GN,'Z',10);cyl(X+.45,2.2,-.08,.09,.3,GN,'Z',12)
# 7 office curtain wall
X=wall(7,[(0,W,0,H)]);win(X,0,4,.7,3.3,AL,3,rec=.05);box(X,X+W,0,.7,.02,.1,MT,.01)
for k in range(5):box(X+k-.035,X+k+.035,0,H,-.10,.05,AL)
box(X,X+W,.68,.76,-.05,.05,AL)
# 8 industrial cladding
X=8*(W+1)
for k in range(20):cyl(X+.1+k*.2,H/2,.06,.075,H+.02,MT,'Z',10)
box(X,X+W,0,H,.06,.2,MT,0);box(X,X+W,1.6,1.68,-.03,.05,MT)
# 9 mashrabiya
X=wall(9,[(.9,3.1,.5,2.75)]);box(X+.9,X+3.1,.5,2.75,.30,.34,GLD,0)
for a in((.8,.95,.4,2.85),(3.05,3.2,.4,2.85),(.8,3.2,2.72,2.87),(.8,3.2,.36,.52)):box(X+a[0],X+a[1],a[2],a[3],-.13,.05,WD,.02)
import mathutils
for s in(1,-1):
    for k in range(-14,15):
        c=k*.21;pts=[]
        for t in np.linspace(-3,3,241):
            x=t;z=s*t+c
            if abs(x)<1.07 and abs(z)<1.10:pts.append((x,z))
        if len(pts)<3:continue
        (a,b),(c2,d)=pts[0],pts[-1];l=math.hypot(c2-a,d-b)
        o=box(-l/2,l/2,-.022,.022,-.02,.02,WD,0);o.rotation_euler=(0,-math.atan2(d-b,c2-a),0);o.location=(X+2+(a+c2)/2,-.02,1.62+(b+d)/2)
# 10 industrial door
X=wall(10,[(.2,3.8,0,2.95)],MT)
for k in range(12):box(X+.2,X+3.8,k*.246+.01,k*.246+.235,.08,.14,SG[1],.02)
box(X+.1,X+3.9,2.95,3.1,-.1,.05,AL)
# 11 small bathroom/kitchen windows
X=wall(11,[(.8,1.5,1.5,2.3),(2.5,3.2,1.5,2.3)]);win(X,.8,1.5,1.5,2.3,AL,0,tr=.5);win(X,2.5,3.2,1.5,2.3,AL,0,tr=.5);sill(X,.8,1.5,1.5);sill(X,2.5,3.2,1.5);cyl(X+2,H/2,-.06,.055,H,WH,'Z',10);cyl(X+2.14,H/2,-.05,.03,H,AL,'Z',8)
# ---- three emission bakes
def setup(mode):
    for n,d in mats.items():
        nt=d['m'].node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission');nt.links.new(e.outputs[0],o.inputs[0]);N=nt.nodes.new;K=nt.links.new
        if mode=='col':
            t=N('ShaderNodeTexNoise');t.inputs['Scale'].default_value=d['ns'];t.inputs['Detail'].default_value=6;g=N('ShaderNodeNewGeometry');K(g.outputs['Position'],t.inputs['Vector'])
            r=N('ShaderNodeMapRange');K(t.outputs[0],r.inputs[0]);r.inputs[1].default_value=.25;r.inputs[2].default_value=.75;r.inputs[3].default_value=1-d['noise'];r.inputs[4].default_value=1+d['noise']
            v=N('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=d['c'];K(r.outputs[0],v.inputs['Scale']);K(v.outputs[0],e.inputs[0])
        elif mode=='nrm':
            g=N('ShaderNodeNewGeometry');s=N('ShaderNodeSeparateXYZ');K(g.outputs['Normal'],s.inputs[0]);c=N('ShaderNodeCombineXYZ');K(s.outputs[0],c.inputs[0]);K(s.outputs[2],c.inputs[1]);m=N('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=-1;K(s.outputs[1],m.inputs[0]);K(m.outputs[0],c.inputs[2])
            v=N('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(.5,)*3;v.inputs[2].default_value=(.5,)*3;K(c.outputs[0],v.inputs[0]);K(v.outputs[0],e.inputs[0])
        else:
            a=N('ShaderNodeAmbientOcclusion');a.samples=24;a.inputs['Distance'].default_value=.6;c=N('ShaderNodeCombineXYZ');c.inputs[0].default_value=d['r'];K(a.outputs['AO'],c.inputs[1]);c.inputs[2].default_value=d['g'];K(c.outputs[0],e.inputs[0])
sc.render.engine='CYCLES';sc.cycles.use_denoising=False;sc.view_settings.view_transform='Raw';sc.render.film_transparent=False;sc.render.resolution_x=PX;sc.render.resolution_y=PX;sc.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=W;cam.rotation_euler=(math.pi/2,0,0);sc.render.pixel_aspect_x=1;sc.render.pixel_aspect_y=1
sc.render.resolution_y=round(PX*H/W)
for mode,sp in(('col',24),('nrm',16),('orm',32)):
    setup(mode);sc.cycles.samples=sp;im=Image.new('RGB',(PX,PX*12))
    for i in range(12):
        cam.location=(i*(W+1)+W/2,-5,H/2);sc.render.filepath='/tmp/t.png';bpy.ops.render.render(write_still=True)
        im.paste(Image.open('/tmp/t.png').convert('RGB').resize((PX,PX),Image.LANCZOS),(0,i*PX))
    im.save(f'{OUT}/fac_{mode}.png')
c=np.asarray(Image.open(f'{OUT}/fac_col.png'),np.float32)/255;o=np.asarray(Image.open(f'{OUT}/fac_orm.png'),np.float32)/255
c=(np.clip(c,0,1)**(1/2.2))*(.45+.55*o[...,1:2])
Image.fromarray((c*255).clip(0,255).astype(np.uint8)).save(f'{OUT}/fac_col.png')
