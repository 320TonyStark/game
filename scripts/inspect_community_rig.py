import bpy
import json
import os
import sys
from mathutils import Vector

def arg_after(flag, default):
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return args[args.index(flag) + 1] if flag in args else default

source = os.path.abspath(arg_after("--source", "vendor"))
out = os.path.abspath(arg_after("--output", "output"))
os.makedirs(out, exist_ok=True)

blend_files = []
for root, _, files in os.walk(source):
    blend_files.extend(os.path.join(root, f) for f in files if f.endswith(".blend"))
if not blend_files:
    raise RuntimeError("Upstream Community Rig archive contained no .blend file")

bpy.ops.wm.open_mainfile(filepath=blend_files[0])

objects = []
meshes = []
armatures = []
for obj in bpy.data.objects:
    objects.append({
        "name": obj.name,
        "type": obj.type,
        "dimensions": [round(float(v), 4) for v in obj.dimensions],
        "vertices": len(obj.data.vertices) if obj.type == "MESH" else 0,
        "polygons": len(obj.data.polygons) if obj.type == "MESH" else 0,
        "materials": [m.name for m in obj.data.materials if m] if obj.type == "MESH" else [],
        "parent": obj.parent.name if obj.parent else None,
    })
    if obj.type == "MESH":
        meshes.append(obj)
    elif obj.type == "ARMATURE":
        armatures.append(obj)

report = {
    "source": "Paddlefruit Project Zomboid Community Rig V4.0.1",
    "source_license": "GPL-3.0",
    "blend_file": os.path.basename(blend_files[0]),
    "object_count": len(objects),
    "mesh_count": len(meshes),
    "armature_count": len(armatures),
    "armatures": [{
        "name": rig.name,
        "bone_count": len(rig.data.bones),
        "bones": [b.name for b in rig.data.bones],
    } for rig in armatures],
    "meshes": [{
        "name": obj.name,
        "vertices": len(obj.data.vertices),
        "polygons": len(obj.data.polygons),
        "uv_layers": len(obj.data.uv_layers),
        "materials": [m.name for m in obj.data.materials if m],
        "armature_modifiers": [m.object.name for m in obj.modifiers if m.type == "ARMATURE" and m.object],
    } for obj in meshes],
    "objects": objects,
}
with open(os.path.join(out, "rig_audit.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

# Render the supplied rig as-is for a truthful baseline inspection.
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
scene.render.resolution_x = 1400
scene.render.resolution_y = 1400
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.world.color = (0.035, 0.035, 0.035)
scene.view_settings.view_transform = "AgX"

# Frame all visible mesh geometry without altering the source model.
points = []
for obj in meshes:
    if obj.hide_render:
        continue
    for corner in obj.bound_box:
        points.append(obj.matrix_world @ Vector(corner))
if not points:
    raise RuntimeError("No visible mesh geometry found in Community Rig file")
min_v = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
max_v = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
center = (min_v + max_v) * 0.5
radius = max((max_v - min_v).length * 0.85, 2.5)

def make_camera(name, direction, filename):
    data = bpy.data.cameras.new(name)
    camera = bpy.data.objects.new(name, data)
    scene.collection.objects.link(camera)
    camera.location = center + Vector(direction).normalized() * radius * 2.2
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    data.lens = 55
    scene.camera = camera
    scene.render.filepath = os.path.join(out, filename)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(camera, do_unlink=True)

# Preserve source materials and create three useful review angles.
make_camera("Review_Front", (0, -1, 0.12), "community_rig_front.png")
make_camera("Review_ThreeQuarter", (1, -1, 0.35), "community_rig_three_quarter.png")
make_camera("Review_Side", (1, 0, 0.12), "community_rig_side.png")

print("COMMUNITY_RIG_AUDIT_OK")
print(json.dumps({k: report[k] for k in ("object_count", "mesh_count", "armature_count")}))
