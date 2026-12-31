import bpy,numpy as np,math,sys
from mathutils import Vector
from scipy.interpolate import CubicSpline
T,OUT=sys.argv[1],sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
V=[];F=[];UV=[];W=[];M=[];COL=[]   # W: dict bone->w ; COL per face
def add(vs,fs,uvs,ws,mat=0,col=(1,1,1)):
    o=len(V);V.extend(vs);W.extend(ws)
    for f in fs:F.append([o+i for i in f]);UV.append([uvs[i] for i in f] if not callable(uvs) else uvs(f));M.append(mat);COL.append(col)
def uvp(x,y):return(x/2048,1-y/2048)
# ---- body loft
sec=np.array([(-.200,.006,.006,.004),(-.165,.017,.014,.003),(-.12,.031,.025,.001),(-.06,.047,.042,-.004),(.01,.058,.054,-.007),(.07,.061,.057,-.006),(.12,.053,.050,-.001),(.155,.043,.042,.006),(.185,.036,.037,.013),(.212,.034,.036,.018),(.238,.0305,.0325,.019),(.258,.022,.025,.016),(.272,.0145,.0165,.011),(.280,.009,.011,.008)])
cs=CubicSpline(sec[:,0],sec[:,1:]);NR,NS=64,40
ys=np.linspace(.280,-.200,NR);vs=[];ws=[];uv={}
L=.48
for i,y in enumerate(ys):
    w,h,z=cs(y)
    for j in range(NS+1):
        a=j/NS*2*math.pi   # 0 = belly
        # slightly flat back, deep keel
        s=math.sin(a);c=-math.cos(a);k=1.0 if c<0 else .93
        vs.append((w*s*(1+.04*c*c),y,z+h*c*k))
        hd=min(max((y-.135)/.06,0),1);tl=min(max((-.10-y)/.06,0),1)
        ws.append({'head':hd*hd*(3-2*hd),'tail':tl*.7,'body':1-hd*hd*(3-2*hd)-tl*.7})
fs=[];uvs=[uvp((j/NS)*2046+1,(.280-ys[i])/L*766+1) for i in range(NR) for j in range(NS+1)]
for i in range(NR-1):
    for j in range(NS):
        a=i*(NS+1)+j;fs.append((a,a+1,a+NS+2,a+NS+1))
add(vs,fs,uvs,ws)
# ---- beak, cere, eyes (material 1 = vertex colour)
def blob(c,r,bone,col,n=12,m=8,sc=(1,1,1),mat=1):
    vs=[];fs=[]
    for i in range(m+1):
        t=i/m*math.pi
        for j in range(n):
            p=j/n*2*math.pi;vs.append((c[0]+r*sc[0]*math.sin(t)*math.cos(p),c[1]+r*sc[1]*math.sin(t)*math.sin(p),c[2]+r*sc[2]*math.cos(t)))
    for i in range(m):
        for j in range(n):fs.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    add(vs,fs,[(.5,.5)]*len(vs),[{bone:1}]*len(vs),mat,col)
def tube(pts,rad,bone,cols,n=10,flat=1.):
    vs=[];fs=[];P=[Vector(p) for p in pts]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();s=d.cross(Vector((0,0,1)))
        if s.length<.05:s=d.cross(Vector((0,1,0)))
        s.normalize();u=s.cross(d)
        for j in range(n):
            a=j/n*2*math.pi;vs.append(tuple(p+s*rad[i]*flat*math.cos(a)+u*rad[i]*math.sin(a)))
    for k in range(len(P)-1):
        fs=[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for j in range(n)]
        o=len(V)
        add([vs[q] for q in range(k*n,(k+2)*n)],[tuple(q-k*n for q in f) for f in fs],[(.5,.5)]*(2*n),[{bone:1}]*(2*n),1,cols[min(k,len(cols)-1)])
Y=(.92,.68,.12);G=(.36,.42,.50);D=(.035,.035,.05)
tube([(0,.268,.012),(0,.279,.0115),(0,.284,.0105)],[.0135,.0128,.0118],'head',[Y,Y],14,.95)
tube([(0,.283,.0105),(0,.291,.0085),(0,.298,.0040),(0,.3015,-.0030),(0,.3005,-.0090)],[.0118,.0100,.0074,.0042,.0006],'head',[G,G,(.2,.23,.29),D],14,.8)
tube([(0,.278,.0020),(0,.288,-.0005),(0,.2945,-.0025)],[.0075,.0052,.001],'head',[G,(.3,.34,.4)],10,1.)
for s in(1,-1):
    blob((s*.0262,.2400,.0250),.0074,'head',Y,14,8,(.5,1.12,1.05));blob((s*.0277,.2404,.0250),.0062,'head',(.045,.02,.012),14,8,(.62,1,1))
    blob((s*.0308,.2425,.0274),.0011,'head',(1,1,1),6,4)
    # brow ridge
    tube([(s*.0225,.253,.0318),(s*.0262,.243,.0340),(s*.0255,.229,.0325)],[.0018,.0034,.0010],'head',[(.44,.32,.22)]*2,8)
# ---- feathers
CELL={'pt':0,'pu':1,'st':2,'su':3,'ct':4,'cu':5,'tt':6,'tu':7}
def feather(base,ang,length,width,kind,ws,z=0.,droop=.05,sh=1,sweep=0.,nl=9,tipw=.5,cup=.10,roll=0.):
    """blade in the xy plane; ang from -Y towards +X*sh"""
    d=Vector((math.sin(ang)*sh,-math.cos(ang),0));p=Vector((math.cos(ang)*sh,math.sin(ang),0))
    for side,cell in((1,kind+'t'),(-1,kind+'u')):
        vs=[];uv=[];c=CELL[cell]*256
        for i in range(nl+1):
            t=i/nl;wd=width*min(1,.35+2.2*t)*(1 if t<tipw else math.sqrt(max(0,1-((t-tipw)/(1-tipw))**2.6)))
            if i==nl:wd=width*.10
            for j,x in enumerate((-1,-.45,0,.45,1)):
                q=Vector(base)+d*(length*t)+p*(wd*.5*x+sweep*length*t*t)
                q.z+=z-droop*length*t*t-cup*wd*x*x*.5+roll*wd*x+(.0007 if side>0 else -.0007)*(1-abs(x))
                vs.append(tuple(q));uv.append(uvp(c+128+x*122,1284+t*760))
        fs=[]
        for i in range(nl):
            for j in range(4):
                a=i*5+j;f=(a,a+5,a+6,a+1)
                if (side*sh)<0:f=f[::-1]
                fs.append(f)
        add(vs,fs,uv,[ws]*len(vs))
lerp=lambda a,b,t:tuple(a[k]+(b[k]-a[k])*t for k in range(3))
SH,EL,WR,TP=(.045,.085,.022),(.165,.040,.026),(.300,.108,.022),(.432,.072,.018)
for s in(1,-1):
    X=lambda p:(p[0]*s,p[1],p[2]);n='R' if s>0 else 'L'
    pl=[.170,.180,.194,.210,.226,.242,.256,.266,.262,.236]
    for i in range(10):
        t=i/9;b=lerp((.302,.070,.021),(.428,.066,.017),t);a=math.radians(17+61*t**1.05)
        w={f'w2{n}':max(0,.45-i*.22),f'w3{n}':1-max(0,.45-i*.22)}
        feather(X(b),a,pl[i],.040-.010*t,'p',w,z=-.0011*i,droop=.045,sh=s,sweep=-.05*t,tipw=.55-.22*t,roll=.10*s*0+.09)
    for i in range(13):
        t=i/12;b=lerp((.158,.020,.024),(.298,.064,.022),t);a=math.radians(1+15*t)
        w={f'w2{n}':1-max(0,.4-(12-i)*.2)-max(0,.4-i*.15),f'w3{n}':max(0,.4-(12-i)*.2),f'w1{n}':max(0,.4-i*.15)}
        feather(X(b),a,.150+.012*t,.038,'s',w,z=.0010*(12-i)*.5,droop=.09,sh=s,tipw=.66,roll=.08)
    for i in range(6):
        t=i/5;b=lerp((.052,.030,.022),(.150,.020,.024),t)
        feather(X(b),math.radians(-3+4*t),.128+.02*t,.040,'s',{f'w1{n}':.35+.65*t,'body':.65-.65*t},z=.008-.001*i,droop=.10,sh=s,tipw=.62,roll=.06)
    # greater + median coverts, above and below
    for row,(zz,ln,wd,back,nn,kd) in enumerate(((.0062,.074,.027,.0,26,'c'),(.0098,.050,.022,.022,28,'c'),(-.0066,.066,.027,.0,24,'c'))):
        for i in range(nn):
            t=i/(nn-1);x=.055+.372*t
            by=np.interp(x,[.055,.16,.30,.38,.43],[.028,.024,.068,.076,.068])+back
            a=math.radians(np.interp(x,[.05,.16,.30,.43],[-2,2,17,74]));l=ln*(1 if x<.31 else 1.12)
            w3=min(max((x-.285)/.03,0),1);w1=min(max((.18-x)/.04,0),1);bd=min(max((.10-x)/.05,0),.7)
            feather((x*s,by,.021),a,l,wd,kd,{f'w3{n}':w3,f'w1{n}':w1*(1-bd),'body':w1*bd,f'w2{n}':1-w3-w1},z=zz*(1 if x<.36 else .7),droop=.13 if zz>0 else -.05,sh=s,nl=5,tipw=.5,roll=.05)
    # airfoil that carries the lesser coverts
    LE=CubicSpline([0,.3,.62,.82,1],[(.018,.112),(.150,.108),(.300,.124),(.385,.106),(.442,.064)]);TE=CubicSpline([0,.3,.62,.82,1],[(.018,-.010),(.150,.004),(.300,.052),(.385,.060),(.440,.056)])
    ns,nc=30,9;TH=lambda t:.0165*(1-t)**.7+.0025
    for k in(0,1):
        vs=[];uv=[];ws=[]
        for i in range(ns+1):
            t=i/ns;a,b=LE(t),TE(t)
            for j in range(nc+1):
                c=j/nc;th=TH(t)*(2.6*math.sqrt(c)*(1-c)+.05*(1-c))*(1 if k==0 else -.55)
                x,y=a[0]+(b[0]-a[0])*c,a[1]+(b[1]-a[1])*c
                vs.append((x*s,y,.021+.002*(1-t)+th));uv.append(uvp(1024*k+4+t*1016,772+c*500))
                w3=min(max((x-.275)/.05,0),1);w1=min(max((.20-x)/.07,0),1);bd=min(max((.11-x)/.07,0),.85)
                ws.append({f'w3{n}':w3,f'w1{n}':w1*(1-bd),'body':w1*bd,f'w2{n}':max(0,1-w3-w1)})
        fs=[]
        for i in range(ns):
            for j in range(nc):
                a=i*(nc+1)+j;f=(a,a+1,a+nc+2,a+nc+1)
                if (s>0)==(k==1):f=f[::-1]
                fs.append(f)
        add(vs,fs,uv,ws)
    # legs: feathered trousers, tarsus, toes, talons
    lg=f'leg{n}'
    blob((s*.024,-.052,-.042),.020,lg,(.80,.70,.56),12,8,(.9,1.7,1.1));blob((s*.025,-.074,-.052),.0135,lg,(.72,.60,.46),12,8,(.8,1.6,.9))
    tube([(s*.025,-.080,-.054),(s*.026,-.105,-.056),(s*.026,-.126,-.054)],[.0062,.0048,.0056],lg,[Y])
    for a,l in((-.55,.030),(0,.036),(.55,.030),(3.14,.020)):
        dx,dy=math.sin(a),-math.cos(a);b=(s*.026,-.126,-.054)
        P=[(b[0]+dx*l*t,b[1]+dy*l*t,b[2]-.006*math.sin(t*3)) for t in(0,.33,.66,1)]
        tube(P,[.0044,.0040,.0036,.0030],lg,[Y],8)
        e=P[-1];tube([e,(e[0]+dx*.006,e[1]+dy*.006,e[2]-.002),(e[0]+dx*.0085,e[1]+dy*.0085,e[2]-.009)],[.0028,.0018,.0003],lg,[D],7)
# ---- tail
for i in range(12):
    k=i-5.5;a=math.radians(abs(k)*2.7);sg=1 if k>0 else -1
    feather((k*.0036,-.150,.006),a,.205-.0022*k*k*.6,.034,'t',{'tail':1},z=-.0009*abs(k),droop=.02,sh=sg,tipw=.8,cup=.06)
for i in range(10):
    k=i-4.5;feather((k*.006,-.118,.012-.0006*k*k),math.radians(abs(k)*2.2),.085,.026,'c',{'tail':1},z=-.0005*abs(k),droop=.05,sh=1 if k>0 else -1,nl=5)
    feather((k*.006,-.110,-.010+.0006*k*k),math.radians(abs(k)*2.2),.085,.026,'c',{'tail':1},droop=-.04,sh=1 if k>0 else -1,nl=5)
me=bpy.data.meshes.new('falcon');me.from_pydata(V,[],F);uvl=me.uv_layers.new(name='UVMap');vc=me.color_attributes.new('Color','FLOAT_COLOR','CORNER')
li=0
for f,(uv,c,m) in enumerate(zip(UV,COL,M)):
    for q in range(len(uv)):
        uvl.data[li].uv=uv[q];vc.data[li].color=(*c,1);li+=1
for p,m in zip(me.polygons,M):p.material_index=m;p.use_smooth=True
def mat(n,tex):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.62 if tex else .32
    if tex:
        i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(T+'/fcol.png');nt.links.new(i.outputs[0],b.inputs['Base Color'])
        k=nt.nodes.new('ShaderNodeTexImage');k.image=bpy.data.images.load(T+'/fnrm.png');k.image.colorspace_settings.name='Non-Color';nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(k.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
    else:
        i=nt.nodes.new('ShaderNodeVertexColor');i.layer_name='Color';nt.links.new(i.outputs[0],b.inputs['Base Color'])
    return m
me.materials.append(mat('plumage',1));me.materials.append(mat('bare',0));me.validate();me.update()
ob=bpy.data.objects.new('Falcon',me);bpy.context.collection.objects.link(ob)
ar=bpy.data.armatures.new('rig');ao=bpy.data.objects.new('Rig',ar);bpy.context.collection.objects.link(ao)
bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,p=None):
    b=ar.edit_bones.new(n);b.head=h;b.tail=t
    if p:b.parent=ar.edit_bones[p]
bone('body',(0,0,0),(0,.1,0));bone('head',(0,.150,.006),(0,.25,.016),'body');bone('tail',(0,-.125,.004),(0,-.25,.004),'body')
for s,n in((1,'R'),(-1,'L')):
    X=lambda p:(p[0]*s,p[1],p[2])
    bone('w1'+n,X(SH),X(EL),'body');bone('w2'+n,X(EL),X(WR),'w1'+n);bone('w3'+n,X(WR),X(TP),'w2'+n);bone('leg'+n,(s*.024,-.045,-.03),(s*.025,-.09,-.054),'body')
bpy.ops.object.mode_set(mode='OBJECT')
gs={b.name:ob.vertex_groups.new(name=b.name) for b in ar.bones}
for i,w in enumerate(W):
    for k,v in w.items():
        if v>.001:gs[k].add([i],v,'REPLACE')
md=ob.modifiers.new('a','ARMATURE');md.object=ao;ob.parent=ao
print('verts',len(V),'faces',len(F))
bpy.ops.export_scene.gltf(filepath=OUT+'/falcon.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=88,export_animations=False,export_skins=True,export_vertex_color='ACTIVE',export_yup=True)
# ---- preview
if len(sys.argv)>3:
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.render.resolution_x=900;sc.render.resolution_y=600
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.75,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
    su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3.5;su.rotation_euler=(.7,.4,0);sc.collection.objects.link(su)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
    for k,p in enumerate([(0.05,-1.1,.55),(.55,.75,.22),(0,.1,-1.5)]):
        cam.location=p;cam.rotation_euler=(Vector((0,0.02,0))-Vector(p)).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{sys.argv[3]}/f{k}.png';bpy.ops.render.render(write_still=True)
