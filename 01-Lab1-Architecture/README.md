# Lab 1 — Industrial Digital Twin Architecture Mapping

**Week 8** · Submitted October 2026

## What the assignment asked

Map a physical asset onto the five-stage twin pipeline: physical asset, sensors, data pipeline, virtual model, actuation and feedback. Draw it and write a short technical brief.

## What I built

A draw.io diagram tracing telemetry from the separator skid through to the feedback path, plus the brief in [`Lab1_Brief.md`](Lab1_Brief.md).

![Architecture](Lab1_Separator_Twin_Architecture.png)

The five stages as I mapped them:

1. **Physical asset** — separator V-100 with its instrument loop: LT-101 interface level transmitter, LV-101 water dump valve, LIC-101 controller, SDV-100 inlet shutdown valve.
2. **Sensors** — LT-101 guided wave radar on a 4-20 mA analog input, valve position feedback, water leg flow totalizer, discrete status on SDV-100.
3. **Data pipeline** — PLC scan, then up to a broker, then to the model.
4. **Virtual model** — level prediction that estimates where the interface is heading instead of only reporting where it is.
5. **Actuation and feedback** — a setpoint the model can nudge, with the PLC's own PID loop staying in charge.

## Files

| File | What it is |
|---|---|
| `Lab1_Brief.md` | The submitted technical brief |
| `Lab1_Separator_Twin_Architecture.png` | Rendered diagram |
| `Lab1_Separator_Twin_Architecture.drawio` | Editable source |

## Looking back

The brief routes telemetry over MQTT through a gateway. By the Twin Checkpoint I had replaced that with OPC UA off Ignition's built-in server, because the separator already sits behind a CompactLogix PLC and Ignition is what a lease like this actually runs. The five stages held up; the transport changed once I thought about what the site already owns.

The part I got right early was keeping the PLC's PID loop in authority and letting the model only adjust a setpoint every 5 seconds. That instinct is what later became the rate-limiting control in the Responsible AI note.
