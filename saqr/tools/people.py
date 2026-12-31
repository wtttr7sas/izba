"""Crowd avatars (Rocketbox, MIT): decimated, one 1024 atlas each -> people.glb"""
import bpy,sys,os,glob,math
from PIL import Image
S,OUT=sys.argv[1],sys.argv[2];bpy.ops.wm.read_factory_settings(use_empty=True)
WHO=[('Male_Adult_19','p0'),('Male_Adult_21','p1'),('Male_Adult_15','p2'),('Male_Adult_05','p3'),('Business_Male_06','p4'),('Construction_Male_07','p5'),('Male_Adult_12','p6'),('Female_Adult_10','p7'),('Female_Adult_06','p8'),('Police_Male_05','p9')]
for who,nm in WHO:
    old=set(bpy.data.objects);d=S if who=='Male_Adult_19' else f'{S}/{who}'
    bpy.ops.import_scene.fbx(filepath=f'{d}/{who}.fbx');new=[o for o in bpy.data.objects if o not in old]
    arm=next(o for o in new if o.type=='ARMATURE');ms=[o for o in new if o.type=='MESH'];b=max((o for o in ms if 'hipoly' in o.name.lower()),key=lambda o:len(o.data.polygons)) if any('hipoly' in o.name.lower() for o in ms) else max(ms,key=lambda o:len(o.data.polygons))
    for o in new:
        if o not in(arm,b):bpy.data.objects.remove(o)
    if arm.animation_data:arm.animation_data_clear()
    # drop hair cards that need transparency on the crowd version
    me=b.data;n=[m.name for m in me.materials];slots={}
    order=sorted(range(len(n)),key=lambda i:(0 if 'body' in n[i] else 1 if 'head' in n[i] else 2));atlas=Image.new('RGBA',(1024,1024),(120,100,80,255));tx={'body':(0,0),'head':(512,0)};free=[(0,512),(512,512)]
    at={}
    for i in order:
        key=n[i].split('.')[0].split('_',1)[1] if '_' in n[i] else n[i];pos=tx.get(key) or free.pop(0);f=glob.glob(f"{d}/{n[i].split('.')[0]}*color.tga");print(who,n[i],pos,bool(f))
        if f:
            im=Image.open(f[0]).convert('RGBA').resize((512,512),Image.LANCZOS);at[i]=im.getchannel('A').getextrema()[0]<60;atlas.paste(im,pos)
            if not at[i]:atlas.paste(im.convert('RGB'),pos)
        slots[i]=pos
    uv=me.uv_layers.active.data
    for p in me.polygons:
        x,y=slots[p.material_index];c=[sum(uv[l].uv[k] for l in p.loop_indices)/p.loop_total for k in(0,1)];fu,fv=math.floor(c[0]),math.floor(c[1])
        for l in p.loop_indices:
            u=min(1,max(0,uv[l].uv[0]-fu));v=min(1,max(0,uv[l].uv[1]-fv));uv[l].uv=((x+2+u*508)/1024,1-(y+2+(1-v)*508)/1024)
        p.material_index=0
    f=f'{S}/{nm}.png';atlas.save(f)
    m=bpy.data.materials.new(nm);m.use_nodes=True;nt=m.node_tree;q=nt.nodes['Principled BSDF'];q.inputs['Roughness'].default_value=.8;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f);nt.links.new(t.outputs[0],q.inputs['Base Color'])
    if any(at.values()):nt.links.new(t.outputs[1],q.inputs['Alpha'])
    me.materials.clear();me.materials.append(m)
    nt_=2500;tri=sum(p.loop_total-2 for p in me.polygons)
    if tri>nt_:
        md=b.modifiers.new('d','DECIMATE');md.ratio=nt_/tri;md.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=b
        while b.modifiers[0].name!='d':bpy.ops.object.modifier_move_up(modifier='d')
        bpy.ops.object.modifier_apply(modifier='d')
    for p in me.polygons:p.use_smooth=True
    b.name=nm;arm.name=nm+'_rig';print(nm,tri,'->',len(me.polygons))
for o in list(bpy.data.objects):
    if o.type=='EMPTY':bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=OUT+'/people.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=84,export_animations=False,export_normals=True)
