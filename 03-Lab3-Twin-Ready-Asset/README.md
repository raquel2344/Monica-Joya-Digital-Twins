# Lab 3 — Your Capstone Piece, Twin-Ready

**Submitted October 29, 2026** · 20 points

## What the assignment asked

Take the capstone asset to a state a twin can actually drive: real-world metric dimensions, semantic naming so software can find a part by name, and an export to Universal Scene Description (`.usda`).

## What I built

A full rebuild of the separator from a parametric script, 20 mesh objects, every one named after the instrument or component it represents.

![Blender](Lab3_Screenshot1_Blender.png)

The naming convention is `Component_Tag_Part`, which is what lets the capstone render script reach into the scene and animate a single piece:

```
Separator_100_Shell          3.048 × 0.914 × 0.914 m
Separator_100_Weir           0.03 × 0.82 × 0.55 m
Separator_100_HeadEast/West  0.457 × 0.914 × 0.914 m
Transmitter_101_Body         0.16 × 0.16 × 0.22 m    (LT-101)
Valve_101_Body / _Actuator   0.14 / 0.11 m           (LV-101)
Valve_100_Body               0.2 m                   (SDV-100)
Bridle_101_Pipe              0.06 × 0.06 × 1.0 m
Skid_01_Base                 4.0 × 1.8 × 0.2 m
```

Every object has scale 1,1,1 and no object carries a baked transform, which matters because a scale of anything else would make the `.usda` dimensions lie about the real equipment.

![USDA](Lab3_Screenshot2_USDA.png)

## Files

| File | What it is |
|---|---|
| `Lab3_Joya_Monica.usda` | The USD scene, 325 KB |
| `Lab3_Joya_Monica.blend` | Blender source |
| `lab3_build.py` | The parametric build script |
| `Lab3_report.txt` | Build log and full object inventory with dimensions |
| `Lab3_Screenshot1_Blender.png` | Scene in Blender |
| `Lab3_Screenshot2_USDA.png` | The exported `.usda` opened as text |

## Why this one carried the whole capstone

The weir crest height of 0.552 m comes out of this file. I measured it from the geometry rather than picking a round number, and that measurement became the carryover threshold in both the AnyLogic model and the Python model. The semantic names are what the capstone render script keys on when it moves the water surface and swings the valve actuator. Lab 3 is the piece everything downstream reads from.

## Limits

The geometry is primitives. There are no flanges, no bolt detail, no real weld seams, and the internals are a weir plate and nothing else: no inlet diverter, no mist extractor, no sand jets. For a question about interface level and carryover timing that is enough, because the liquid volume below the weir is what sets the answer. For a CFD study of separation efficiency it would not be close.
