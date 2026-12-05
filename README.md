# ITAI 4371 — Digital Twins and Virtual Simulation

**Monica Joya** · Houston City College · Fall 2026 · Instructor: Dr. G. Brown

This repository is my coursework portfolio for ITAI 4371, arranged in the order I submitted it. Every folder holds the artifacts I actually turned in plus a short README explaining what the assignment asked for, what I built, and where the work fell short.

---

## The system I modeled

A horizontal three-phase separator skid, tag **V-100**, at a wellsite. Produced fluid comes in from the well and the vessel separates it by gravity into gas off the top, oil over a weir, and water out the bottom. The physical reference is a Sivalls H-3610-10: 36 inch outside diameter by 10 feet seam to seam, which is 0.9144 m by 3.048 m. Inlet is 1,000 bbl/d at a 40 percent water cut.

I picked this system in Week 8 and kept it for the rest of the course, so Lab 1 through the capstone all describe the same piece of equipment at increasing fidelity.

## The question the twin answers

> When the LV-101 water dump valve sticks at half travel, how long does the operator have between the LAH-101 high interface alarm and water carrying over the oil weir?

The answer the twin produces is **25.6 minutes**: the alarm fires at 68.8 minutes and water crosses the 0.552 m weir crest at 94.4 minutes. That interval is the deliverable, because it is what tells a production foreman whether a stuck dump valve is something an operator can walk out and catch or something that needs an automatic trip.

## Contents

| Folder | Submission | What it holds |
|---|---|---|
| [`01-Lab1-Architecture`](01-Lab1-Architecture) | Lab 1, Week 8 | Five-stage twin architecture, drawn in draw.io |
| [`02-Lab2-Capstone-Space`](02-Lab2-Capstone-Space) | Lab 2, Week 9 | First 3D scene of the skid at real scale, built in Blender |
| [`03-Lab3-Twin-Ready-Asset`](03-Lab3-Twin-Ready-Asset) | Lab 3, Oct 29 | Rebuilt asset with semantic naming, exported to `.usda` |
| [`04-Twin-Checkpoint`](04-Twin-Checkpoint) | Midterm, Nov 11 | AnyLogic model, baseline vs fault runs, design document |
| [`05-Weekly-Notes`](05-Weekly-Notes) | Weeklies 1–3 | Classification exercise, generative 3D trust note, threat and privacy note |
| [`06-Capstone`](06-Capstone) | Capstone, Dec 4 | Slides, Responsible AI note, the Python level model, the Blender render script |

**[REFLECTION.md](REFLECTION.md)** is the end-of-term write-up: what I did, what came out of it, what went wrong, and what I would do differently.

## Verification in one line

Two models, built from different physics, were run against the same fault with the dump valve stuck at 50 percent travel as the only changed variable. The AnyLogic discrete-event queue model put carryover at roughly 1.6 hours. The Python geometry model, which integrates horizontal cylinder segment volume against net water accumulation, put it at 94.4 minutes. They agree, and that agreement is the sanity check behind the number above.

## What this twin is and is not

It is **behavioral**. The model reproduces how the vessel responds to a fault, and the geometry moves in step with the model output, but it runs on a recorded trace rather than a live OPC UA feed from the PLC. Making it fully synchronized means connecting to the real Ignition server, which I did not have access to. The limits are written out in `REFLECTION.md` and on slide 5 of the capstone deck.

## Live model

AnyLogic Cloud: https://cloud.anylogic.com/model/a005a946-3f04-455b-a643-6660a51ed6a8
