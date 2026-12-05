"""ITAI 4371 Lab 2: builds, renders, and saves the separator skid scene.
Run inside Blender: Scripting workspace > New > paste > Alt+P.
Outputs go to Documents/ITAI4371_Lab2/.
"""
import bpy, os, math

out_dir = os.path.join(os.path.expanduser("~"), "Documents", "ITAI4371_Lab2")
os.makedirs(out_dir, exist_ok=True)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)

def mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1.0)
    return m

steel = mat("Steel_Gray", (0.45, 0.47, 0.50))
gravel = mat("Gravel_Tan", (0.50, 0.42, 0.30))
green = mat("Enclosure_Green", (0.08, 0.28, 0.14))
yellow = mat("Valve_Yellow", (0.85, 0.60, 0.08))

def add(kind, name, loc, dims, rot=(0,0,0), m=steel):
    if kind == "plane":
        bpy.ops.mesh.primitive_plane_add(location=loc)
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(location=loc)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = [math.radians(a) for a in rot]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    o.data.materials.append(m)
    return o

add("plane", "Gravel_Pad", (0, 0, 0), (30, 30, 0), m=gravel)
add("cube", "Skid_Base", (0, 0, 0.1), (4, 1.8, 0.2))
add("cyl", "Separator_V100", (0, 0, 0.9), (1, 1, 3), rot=(0, 90, 0))
add("cube", "Saddle_01", (-1, 0, 0.4), (0.3, 1.2, 0.4))
add("cube", "Saddle_02", (1, 0, 0.4), (0.3, 1.2, 0.4))
add("cyl", "Inlet_Pipe", (-2.2, 0, 0.9), (0.15, 0.15, 1.5), rot=(0, 90, 0))
add("cyl", "Gas_Outlet", (0, 0, 1.6), (0.15, 0.15, 0.5))
add("cyl", "Water_Dump_Line", (0.8, -0.55, 0.3), (0.1, 0.1, 0.5))
add("cube", "Dump_Valve_LV101", (0.8, -0.55, 0.35), (0.3, 0.3, 0.3), m=yellow)
add("cube", "PLC_Enclosure", (-0.5, -2.4, 1.0), (0.3, 0.6, 0.8), m=green)
add("cube", "PLC_Post", (-0.5, -2.4, 0.3), (0.08, 0.08, 0.6))

bpy.ops.object.light_add(type='AREA', location=(3, -4, 6))
L = bpy.context.active_object
L.name = "Area_Light"
L.data.energy = 1200
L.data.size = 5
L.rotation_euler = (math.radians(30), 0, math.radians(35))
bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
S = bpy.context.active_object
S.name = "Sun_Light"
S.data.energy = 2.5
S.rotation_euler = (math.radians(50), 0, math.radians(-40))

bpy.ops.object.camera_add(location=(6.5, -6.5, 3.4))
C = bpy.context.active_object
C.name = "Camera_Main"
C.rotation_euler = (math.radians(72), 0, math.radians(45))
C.data.lens = 40
bpy.context.scene.camera = C

w = bpy.context.scene.world
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.65, 0.80, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = os.path.join(out_dir, "Lab2_Joya_Monica.png")
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "Lab2_Joya_Monica.blend"))
print("DONE ->", out_dir)
