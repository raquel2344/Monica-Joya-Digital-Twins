# ITAI 4371 - Lab 3 - Monica Joya
# Dimensions follow Sivalls, Inc. "Oil and Gas Separation Design Manual",
# Table 4A, horizontal separator model H-3610-10:
#   36 in OD x 10 ft seam-to-seam, 1000 psig W.P.,
#   6 in flanged inlet and gas outlet, 2 in standard liquid valve.
# Builds the detailed Three-Phase Separator V-100 on the Lab 2 skid,
# renames every object and mesh to Thing_Number_Part, applies metric
# scale, saves Lab3_Joya_Monica.blend and exports Lab3_Joya_Monica.usda
#
# Run this from Blender's Scripting tab with Lab2_Joya_Monica.blend open.

import bpy, bmesh, math, os
from mathutils import Matrix, Vector

OUT_DIR   = r"C:\Users\RAQUE\Documents\ITAI4371_Lab3"
BLEND_OUT = os.path.join(OUT_DIR, "Lab3_Joya_Monica.blend")
USD_OUT   = os.path.join(OUT_DIR, "Lab3_Joya_Monica.usda")
REPORT    = os.path.join(OUT_DIR, "Lab3_report.txt")

log = []
def say(*a):
    line = " ".join(str(x) for x in a)
    log.append(line)
    print(line)

scn = bpy.context.scene
scn.unit_settings.system       = 'METRIC'
scn.unit_settings.scale_length = 1.0
scn.unit_settings.length_unit  = 'METERS'

# ---------------------------------------------------------------- materials
def get_mat(name, rgba, metallic=0.0, rough=0.5):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        if b:
            b.inputs["Base Color"].default_value = rgba
            b.inputs["Metallic"].default_value   = metallic
            b.inputs["Roughness"].default_value  = rough
    return m

MAT_STEEL = get_mat("Steel_Gray",       (0.55, 0.57, 0.60, 1.0), 0.85, 0.35)
MAT_VALVE = get_mat("Valve_Yellow",     (0.85, 0.65, 0.05, 1.0), 0.20, 0.45)
MAT_INST  = get_mat("Instrument_White", (0.88, 0.89, 0.90, 1.0), 0.10, 0.40)

# ---------------------------------------------------- locate the Lab 2 skid
skid = bpy.data.objects.get("Skid_Base") or bpy.data.objects.get("Skid_01_Base")
if skid is None:
    raise RuntimeError("Skid_Base not found - open Lab2_Joya_Monica.blend first")

target_coll = skid.users_collection[0] if skid.users_collection else scn.collection

corners = [skid.matrix_world @ Vector(c) for c in skid.bound_box]
xs = [v.x for v in corners]; ys = [v.y for v in corners]; zs = [v.z for v in corners]
skid_top = max(zs)
skid_cx  = (min(xs) + max(xs)) / 2.0
skid_cy  = (min(ys) + max(ys)) / 2.0
skid_len_x = max(xs) - min(xs)
skid_len_y = max(ys) - min(ys)
say("Skid top Z = %.3f m, centre = (%.3f, %.3f), footprint %.2f x %.2f m"
    % (skid_top, skid_cx, skid_cy, skid_len_x, skid_len_y))

# ------------------------------------------------ remove old coarse parts
OLD = ["Separator_V100", "Saddle_01", "Saddle_02", "Inlet_Pipe",
       "Gas_Outlet", "Water_Dump_Line", "Dump_Valve_LV101"]
for n in OLD:
    o = bpy.data.objects.get(n)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
        say("removed old object:", n)

# clear any separator parts from a previous run of this script
PREFIX = ("Separator_100", "Bridle_101", "Transmitter_101", "Valve_100", "Valve_101")
for o in [x for x in bpy.data.objects if x.name.startswith(PREFIX)]:
    say("removed previous part:", o.name)
    bpy.data.objects.remove(o, do_unlink=True)

# ------------------------------------------------------- geometry helpers
def _finish(name, bm, parent, loc, mat):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.name = name
    ob = bpy.data.objects.new(name, me)
    target_coll.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (0.0, 0.0, 0.0)
    ob.scale = (1.0, 1.0, 1.0)
    if parent is not None:
        ob.parent = parent
    if mat is not None:
        me.materials.append(mat)
    return ob

def cyl(name, r, L, axis='Z', loc=(0, 0, 0), parent=None, mat=MAT_STEEL, seg=32):
    bm = bmesh.new()
    M = Matrix.Identity(4)
    if axis == 'X':
        M = Matrix.Rotation(math.radians(90), 4, 'Y')
    elif axis == 'Y':
        M = Matrix.Rotation(math.radians(90), 4, 'X')
    try:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                              radius1=r, radius2=r, depth=L, matrix=M)
    except TypeError:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                              diameter1=r, diameter2=r, depth=L, matrix=M)
    return _finish(name, bm, parent, loc, mat)

def box(name, sx, sy, sz, loc=(0, 0, 0), parent=None, mat=MAT_STEEL):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    return _finish(name, bm, parent, loc, mat)

def ellipsoid(name, r, sx, loc=(0, 0, 0), parent=None, mat=MAT_STEEL):
    bm = bmesh.new()
    M = Matrix.Diagonal((sx, 1.0, 1.0, 1.0))
    try:
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16,
                                  radius=r, matrix=M)
    except TypeError:
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16,
                                  diameter=r * 2.0, matrix=M)
    return _finish(name, bm, parent, loc, mat)

# ------------------------------------------------------ real dimensions, m
# Sivalls H-3610-10: 36 in OD, 10 ft seam-to-seam, 6 in inlet and gas outlet,
# 2 in liquid valves. NPS outside diameters: 6 in = 0.1683 m, 2 in = 0.0603 m.
SHELL_R   = 0.4572          # 36 in OD / 2
SHELL_L   = 3.048           # 10 ft seam to seam
HEAD_DEEP = 0.2286          # 2:1 elliptical head depth = OD / 4
SADDLE_H  = 0.50            # saddle height
R_6IN     = 0.1683 / 2.0    # 6 in NPS outside radius
R_2IN     = 0.0603 / 2.0    # 2 in NPS outside radius

origin_z = skid_top + SADDLE_H + SHELL_R   # shell centreline height

asm = bpy.data.objects.new("Separator_100_Assembly", None)
target_coll.objects.link(asm)
asm.empty_display_type = 'PLAIN_AXES'
asm.empty_display_size = 0.5
asm.location = (skid_cx, skid_cy, origin_z)
asm.scale = (1.0, 1.0, 1.0)
# lay the vessel along the skid's long side
if skid_len_y > skid_len_x:
    asm.rotation_euler = (0.0, 0.0, math.radians(90))
    say("skid runs along Y, assembly rotated 90 deg about Z")
else:
    asm.rotation_euler = (0.0, 0.0, 0.0)

half = SHELL_L / 2.0

parts = []
parts.append(cyl("Separator_100_Shell",  SHELL_R, SHELL_L, 'X', (0, 0, 0), asm, MAT_STEEL, 48))
parts.append(ellipsoid("Separator_100_HeadWest", SHELL_R, HEAD_DEEP / SHELL_R, (-half, 0, 0), asm))
parts.append(ellipsoid("Separator_100_HeadEast", SHELL_R, HEAD_DEEP / SHELL_R, ( half, 0, 0), asm))

parts.append(box("Separator_100_SaddleWest", 0.30, 1.00, SADDLE_H,
                 (-1.00, 0, -SHELL_R - SADDLE_H / 2.0), asm))
parts.append(box("Separator_100_SaddleEast", 0.30, 1.00, SADDLE_H,
                 ( 1.00, 0, -SHELL_R - SADDLE_H / 2.0), asm))

# nozzles sized from the spec sheet
parts.append(cyl("Separator_100_NozzleInlet", R_6IN, 0.24, 'X',
                 (-half - HEAD_DEEP - 0.12, 0, 0), asm))        # 6 in inlet
parts.append(cyl("Separator_100_NozzleGasOutlet", R_6IN, 0.45, 'Z',
                 (0.95, 0, SHELL_R + 0.225), asm))              # 6 in gas outlet
parts.append(cyl("Separator_100_NozzleOilOutlet", R_2IN, 0.25, 'Z',
                 (1.25, 0, -SHELL_R - 0.125), asm))             # 2 in oil outlet
parts.append(cyl("Separator_100_NozzleWaterDump", R_2IN, 0.25, 'Z',
                 (-0.55, 0, -SHELL_R - 0.125), asm))            # 2 in water outlet
parts.append(cyl("Separator_100_Manway", 0.2286, 0.12, 'Z',
                 (-0.45, 0, SHELL_R + 0.06), asm))              # 18 in manway
parts.append(box("Separator_100_Weir", 0.03, 0.82, 0.55,
                 (0.65, 0, -0.18), asm))

# LT-101 guided wave radar interface level transmitter on a 2 in external bridle
parts.append(cyl("Bridle_101_Pipe", R_2IN, 1.00, 'Z',
                 (0.00, -(SHELL_R + 0.12), 0.00), asm))
parts.append(box("Transmitter_101_Body", 0.16, 0.16, 0.22,
                 (0.00, -(SHELL_R + 0.12), 0.61), asm, MAT_INST))

# LV-101 water dump control valve, 2 in
parts.append(box("Valve_101_Body", 0.14, 0.14, 0.14,
                 (-0.55, 0, -SHELL_R - 0.25 - 0.07), asm, MAT_VALVE))
parts.append(cyl("Valve_101_Actuator", 0.055, 0.14, 'Y',
                 (-0.55, 0.14, -SHELL_R - 0.25 - 0.07), asm, MAT_VALVE))

# SDV-100 inlet emergency shutdown valve, 6 in
parts.append(box("Valve_100_Body", 0.20, 0.20, 0.20,
                 (-half - HEAD_DEEP - 0.24 - 0.10, 0, 0), asm, MAT_VALVE))

say("built %d new separator parts" % len(parts))

# ------------------------------------------- rename the Lab 2 survivors
RENAME = {
    "Skid_Base":     "Skid_01_Base",
    "Gravel_Pad":    "Pad_01_Gravel",
    "PLC_Enclosure": "Panel_01_Enclosure",
    "PLC_Post":      "Panel_01_Post",
    "Camera_Main":   "Camera_01_Main",
    "Sun_Light":     "Light_01_Sun",
    "Area_Light":    "Light_01_Area",
}
for old, new in RENAME.items():
    o = bpy.data.objects.get(old)
    if o:
        o.name = new
        say("renamed", old, "->", new)

# ---------------------- bake any leftover scale and match mesh data names
# drop unused mesh data first, or new meshes get a _001 suffix on rename
for m in list(bpy.data.meshes):
    if m.users == 0:
        bpy.data.meshes.remove(m)

for ob in bpy.data.objects:
    if ob.type == 'MESH' and tuple(round(s, 6) for s in ob.scale) != (1.0, 1.0, 1.0):
        s = ob.scale[:]
        ob.data.transform(Matrix.Diagonal((s[0], s[1], s[2], 1.0)))
        ob.scale = (1.0, 1.0, 1.0)
        say("baked scale into mesh for", ob.name, s)
    if ob.data is not None and hasattr(ob.data, "name"):
        ob.data.name = ob.name

# -------------------------------------------------------------- save files
os.makedirs(OUT_DIR, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
say("saved", BLEND_OUT)

try:
    bpy.ops.wm.usd_export(filepath=USD_OUT)
    say("exported", USD_OUT)
except Exception as e:
    say("USD export failed:", repr(e))
    say("export it by hand with File > Export > Universal Scene Description")

# ------------------------------------------------------------- the report
say("")
say("OBJECT INVENTORY  (name | dimensions m | scale)")
rows = sorted([o for o in bpy.data.objects], key=lambda o: o.name)
for o in rows:
    d = tuple(round(v, 3) for v in o.dimensions) if o.type == 'MESH' else ("-", "-", "-")
    s = tuple(round(v, 3) for v in o.scale)
    say("  %-32s %-22s %s" % (o.name, d, s))
say("")
say("mesh objects: %d" % len([o for o in bpy.data.objects if o.type == 'MESH']))
bad = [o.name for o in bpy.data.objects
       if tuple(round(v, 4) for v in o.scale) != (1.0, 1.0, 1.0)]
say("objects whose scale is not 1,1,1: %s" % (bad if bad else "none"))

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print("DONE - report written to", REPORT)
