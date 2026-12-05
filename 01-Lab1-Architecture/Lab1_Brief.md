# ITAI 4371 Week 8 Lab 1: Industrial Digital Twin Architecture Mapping

**Monica Joya** | Capstone system: Three-Phase Separator Skid V-100

![Three-Phase Separator Skid V-100 Digital Twin Architecture](Separator_Twin_Lab1.png)

## Technical Brief

**Physical Asset & Mission:** I am modeling a horizontal three-phase separator skid (V-100) that splits produced well fluid into gas, oil, and water. The twin targets one common failure: a stuck water dump valve. If the valve sticks, the oil/water interface rises, water carries over into the oil line, and the oil goes off spec.

**Coupling Complexity:** The virtual-to-physical feedback path is the hardest part. Upstream telemetry at 1 Hz is light on bandwidth, but any setpoint the model sends back must pass through the MQTT broker, the gateway, and the PLC safely. A late or wrong command could flood or drain the vessel, so the PLC's own PID loop stays in charge and the model only adjusts its setpoint every 5 seconds.

**Operator Impact:** A static SCADA screen only shows the current level. This twin estimates where the interface is heading, flags a stuck valve before carryover happens, and lets the operator see the problem in a 3D view, so they act early instead of reacting to an alarm.
