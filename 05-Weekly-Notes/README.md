# Weekly Notes

Three short written assignments, 10 points each. Each one pushed on the capstone from a different direction.

## Weekly 1 — Classification exercise (Week 8)

Classify two scenarios on the digital model / digital shadow / digital twin scale and trace the data coupling in each direction.

Scenario A was an emergency department that did not exist yet, built from architectural plans. I classified it as a **digital model**: no sensor data flows upstream because there is nothing to sense, and nothing flows back downstream to control anything, so coupling is manual both ways.

Scenario B was cold storage with IoT temperature and humidity sensors feeding a cloud SCADA dashboard every 60 seconds. I classified it as a **digital shadow**: upstream is automatic, but downstream the system only sends an SMS and a person has to go adjust the damper, so a human closes the loop.

That distinction, who or what closes the loop, is the one I used all term when deciding what my own twin could honestly claim.

## Weekly 2 — Can you trust a generated 3D model? (Submitted October 30, 2026)

A note on whether to use generative 3D for the capstone asset. I argued no, on two grounds.

**Provenance.** Copyright over the training data belongs to the artists, CAD engineers and photogrammetry crews who posted the originals, often under licenses that forbid commercial reuse. A generated mesh may carry no copyright at all, because no person authored it. For a commercial twin that means I could not show an operator where every piece came from, and a mesh that reproduces a vendor's licensed drawing moves their liability into my model.

**Domain fidelity.** A generator trained on consumer imagery hands back a smooth, pristine cylinder with rounded ends, because photographs only show the outside. The internals that decide the answer, the weir in particular, are exactly what it cannot know about.

This is why Lab 3 is a parametric script built from a published Sivalls datasheet with my own names on every part.

## Weekly 3 — Cyber-physical threat and privacy note (Submitted November 22, 2026)

Full text: [`Weekly3_Threat_and_Privacy_Note.md`](Weekly3_Threat_and_Privacy_Note.md)

This is the note the capstone Responsible AI deliverable was built from. It identifies the data subjects, works out a telemetry spoofing attack in enough detail to put a number on the consequence, and lays out six engineering controls in layers.

The finding that stuck with me: a spoofed LT-101 reading is worse than a sensor that fails outright, because a dead sensor announces itself and a forged one lets the vessel flood with every screen reading normal.
