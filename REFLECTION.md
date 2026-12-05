# Final Reflection

**Monica Joya** · ITAI 4371 · December 2026

## What I did

I picked a three-phase separator skid in Week 8 and kept it for the rest of the term. Everything in this repository is the same vessel at a higher resolution each time. Lab 1 mapped it onto the five-stage architecture. Lab 2 built it in Blender at real scale. Lab 3 rebuilt it as a parametric script with semantic part names and exported it to USD. The Twin Checkpoint put it in AnyLogic and injected a stuck dump valve. The capstone wrote an independent physics model, drove the Blender geometry from that model's output, and presented the whole thing in seven slides.

I worked solo for most of it. The team went quiet early, and rather than wait I moved forward on my own and kept the scope to something one person could finish.

## What came out of it

The number I set out to produce: **25.6 minutes** of operator response time between the high interface alarm and water carrying over the oil weir, when the dump valve sticks at half travel.

What makes me trust it is that two models built on different physics agree. AnyLogic treated the water as a queue and gave roughly 1.6 hours to carryover. The Python model integrated cylinder segment volume against net accumulation and gave 94.4 minutes. Neither one knows about the other. Getting the same answer twice from different directions is better evidence than getting a precise answer once.

## What went wrong, and what I did about it

**My own numbers drifted.** The constants in my capstone proposal were not the constants in my submitted Twin Checkpoint. The proposal said a 0.700 m weir and 400 over 200 bbl/d. The checkpoint said 0.552 m and 600 over 300. I had built the physics model on the proposal numbers without noticing. I caught it by going back and reading the actual submitted work instead of trusting what I remembered writing, then rebuilt the model and re-rendered. The alarm setpoint had to be re-derived too, because the value I was about to use would have sat 2 mm below the carryover threshold, which would have left the operator no response time at all and made the whole deliverable meaningless. That is the most useful mistake I made all term, and the lesson is that the submitted artifact is the source of truth, not my notes about it.

**I trusted a script I had not looked at.** The first full render came out with the water fully opaque, which hid the weir and the LT-101 probe, the two things the video exists to show. The script was correct in the sense that it ran. It was wrong in the sense that nobody had looked at a single frame. I now treat rendering a preview and actually opening it as part of the job rather than a formality.

**Small timing faults.** The on-screen readout rebuilt every 8 frames while the status line updated continuously, so for a few frames at each transition the panel and the status disagreed. Anchoring the readout windows to the exact alarm and carryover frames fixed it. It was a small bug with an outsized effect, because those are exactly the frames a viewer is looking at.

**Blender does not do live data.** For a while I assumed this meant I could not claim a twin without Omniverse. Working through it changed how I think about the definition. What makes something a twin is the data path, and I had one: the model writes a file, the renderer reads that file, the geometry moves because the physics said so. The platform is an implementation detail.

## What I learned

**The data path is the definition.** A model that produces numbers and a scene that looks right are two separate deliverables until something connects them. The CSV is small and unglamorous and it is the entire argument for calling this a twin.

**Measure constants, do not invent them.** The 0.552 m weir crest came out of the Lab 3 geometry. If I had picked a round 0.55 or 0.6 the model would still have run and every number downstream would have been fiction.

**Say what the thing cannot do.** This twin is behavioral. It runs on a recorded trace, not a live OPC UA feed, and it models the water interface while ignoring gas handling and oil carry-under. Writing those limits into the deck made the work more credible rather than less, and it is the part of the presentation I was most comfortable defending in questions.

**Scripting the geometry paid for itself three times.** Building Lab 2 with a Python script instead of by hand meant Lab 3 was a rewrite and the capstone render was a third variation on the same pattern. I did not plan that, and it is the thing I would do deliberately next time.

**Security is a design input.** Writing the threat note forced me to notice that a spoofed sensor is worse than a dead one, because a dead sensor announces itself. That changed what I think the twin needs: a cross-check against a second instrument, so the model has a way to doubt its own input.

## What I would do differently

I would connect to a live source, even a simulated OPC UA server running on the same laptop, so the twin reads a stream rather than a file. That is the step between behavioral and fully synchronized, and it is the honest next milestone for this project.

I would also build the verification earlier. The two-model agreement is the strongest thing in the capstone and I only had it in the last week. Having it in Week 10 would have given me time to find out where the two models disagree, which is usually more interesting than where they agree.
