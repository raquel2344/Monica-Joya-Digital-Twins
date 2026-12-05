# Capstone — Tell the Story of Your Small Twin

**Presented December 2, 2026** · **Artifacts due December 4, 2026** · 100 points

## The deliverables

| # | Required | Here |
|---|---|---|
| 1 | Slides | `V100_Capstone_Joya.pdf` |
| 2 | AnyLogic model | [cloud.anylogic.com](https://cloud.anylogic.com/model/a005a946-3f04-455b-a643-6660a51ed6a8) |
| 3 | `.usda` and `.blend` | [`../03-Lab3-Twin-Ready-Asset`](../03-Lab3-Twin-Ready-Asset) |
| 4 | Responsible AI note | `Joya_ITAI4371_ResponsibleAI_V100.pdf` |
| 5 | Portfolio | this repository |

`Joya_ITAI4371_Capstone_Index.pdf` is the one-page submission index that ties the five together.

## The model

[`model/v100_level_model.py`](model/v100_level_model.py) is the physics. It integrates the volume of a horizontal cylinder segment against net water accumulation:

```
A(h) = R²·acos((R−h)/R) − (R−h)·√(2Rh − h²)
V(h) = A(h) · L
```

with the constants taken from the real equipment and from the Lab 3 geometry:

```
OD 36 in, length 10 ft    →  D = 0.9144 m, L = 3.048 m
inlet 1,000 bbl/d at 40 % water cut  →  400 bbl/d water in
dump valve sized at 67 % travel      →  600 bbl/d out
dump valve stuck at 50 % travel      →  300 bbl/d out
weir crest measured from the .usda   →  0.552 m
LAH-101 setpoint                     →  0.450 m
```

It writes [`model/v100_level_trace.csv`](model/v100_level_trace.csv), one row per timestep.

Results: the normal interface sits at 0.153 m. With the valve stuck, the alarm fires at **68.8 minutes**, carryover happens at **94.4 minutes**, and the operator has **25.6 minutes** in between.

## The render

[`render/v100_twin_video.py`](render/v100_twin_video.py) is what makes this a twin rather than an animation. It opens the Lab 3 `.blend`, reads `v100_level_trace.csv` row by row, and sets the water surface height from the file. The model does not know what it looks like and the geometry does not know any physics. The CSV is the link between them, and that link is the whole argument:

```
v100_level_model.py  →  v100_level_trace.csv  →  v100_twin_video.py  →  moving geometry
```

Change a constant in the model and the video changes, with nothing re-animated by hand.

Two clips from the render are in [`video/`](video): a 9-second orbit of the asset, and the 25-second fault transient where the interface climbs past the alarm and over the weir.

## On Omniverse

Omniverse earns the attention it gets, and it solves problems I do not have on this project. It is built for many people editing one scene at once across different tools, for physically accurate simulation at scale, and for streaming a twin that stays live. I had one vessel, one fault, one question, and one laptop. Blender plus a CSV answers that question, and bringing in a platform designed for a factory floor would have added weight without adding an answer.
