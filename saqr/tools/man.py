"""Rocketbox Male_Adult_19 (MIT, (c) Microsoft) + walk/run/idle/sit clips -> one light GLB."""
import bpy,sys,os
S,OUT=sys.argv[1],sys.argv[2];bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=S+'/Male_Adult_19.fbx')
keep=[];arm=None
for o in list(bpy.data.objects):
    print(o.type,o.name,len(o.data.polygons) if o.type=='MESH' else '',o.scale[:],[m.name for m in o.data.materials] if o.type=='MESH' else '')
    if o.type=='ARMATURE':arm=o
mesh=[o for o in bpy.data.objects if o.type=='MESH']
body=next(o for o in mesh if 'hipoly' in o.name.lower() and 'ultra' not in o.name.lower())
for o in mesh:
    if o is not body:bpy.data.objects.remove(o)
if arm.animation_data:arm.animation_data_clear()
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
print('bones',[b.name for b in arm.data.bones])
clips={}
for n,f in(('idle','m_idle_breathe_01'),('walk','m_walk_neutral'),('run','m_run_neutral'),('sit','m_sit_chair_breathe_01'),('wave','m_wave_01'),('talk','m_gestic_talk_neutral_01'),('angry','m_gestic_talk_angry_01'),('phone','m_cell_phone_talk_01'),('laugh','m_gestic_laugh_loud'),('look','m_idle_look_around_01')):
    old=set(bpy.data.objects);oa=set(bpy.data.actions);bpy.ops.import_scene.fbx(filepath=f'{S}/{f}.fbx')
    new=[o for o in bpy.data.objects if o not in old];src=next(o for o in new if o.type=='ARMATURE');act=src.animation_data.action
    print(n,act.name,tuple(act.frame_range),src.scale[:],bpy.context.scene.render.fps)
    # rest poses differ between avatar and clip: rebuild every key from the clip's real bone orientations
    sc_=bpy.context.scene;f0,f1=int(act.frame_range[0]),int(min(act.frame_range[1],{'sit':40,'idle':83,'walk':999,'run':999}.get(n,95)))
    arm.animation_data_clear();arm.animation_data_create();na=bpy.data.actions.new(n);na.use_fake_user=True;arm.animation_data.action=na
    for pb in arm.pose.bones:pb.rotation_mode='QUATERNION'
    arm.rotation_mode='QUATERNION';loc=[];q0=None;last={}
    for f in range(f0,f1+1):
        sc_.frame_set(f);w=src.matrix_world;loc.append(w.translation.copy());t=f-f0
        arm.location=w.translation;arm.rotation_quaternion=w.to_quaternion();arm.keyframe_insert('location',frame=t);arm.keyframe_insert('rotation_quaternion',frame=t)
        for pb in arm.pose.bones:
            sb=src.pose.bones.get(pb.name)
            if not sb:continue
            sl=(sb.parent.matrix.inverted()@sb.matrix) if sb.parent else sb.matrix
            rl=(pb.bone.parent.matrix_local.inverted()@pb.bone.matrix_local) if pb.bone.parent else pb.bone.matrix_local
            if 'Eye' in pb.name or pb.name.startswith('Bip01 M') or 'Mouth' in pb.name or 'lip' in pb.name or 'Masseter' in pb.name or 'Caninus' in pb.name or 'Cheek' in pb.name:continue
            q=rl.to_quaternion().inverted()@sl.to_quaternion()
            if pb.name in last and last[pb.name].dot(q)<0:q.negate()
            last[pb.name]=q.copy();pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=t)
    clips[n]=na
    for o in new:bpy.data.objects.remove(o)
def curves(a):
    if hasattr(a,'fcurves'):return a.fcurves
    return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
import math
from mathutils import Vector
speed={}
for n,a in clips.items():
    for c in curves(a):
        if c.data_path=='location':
            K=c.keyframe_points;f0,v0,f1,v1=K[0].co[0],K[0].co[1],K[-1].co[0],K[-1].co[1]
            print(n,'loc',c.array_index,round(v0,3),round(v1,3))
            if abs(v1-v0)>.3 and c.array_index<2:
                speed[n]=abs(v1-v0)/((f1-f0)/30)
                g=(v1-v0)/(f1-f0)
                for k in K:
                    d=g*(k.co[0]-f0)+v0
                    k.co[1]-=d;k.handle_left[1]-=d;k.handle_right[1]-=d
            elif c.array_index<2:
                m=sum(k.co[1] for k in K)/len(K)
                for k in K:k.co[1]-=m;k.handle_left[1]-=m;k.handle_right[1]-=m
print('speed',speed)
def use(a):
    arm.animation_data_create();arm.animation_data.action=a
    if hasattr(a,'slots') and a.slots:arm.animation_data.action_slot=a.slots[0]
from mathutils import Matrix,Quaternion
PB=arm.pose.bones;B=lambda n:PB['Bip01 '+n];VL=bpy.context.view_layer
def base(n,f=0):
    use(clips[n]);sc_.frame_set(f);loc=arm.location.copy();rot=arm.rotation_quaternion.copy();q={b.name:b.rotation_quaternion.copy() for b in PB}
    arm.animation_data.action=None;arm.location=loc;arm.rotation_quaternion=rot
    for b in PB:b.rotation_quaternion=q[b.name]
    VL.update()
def turn(pb,Q):   # world rotation about the joint
    A=arm.matrix_world.to_3x3().normalized();R=(A.inverted()@Q.to_matrix()@A).to_4x4();h=pb.matrix.translation.copy()
    pb.matrix=Matrix.Translation(h)@R@Matrix.Translation(-h)@pb.matrix;VL.update()
W=lambda b:arm.matrix_world@b.matrix.translation
def aim(b,c,d):
    v=(W(B(c))-W(B(b))).normalized();turn(B(b),v.rotation_difference(Vector(d).normalized()))
def limb(a,b,c,t,hint):   # two-bone IK
    h=W(B(a));l1=(W(B(b))-h).length;l2=(W(B(c))-W(B(b))).length;t=Vector(t);d=t-h;L=min(d.length,(l1+l2)*.995);d.normalize();x=(l1*l1-l2*l2+L*L)/(2*L);y=math.sqrt(max(0,l1*l1-x*x))
    H=Vector(hint);H=(H-d*H.dot(d)).normalized();k=h+d*x+H*y;aim(a,b,k-h);aim(b,c,h+d*L-k)
def grab():return(arm.location.copy(),arm.rotation_quaternion.copy(),{b.name:b.rotation_quaternion.copy() for b in PB})
rx=lambda a,ax:Quaternion(Vector(ax),math.radians(a))
def clip(n,keys,loop=False):
    arm.animation_data_create();a=bpy.data.actions.new(n);a.use_fake_user=True;arm.animation_data.action=a
    for (f0,p0),(f1,p1) in zip(keys,keys[1:]):
        for f in range(f0,f1+(1 if f1==keys[-1][0] else 0)):
            t=(f-f0)/(f1-f0);t=t*t*(3-2*t);arm.location=p0[0].lerp(p1[0],t);arm.rotation_quaternion=p0[1].slerp(p1[1],t);arm.keyframe_insert('location',frame=f);arm.keyframe_insert('rotation_quaternion',frame=f)
            for b in PB:
                if ' M' in b.name or 'Eye' in b.name or 'Mouth' in b.name or 'lip' in b.name or 'Mass' in b.name or 'Can' in b.name or 'Cheek' in b.name:continue
                b.rotation_quaternion=p0[2][b.name].slerp(p1[2][b.name],t);b.keyframe_insert('rotation_quaternion',frame=f)
    clips[n]=a
def fist():
    for sd in 'LR':
        for k in '1234':
            for e in('','1','2'):
                b=B(f'{sd} Finger{k}{e}');b.rotation_quaternion=b.rotation_quaternion@Quaternion((0,0,1),math.radians(-68 if e else -55))
    VL.update()
def guard(tw=0,ln=8,dz=-.05):
    base('idle');arm.location.z+=dz;VL.update();fist();turn(B('Spine'),rx(ln,(1,0,0))@rx(tw,(0,0,1)))
    limb('L Thigh','L Calf','L Foot',(.13,-.22,.09),(0,-1,0));limb('R Thigh','R Calf','R Foot',(-.15,.24,.10),(0,-1,0))
    aim('L UpperArm','L Forearm',(.30,-.55,-.75));aim('L Forearm','L Hand',(-.25,-.72,.62));aim('R UpperArm','R Forearm',(-.32,-.35,-.85));aim('R Forearm','R Hand',(.28,-.62,.72))
guard();G0=grab()
guard(28,12);aim('R UpperArm','R Forearm',(.12,-.98,.06));aim('R Forearm','R Hand',(.12,-1,.04));P1=grab()
guard(-30,12);aim('L UpperArm','L Forearm',(-.12,-.98,.06));aim('L Forearm','L Hand',(-.12,-1,.04));P2=grab()
guard(-20,-6);aim('R UpperArm','R Forearm',(-.5,.35,-.6));P0=grab()
clip('guard',[(0,G0),(12,(G0[0]+Vector((0,0,.02)),G0[1],G0[2])),(24,G0)]);clip('punchR',[(0,G0),(3,P0),(7,P1),(16,G0)]);clip('punchL',[(0,G0),(6,P2),(15,G0)])
base('idle');turn(B('Spine'),rx(-24,(1,0,0)));turn(B('Neck'),rx(-22,(1,0,0)));aim('L UpperArm','L Forearm',(.8,-.3,-.5));aim('R UpperArm','R Forearm',(-.8,-.3,-.5));limb('L Thigh','L Calf','L Foot',(.1,-.1,.1),(0,-1,0));limb('R Thigh','R Calf','R Foot',(-.12,.28,.12),(0,-1,0));H1=grab()
base('idle');I0=grab();clip('hit',[(0,I0),(5,H1),(18,I0)])
def lie(a,z,y=0):arm.rotation_quaternion=rx(a,(1,0,0))@arm.rotation_quaternion;arm.location=Vector((0,y,z));VL.update()
base('idle');lie(-38,.72,.25);aim('L UpperArm','L Forearm',(.8,.1,.4));aim('R UpperArm','R Forearm',(-.8,.1,.4));F1=grab()
base('idle');lie(-88,.13,.55);aim('L UpperArm','L Forearm',(.9,.35,-.05));aim('R UpperArm','R Forearm',(-.75,.6,-.05));limb('R Thigh','R Calf','R Foot',(-.18,-.12,.10),(0,0,1));F2=grab()
clip('fall',[(0,I0),(8,F1),(16,F2),(20,F2)])
base('idle');lie(-30,.42,.2);limb('L Thigh','L Calf','L Foot',(.15,-.25,.09),(0,-1,.5));limb('R Thigh','R Calf','R Foot',(-.15,-.2,.09),(0,-1,.5));aim('R UpperArm','R Forearm',(-.4,.6,-.7));aim('R Forearm','R Hand',(-.1,.3,-1));U1=grab()
base('idle');arm.location.z=.62;VL.update();turn(B('Spine'),rx(35,(1,0,0)));limb('L Thigh','L Calf','L Foot',(.12,-.12,.09),(0,-1,0));limb('R Thigh','R Calf','R Foot',(-.12,.1,.10),(0,-1,0));U2=grab()
clip('getup',[(0,F2),(12,U1),(24,U2),(36,I0)])
# hands on a car wheel (hips at .59)
base('sit');lie(-6,.591);limb('L UpperArm','L Forearm','L Hand',(.17,-.47,.98),(.6,0,-1));limb('R UpperArm','R Forearm','R Hand',(-.17,-.47,.98),(-.6,0,-1));limb('L Thigh','L Calf','L Foot',(.13,-.72,.18),(0,-.3,1));limb('R Thigh','R Calf','R Foot',(-.13,-.72,.18),(0,-.3,1));D=grab();clip('drive',[(0,D),(10,D)])
# bicycle: saddle .92, bars at y -.62 z 1.02, crank at y -.10 z .30
ks=[]
for k in range(9):
    a=k/8*2*math.pi;base('idle');arm.location=Vector((0,.12,.98));VL.update();turn(B('Spine'),rx(26,(1,0,0)));turn(B('Neck'),rx(-18,(1,0,0)))
    for sd,s_,ph in(('L',1,0),('R',-1,math.pi)):limb(f'{sd} Thigh',f'{sd} Calf',f'{sd} Foot',(.10*s_,-.14-.17*math.sin(a+ph),.38+.17*math.cos(a+ph)),(0,-1,.3));limb(f'{sd} UpperArm',f'{sd} Forearm',f'{sd} Hand',(.24*s_,-.52,1.06),(.6*s_,.2,-.8))
    ks.append((k*4,grab()))
clip('bike',ks)
base('idle');arm.location.z+=.13;VL.update();limb('L Thigh','L Calf','L Foot',(.05,-.17,.26),(0,-1,0));limb('R Thigh','R Calf','R Foot',(-.05,.17,.26),(0,-1,0))
for sd,s_ in(('L',1),('R',-1)):limb(f'{sd} UpperArm',f'{sd} Forearm',f'{sd} Hand',(.22*s_,-.40,1.17),(.7*s_,.3,-.7))
K=grab();clip('scoot',[(0,K),(10,K)])
for n_,(sf,sz,bf,bz,bw,pf,pz,ln_) in {'moto0':(-.33,.86,.24,1.13,.30,-.02,.40,20),'moto1':(-.28,.92,.33,1.24,.33,.0,.38,8),'moto2':(-.14,.98,.24,1.24,.36,-.08,.46,12),'moto3':(-.28,.90,.36,1.0,.27,-.26,.50,44)}.items():
    base('idle');arm.location=Vector((0,-sf,sz+.09));VL.update();fist();turn(B('Spine'),rx(ln_,(1,0,0)));turn(B('Neck'),rx(-ln_*.75,(1,0,0)))
    for sd,s_ in(('L',1),('R',-1)):limb(f'{sd} Thigh',f'{sd} Calf',f'{sd} Foot',(.17*s_,-pf,pz),(.35*s_,-1,.5));limb(f'{sd} UpperArm',f'{sd} Forearm',f'{sd} Hand',(bw*s_,-bf+.05,bz+.02),(.8*s_,.3,-.6))
    K=grab();clip(n_,[(0,K),(4,K)])
import numpy as np
from PIL import Image
TX={}
for k,sz in(('body',1024),('head',1024),('keffiyeh',1024)):
    for t in('color','normal'):
        im=Image.open(f'{S}/m250_{k}_{t}.tga').convert('RGBA' if k=='keffiyeh' and t=='color' else 'RGB');q=sz if t=='color' else 512
        im=im.resize((q,q),Image.LANCZOS);im.save(f'/tmp/man/{k}_{t}.png');TX[k,t]=im
print('keff alpha',TX['keffiyeh','color'].getchannel('A').getextrema())
for i,m in enumerate(body.data.materials):
    k=m.name.split('_')[1].split('.')[0];m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
    o=N('ShaderNodeOutputMaterial');b=N('ShaderNodeBsdfPrincipled');L(b.outputs[0],o.inputs[0]);b.inputs['Roughness'].default_value={'body':.78,'head':.5,'keffiyeh':.85}[k];b.inputs['Metallic'].default_value=0
    c=N('ShaderNodeTexImage');c.image=bpy.data.images.load(f'/tmp/man/{k}_color.png');L(c.outputs[0],b.inputs['Base Color'])
    z=N('ShaderNodeTexImage');z.image=bpy.data.images.load(f'/tmp/man/{k}_normal.png');z.image.colorspace_settings.name='Non-Color';nm=N('ShaderNodeNormalMap');L(z.outputs[0],nm.inputs['Color']);L(nm.outputs[0],b.inputs['Normal'])
    if k=='keffiyeh' and TX[k,'color'].getchannel('A').getextrema()[0]<128:L(c.outputs[1],b.inputs['Alpha'])
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.resolution_x=300;sc.render.resolution_y=420;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=.8;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.85,1)
su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3;su.rotation_euler=(.8,.3,.4);sc.collection.objects.link(su)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=60
sh=Image.new('RGB',(300*13,840))
for i,(n,f) in enumerate((('wave',30),('talk',30),('angry',30),('phone',40),('guard',0),('punchR',7),('punchL',6),('hit',5),('fall',18),('getup',24),('drive',0),('bike',6),('scoot',0))):
    use(clips[n]);sc.frame_set(f)
    for j,p in enumerate(((1.6,-4.6,1.5),(3.6,3.2,1.6))):
        cam.location=p;cam.rotation_euler=(Vector((0,0,.95))-Vector(p)).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/t.png';bpy.ops.render.render(write_still=True);sh.paste(Image.open('/tmp/t.png').convert('RGB'),(i*300,j*420))
sh.save('/tmp/man.jpg')
use(clips['idle']);sc.frame_set(1)
for o in(su,cam):bpy.data.objects.remove(o)
for o in list(bpy.data.objects):
    if o.type=='EMPTY':bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=OUT+'/man.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=88,export_animation_mode='ACTIONS',export_anim_slide_to_zero=True,export_force_sampling=True,export_optimize_animation_size=True,export_yup=True)
