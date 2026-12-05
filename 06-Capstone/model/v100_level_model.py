"""
V-100 Three-Phase Separator - Water Interface Level Model
Monica Joya / ITAI 4371 Capstone

Question: if water dump valve LV-101 sticks at 50 percent open, how long until
water carryover, and does the LAH-101 alarm fire before it happens?

Vessel: Sivalls H-3610-10 horizontal three-phase separator, 36 in OD x 10 ft S/S.
Sensor: LT-101 guided wave radar, measuring the oil/water interface level.

Assumptions documented in the capstone proposal:
  inlet 1,000 bbl/d, 40 percent water cut
  water residence time 5 min at normal interface level
  LV-101 passes 400 bbl/d fully open, 200 bbl/d stuck at 50 percent
  water carryover begins at interface level 0.70 m

LAH-101 setpoint basis:
  The operator action on alarm is a remote trip of SDV-100 from the Ignition
  screen. 15 min is taken as the required response time, covering annunciation,
  acknowledgment, diagnosis of the stuck dump valve, and the trip itself, with
  margin for an occupied operator. LAH-101 at 0.55 m delivers 17.5 min, meeting
  that requirement with 2.5 min to spare. 0.60 m gives only 11.4 min and fails
  it; 0.50 m gives 23.7 min but trips at 40.7 min on an upset that may still
  self-correct. 0.55 m is also a round value on the LT-101 span.

Only the water phase is integrated. Oil outlet is assumed to stay on its own
level control, so the oil/gas interface is not the limiting variable here.
"""

import math
import csv

# ----------------------------------------------------------------------
# Vessel geometry
# ----------------------------------------------------------------------
OD_IN = 36.0                      # in, outside diameter
LENGTH_FT = 10.0                  # ft, seam to seam
D = OD_IN * 0.0254                # m
R = D / 2.0                       # m
L = LENGTH_FT * 0.3048            # m

# ----------------------------------------------------------------------
# Process conditions
# ----------------------------------------------------------------------
BBL_TO_M3 = 0.158987
INLET_BPD = 1000.0
WATER_CUT = 0.40
WATER_IN_BPD = INLET_BPD * WATER_CUT          # 400 bbl/d
DUMP_OPEN_BPD = 400.0                          # LV-101 fully open
DUMP_STUCK_BPD = 200.0                         # LV-101 stuck at 50 percent

RESIDENCE_MIN = 5.0                            # water residence at normal level
CARRYOVER_M = 0.70                             # interface level at carryover
LAH_M = 0.55                                   # LAH-101 high interface alarm

DT_S = 1.0                                     # integration step
MAX_MIN = 240.0                                # stop after 4 h

def bpd_to_m3_per_min(bpd):
    return bpd * BBL_TO_M3 / 1440.0

# ----------------------------------------------------------------------
# Horizontal cylinder: volume held below a given liquid level
# ----------------------------------------------------------------------
def segment_area(h):
    """Cross-sectional area of the circular segment below height h."""
    h = max(0.0, min(h, D))
    return R * R * math.acos((R - h) / R) - (R - h) * math.sqrt(max(0.0, 2 * R * h - h * h))

def volume_at(h):
    return segment_area(h) * L

def level_at(volume):
    """Invert volume to level by bisection."""
    lo, hi = 0.0, D
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if volume_at(mid) < volume:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

# ----------------------------------------------------------------------
# Normal interface level from the 5 min residence assumption
# ----------------------------------------------------------------------
q_water_in = bpd_to_m3_per_min(WATER_IN_BPD)
v_normal = q_water_in * RESIDENCE_MIN
h_normal = level_at(v_normal)

# ----------------------------------------------------------------------
# Transient: LV-101 sticks at 50 percent at t = 0
# ----------------------------------------------------------------------
q_out = bpd_to_m3_per_min(DUMP_STUCK_BPD)
q_net = q_water_in - q_out

t = 0.0
v = v_normal
trace = []
t_alarm = None
t_carryover = None

while t <= MAX_MIN * 60.0:
    h = level_at(v)
    trace.append((t / 60.0, h, v))
    if t_alarm is None and h >= LAH_M:
        t_alarm = t / 60.0
    if t_carryover is None and h >= CARRYOVER_M:
        t_carryover = t / 60.0
        break
    v += q_net * (DT_S / 60.0)
    t += DT_S

# ----------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------
print("V-100 three-phase separator, water interface level")
print("Sivalls H-3610-10, {:.0f} in OD x {:.0f} ft S/S".format(OD_IN, LENGTH_FT))
print("  diameter            {:.4f} m".format(D))
print("  length              {:.4f} m".format(L))
print("  full water volume   {:.3f} m3".format(volume_at(D)))
print()
print("Water balance")
print("  water in            {:.0f} bbl/d  = {:.5f} m3/min".format(WATER_IN_BPD, q_water_in))
print("  LV-101 stuck at 50% {:.0f} bbl/d  = {:.5f} m3/min".format(DUMP_STUCK_BPD, q_out))
print("  net accumulation    {:.0f} bbl/d  = {:.5f} m3/min".format(WATER_IN_BPD - DUMP_STUCK_BPD, q_net))
print()
print("Levels")
print("  normal interface    {:.4f} m   ({:.3f} m3, {:.1f} min residence)".format(h_normal, v_normal, RESIDENCE_MIN))
print("  LAH-101 alarm       {:.4f} m   ({:.3f} m3)".format(LAH_M, volume_at(LAH_M)))
print("  carryover limit     {:.4f} m   ({:.3f} m3)".format(CARRYOVER_M, volume_at(CARRYOVER_M)))
print()
print("Answer to the capstone question")
print("  LAH-101 trips at        {:.1f} min after the valve sticks".format(t_alarm))
print("  carryover begins at     {:.1f} min after the valve sticks".format(t_carryover))
print("  operator response time  {:.1f} min".format(t_carryover - t_alarm))
print("  alarm fires first:      {}".format("yes" if t_alarm < t_carryover else "NO"))

with open("v100_level_trace.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["time_min", "interface_level_m", "water_volume_m3"])
    for row in trace:
        if abs(row[0] - round(row[0], 3)) < 1e-9 or int(row[0] * 60) % 10 == 0:
            w.writerow(["{:.4f}".format(row[0]), "{:.5f}".format(row[1]), "{:.5f}".format(row[2])])
print()
print("Wrote v100_level_trace.csv ({} s steps, sampled every 10 s)".format(int(DT_S)))
