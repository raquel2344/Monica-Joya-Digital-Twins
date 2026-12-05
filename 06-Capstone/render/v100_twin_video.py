# =====================================================================
# V-100 THREE-PHASE SEPARATOR - DIGITAL TWIN VIDEO
# Monica Joya / ITAI 4371 Capstone
#
# Renders a 43 s 1080p video of the V-100 separator skid in three acts:
#   Act 1  orbit around the vessel, exterior showcase
#   Act 2  push in on LT-101, then on LV-101
#   Act 3  locked side view while the stuck-valve transient plays out
#
# The water level in Act 3 is NOT hand-animated. It is read from
# v100_level_trace.csv, which v100_level_model.py produces. The picture
# moves because the model says so.
#
# Run headless on Windows:
#   "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P v100_twin_video.py
# Options after "--":
#   --still N     render one frame to PNG instead (quick look)
#   --no-render   build and save the .blend only
# =====================================================================

import bpy
import csv
import math
import os
import sys
from mathutils import Vector

# -------------------- OUTPUT LOCATION --------------------------------

if os.name == "nt":
    OUTPUT_DIR = r"C:\Users\RAQUE\Documents\ITAI4371_Capstone"
else:
    OUTPUT_DIR = os.path.expanduser("~/separator_twin/out")

VIDEO_NAME = "V100_Digital_Twin.mp4"
BLEND_NAME = "V100_Digital_Twin.blend"
CSV_NAME = "v100_level_trace.csv"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------- VESSEL AND PROCESS CONSTANTS -------------------
# Sivalls H-3610-10, 36 in OD x 10 ft S/S. Same figures as the model.

OD_IN, LEN_FT = 36.0, 10.0
D = OD_IN * 0.0254                 # 0.9144 m
R = D / 2.0                        # 0.4572 m
L = LEN_FT * 0.3048                # 3.048 m
BOTTOM = -R                        # vessel invert, z

H_NORMAL = 0.1531                  # normal interface, m above invert
H_ALARM = 0.550                    # LAH-101 setpoint
H_CARRY = 0.700                    # carryover, also the oil weir crest
T_ALARM = 47.0                     # min, from the model
T_CARRY = 64.5                     # min, from the model

WEIR_H = H_CARRY                   # oil weir crest sits at the carryover level

# -------------------- TIMELINE ---------------------------------------

FPS = 24
RES_X, RES_Y = 1920, 1080

ACT1_END = 216                     # 9.0 s orbit
ACT2_END = 396                     # 7.5 s detail passes
SETTLE_END = 432                   # 1.5 s move to side view
TRANSIENT_FRAMES = 600             # 25.0 s transient
TRANSIENT_START = SETTLE_END + 1
TOTAL_FRAMES = SETTLE_END + TRANSIENT_FRAMES

PROCESS_SPAN_MIN = 70.0            # process minutes shown across Act 3
READOUT_STEP = 8                   # frames between readout text updates

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STILL_FRAME = int(ARGS[ARGS.index("--still") + 1]) if "--still" in ARGS else None
NO_RENDER = "--no-render" in ARGS

# -------------------- LEVEL DATA FROM THE MODEL ----------------------

def segment_area(h):
    h = max(0.0, min(h, D))
    return R * R * math.acos((R - h) / R) - (R - h) * math.sqrt(max(0.0, 2 * R * h - h * h))

def find_csv():
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    for folder in (here, os.getcwd(), OUTPUT_DIR):
        path = os.path.join(folder, CSV_NAME)
        if os.path.isfile(path):
            return path
    return None

def load_trace():
    """Return [(minutes, level_m)] from the model's CSV, or recompute it."""
    path = find_csv()
    if path:
        rows = []
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                rows.append((float(row["time_min"]), float(row["interface_level_m"])))
        if rows:
            print("Level data read from:", path)
            return rows, path
    print("!! " + CSV_NAME + " not found. Recomputing the trace internally.")
    print("!! Run v100_level_model.py first so the video is driven by the model output.")
    q_net = (400.0 - 200.0) * 0.158987 / 1440.0          # m3/min
    v, rows, t = segment_area(H_NORMAL) * L, [], 0.0
    while t <= PROCESS_SPAN_MIN:
        lo, hi = 0.0, D
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if segment_area(mid) * L < v:
                lo = mid
            else:
                hi = mid
        rows.append((t, 0.5 * (lo + hi)))
        v += q_net * 0.25
        t += 0.25
    return rows, None

TRACE, TRACE_PATH = load_trace()

def level_at_minute(minutes):
    """Interpolate the model trace. Holds the last value past the end."""
    if minutes <= TRACE[0][0]:
        return TRACE[0][1]
    if minutes >= TRACE[-1][0]:
        return TRACE[-1][1]
    lo, hi = 0, len(TRACE) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if TRACE[mid][0] <= minutes:
            lo = mid
        else:
            hi = mid
    t0, h0 = TRACE[lo]
    t1, h1 = TRACE[hi]
    return h0 if t1 == t0 else h0 + (h1 - h0) * (minutes - t0) / (t1 - t0)

def minute_at_frame(frame):
    """Process minutes shown at a given frame. Flat before the transient."""
    if frame < TRANSIENT_START:
        return 0.0
    span = (frame - TRANSIENT_START) / float(TRANSIENT_FRAMES - 1)
    return max(0.0, min(1.0, span)) * PROCESS_SPAN_MIN

FRAME_ALARM = TRANSIENT_START + int(TRANSIENT_FRAMES * T_ALARM / PROCESS_SPAN_MIN)
FRAME_CARRY = TRANSIENT_START + int(TRANSIENT_FRAMES * T_CARRY / PROCESS_SPAN_MIN)

# -------------------- SCENE RESET ------------------------------------

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")

for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
             bpy.data.cameras, bpy.data.lights, bpy.data.actions):
    for block in list(coll):
        if block.users == 0:
            coll.remove(block)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES
scene.render.fps = FPS
if scene.world is None:
    scene.world = bpy.data.worlds.new("World")

# -------------------- MATERIALS --------------------------------------

def material(name, color, metallic=0.0, roughness=0.4, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, alpha)
    mat.metallic = metallic
    mat.roughness = roughness
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(mat, attr, val)
            except Exception:
                pass
    return mat

steel      = material("Carbon Steel", (0.26, 0.33, 0.40), 0.8, 0.35)
shell_mat  = material("Vessel Shell Cutaway", (0.38, 0.56, 0.72), 0.45, 0.3, 0.14)
head_mat   = material("Vessel Head", (0.34, 0.44, 0.54), 0.3, 0.35, 0.22)
oil_mat    = material("Oil Phase", (0.88, 0.44, 0.07), 0.1, 0.35)
water_mat  = material("Water Phase", (0.05, 0.36, 0.85), 0.1, 0.30)
gas_mat    = material("Gas Phase", (0.25, 0.80, 0.88), 0.1, 0.3, 0.12)
iface_mat  = material("Oil Water Interface", (0.20, 0.95, 1.00), 0.0, 0.2)
baffle_mat = material("Internals", (0.58, 0.66, 0.73), 0.6, 0.35)
instr_mat  = material("Instrument", (0.95, 0.80, 0.10), 0.5, 0.35)
valve_mat  = material("Valve Body", (0.85, 0.20, 0.18), 0.5, 0.35)
sdv_mat    = material("Shutdown Valve", (0.95, 0.55, 0.10), 0.5, 0.35)
pipe_mat   = material("Process Pipe", (0.45, 0.50, 0.56), 0.7, 0.35)
white      = material("Text White", (1, 1, 1))
grey       = material("Text Grey", (0.62, 0.70, 0.78))
green      = material("Status Green", (0.10, 0.90, 0.35))
amber      = material("Status Amber", (1.00, 0.72, 0.05))
red        = material("Status Red", (1.00, 0.26, 0.22))
cyan       = material("Accent Cyan", (0.25, 0.85, 0.95))
panel_mat  = material("HUD Panel", (0.03, 0.06, 0.10), 0.0, 0.5, 0.88)
dark       = material("Backdrop", (0.012, 0.025, 0.045))

# -------------------- GEOMETRY HELPERS -------------------------------

def smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True

def cube(name, location, size, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Rounded Edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return obj

def cylinder(name, location, radius, depth, mat, rotation=(0, 0, 0), verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    smooth(obj)
    return obj

def sphere(name, location, radius, mat, segments=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings,
                                         radius=radius, location=location)
    obj = bpy.context.object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    smooth(obj)
    return obj

def hide_object(obj):
    """Keep an object out of the render but still usable as a boolean cutter."""
    obj.hide_render = True
    obj.display_type = "WIRE"

def get_fcurves(obj):
    """F-curves for both legacy and Blender 4.4+/5.x layered actions."""
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    action = ad.action
    if hasattr(action, "fcurves") and len(action.fcurves):
        return list(action.fcurves)
    curves = []
    slot = getattr(ad, "action_slot", None)
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            bag = strip.channelbag(slot) if slot else None
            if bag:
                curves.extend(bag.fcurves)
    return curves

def set_interp(obj, mode="BEZIER"):
    for fc in get_fcurves(obj):
        for key in fc.keyframe_points:
            key.interpolation = mode

def show_between(obj, f0, f1):
    """Render obj only on frames f0..f1 inclusive."""
    for frame, hidden in ((max(1, f0 - 1), True), (f0, False), (f1 + 1, True)):
        obj.hide_render = hidden
        obj.hide_viewport = hidden
        obj.keyframe_insert("hide_render", frame=frame)
        obj.keyframe_insert("hide_viewport", frame=frame)

# -------------------- VESSEL AND SKID --------------------------------

vessel = cylinder("V-100 Pressure Vessel", (0, 0, 0), R, L, shell_mat,
                  (0, math.pi / 2, 0), verts=64)

for x, side in ((-L / 2, "West"), (L / 2, "East")):
    head = sphere("V-100 Head %s" % side, (x, 0, 0), R, head_mat, 48, 24)
    head.scale = (0.42, 1, 1)

SKID_TOP = -1.05
for x in (-0.95, 0.95):
    cube("Saddle Support", (x, 0, (BOTTOM + SKID_TOP) / 2),
         (0.16, 0.78, BOTTOM - SKID_TOP), steel)
cube("Skid Beam North", (0, 0.62, SKID_TOP - 0.06), (4.0, 0.12, 0.16), steel)
cube("Skid Beam South", (0, -0.62, SKID_TOP - 0.06), (4.0, 0.12, 0.16), steel)
cube("Skid Deck", (0, 0, SKID_TOP - 0.17), (4.0, 1.40, 0.06), steel)

# -------------------- FLUID PHASES (boolean cutaway) -----------------
# Each phase is a cylinder trimmed by an animated cutter box, so the
# liquid always fills the real cross-section of the vessel.

CUT = 4.0   # cutter box size, comfortably larger than the vessel

def phase_body(name, mat, radius_scale=0.985):
    body = cylinder(name, (0, 0, 0), R * radius_scale, L * 0.965, mat,
                    (0, math.pi / 2, 0), verts=64)
    return body

def add_intersect(body, cutter, name):
    mod = body.modifiers.new(name, "BOOLEAN")
    mod.operation = "INTERSECT"
    mod.object = cutter
    try:
        mod.solver = "FAST"
    except Exception:
        pass
    return mod

# A hidden copy of the vessel interior, used to clip flat markers to the shell.
vessel_cut = cylinder("Vessel Interior Cutter", (0, 0, 0), R * 0.985, L * 0.965,
                      None, (0, math.pi / 2, 0), verts=64)
hide_object(vessel_cut)

# Water: everything below the interface.
water_body = phase_body("Water Phase", water_mat)
water_cut = cube("Water Cutter", (0, 0, BOTTOM + H_NORMAL - CUT / 2), (CUT, CUT, CUT), None)
hide_object(water_cut)
add_intersect(water_body, water_cut, "Below Interface")

# Oil: between the interface and the weir crest.
oil_body = phase_body("Oil Phase", oil_mat)
oil_cut = cube("Oil Cutter", (0, 0, 0), (CUT, CUT, 1.0), None)
hide_object(oil_cut)
add_intersect(oil_body, oil_cut, "Interface To Weir")

# Gas: above the weir crest. Static.
gas_body = phase_body("Gas Phase", gas_mat)
gas_cut = cube("Gas Cutter", (0, 0, BOTTOM + WEIR_H + CUT / 2), (CUT, CUT, CUT), None)
hide_object(gas_cut)
add_intersect(gas_body, gas_cut, "Above Weir")

# Bright slab riding on the interface, so LT-101's measurement is legible.
# Clipped to the vessel so its width always matches the chord at that level.
iface = cube("LT-101 Measured Interface", (0, 0, BOTTOM + H_NORMAL),
             (L * 0.96, D * 1.02, 0.008), iface_mat)
add_intersect(iface, vessel_cut, "Clip To Shell")

def key_level(frame, h):
    """Place every level-driven object for interface height h."""
    water_cut.location = (0, 0, BOTTOM + h - CUT / 2)
    water_cut.keyframe_insert("location", frame=frame)

    oil_thickness = max(0.001, WEIR_H - h)
    oil_cut.location = (0, 0, BOTTOM + h + oil_thickness / 2)
    oil_cut.scale = (1.0, 1.0, oil_thickness)
    oil_cut.keyframe_insert("location", frame=frame)
    oil_cut.keyframe_insert("scale", frame=frame)

    iface.location = (0, 0, BOTTOM + h)
    iface.keyframe_insert("location", frame=frame)

# Hold at normal level through Acts 1 and 2, then follow the model.
key_level(1, H_NORMAL)
key_level(SETTLE_END, H_NORMAL)
for frame in range(TRANSIENT_START, TOTAL_FRAMES + 1, 4):
    key_level(frame, level_at_minute(minute_at_frame(frame)))
key_level(TOTAL_FRAMES, level_at_minute(PROCESS_SPAN_MIN))

for obj in (water_cut, oil_cut, iface):
    set_interp(obj, "LINEAR")

# -------------------- INTERNALS --------------------------------------

cube("Inlet Diverter", (-1.10, 0, 0.05), (0.04, 0.62, 0.55), baffle_mat)
weir = cube("Oil Weir", (1.00, 0, BOTTOM + WEIR_H / 2), (0.035, 0.68, WEIR_H), baffle_mat)
cube("Gas Demister", (1.18, 0, R * 0.62), (0.26, 0.60, 0.04), baffle_mat)

# -------------------- NOZZLES, PIPING, INSTRUMENTS -------------------

# Inlet with SDV-100, the valve the operator trips.
cylinder("Inlet Nozzle", (-L / 2 - 0.26, 0, 0.12), 0.07, 0.55, pipe_mat, (0, math.pi / 2, 0))
sdv = cylinder("SDV-100 Inlet Shutdown Valve", (-L / 2 - 0.52, 0, 0.12), 0.12, 0.17,
               sdv_mat, (0, math.pi / 2, 0))
cube("SDV-100 Actuator", (-L / 2 - 0.52, 0, 0.30), (0.16, 0.16, 0.20), sdv_mat)

# Gas outlet.
cylinder("Gas Outlet Nozzle", (1.30, 0, R + 0.18), 0.055, 0.40, pipe_mat)

# Oil outlet, downstream of the weir.
cylinder("Oil Outlet Nozzle", (1.32, 0, BOTTOM - 0.22), 0.05, 0.45, pipe_mat)

# Water outlet with LV-101, the valve that sticks.
cylinder("Water Outlet Nozzle", (-0.75, 0, BOTTOM - 0.20), 0.05, 0.42, pipe_mat)
lv101 = cylinder("LV-101 Water Dump Valve", (-0.75, 0, BOTTOM - 0.46), 0.10, 0.15, valve_mat)
cube("LV-101 Actuator", (-0.75, 0.17, BOTTOM - 0.46), (0.13, 0.17, 0.13), valve_mat)

# LT-101 guided wave radar, top mounted, probe hanging to the interface.
lt101 = cube("LT-101 Transmitter Head", (0.55, 0, R + 0.26), (0.17, 0.13, 0.13), instr_mat)
cylinder("LT-101 Nozzle", (0.55, 0, R + 0.10), 0.045, 0.22, pipe_mat)
cylinder("LT-101 Guided Wave Probe", (0.55, 0, BOTTOM + R * 0.55),
         0.008, R * 1.5, instr_mat, verts=12)

# LIC-101 controller cabinet on the skid.
cube("LIC-101 Control Cabinet", (-1.65, 0.38, SKID_TOP + 0.18), (0.22, 0.14, 0.30), steel)

# -------------------- CAMERA -----------------------------------------

target = bpy.data.objects.new("Camera Target", None)
scene.collection.objects.link(target)
target.location = (0, 0, 0)

bpy.ops.object.camera_add(location=(0, -4.2, 0.35))
camera = bpy.context.object
camera.name = "Twin Camera"
camera.data.type = "PERSP"
camera.data.lens = 40.0
camera.data.sensor_width = 36.0
camera.data.clip_start = 0.05
camera.data.clip_end = 500
track = camera.constraints.new("TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"
scene.camera = camera

LT_POS = (0.55, 0, R + 0.26)
LV_POS = (-0.75, 0, BOTTOM - 0.46)

def key_cam(frame, location, look_at):
    camera.location = location
    camera.keyframe_insert("location", frame=frame)
    target.location = look_at
    target.keyframe_insert("location", frame=frame)

# Act 1: 330 degree orbit, slightly above centreline.
ORBIT_R, ORBIT_Z = 3.6, 1.25
STEPS = 22
for i in range(STEPS + 1):
    ang = math.radians(-40 + 330 * i / STEPS)
    frame = 1 + int((ACT1_END - 1) * i / STEPS)
    key_cam(frame, (ORBIT_R * math.sin(ang), -ORBIT_R * math.cos(ang), ORBIT_Z), (0, 0, 0))

# Act 2: push in on LT-101, hold, swing down to LV-101, hold.
key_cam(ACT1_END + 54, (0.95, -1.00, R + 0.60), LT_POS)
key_cam(ACT1_END + 102, (0.80, -0.92, R + 0.52), LT_POS)
key_cam(ACT1_END + 150, (-0.30, -1.05, BOTTOM - 0.30), LV_POS)
key_cam(ACT2_END, (-0.42, -0.98, BOTTOM - 0.38), LV_POS)

# Act 3: settle to a straight side view and stay there.
key_cam(SETTLE_END, (0, -4.2, 0.30), (0, 0, 0.05))
key_cam(TOTAL_FRAMES, (0, -4.2, 0.30), (0, 0, 0.05))

set_interp(camera, "BEZIER")
set_interp(target, "BEZIER")

# -------------------- LIGHTING AND BACKDROP --------------------------

def area_light(name, location, energy, size):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 0)) - light.location).to_track_quat("-Z", "Y").to_euler()

area_light("Key Light", (1.8, -3.4, 3.6), 900, 4)
area_light("Fill Light", (-3.0, -1.8, 1.6), 500, 3)
area_light("Rim Light", (1.2, 2.6, 2.4), 800, 3)

scene.world.color = (0.012, 0.025, 0.045)
cube("Backdrop Floor", (0, 0, SKID_TOP - 0.22), (60, 60, 0.05), dark)

# -------------------- TEXT AND HUD -----------------------------------

HALF_W = 1.0 * 18.0 / 40.0          # frustum half width at 1 m, 40 mm lens
HALF_H = HALF_W * RES_Y / RES_X
HUD_Z = -1.0

S_TITLE = HALF_H * 0.105
S_SUB = HALF_H * 0.062
S_BODY = HALF_H * 0.058
S_STATUS = HALF_H * 0.090

def make_text(body, size, mat, align="LEFT"):
    bpy.ops.object.text_add()
    obj = bpy.context.object
    obj.name = "Text: " + body.split("\n")[0][:40]
    obj.data.body = body
    obj.data.size = size
    obj.data.align_x = align
    obj.data.align_y = "CENTER"
    obj.data.space_line = 1.2
    obj.data.materials.append(mat)
    return obj

def hud(body, x, y, size, mat=white, align="LEFT"):
    obj = make_text(body, size, mat, align)
    obj.parent = camera
    obj.location = (x, y, HUD_Z)
    obj.rotation_euler = (0, 0, 0)
    return obj

def hud_panel(x0, y0, x1, y1):
    bpy.ops.mesh.primitive_plane_add(size=1)
    p = bpy.context.object
    p.name = "HUD Panel"
    p.data.materials.append(panel_mat)
    p.parent = camera
    p.location = ((x0 + x1) / 2, (y0 + y1) / 2, HUD_Z - 0.004)
    p.scale = (x1 - x0, y1 - y0, 1)
    return p

LFT = -HALF_W + 0.030
TOP = HALF_H - 0.030
RGT = HALF_W - 0.030
BOT = -HALF_H + 0.030

# Title block, Acts 1 and 2 only.
t1 = hud("V-100 THREE-PHASE SEPARATOR SKID", LFT, TOP, S_TITLE, white)
t2 = hud("Sivalls H-3610-10   36 in OD x 10 ft S/S   |   Monica Joya, ITAI 4371",
         LFT, TOP - S_TITLE * 1.5, S_SUB, cyan)
for obj in (t1, t2):
    show_between(obj, 1, SETTLE_END)

cap_lt = hud("LT-101   GUIDED WAVE RADAR\nOil / water interface level",
             LFT, BOT + S_BODY * 1.4, S_BODY, instr_mat)
show_between(cap_lt, ACT1_END + 30, ACT1_END + 120)

cap_lv = hud("LV-101   WATER DUMP VALVE\nFails stuck at 50 percent in this scenario",
             LFT, BOT + S_BODY * 1.4, S_BODY, valve_mat)
show_between(cap_lv, ACT1_END + 130, ACT2_END)

# -------------------- ACT 3 HUD --------------------------------------

q_hdr = hud("SCENARIO", LFT, TOP, S_SUB, grey)
q_txt = hud("LV-101 sticks at 50 percent. How long until water carryover,\n"
            "and does LAH-101 fire first?", LFT, TOP - S_SUB * 2.0, S_BODY, white)
for obj in (q_hdr, q_txt):
    show_between(obj, TRANSIENT_START, TOTAL_FRAMES)

PX0 = RGT - 0.175
panel = hud_panel(PX0 - 0.012, TOP - 0.138, RGT + 0.012, TOP + 0.016)
show_between(panel, TRANSIENT_START, TOTAL_FRAMES)

p_hdr = hud("LIVE FROM MODEL", PX0, TOP - 0.004, S_BODY, green)
show_between(p_hdr, TRANSIENT_START, TOTAL_FRAMES)

STATIC_ROWS = [
    ("Water in", "400 bbl/d"),
    ("LV-101 passing", "200 bbl/d"),
    ("LV-101 position", "50 % STUCK"),
    ("LAH-101 setpoint", "0.550 m"),
    ("Carryover at", "0.700 m"),
]
for k, (name, val) in enumerate(STATIC_ROWS):
    y = TOP - 0.028 - k * 0.0165
    a = hud(name, PX0, y, S_BODY, grey)
    b = hud(val, RGT, y, S_BODY, white, "RIGHT")
    show_between(a, TRANSIENT_START, TOTAL_FRAMES)
    show_between(b, TRANSIENT_START, TOTAL_FRAMES)

# Counting readout: one text object per sample window, visibility keyed.
for frame in range(TRANSIENT_START, TOTAL_FRAMES + 1, READOUT_STEP):
    last = min(frame + READOUT_STEP - 1, TOTAL_FRAMES)
    minutes = min(minute_at_frame(frame), TRACE[-1][0])
    h = level_at_minute(minutes)
    tone = red if minutes >= T_CARRY else (amber if minutes >= T_ALARM else white)
    body = "Elapsed      %02d:%02d\nLT-101       %.3f m" % (int(minutes), int(minutes % 1 * 60), h)
    obj = hud(body, PX0, TOP - 0.118, S_BODY, tone)
    show_between(obj, frame, last)

# Status line, three states.
s_norm = hud("STATUS:  NORMAL OPERATION", LFT, BOT, S_STATUS, green)
show_between(s_norm, TRANSIENT_START, FRAME_ALARM - 1)

s_alarm = hud("LAH-101 HIGH INTERFACE ALARM  |  47.0 min  |  operator trips SDV-100",
              LFT, BOT, S_STATUS, amber)
show_between(s_alarm, FRAME_ALARM, FRAME_CARRY - 1)

s_carry = hud("WATER CARRYOVER OVER THE OIL WEIR  |  64.5 min  |  17.5 min of margin",
              LFT, BOT, S_STATUS, red)
show_between(s_carry, FRAME_CARRY, TOTAL_FRAMES)

# Alarm and carryover level markers on the vessel.
for h, mat, name in ((H_ALARM, amber, "LAH-101 Setpoint Marker"),
                     (H_CARRY, red, "Carryover Limit Marker")):
    z = BOTTOM + h                      # marker height in vessel coordinates
    y = -math.sqrt(max(0.0, R * R - z * z)) - 0.004   # hug the shell at that height
    m = cube(name, (0, y, z), (L * 0.96, 0.006, 0.006), mat)
    show_between(m, TRANSIENT_START, TOTAL_FRAMES)

# -------------------- RENDER SETTINGS --------------------------------

scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light = "STUDIO"
shading.color_type = "MATERIAL"
shading.show_shadows = False
for attr, val in (("show_cavity", True), ("cavity_type", "WORLD")):
    try:
        setattr(shading, attr, val)
    except Exception:
        pass
try:
    scene.display.render_aa = "8"
except Exception:
    pass

scene.render.resolution_x = RES_X
scene.render.resolution_y = RES_Y
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"

def set_video_output():
    try:
        scene.render.image_settings.media_type = "VIDEO"
    except Exception:
        pass
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.image_settings.color_mode = "RGB"
    ff = scene.render.ffmpeg
    ff.format = "MPEG4"
    ff.codec = "H264"
    ff.constant_rate_factor = "HIGH"
    ff.ffmpeg_preset = "GOOD"
    scene.render.filepath = os.path.join(OUTPUT_DIR, VIDEO_NAME)

set_video_output()

# -------------------- SAVE AND RENDER --------------------------------

blend_path = os.path.join(OUTPUT_DIR, BLEND_NAME)
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

print("=" * 60)
print("V-100 DIGITAL TWIN VIDEO")
print("Level source :", TRACE_PATH or "recomputed internally (CSV not found)")
print("Video        :", scene.render.filepath)
print("Blend        :", blend_path)
print("Frames       :", TOTAL_FRAMES, "@", FPS, "fps  =", round(TOTAL_FRAMES / FPS, 1), "s")
print("Act 1 orbit  : 1 -", ACT1_END)
print("Act 2 detail :", ACT1_END + 1, "-", ACT2_END)
print("Act 3 trend  :", TRANSIENT_START, "-", TOTAL_FRAMES)
print("Alarm frame  :", FRAME_ALARM, " carryover frame:", FRAME_CARRY)
print("=" * 60)

if NO_RENDER:
    pass
elif STILL_FRAME is not None:
    try:
        scene.render.image_settings.media_type = "IMAGE"
    except Exception:
        pass
    scene.render.image_settings.file_format = "PNG"
    scene.frame_set(STILL_FRAME)
    scene.render.filepath = os.path.join(OUTPUT_DIR, "preview_%04d.png" % STILL_FRAME)
    bpy.ops.render.render(write_still=True)
    print("STILL:", scene.render.filepath)
else:
    bpy.ops.render.render(animation=True)
    print("VIDEO RENDER COMPLETE:", scene.render.filepath)
