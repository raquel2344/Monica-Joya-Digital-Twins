# Twin Checkpoint — Midterm

**Submitted November 11, 2026** · 100 points

## What the assignment asked

A working AnyLogic model of the operational system with an empirical comparison between a nominal baseline and an injected fault, plus a design document.

## What I built

A discrete-event model of the separator's water handling in AnyLogic, run twice: once nominal, once with the dump valve degraded.

| | Baseline | Fault injected |
|---|---|---|
| LV-101 travel | 67 percent (sized) | stuck at 50 percent |
| Water drain capacity | 600 bbl/d | 300 bbl/d |
| Water inflow | 400 bbl/d | 400 bbl/d |
| Net accumulation | none, level holds at 0.153 m | +100 bbl/d, about 4.2 bbl/h |
| Outcome | steady state | carryover at roughly 1.6 hours |

![Baseline](ScreenshotA_Baseline.png)
![Fault](ScreenshotB_Fault.png)

The fault is a stuck control valve, and I chose it because it is the documented common failure in this service rather than the most dramatic one. Field reports from dump valve vendors put valve sticking as the main failure point on separators in sandy service, with valves found barely cracked open.

## Files

| File | What it is |
|---|---|
| `Design_Document_Joya_Monica.pdf` | The two-page design document |
| `ScreenshotA_Baseline.png` | Nominal run |
| `ScreenshotB_Fault.png` | Fault run |

Live model: https://cloud.anylogic.com/model/a005a946-3f04-455b-a643-6660a51ed6a8

## Where this fed the capstone

The 1.6 hour figure from this model is one half of the verification in the capstone. The other half is an independent Python model that computes the same event from cylinder geometry and gets 94.4 minutes. Two methods landing within about two minutes of each other is the strongest evidence in the whole project, and it only exists because this model came first and gave me something to check against.
