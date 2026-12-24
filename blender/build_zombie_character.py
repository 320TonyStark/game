import bpy, math, os
from mathutils import Vector
from math import radians

OUT = os.path.abspath(os.environ.get("ASSET_OUT", "output/zombie-character"))
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.armatures):
    pass
scene=bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items.keys() else 'BLENDER_EEVEE'
scene.render.resolution_x=1500; scene.render.resolution_y=1500; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.world.color=(0.025,0.032,0.04)

def mat(name,color,rough=0.85,metal=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    return m
variant = os.environ.get("ZOMBIE_VARIANT", "office").lower()
skin=mat('Sallow mottled skin',(0.25,.30,.22)); skin2=mat('Bruised skin',(.19,.22,.19))
palettes = {
    "office": ((.19,.12,.085),(.34,.24,.16),(.075,.09,.085),(.055,.035,.023)),
    "maintenance": ((.12,.16,.13),(.29,.24,.13),(.10,.075,.045),(.045,.035,.025)),
    "medical": ((.16,.20,.19),(.38,.39,.32),(.11,.12,.13),(.055,.035,.023)),
}
shirt_color, seam_color, pants_color, boot_color = palettes.get(variant, palettes["office"])
shirt=mat('Worn uniform fabric',shirt_color); shirt2=mat('Faded seams',seam_color)
pants=mat('Worn trousers',pants_color); boots=mat('Cracked leather',boot_color)
hair=mat('Greasy dark hair',(.035,.028,.022)); eye=mat('Clouded eyes',(.48,.42,.28),.3)
teeth=mat('Old teeth',(.58,.53,.4)); wound=mat('Dried wound',(.20,.035,.025))
def uv(name,loc,scale,material,seg=24,rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons:p.use_smooth=True
    return o
def cyl_between(name,a,b,r,material,r2=None,verts=16):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=(r if r2 is None else r2), depth=d.length, location=(a+b)/2)
    o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.data.materials.append(material)
    bevel=o.modifiers.new('Soft worn edges','BEVEL'); bevel.width=.035; bevel.segments=2
    o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return o
# Torso, pelvis and layered, torn clothes
uv('Pelvis',(0,0,1.02),(.30,.20,.27),pants)
uv('Chest beneath shirt',(0,0,1.53),(.37,.23,.48),shirt)
uv('Shoulder left',(-.39,0,1.79),(.20,.21,.22),shirt); uv('Shoulder right',(.39,0,1.79),(.20,.21,.22),shirt)
uv('Collar',(0,-.005,1.91),(.18,.18,.13),shirt2)
# shirt placket, seams, pockets and frayed strips
cyl_between('Button placket',(0,-.237,1.25),(0,-.237,1.82),.018,shirt2,verts=10)
for z in [1.35,1.48,1.61,1.74]: uv('Dull shirt button',(0,-.258,z),(.018,.012,.018),teeth,12,8)
for x in [-.22,.22]:
    uv('Chest pocket',(x,-.232,1.62),(.105,.025,.12),shirt2)
    cyl_between('Pocket seam',(x-.09,-.26,1.52),(x+.09,-.26,1.52),.009,teeth,verts=8)
# Neck and anatomically shaped head
cyl_between('Neck',(0,0,1.83),(0,0,2.04),.115,skin)
uv('Skull',(0,-.015,2.18),(.235,.205,.30),skin)
uv('Jaw',(0,-.075,2.025),(.19,.18,.13),skin2)
uv('Cheek left',(-.16,-.155,2.12),(.085,.07,.10),skin2); uv('Cheek right',(.16,-.155,2.12),(.085,.07,.10),skin)
uv('Nose bridge',(0,-.205,2.17),(.052,.07,.12),skin)
uv('Nose tip',(0,-.265,2.115),(.07,.06,.045),skin2)
for x in [-.095,.095]:
    uv('Eye socket',(x,-.181,2.235),(.075,.045,.055),skin2)
    uv('Clouded eye',(x,-.219,2.235),(.037,.018,.026),eye,16,10)
    uv('Sunken brow',(x,-.206,2.29),(.09,.045,.035),skin2)
uv('Open mouth shadow',(0,-.232,2.045),(.105,.025,.045),wound)
for x in [-.055,-.018,.02,.055]: uv('Uneven tooth',(x,-.255,2.045),(.012,.012,.018),teeth,10,8)
# Hair cap and ragged locks
uv('Hair crown',(0,.005,2.405),(.24,.205,.105),hair)
for i in range(11):
    x=-.20+i*.04
    uv('Clumped hair lock',(x,.0+(i%3)*.035,2.36-(i%4)*.018),(.035,.07,.105),hair,12,8)
# Arms, sleeves, exposed forearms, hands and fingers
for side in [-1,1]:
    s=side
    uv('Sleeve upper',(s*.46,0,1.68),(.17,.18,.25),shirt)
    cyl_between('Sleeve forearm',(s*.49,0,1.55),(s*.56,-.005,1.28),.125,shirt, .09)
    uv('Torn sleeve cuff',(s*.56,-.005,1.27),(.10,.105,.055),shirt2)
    cyl_between('Forearm',(s*.56,-.005,1.25),(s*.60,-.025,.98),.082,skin,.065)
    uv('Wrist',(s*.60,-.025,.96),(.07,.065,.07),skin2)
    uv('Palm',(s*.62,-.055,.86),(.095,.055,.11),skin)
    for j in range(4):
        xx=s*(.555+j*.043)
        cyl_between('Crooked finger',(xx,-.065,.83),(xx+s*.012,-.08,.73-(j%2)*.025),.018,skin,.013,10)
    cyl_between('Thumb',(s*.55,-.06,.88),(s*.49,-.08,.80),.023,skin,.016,10)
    # sleeves with torn fabric strips
    uv('Elbow patch',(s*.51,-.145,1.48),(.08,.018,.09),shirt2)
# Legs with jeans, knees and boots
for side in [-1,1]:
    x=side*.17
    cyl_between('Jeans thigh',(x,0,1.02),(x*1.05,0,.58),.16,pants,.12)
    uv('Knee',(x*1.05,-.005,.57),(.125,.14,.13),pants)
    cyl_between('Jeans shin',(x*1.05,0,.55),(x*1.12,-.015,.16),.105,pants,.085)
    uv('Boot upper',(x*1.12,-.035,.13),(.13,.20,.13),boots)
    uv('Boot sole',(x*1.12,-.07,.045),(.14,.23,.045),mat('Rubber sole',(.018,.018,.016)))
# Distinct occupational details for each survivor archetype
if variant == "office":
    # Loose, stained tie
    cyl_between('Loose necktie',(0,-.205,1.88),(0,-.255,1.40),.045,mat('Tie charcoal',(.035,.045,.055)),.012,12)
elif variant == "maintenance":
    # Workman's cap and tool pouch
    uv('Work cap crown',(0,.0,2.44),(.22,.19,.065),mat('Faded work cap',(.16,.18,.12)))
    uv('Work cap brim',(0,-.16,2.405),(.19,.10,.025),mat('Cap brim',(.10,.12,.08)))
    uv('Tool pouch',(.23,-.22,1.18),(.12,.055,.10),mat('Tool pouch leather',(.10,.055,.025)))
elif variant == "medical":
    # Torn medical overshirt panels and ID badge
    uv('Medical overshirt left',(-.19,-.20,1.48),(.14,.045,.31),mat('Faded medical coat',(.32,.35,.31)))
    uv('Medical overshirt right',(.19,-.20,1.48),(.14,.045,.31),mat('Faded medical coat',(.32,.35,.31)))
    uv('Medical ID badge',(.20,-.26,1.72),(.045,.018,.06),mat('Badge plastic',(.55,.58,.52)),12,8)
# Damage, stains, abrasions
for loc,sc in [((-.12,-.226,1.46),(.065,.012,.035)),((.13,-.218,1.31),(.05,.012,.025)),((-.19,-.19,2.16),(.025,.012,.045)),((.57,-.09,1.10),(.025,.012,.07))]:
    uv('Old abrasion',loc,sc,wound,16,10)
# Rig with core bones; mesh parts are grouped with deforming armature through nearest-bone weights
arm=bpy.data.armatures.new('SurvivorRig'); rig=bpy.data.objects.new('Zombie_Rig',arm); scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,parent=None,connected=False):
    b=arm.edit_bones.new(n); b.head=h; b.tail=t
    if parent:b.parent=arm.edit_bones[parent]; b.use_connect=connected
bone('root',(0,0,.05),(0,0,.95))
bone('spine',(0,0,.95),(0,0,1.65),'root')
bone('chest',(0,0,1.65),(0,0,1.88),'spine')
bone('neck',(0,0,1.88),(0,0,2.05),'chest')
bone('head',(0,0,2.05),(0,0,2.36),'neck')
for s,n in [(-1,'L'),(1,'R')]:
    bone(n+'_upper_arm',(s*.20,0,1.78),(s*.50,0,1.48),'chest')
    bone(n+'_forearm',(s*.50,0,1.48),(s*.60,0,.98),n+'_upper_arm')
    bone(n+'_hand',(s*.60,0,.98),(s*.62,0,.78),n+'_forearm')
    bone(n+'_thigh',(s*.16,0,1.02),(s*.18,0,.56),'root')
    bone(n+'_shin',(s*.18,0,.56),(s*.19,0,.14),n+'_thigh')
bpy.ops.object.mode_set(mode='OBJECT'); rig.show_in_front=True
# Parent all character pieces to the rig with sensible rigid bone weights
for o in list(scene.objects):
    if o==rig or o.type!='MESH':continue
    name=o.name.lower()
    if any(k in name for k in ['head','skull','jaw','cheek','nose','eye','brow','mouth','tooth','hair','neck']): bn='head' if name not in ['neck'] else 'neck'
    elif any(k in name for k in ['boot','sole']): bn='L_shin' if o.location.x<0 else 'R_shin'
    elif any(k in name for k in ['jeans thigh','knee']): bn='L_thigh' if o.location.x<0 else 'R_thigh'
    elif 'jeans shin' in name: bn='L_shin' if o.location.x<0 else 'R_shin'
    elif any(k in name for k in ['sleeve','shoulder','elbow']): bn='L_upper_arm' if o.location.x<0 else 'R_upper_arm'
    elif any(k in name for k in ['forearm','wrist','palm','finger','thumb']): bn='L_forearm' if o.location.x<0 else 'R_forearm'
    elif any(k in name for k in ['pelvis']): bn='root'
    elif any(k in name for k in ['chest','collar','button','pocket','placket','abrasion']): bn='chest'
    else: bn='spine'
    vg=o.vertex_groups.new(name=bn); vg.add(list(range(len(o.data.vertices))),1.0,'REPLACE')
    mod=o.modifiers.new('Character deformation','ARMATURE'); mod.object=rig
    o.parent=rig
# Ground and studio setup
groundmat=mat('Studio floor',(.035,.043,.047))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,0)); floor=bpy.context.object; floor.name='Studio floor'; floor.data.materials.append(groundmat)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,power,size,color):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size; d.color=color
    o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc; aim(o,(0,0,1.2))
area('Warm key',(-3,-4,5),850,4,(1,.72,.48)); area('Cool fill',(3,-2,3),500,3,(.48,.65,1)); area('Rim',(1,3,4),1100,2,(1,.35,.18))
camd=bpy.data.cameras.new('Portrait camera'); cam=bpy.data.objects.new('Portrait camera',camd); scene.collection.objects.link(cam)
cam.location=(3.2,-5.6,2.7); aim(cam,(0,0,1.22)); camd.lens=58; scene.camera=cam
scene.render.filepath=os.path.join(OUT,variant+'_zombie_review.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,variant+'_zombie.blend'))
bpy.ops.render.render(write_still=True)
# GLB export: character objects and armature only
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o==rig or (o.type=='MESH' and o!=floor):o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,variant+'_zombie.glb'),export_format='GLB',use_selection=True,export_animations=True)
print('ZOMBIE_ASSET_BUILD_OK:', variant)
