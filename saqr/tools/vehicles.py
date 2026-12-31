import bpy,bmesh,math,random,sys
from mathutils import Vector
import numpy as np
from scipy.interpolate import PchipInterpolator as PI
OUT=sys.argv[1];PREV=len(sys.argv)>2;bpy.ops.wm.read_factory_settings(use_empty=True)
def M(n,c,r=.5,m=0.,a=1.,e=None,vc=False):
    k=bpy.data.materials.new(n);k.use_nodes=True;nt=k.node_tree;q=nt.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=r;q.inputs['Metallic'].default_value=m;q.inputs['Alpha'].default_value=a
    if e:q.inputs['Emission Color'].default_value=(*e,1);q.inputs['Emission Strength'].default_value=1
    if vc:i=nt.nodes.new('ShaderNodeVertexColor');i.layer_name='Color';nt.links.new(i.outputs[0],q.inputs['Base Color'])
    return k
MT={'paint':M('paint',(1,1,1),.28,.35),'glass':M('glass',(.03,.045,.05),.05,.2,.42),'trim':M('trim',(1,1,1),.55,.1,vc=True),'front':M('front',(.9,.9,.88),.15,.1,e=(1,.95,.85)),'rear':M('rear',(.55,.02,.02),.2,.1,e=(1,.03,.02))}
class B:
    def __init__(s,n):s.n=n;s.p={}
    def add(s,m,v,f,c=(1,1,1),sm=False):
        o=s.p.setdefault(m,[[],[],[],[]]);k=len(o[0]);o[0]+=[tuple(x) for x in v]
        for q in f:o[1].append([k+i for i in q]);o[2].append(c);o[3].append(sm)
    def box(s,m,x0,x1,y0,y1,z0,z1,c=(1,1,1),b=0):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts:v.co=((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0))
        if b:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=2,affect='EDGES',profile=.6)
        bm.verts.index_update();s.add(m,[v.co[:] for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces],c,bool(b));bm.free()
    def tube(s,m,pts,r,c=(1,1,1),n=8):
        P=[Vector(p) for p in pts];r=r if isinstance(r,(list,tuple)) else [r]*len(P);v=[]
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=d.cross(Vector((0,0,1)));u=(u if u.length>.05 else d.cross(Vector((0,1,0)))).normalized();w=u.cross(d);v+=[p+(u*math.cos(j/n*6.2832)+w*math.sin(j/n*6.2832))*r[i] for j in range(n)]
        s.add(m,v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]+[tuple(range(n-1,-1,-1)),tuple((len(P)-1)*n+j for j in range(n))],c,True)
    def ring(s,m,c0,R,r,c,ax='X',n=24,k=8):
        v=[]
        for i in range(n):
            a=i/n*6.2832
            for j in range(k):
                b=j/k*6.2832;q=R+r*math.cos(b);h=r*math.sin(b);v.append((c0[0]+h,c0[1]+q*math.cos(a),c0[2]+q*math.sin(a)) if ax=='X' else (c0[0]+q*math.cos(a),c0[1]+q*math.sin(a),c0[2]+h))
        s.add(m,v,[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)],c,True)
    def done(s,off=(0,0,0)):
        me=bpy.data.meshes.new(s.n);V=[];F=[];C=[];S=[];I=[];ms=list(s.p)
        for i,m in enumerate(ms):
            v,f,c,sm=s.p[m];k=len(V);V+=[(a-off[0],b-off[1],z-off[2]) for a,b,z in v];F+=[[k+q for q in x] for x in f];C+=c;S+=sm;I+=[i]*len(f)
        me.from_pydata(V,[],F);l=me.color_attributes.new('Color','FLOAT_COLOR','CORNER');j=0
        for p,c,sm,i in zip(me.polygons,C,S,I):
            p.material_index=i;p.use_smooth=sm
            for _ in p.loop_indices:l.data[j].color=(*c,1);j+=1
        for m in ms:me.materials.append(MT[m])
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
        try:me.set_sharp_from_angle(angle=math.radians(38))
        except Exception:pass
        o=bpy.data.objects.new(s.n,me);bpy.context.collection.objects.link(o);print(s.n,len(F));return o
BK=(.025,.025,.03);GY=(.35,.36,.38);CH=(.75,.76,.78);TAN=(.42,.33,.24);LG=(.55,.52,.46)
def car(n,L,w,belt,roof,wb,r,gz,hood,cab,rake,bed=False,bar=False,seat=(.10,.60)):
    b=B(n);h=L/2;f=h;ya,yb=wb/2+.05,-wb/2+.05
    tb=[(-h,belt-.10),(-h+.10,belt-.01)]+([(cab[1]-.02,belt)] )+[(cab[0],belt),(cab[0]+.10,belt-.02),(h-.65,hood),(h-.16,hood-.10),(h,hood-.24)]
    tb=sorted(set(tb));T=PI([p[0] for p in tb],[p[1] for p in tb]);wd=PI([-h,-h+.12,-h+.5,0,h-.7,h-.18,h],[w*.80,w*.93,w,w,w*.985,w*.90,w*.74]);bt=PI([-h,-h+.35,-wb/2,wb/2,h-.35,h],[gz+.14,gz+.02,gz,gz,gz+.02,gz+.10])
    ys=sorted(set([*np.linspace(-h,h,53),-h+.03,h-.03]));ny=len(ys);prof=[(0,0,'b'),(.80,0,'b'),(.95,.035,'s'),(1.,.16,'s'),(1.008,.40,'s'),(1.,.62,'s'),(.985,.80,'s'),(.955,.92,'s'),(.90,.985,'s'),(.72,1.012,'s'),(.36,1.03,'s'),(0,1.035,'s')];np_=len(prof);V=[];F=[]
    for y in ys:
        z0,z1,W=float(bt(y)),float(T(y)),float(wd(y))
        for sx in(1,-1):
            for x,t,_ in prof:V.append((sx*x*W,y,z0+(z1-z0)*t))
    def arch(y,z):return any((y-c)**2+(z-r)**2<(r+.075)**2 for c in(ya,yb))
    for i in range(ny-1):
        for q in(0,1):
            for j in range(np_-1):
                a=i*2*np_+q*np_+j;F.append((a,a+1,a+2*np_+1,a+2*np_))
    for i in(0,ny-1):
        for j in range(np_-1):a=i*2*np_+j;F.append((a,a+1,a+np_+1,a+np_))
    me=bpy.data.meshes.new('t');me.from_pydata(V,[],F);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o)
    cut=[]
    for c in(ya,yb):
        for sx in(1,-1):bpy.ops.mesh.primitive_cylinder_add(radius=r+.07,depth=.62,vertices=36,location=(sx*w,c,r),rotation=(0,math.pi/2,0));cut.append(bpy.context.object)
    if bed:bpy.ops.mesh.primitive_cube_add(size=1,location=(0,(-h+.07+cab[1]-.06)/2,belt));q=bpy.context.object;q.scale=(w*1.72,abs(-h+.07-cab[1]+.06),1.0);bpy.ops.object.transform_apply(location=False,rotation=False);cut.append(q)
    for c in cut:
        d=o.modifiers.new('b','BOOLEAN');d.object=c;d.operation='DIFFERENCE';d.solver='EXACT';bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='b');bpy.data.objects.remove(c)
    m=o.data;P=[v.co.copy() for v in m.vertices]
    for p in m.polygons:
        c=p.center;ins=any((c.y-q)**2+(c.z-r)**2<(r+.068)**2 for q in(ya,yb)) or c.z<gz+.03 or bed and c.y<cab[1]-.05 and abs(c.x)<w*.858 and c.y>-h+.075 and c.z<belt-.02
        b.add('trim' if ins else 'paint',[P[i] for i in p.vertices],[range(len(p.vertices))],BK,not ins and True)
    bpy.data.objects.remove(o)
    # greenhouse: rings at five heights between the belt and the roof
    y0,y1=cab;xb,xt=w*.93,w*.72 if not bed else w*.76;fr,rr=rake;Z=roof-belt
    def rg(t):
        e=1-(1-t)**1.35;x=xb+(xt-xb)*(t**1.25);a=y0-fr*t;c=y1+rr*t;z=belt-.012+Z*(.93*t+.07*e);S=[(0,a+.10*(1-.3*t)),(x*.55,a+.075*(1-.3*t)),(x*.90,a),(x*.985,a-.08)];ln=a-c
        ms=[.40,.435] if not bed else [.55,.59]
        S+=[(x,a-ln*ms[0]),(x,a-ln*ms[1])];S+=[(x*.99,c+ln*.16),(x*.985,c+ln*.115)] if y0-y1>2.1 else [];S+=[(x*.965,c+.09),(x*.88,c),(x*.5,c-.035),(0,c-.04)];return[(q[0],q[1],z) for q in S]
    ts=[0,.07,.30,.58,.86,.93,1];R=[rg(t) for t in ts];k=len(R[0]);long=k>10
    for sx in(1,-1):
        for i in range(len(ts)-1):
            for j in range(k-1):
                q=[R[i][j],R[i][j+1],R[i+1][j+1],R[i+1][j]];pil=j in((2,4,6) if long else (2,4)) or (j==k-4);gl=0<i<len(ts)-2 and not pil
                b.add('glass' if gl else('trim' if pil and j in(4,) and 0<i<len(ts)-2 else 'paint'),[(sx*x,y,z) for x,y,z in q],[(0,1,2,3)],BK,True)
    top=R[-1];rf=[[(x*u,y,z+.045*(1-u*u)) for x,y,z in top] for u in(1,.66,.33,0)]
    for sx in(1,-1):
        for i in range(3):
            for j in range(k-1):b.add('paint',[(sx*x,y,z) for x,y,z in(rf[i][j],rf[i][j+1],rf[i+1][j+1],rf[i+1][j])],[(0,1,2,3)],sm=True)
    # cabin
    b.box('trim',-w*.88,w*.88,y1+.05,y0+.15,gz+.10,gz+.16,BK);sy,sz=seat
    for sx in(.38,-.38):
        b.box('trim',sx-.25,sx+.25,sy-.25,sy+.27,sz-.18,sz-.04,TAN,.05);b.box('trim',sx-.24,sx+.24,sy-.38,sy-.24,sz-.1,sz+.58,TAN,.05);b.box('trim',sx-.13,sx+.13,sy-.37,sy-.27,sz+.62,sz+.82,TAN,.04)
    if not bed or cab[0]-cab[1]>2:b.box('trim',-w*.72,w*.72,sy-1.12,sy-.62,sz-.18,sz-.02,TAN,.05);b.box('trim',-w*.72,w*.72,sy-1.24,sy-1.10,sz-.1,sz+.52,TAN,.05)
    b.box('trim',-w*.90,w*.90,sy+.72,y0+.12,belt-.30,belt-.02,(.05,.05,.055),.05);b.box('trim',-.13,.13,sy-.3,sy+.75,sz-.25,sz+.02,(.06,.06,.065),.03)
    st=(-.38,sy+.50,sz+.36);b.ring('trim',(0,0,0),.185,.017,BK,'Z',24,6);v=b.p['trim'][0];q=len(v)-144
    for i in range(q,len(v)):x,y,z=v[i];a=1.15;v[i]=(st[0]+x,st[1]+y*math.cos(a)-z*math.sin(a),st[2]+y*math.sin(a)+z*math.cos(a))
    b.tube('trim',[st,(st[0],st[1]+.3,st[2]-.12)],.03,BK);b.box('trim',st[0]-.16,st[0]+.16,st[1]-.02,st[1]+.02,st[2]-.02,st[2]+.02,BK)
    # trims and lights
    hw=float(wd(h-.12));zl=float(T(h-.12))
    for sx in(1,-1):
        for fr_ in(0,1):
            a,c=(sx*hw*.56,sx*hw*1.0) if 1 else 0;x0,x1=min(a,c),max(a,c)
            if fr_==0:b.box('front',x0-(.012 if sx<0 else 0),x1+(.012 if sx>0 else 0),h-.24,h-.02,zl-.20,zl-.07,(1,1,1),.03)
        hr=float(wd(-h+.08));zr=float(T(-h+.1));a,c=sx*hr*.66,sx*hr*1.0;a*=1.0;c*=1.02;b.box('rear',min(a,c),max(a,c),-h-.03,-h+.16,zr-(.52 if bed or roof>1.7 else .24),zr-.08,(1,1,1),.02)
        b.box('trim',sx*(w+.10)-.09,sx*(w+.10)+.09,cab[0]-.33-rake[0]*.2,cab[0]-.20-rake[0]*.2,belt+.03,belt+.19,BK,.03)
        b.box('trim',sx*w-.014,sx*w+.014,-wb/2+r+.12,wb/2-r-.06,gz+.02,gz+.11,BK,.01)
        ln=cab[0]-cab[1]
        for y in(cab[0]-.28,cab[0]-ln*.42,*( [cab[0]-ln*.80] if ln>2.1 else [])):b.box('trim',sx*w*1.004-.004,sx*w*1.004+.004,y-.006,y+.006,gz+.12,belt-.07,BK)
        for y in(cab[0]-ln*.34,*([cab[0]-ln*.74] if ln>2.1 else [])):b.box('trim',sx*(w+.012)-.018,sx*(w+.012)+.018,y-.10,y+.10,belt-.17,belt-.135,CH,.01)
        b.tube('trim',[(sx*.52*1,-h+.12,gz+.05),(sx*.52,-h-.02,gz+.05)],.035,CH)
    b.box('trim',-hw*.50,hw*.50,h-.12,h-.012,zl-.26,zl-.07,BK,.02)
    for i in range(4):b.box('trim',-hw*.49,hw*.49,h-.02,h-.004,zl-.245+i*.045,zl-.23+i*.045,CH)
    b.box('trim',-hw*.72,hw*.72,h-.16,h+.012,gz+.10,gz+.26,BK,.04);b.box('trim',-w*.72,w*.72,-h-.012,-h+.12,gz+.10,gz+.22,BK,.03)
    for y in(h+.016,-h-.016):b.box('trim',-.17,.17,y-.004,y+.004,gz+.27,gz+.38,(.9,.9,.88))
    if bed:
        z=belt-.48;b.box('trim',-w*.86,w*.86,-h+.07,cab[1]-.06,z-.02,z+.01,(.12,.12,.13))
    if roof>1.7 and not bed:
        for sx in(1,-1):b.tube('trim',[(sx*w*.60,cab[0]-rake[0]-.1,roof+.02),(sx*w*.60,cab[0]-rake[0]-.3,roof+.09),(sx*w*.60,cab[1]+.5,roof+.09),(sx*w*.60,cab[1]+.3,roof+.02)],.016,CH)
    if bar:
        y=(cab[0]+cab[1])/2-.1;b.box('trim',-.55,.55,y-.13,y+.13,roof+.04,roof+.08,BK,.02);b.box('rear',-.54,-.06,y-.12,y+.12,roof+.08,roof+.18,(1,1,1),.03);b.box('front',.06,.54,y-.12,y+.12,roof+.08,roof+.18,(1,1,1),.03)
        for sx in(1,-1):b.box('trim',sx*w*1.012-.003,sx*w*1.012+.003,-h+.7,h-1.0,gz+.42,gz+.60,(.03,.10,.32))
    b.done()
car('sedan',4.75,.90,.93,1.43,2.78,.335,.20,.90,(1.02,-1.55),(.72,.62))
car('suv',4.92,.97,1.17,1.86,2.85,.40,.30,1.16,(1.05,-2.32),(.50,.22),seat=(.12,.80))
car('pickup',5.35,.93,1.10,1.78,3.15,.39,.32,1.08,(1.15,-.98),(.52,.16),bed=True,seat=(.22,.78))
car('police',4.75,.90,.93,1.43,2.78,.335,.20,.90,(1.02,-1.55),(.72,.62),bar=True)
def wheel(n,r,wd,sp,col=CH):
    b=B(n);t=wd/2;pr=[(r*.64,-t*.9),(r*.86,-t),(r*.97,-t*.8),(r,-t*.35),(r,t*.35),(r*.97,t*.8),(r*.86,t),(r*.64,t*.9)];N=28;v=[(x,q*math.cos(i/N*6.2832),q*math.sin(i/N*6.2832)) for q,x in pr for i in range(N)]
    b.add('trim',v,[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(len(pr)-1) for i in range(N)],BK,True)
    for s in(1,-1):
        b.ring('trim',(s*t*.82,0,0),r*.635,.018,col,'X',N,6);b.add('trim',[(s*t*.35,0,0)]+[(s*t*.35,r*.64*math.cos(i/N*6.2832),r*.64*math.sin(i/N*6.2832)) for i in range(N)],[(0,1+i,1+(i+1)%N) for i in range(N)],(.08,.08,.085))
        for i in range(sp):
            a=i/sp*6.2832;c,q=math.cos(a),math.sin(a);u=lambda R,W,X:(s*X,R*c-W*q,R*q+W*c);b.add('trim',[u(.03,-.05,t*.72),u(.03,.05,t*.72),u(r*.63,.028,t*.80),u(r*.63,-.028,t*.80),u(.03,-.06,t*.4),u(.03,.06,t*.4),u(r*.63,.035,t*.45),u(r*.63,-.035,t*.45)],[(0,1,2,3),(1,5,6,2),(0,3,7,4)],col)
        b.tube('trim',[(s*t*.4,0,0),(s*t*.86,0,0)],.055,col,12)
    b.done()
wheel('wheel',.335,.22,5);wheel('wheelB',.40,.27,6,(.45,.46,.48))
# bicycle: wheel separate
def spokes(n,R,k,w=.017):
    b=B(n);b.ring('trim',(0,0,0),R-w,w,BK,'X',32,6);b.ring('trim',(0,0,0),R-.045,.010,CH,'X',32,5)
    for i in range(k):a=i/k*6.2832;s=.03 if i%2 else -.03;b.tube('trim',[(s,0,0),(0,(R-.045)*math.cos(a),(R-.045)*math.sin(a))],.0016,CH,3)
    b.tube('trim',[(-.05,0,0),(.05,0,0)],.018,GY,8);b.done()
spokes('bikeW',.34,20)
b=B('bike');c=(1,1,1);bb=(0,.10,.30);se=(0,.27,.80);hd=(0,-.0,0)
fY,rY=.55,-.47;bb=(0,-.02,.29);seat=(0,-.17,.80);h1=(0,.40,.86);h0=(0,.43,.72)
for a,q,r in((bb,seat,.017),(bb,h0,.021),(seat,h1,.017),(h1,h0,.022)):b.tube('paint',[a,q],r)
for s in(1,-1):b.tube('paint',[(0,-.05,.29),(s*.055,rY,.34)],.011);b.tube('paint',[(0,-.16,.77),(s*.055,rY,.34)],.009);b.tube('paint',[(s*.02,.44,.70),(s*.055,.47,.55),(s*.055,fY,.34)],.012)
b.tube('trim',[(0,-.17,.80),(0,-.185,.90)],.013,CH);b.box('trim',-.07,.07,-.30,-.10,.90,.945,BK,.02);b.tube('trim',[(0,.40,.86),(0,.37,1.0),(0,.43,1.04)],.014,CH);b.tube('trim',[(-.27,.36,1.05),(-.16,.42,1.04),(.16,.42,1.04),(.27,.36,1.05)],.012,CH)
for s in(1,-1):b.tube('trim',[(s*.18,.41,1.04),(s*.28,.355,1.05)],.017,BK)
b.ring('trim',(.045,-.02,.29),.085,.006,GY,'X',24,4);b.box('front',-.03,.03,.46,.50,.90,.96,b=.01);b.box('rear',-.03,.03,-.22,-.20,.80,.84);b.done()
b=B('crank')
for s in(1,-1):b.box('trim',s*.06-.008,s*.06+.008,-.012,.012,min(0,s*.17),max(0,s*.17),CH);b.box('trim',s*.105-.045,s*.105+.045,-.035,.035,s*.17-.01,s*.17+.01,BK)
b.done()
b=B('scooter');b.box('paint',-.085,.085,-.40,.28,.125,.165,b=.015);b.box('trim',-.075,.075,-.38,.26,.165,.17,BK);b.tube('paint',[(0,.27,.15),(0,.40,.30)],.025);b.tube('paint',[(0,.44,.18),(0,.36,1.12)],.021);b.tube('trim',[(-.24,.34,1.13),(.24,.34,1.13)],.013,GY)
for s in(1,-1):b.tube('trim',[(s*.13,.34,1.13),(s*.25,.34,1.13)],.018,BK)
b.box('front',-.03,.03,.375,.405,.98,1.03,b=.01);b.box('rear',-.03,.03,-.43,-.41,.15,.18);b.box('trim',-.03,.03,-.50,-.34,.19,.21,BK);b.done();b=B('scootW');b.ring('trim',(0,0,0),.085,.022,BK,'X',20,8);b.tube('trim',[(-.02,0,0),(.02,0,0)],.07,GY,14);b.done()
# light aircraft, span 10.6 m
b=B('plane');S=[(3.55,.02,.02,1.32),(3.45,.30,.30,1.32),(3.1,.44,.42,1.32),(2.3,.52,.50,1.34),(1.6,.56,.60,1.42),(.8,.58,.72,1.52),(-.4,.56,.70,1.52),(-1.2,.42,.48,1.46),(-2.6,.22,.28,1.46),(-4.1,.08,.14,1.52),(-4.3,.03,.08,1.54)];N=20;v=[]
for y,x,z,c0 in S:v+=[(x*math.copysign(abs(math.cos(i/N*6.2832))**.75,math.cos(i/N*6.2832)),y,c0+z*math.copysign(abs(math.sin(i/N*6.2832))**.8,math.sin(i/N*6.2832))) for i in range(N)]
for k in range(len(S)-1):
    for i in range(N):
        a=(i+.5)/N*360;g=(4<=k<=5 and (22<a<158) and not(75<a<105 and k==5)) or k==3 and 40<a<140;st=k>=2 and (170<a<200 or a>340 or a<10)
        b.add('glass' if g else 'trim' if st else 'paint',[v[k*N+i],v[k*N+(i+1)%N],v[(k+1)*N+(i+1)%N],v[(k+1)*N+i]],[(0,1,2,3)],(.05,.22,.50),True)
def foil(b,p,q,c0,c1,t,m='paint',vert=False):
    pf=[(0,0),(.05,.5),(.25,1),(.6,.72),(1,.03),(.6,-.3),(.2,-.45),(.05,-.3)];v=[]
    for o,c in((p,c0),(q,c1)):
        for y,z in pf:v.append((o[0]+(z*t*c if vert else 0),o[1]-y*c,o[2]+(0 if vert else z*t*c)))
    n=len(pf);b.add(m,v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],sm=True)
for s in(1,-1):
    foil(b,(0,1.25,2.18),(s*3.0,1.22,2.24),1.55,1.5,.075);foil(b,(s*3.0,1.22,2.24),(s*5.3,1.05,2.34),1.5,1.05,.07);b.tube('trim',[(s*.52,.75,1.05),(s*2.6,.75,2.2)],.035,CH)
    foil(b,(0,-3.55,1.60),(s*1.65,-3.75,1.60),.85,.55,.06);b.tube('trim',[(s*.4,.15,1.0),(s*1.15,.10,.24)],.04,CH);b.box('rear' if s<0 else 'front',s*5.32-.03,s*5.32+.03,.6,.8,2.32,2.38)
    b.box('trim',s*.27-.2,s*.27+.2,.05,.45,1.0,1.12,TAN,.03);b.box('trim',s*.27-.2,s*.27+.2,-.06,.05,1.05,1.75,TAN,.03)
foil(b,(0,-3.15,1.6),(0,-4.0,3.0),1.25,.65,.07,vert=True);b.box('trim',-.5,.5,1.15,1.7,1.2,1.62,(.05,.05,.055),.04);b.tube('trim',[(0,2.7,1.0),(0,2.85,.22)],.04,CH);b.box('front',-.09,.09,3.42,3.5,1.02,1.12,b=.02)
for x,y,r in((1.17,.10,.21),(-1.17,.10,.21),(0,2.85,.19)):b.ring('trim',(x,y,r+.0),r-.07,.07,BK,'X',18,8);b.tube('trim',[(x-.05,y,r),(x+.05,y,r)],r*.5,GY,12)
b.done();b=B('prop');b.tube('trim',[(0,-.12,0),(0,.10,0),(0,.26,0)],[.15,.14,.01],CH,14)
for s in(1,-1):b.add('trim',[(-.05,0,s*.1),(.05,.05,s*.1),(.085,.05,s*.55),(-.075,-.02,s*.55),(.03,.03,s*.98),(-.04,0,s*.98)],[(0,1,2,3),(3,2,4,5)],(.04,.04,.045));b.box('trim',-.045,.045,-.01,.03,min(s*.9,s*.98),max(s*.9,s*.98),(.8,.6,.05))
b.done()
# airliner for the apron (37 m, unbranded)
b=B('jet');S=[(18.5,.05,4.2),(18,.75,4.3),(17,1.35,4.5),(15.2,1.85,4.75),(13,1.95,4.85),(-6,1.95,4.85),(-11,1.6,5.15),(-15.5,.8,5.8),(-18.3,.25,6.3)];N=22;v=[]
for y,r,z in S:v+=[(r*math.cos(i/N*6.2832),y,z+r*math.sin(i/N*6.2832)) for i in range(N)]
b.add('paint',v,[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(len(S)-1) for i in range(N)],sm=True)
for s in(1,-1):
    foil(b,(s*1.2,4.5,3.8),(s*6.5,.2,4.3),7.0,4.0,.05);foil(b,(s*6.5,.2,4.3),(s*17,-6.2,5.2),4.0,1.5,.045);foil(b,(s*17,-6.2,5.2),(s*17.4,-7.4,7.0),1.4,.6,.05);foil(b,(s*.4,-14.3,6.4),(s*6.6,-17.6,6.9),3.6,1.5,.05)
    b.tube('paint',[(s*5.7,3.6,2.75),(s*5.7,3.4,2.75),(s*5.7,1.4,2.75),(s*5.7,-.4,2.85)],[.95,1.05,1.0,.55],n=18);b.tube('trim',[(s*5.7,3.64,2.75),(s*5.7,3.3,2.75)],.86,BK,18)
    for k in range(30):
        y=12.6-k*.68;b.box('trim',s*1.93-.03,s*1.93+.03,y-.13,y+.13,5.12,5.5,(.03,.05,.08))
    for y in(12.9,-6.2):b.box('trim',s*1.9-.05,s*1.9+.05,y-.4,y+.4,4.0,5.9,(.62,.64,.66))
    for y in(-1.6,-2.8):b.tube('trim',[(s*2.6,y,.55),(s*3.3,y,.55)],.55,BK,16)
    b.tube('trim',[(s*2.9,-2.2,.6),(s*2.7,-2.0,4)],.14,CH);b.box('trim',min(s*.35,s*1.2),max(s*.35,s*1.2),16.2,16.6,5.05,5.45,(.03,.05,.08))
foil(b,(0,-11.9,6.3),(0,-17.2,12.4),6.4,2.6,.06,vert=True);b.add('trim',[(x,-13.1-(z-7.6)*.86-d,z) for x in(.20,-.20) for z,d in((8.2,.6),(8.2,3.7),(12.1,2.0),(12.1,.35))],[(0,1,2,3),(4,5,6,7)],(.02,.34,.28))
for x in(-.25,.25):b.tube('trim',[(x-.12,13.6,.4),(x+.12,13.6,.4)],.4,BK,14)
b.tube('trim',[(0,13.6,.4),(0,13.4,3.3)],.1,CH);b.done()
bpy.ops.export_scene.gltf(filepath=OUT+'/vehicles.glb',export_format='GLB',export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
if PREV:
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=False;sc.render.resolution_x=640;sc.render.resolution_y=380;sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.7,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7;su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3;su.rotation_euler=(.7,.5,.3);sc.collection.objects.link(su);cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;MT['paint'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.05,.04,1)
    from PIL import Image
    O=bpy.data.objects;sh=Image.new('RGB',(1920,1140));bpy.ops.mesh.primitive_plane_add(size=200)
    J=[('sedan','wheel',1.44,-1.34,.335,.78,(4.6,5.2,2.1)),('sedan','wheel',1.44,-1.34,.335,.78,(5,-5.4,2.4)),('suv','wheelB',1.475,-1.375,.40,.84,(5,5.4,2.4)),('pickup','wheelB',1.625,-1.525,.39,.80,(5.4,-5.4,3.2)),('police','wheel',1.44,-1.34,.335,.78,(5,4.6,2.6)),('bike','bikeW',.55,-.47,.34,0,(2.1,1.1,1.0)),('scooter','scootW',.46,-.43,.107,0,(2.1,1.1,1.0)),('plane','prop',0,0,0,0,(8,8,4.6)),('jet','jet',0,0,0,0,(30,26,12))]
    ex=[]
    for i,(a,wn,f,r_,zz,x,c) in enumerate(J):
        for o in O:o.hide_render=o.type=='MESH' and o.name not in(a,'Plane')
        for e in ex:O.remove(e)
        ex=[]
        if wn!='jet':
            for y in((f,r_) if wn!='prop' else (3.6,)):
                for sx in((1,-1) if x else (1,)):
                    q=O[wn].copy();q.hide_render=False;q.location=(sx*x,y,zz if wn!='prop' else 1.32);sc.collection.objects.link(q);ex.append(q)
        cam.location=c;t=Vector((0,0,1.6 if a in('plane',) else 4 if a=='jet' else .7));cam.rotation_euler=(t-Vector(c)).to_track_quat('-Z','Y').to_euler();cam.data.lens=42;sc.render.filepath='/tmp/t.png';bpy.ops.render.render(write_still=True);sh.paste(Image.open('/tmp/t.png').convert('RGB'),(i%3*640,i//3*380))
    sh.save('/tmp/v.jpg')
