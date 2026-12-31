import bpy,math,random,sys
from mathutils import Vector
T,OUT=sys.argv[1],sys.argv[2];bpy.ops.wm.read_factory_settings(use_empty=True)
class B:
    def __init__(s,n):s.n=n;s.v=[];s.f=[];s.c=[];s.uv=[];s.m=[];s.sm=[]
    def add(s,v,f,c,uv=None,m=0,sm=False):
        o=len(s.v);s.v+=v
        for q in f:s.f.append([o+i for i in q]);s.c.append(c);s.uv.append([uv[i] if uv else(0,0) for i in q]);s.m.append(m);s.sm.append(sm)
    def box(s,x0,x1,y0,y1,z0,z1,c):
        s.add([(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],c)
    def beam(s,a,b,w,c):
        a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.cross(Vector((0,0,1)));u=u.normalized() if u.length>.05 else Vector((1,0,0));k=u.cross(d)
        P=[tuple(p+(u*i+k*j)*w/2) for p in(a,b) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];s.add(P,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,6,7)],c)
    def lathe(s,prof,n,c,cx=0,cy=0,rot=0,sm=True):
        v=[(cx+r*math.cos(j/n*6.28319+rot),cy+r*math.sin(j/n*6.28319+rot),z) for r,z in prof for j in range(n)]
        for i in range(len(prof)-1):
            cc=c[min(i,len(c)-1)] if isinstance(c,list) else c;o=i*n
            s.add([v[o+j] for j in range(2*n)],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],cc,sm=sm)
    def done(s):
        me=bpy.data.meshes.new(s.n);me.from_pydata(s.v,[],s.f);u=me.uv_layers.new(name='UVMap');k=me.color_attributes.new('Color','FLOAT_COLOR','CORNER');i=0
        for q,c in zip(s.uv,s.c):
            for a in q:u.data[i].uv=a;k.data[i].color=(*c,1);i+=1
        for p,m,sm in zip(me.polygons,s.m,s.sm):p.material_index=m;p.use_smooth=sm
        me.materials.append(MV)
        if max(s.m):me.materials.append(MF)
        me.validate();o=bpy.data.objects.new(s.n,me);bpy.context.collection.objects.link(o);print(s.n,len(s.f))
MV=bpy.data.materials.new('vc');MV.use_nodes=True;nt=MV.node_tree;i=nt.nodes.new('ShaderNodeVertexColor');i.layer_name='Color';nt.links.new(i.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
MF=bpy.data.materials.new('frond');MF.use_nodes=True;nt=MF.node_tree;i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(T+'/frond.png');nt.links.new(i.outputs[0],nt.nodes['Principled BSDF'].inputs[0]);nt.links.new(i.outputs[1],nt.nodes['Principled BSDF'].inputs['Alpha'])
R=random.Random(7)
# palm
p=B('palm');pr=[];H=8.2
for k in range(15):
    z=k/14*H;pr+=[(.27-.09*k/14+(.05 if k==0 else 0),z),(.31-.09*k/14,z+.42)] if k<14 else [(.2,z)]
p.lathe(pr,8,[(.30,.22,.15),(.22,.16,.11)],sm=False)
for k in range(26):
    a=k*2.39996;t=k/25;el=math.radians(78-108*t**.9);L=3.7+R.random()*.7;n=5;v=[];uv=[];f=[]
    q=Vector((0,0,H+.1));w=.62
    for i in range(n+1):
        u=i/n;e=el-u*u*1.25;d=Vector((math.cos(e),0,math.sin(e)))
        if i:q=q+d*(L/n)
        ww=w*(1 if 0<i<n else .55);dn=-.42*ww
        for y,z,vv in((-ww,dn,0),(0,0,.5),(ww,dn,1)):v.append((q.x,y,q.z+z));uv.append((u,vv))
    c,s_=math.cos(a),math.sin(a);v=[(x*c-y*s_,x*s_+y*c,z) for x,y,z in v]
    for i in range(n):f+=[(i*3,i*3+3,i*3+4,i*3+1),(i*3+1,i*3+4,i*3+5,i*3+2)]
    p.add(v,f,(1,1,1),uv,1,True)
for k in range(5):a=k*1.26;p.lathe([(.02,H-1.1),(.2,H-.85),(.22,H-.5),(.03,H-.1)],6,(.52,.24,.08),math.cos(a)*.42,math.sin(a)*.42)
p.done()
# mosque dome (unit radius) & minaret (30 m)
W=(.86,.83,.76);G=(.72,.53,.20);TU=(.16,.42,.40)
d=B('dome');d.lathe([(1.06,-.02),(1.06,.12),(1.0,.14),(1.0,.44),(1.05,.46),(1.05,.52),(.98,.54)],24,W,sm=False)
d.lathe([(.98+.06*math.sin(t*3.0)*(1-t) if 0 else math.cos(t*1.5708)**.82*(1.0+.05*math.sin(t*3.14)),.54+1.08*math.sin(t*1.5708)) for t in[k/14 for k in range(14)]]+[(.02,1.64)],24,TU)
d.lathe([(.02,1.6),(.06,1.68),(.02,1.76),(.045,1.83),(.012,1.9),(.012,2.1)],8,G)
for k in range(12):
    a=k*math.pi/6;d.add([(1.005*math.cos(a+o),1.005*math.sin(a+o),z) for z in(.18,.40) for o in(-.08,.08)],[(0,1,3,2)],(.05,.08,.10))
d.done()
m=B('minaret')
m.lathe([(1.7,-1),(1.7,8),(1.9,8.2),(1.9,8.8),(1.7,9)],4,W,rot=math.pi/4,sm=False)
m.lathe([(1.25,9),(1.2,18),(1.75,18.6),(1.95,19),(1.95,20),(1.85,20),(1.85,19.1),(1.0,19.1),(.95,24),(1.3,24.5),(1.35,25.1),(.95,25.1)],8,[W,(.78,.70,.58),W],sm=False)
m.lathe([(.95,25.1),(1.02,25.8),(.8,26.9),(.35,27.9),(.05,28.6)],12,TU);m.lathe([(.05,28.5),(.2,28.9),(.05,29.3),(.14,29.6),(.03,29.9),(.03,30.8)],8,G)
for z,r in((4.5,1.22),(12,1.17),(15.3,1.15),(21.8,.93)):
    for k in range(4 if z<9 else 8):
        a=k*math.pi/(2 if z<9 else 4)+(0 if z<9 else math.pi/8);rr=r*(1 if z<9 else .93);u=Vector((-math.sin(a),math.cos(a),0));c=Vector((math.cos(a),math.sin(a),0))*rr
        m.add([tuple(c+u*x+Vector((0,0,z+y))) for x,y in((-.22,-.8),(.22,-.8),(.22,.5),(0,.95),(-.22,.5))],[(0,1,2,3,4)],(.05,.08,.10))
m.done()
# dhow
h=B('dhow');n=14;v=[];WD=(.30,.17,.09);WL=(.45,.29,.16)
for i in range(n+1):
    t=i/n;y=-8+t*16.5;bw=2.1*max(0,1-abs(2*t-.92)**2.6)**.7+.03;sh=1.1+1.5*abs(2*t-.95)**2.6
    for a,b in((-1,1),(-.92,.35),(-.55,-.45),(0,-.9),(.55,-.45),(.92,.35),(1,1)):v.append((a*bw,y,sh if b==1 else b))
h.add(v,[(i*7+j,i*7+j+1,i*7+j+8,i*7+j+7) for i in range(n) for j in range(6)],WD,sm=True)
h.add([(v[i*7+j][0]*.97,v[i*7+j][1],.75) for i in range(n+1) for j in(0,6)],[(i*2,i*2+1,i*2+3,i*2+2) for i in range(n)],WL)
h.box(-1.2,1.2,-6.2,-3.4,.7,2.5,(.80,.74,.60));h.box(-1.35,1.35,-6.4,-3.2,2.5,2.65,(.25,.42,.45));h.beam((0,1,.6),(0,1.5,9.5),.22,WL);h.beam((0,5.8,2.2),(0,-3.4,11.5),.14,WL)
v=[];
for i in range(9):
    for j in range(7):
        a=i/8;b=j/6;top=Vector((0,5.8,2.2)).lerp(Vector((0,-3.4,11.5)),a);bot=Vector((0,5.6,2.1)).lerp(Vector((0,-4.2,2.9)),a);q=top.lerp(bot,b);v.append((q.x+1.5*math.sin(b*3.1)*math.sin(a*2.6),q.y,q.z))
h.add(v,[(i*7+j,i*7+j+7,i*7+j+8,i*7+j+1) for i in range(8) for j in range(6)],(.88,.83,.72),sm=True);h.done()
# quay crane
k=B('crane');BL=(.12,.30,.55);
for x in(-9,9):
    for y in(-12,12):k.beam((x,y,0),(x,y,38),1.5,BL)
    k.beam((x,-12,12),(x,12,12),1.3,BL);k.beam((x,-12,38),(x,12,38),1.5,BL);k.beam((x,-12,12),(x,12,38),.8,BL)
for x in(-3,3):k.beam((x,-26,39.5),(x,56,39.5),1.3,BL)
for q in range(-26,57,8):k.beam((-3,q,39.5),(3,q,39.5),.6,BL)
for x in(-9,9):k.beam((x,12,38),(0,8,62),1.1,BL);k.beam((x,-12,38),(0,8,62),.9,BL)
for y in(30,54):
    for x in(-3,3):k.beam((0,8,62),(x,y,40),.35,(.8,.8,.8))
k.box(-5,5,-24,-12,40.3,45,(.85,.85,.82));k.box(-2,2,20,24,35.5,38.5,(.9,.88,.8))
for x in(-2,2):k.beam((x,28,39),(x,28,16),.12,(.1,.1,.1))
k.box(-3.1,3.1,26.8,29.2,13.4,16,(.66,.20,.12));k.done()
# container ship 190 m
s=B('ship');n=16;v=[]
for i in range(n+1):
    t=i/n;y=-95+190*t;w=15*min(1,(1-t)*4.2)**.6*min(1,.72+t*2)
    if i==n:w=.3
    zt=9+(2.5 if t>.88 else 0)
    for x,z in((-w*.8,-6),(-w,1.4),(-w,zt),(w,zt),(w,1.4),(w*.8,-6)):v.append((x,y+(6*(z+6)/18 if t>.9 else 0),z))
for a,c in((0,(.42,.08,.06)),(1,(.06,.12,.24)),(2,(.32,.36,.34)),(3,(.06,.12,.24)),(4,(.42,.08,.06))):s.add(v,[(i*6+a,i*6+a+1,i*6+a+7,i*6+a+6) for i in range(n)],c)
s.add(v[:6],[(0,1,2,3,4,5)],(.06,.12,.24))
CO=[(.58,.12,.08),(.08,.22,.42),(.10,.38,.24),(.74,.42,.08),(.62,.62,.60),(.28,.10,.10),(.12,.40,.46)]
for b in range(11):
    y=-58+b*12.8
    if y+12>84:continue
    for q in range(10):
        if b>9 and not 2<=q<8:continue
        ht=R.randint(2,5)
        for z in range(ht):s.box(-12.3+q*2.46,-12.3+q*2.46+2.4,y,y+12.1,9+z*2.6,9+z*2.6+2.55,R.choice(CO))
s.box(-13,13,-84,-70,9,31,(.88,.88,.85));s.box(-15,15,-82,-73,28,31,(.12,.16,.20));s.box(-4,4,-92,-85,9,34,(.70,.30,.08));s.done()
# car, white by default so instances can tint it
c=B('car');K=(1,1,1);GLS=(.03,.04,.06)
pf=[(-2.25,.35),(-2.3,.85),(-1.45,1.0),(-.75,1.48),(.75,1.5),(1.6,1.02),(2.2,.95),(2.3,.4)]
v=[(x,y,z) for x in(-.9,.9) for y,z in pf];m_=len(pf)
for i in range(m_-1):c.add([v[i],v[i+1],v[m_+i+1],v[m_+i]],[(0,1,2,3)],GLS if i in(2,4) else K)
c.add(v,[tuple(range(m_)),tuple(range(2*m_-1,m_-1,-1))],K)
for x in(-.91,.91):c.add([(x,y,z) for y,z in((-1.3,1.04),(-.72,1.42),(.7,1.43),(1.42,1.05))],[(0,1,2,3)],GLS)
for x in(-.8,.8):
    for y in(-1.45,1.4):
        c.add([(x+o,y+.34*math.cos(j*.7854),.34+.34*math.sin(j*.7854)) for o in(-.14,.14) for j in range(8)],[tuple(range(8)),tuple(range(15,7,-1))]+[(j,(j+1)%8,8+(j+1)%8,8+j) for j in range(8)],(.02,.02,.02))
c.done()
# pigeon: wings are flat in x so the shader can flap them
g=B('pigeon');GR=(.42,.45,.50);v=[];S=[(.17,.004,.0),(.155,.02,.022),(.135,.030,.025),(.11,.028,.012),(.06,.052,0),(0,.058,-.005),(-.07,.04,0),(-.13,.02,.005),(-.16,.012,.005)]
for y,r,z in S:v+=[(r*math.cos(j*.7854),y,z+r*.9*math.sin(j*.7854)) for j in range(8)]
for i in range(len(S)-1):g.add(v[i*8:i*8+16],[(j,(j+1)%8,8+(j+1)%8,8+j) for j in range(8)],(.16,.30,.27) if 1<i<4 else GR if i>3 else (.30,.33,.40),sm=True)
g.add([(-.02,-.13,.008),(.02,-.13,.008),(.07,-.26,.008),(-.07,-.26,.008)],[(0,1,2,3)],(.30,.32,.37))
for q in(1,-1):g.add([(q*.03,.08,.02),(q*.17,.10,.02),(q*.36,-.03,.02),(q*.22,-.06,.02),(q*.05,-.08,.02)],[(0,1,2,3,4) if q<0 else(4,3,2,1,0)],(.62,.65,.69))
g.done()
bpy.ops.export_scene.gltf(filepath=OUT+'/props.glb',export_format='GLB',export_animations=False,export_vertex_color='ACTIVE',export_yup=True)
