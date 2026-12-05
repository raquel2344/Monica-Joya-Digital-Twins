# ITAI 4371 Week 9 Lab 2: Build and Render Your Capstone Space

**Monica Joya** | Capstone system: Three-Phase Separator Skid V-100

![Separator skid render](Lab2_Joya_Monica.png)

## Technical Abstract

My capstone system is a single three-phase separator skid at a wellsite. The scene has ten entities at real scale: the gravel pad, the 4 m steel skid base, the 3 m by 1 m horizontal separator vessel V-100, two saddle supports, the inlet pipe, the gas outlet nozzle on top, the water dump line and yellow dump valve LV-101 underneath, and the green PLC enclosure on a post beside the skid.

An operational twin of this space needs behavioral fidelity, not visual detail: the vessel's interface level and the dump valve position must update from live sensor data. For this baseline geometry I used plain primitives and left out piping flanges, the oil outlet line, instrument tubing, grating, and the surrounding well pad equipment, since none of them change the level question the twin answers.

The people here are the Production Operator, who checks the skid on rounds, and the I&E Technician, who services the valve and PLC. I left human models out because the twin targets the automated valve loop, and operators act through the SCADA alarm rather than standing at the skid.
