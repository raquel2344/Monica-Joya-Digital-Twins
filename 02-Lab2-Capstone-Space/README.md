# Lab 2 — Build and Render Your Capstone Space

**Week 9** · Submitted October 2026

## What the assignment asked

Build the capstone system as a 3D scene in Blender at real-world metric scale, render it, and write a technical abstract covering the entities, the fidelity the twin needs, and the people in the space.

## What I built

A ten-entity scene of the wellsite skid at true scale.

![Lab 2 render](Lab2_Joya_Monica.png)

The entities: the gravel pad, the 4 m steel skid base, the 3 m by 1 m horizontal vessel V-100, two saddle supports, the inlet pipe, the gas outlet nozzle on top, the water dump line with yellow dump valve LV-101 underneath, and the green PLC enclosure on a post beside the skid.

## Files

| File | What it is |
|---|---|
| `Lab2_Abstract.md` | The submitted technical abstract |
| `Lab2_Joya_Monica.png` | Render |
| `Lab2_Joya_Monica.blend` | Blender source |
| `Lab2_build_scene.py` | The script that generates the scene |

## The decision that mattered

I built the scene with a Python script rather than by hand in the Blender interface. At the time that was about being able to redo it quickly after a mistake. It turned out to be the single most useful choice I made all term, because Lab 3 was a rewrite of the same script and the capstone render is a third script built on the same pattern. Clicking the geometry together by hand would have meant rebuilding it twice.

## What I deliberately left out

Piping flanges, the oil outlet line, instrument tubing, grating, and the rest of the well pad equipment. None of them change the level question the twin answers, and an operational twin needs behavioral fidelity rather than visual detail. I also left out human figures, since the twin targets the automated valve loop and operators act through the SCADA alarm rather than standing at the skid.
