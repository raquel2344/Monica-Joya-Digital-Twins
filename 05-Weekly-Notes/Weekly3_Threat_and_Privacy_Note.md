# Cyber-Physical Threat and Privacy Note: Three-Phase Separator Skid V-100

Monica Joya · ITAI 4371 · Weekly 3 · November 22, 2026

## 1. Data subjects and human exposure

The skid carries no cameras, so human exposure comes entirely from control system records. Three roles touch V-100: the lease operator who walks the skid, the control room operator who watches the Ignition SCADA screen and trips inlet valve SDV-100, and the instrument technician who calibrates LT-101. Ignition logs every alarm acknowledgement, every manual SDV-100 trip, and every LIC-101 setpoint change against a named operator account. Consent rests on the monitoring notice at the SCADA login and the company acceptable use policy. The surveillance concern is that the time between an alarm and the operator's trip is recorded against a name, and could be reused to score operator performance, a purpose the records were never collected for.

## 2. Telemetry ingestion profile

- LT-101 guided wave radar interface level transmitter: 4-20 mA analog into the CompactLogix PLC, scanned every 100 ms
- LV-101 dump valve position feedback and the water leg flow totalizer: supporting points into the same PLC
- SDV-100 open/closed status: discrete input
- PLC to Ignition SCADA: EtherNet/IP, 1 s tag updates
- Ignition's built-in OPC UA server to the twin on the RTX 3050 laptop: 1 s
- Twin to the AWS S3 archive: HTTPS, 15-minute batches

## 3. Information leakage and impact analysis

A compromised Ignition historian or S3 archive exposes the production figures: 1,000 bbl/d at a 40 percent water cut. Those numbers are commercially sensitive, and they feed royalty and regulatory reporting, so a leak invites competitive use and disputes over the numbers. The LIC-101 setpoint and the 0.552 m weir height tell a saboteur exactly how much headroom the vessel has: 6.56 bbl above the normal level. The Lab 3 `.usda` adds the spatial layout under engineering identifiers like `Valve_101_Actuator` and `Transmitter_101_Body`, a map of which hardware to target. The operator is harmed too, since the audit records carry their name and response times.

## 4. Cyber-physical threat vector: telemetry spoofing / false data injection

An attacker on the control network injects a steady, plausible LT-101 reading while LV-101 is stuck at 50 percent travel. Drain capacity falls from 600 to 300 bbl/d against 400 bbl/d of inflow, so water builds at 100 bbl/d, 4.2 bbl/h. The forged level is the twin's only view of the vessel: the model keeps reporting a healthy 0.67 valve utilization, the high-interface alarm never fires, and the twin keeps writing LIC-101 setpoints based on a level that does not exist. Water crosses the weir at 0.552 m in about 1.6 hours and spills into the oil outlet with nothing abnormal on any screen.

## 5. Engineering safeguards and defense in depth

- **Zero-trust network segmentation**: the PLC and twin laptop sit on an OT segment behind a firewall, and the twin reads through Ignition's OPC UA server with no direct path to the PLC
- **Cryptographic sensor authentication (mTLS)**: OPC UA with mutual certificate authentication and signed, encrypted messages, so values injected by an untrusted client are rejected
- **Cross-sensor plausibility check**: compare the LT-101 trend to the water leg flow totalizer, and a flat level while the drain runs below inflow raises a sensor integrity alarm. This is the control aimed squarely at spoofing
- **Rate limiting on actuation**: a cap on how far and how often the twin can move the LIC-101 setpoint, with anything beyond the cap requiring operator confirmation
- **Physical out-of-band interlock**: SDV-100 stays under operator control, independent of the twin and its network path
- **Privacy**: the skid has no cameras, so the control sits on the records. Operator names become role labels before the archive upload, the named original stays in Ignition on site, and the S3 copy keeps its write-once retention

Each layer assumes the one before it failed: certificates keep forged values out, the plausibility check catches one that gets through, the setpoint cap limits what a fooled twin can change, and SDV-100 ends the event with no network involved at all.
