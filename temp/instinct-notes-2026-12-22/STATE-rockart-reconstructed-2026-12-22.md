# Rock art track: reconstructed state, 22 December 2026

## What this file is

Reconstructed, not recovered. The original STATE.md ended at its 08:45 entry on 22 December and never recorded the rock-art work. This file reproduces the three reports that did record it, verbatim, taken from the agent's own message bodies in the transcript.

- 09:07:36 SAST, first one-day SHFA tracing check
- 09:09:47 SAST, group split, with a withdrawn claim
- 09:15:02 SAST, the pre-specified cut failing

Nothing inside those three sections is tidied, reordered or summarised. Numbers, wording, arrows and dashes are as sent. Where a report says something was not done, it was not done; the source's own words are the status.

## Results and plans, in the source's own terms

Results: the SHFA corpus harvest (26,915 records verified against the API's own count, 2,117 tracings, all downloaded at 1,000 px, 0 failures); ink composition measured on all 2,117; the palette-by-era table; the pre-specified density cut, which failed and was recorded in convention_cut.json before any rate existed; the stroke thickness and bounding-box diagonal probe on 400 calibration-half images.

Plans, not results: the replacement cut (never fixed), G0, the motif rate, and any group table under a corrected statistic. In the 09:15 report's own words, "No G0, no motif rate, no group table under the corrected statistic."

## The five reports before these

Not reproduced here; they are in the transcript. 08:45 (motif detector correction), 08:48 (three answers plus plate re-render), 08:49:37 (rock-art scoping report, nothing built and nothing downloaded beyond test records), 08:50:29 (correction: SHFA is 26,915 images, not 673), 08:50:44 (per-mode operating points). The scoping report and that correction are what the 09:07 numbers rest on.

---

## Report, 22 December 2026, 09:07:36 SAST

One-day SHFA tracing check, first result, and it is the negative one: as it stands the corpus cannot carry a single-operating-point test. Numbers below, and what remains to finish it.

1. CORPUS, ACTUALLY SCORED-READY
Harvested the whole gallery index through the API and verified it against the API's own count: 26,915 records, 26,915 unique ids, exactly matching. Of those, 2,117 are Tracing (Plastic).
- Distinct sites behind those 2,117 tracings: 1,795.
- Distinct rock_carving_objects: 648.
- Largest single site: 22 tracings, which is 1.0 per cent of the corpus, so no one panel can carry the result.
- Institutions: 11. One institution holds 1,672 of the 2,117 (79 per cent) across 1,443 sites.
- Years: 38 distinct, 1970s to 2020s.
All 2,117 images downloaded at 1,000 px through the IIIF service, 0 failures, and every record's CC BY-SA 4.0 attribution string is in the metadata I stored, so plates can be reproduced with attribution.

2. WHY IT CANNOT CARRY THE TEST YET
The tracings do not share one drawing convention, and the same colour means opposite things in different years. Two examples, both visible in the attached overlay:
- Foss 518, 2011: red outlines for the carved figures, solid black discs for cup marks, black caption and scale bar.
- Lommeland 51:1, 52:1, 59:1, 2020: the figures are solid black, and the red hairlines are labelled "Exfoliation", a geological boundary that is not a glyph at all. Blue and green dots mark drill holes, "Borrhål".

So a red-component rule counts exfoliation as figures in the 2020 material and counts figures as nothing in the 2011 material. My first segmentation pass did exactly that, which is why I checked it by eye before scoring anything. The overlay shows the accepted components boxed: blue for red, green for black.

I then measured the ink composition of the tracings to size the problem, 1,310 of the 2,117 before this run hit its time limit:
- 1,310 of 1,310 contain black ink. 653 of them (50 per cent) also contain red ink. None are red-only.
- Red presence tracks documentation year: of the 1995-1999 tracings, 381 are black-only and 81 carry red; of the 2000-2010 tracings, 570 carry red and 199 are black-only; from 2015 on it is black-only again, 26 against 2.
That is a convention change by era inside one institution, not noise. A single frozen operating point would be measuring which year a tracing was made in.

3. WHAT I AM NOT REPORTING, AND WHY
No G0 number and no motif rate this run. Computing either on the pooled corpus would produce a figure about drawing practice, which is the failure mode you flagged. The honest state is: the corpus needs per-convention calibration before it can carry a claim.

4. WHAT FINISHES IT
- Finish the ink measurement on the remaining 807 tracings: about 20 minutes.
- Split the corpus into convention groups by ink composition and era, and confirm each group by eye on a sample of four or five tracings: about 2 hours.
- Calibrate and freeze an operating point per group, on a calibration half split by site hash, and report it per group beside the rate: about 3 hours.
- G0 within group, using repeat tracings of the same rock_carving_object, which 648 objects give us: about 2 hours.
- Motif rate with the three nulls, bootstrapped over sites, with the largest site's share disclosed and the rate with that site dropped: about 2 hours.
Call it one more working day, and the deliverable then is a rate per convention group rather than one pooled number, with the group sizes visible so a reader can see how much of the corpus each rests on.

If he would rather have a single number, the alternative is to restrict to the largest homogeneous group and say so, which would cover roughly a third of the tracings and drop the rest. I would not do that without saying plainly what it excludes.

---

## Report, 22 December 2026, 09:09:47 SAST

Group split, with one correction to what I told you an hour ago and one complication that changes the next step.

1. INK MEASUREMENT IS COMPLETE, ALL 2,117
Not the 1,310 I reported. Every tracing now has its ink composition measured.

2. GROUPS BY INK AND ERA, WITH SIZES AND REPEAT-DOCUMENTED OBJECTS
Group sizes, share of the 2,117, distinct sites, distinct rock_carving_objects, and objects that have more than one tracing (the raw material for G0):

red+black / 2000-2010    558  26.4%   504 sites   175 objects    84 repeat
red+black / 2015+        489  23.1%   401 sites   154 objects    86 repeat
black only / 1995-1999   381  18.0%   357 sites    48 objects    37 repeat
black only / 2000-2010   199   9.4%   167 sites    80 objects    33 repeat
red+black / pre-1995     197   9.3%   195 sites   194 objects     3 repeat
red+black / 1995-1999    129   6.1%   124 sites    66 objects    14 repeat
black only / 2015+        80   3.8%    54 sites    32 objects    14 repeat
black only / pre-1995     52   2.5%    35 sites    19 objects     6 repeat
black only / unknown      29   1.4%     8 sites     7 objects     2 repeat
red+black / unknown        3   0.1%     3 sites     3 objects     0 repeat

Four groups are big enough to carry their own G0 by the standard I set (at least 30 repeat-documented objects): red+black 2000-2010, red+black 2015+, black-only 1995-1999, black-only 2000-2010. The others get no rate and will say so, per your rule, rather than being merged.

3. CORRECTION TO WHAT I SAID EARLIER
I told you red presence falls after 2015, black-only 26 against 2. That was computed on the first 1,310 images, and on the full 2,117 it is the other way round: 2015+ is 489 red+black against 80 black-only. The earlier claim came from a partial pass and is withdrawn.

4. THE COMPLICATION, AND IT IS THE REAL ONE
Red presence does not separate the two conventions I saw by eye. The 2020 Lommeland tracings that draw exfoliation in red are counted as red+black, exactly like the 2011 Foss tracings that draw the figures in red. So ink composition splits the corpus by palette, not by meaning, and the group table above is a palette table.

What separates them is a shape property of the red components, not their colour: glyph outlines are closed contours with ink distributed around a perimeter, while exfoliation hairlines are long, thin and sparse, with a large bounding box and almost no ink inside it. So the second split axis has to be measured from the images: red ink density inside the component bounding box, and elongation, per image, then cut at a threshold fixed on the calibration half.

That is the next step, and it is a small addition rather than a redesign: same calibration-half-by-site-hash discipline, one extra per-image statistic, and the convention groups become (red-as-glyph, red-as-annotation) crossed with the palette split. The groups that survive as scoring groups are then the ones with enough repeat objects after both cuts, and I will report the survivors with their sizes.

Nothing scored yet, no G0 and no rate, and I am holding there rather than computing a number on a palette split I now know is not a convention split.

---

## Report, 22 December 2026, 09:15:02 SAST

The pre-specified shape cut failed, and it failed in a way worth recording before I replace it.

1. WHAT I FIXED IN ADVANCE
Calibration half = sites with even site id (1,060 images), scoring half = odd site id (1,057 images). Statistic: per image, the median ink density of its red components, area over bounding-box area. Cut: the posterior-0.5 crossing of a two-component Gaussian mixture on log density, fitted on the calibration half only. Recorded in convention_cut.json before any rate existed.

2. WHAT CAME BACK
The mixture put its components at density 0.083 and 0.968 with weights 0.83 and 0.17, and the crossing at density 1.089. Density is bounded above by 1 by construction, so the cut sat outside the attainable range and every one of the 2,117 images fell on the same side: 1,273 "red as annotation", 844 "black only", 0 "red as glyph".

The error is mine and it is conceptual, not numerical. I assumed glyph contours would sit high in density. They do not: an outline carries ink only along its boundary, so its density is low, while a solid filled shape has density near 0.8. The mixture's upper component at 0.968 is filled red areas, not contours. Density separates outline from fill, and both the glyph contours and the exfoliation hairlines I need to tell apart are outlines. The statistic could not have worked.

3. THE REPLACEMENT, AND WHAT IT LOOKS LIKE
Stroke thickness (2 x area / perimeter, per component) and bounding-box scale, per image. On 400 calibration-half images: median stroke thickness 2.5 px, quartiles 2.1 to 3.4; median bbox diagonal 76 px, but the 75th percentile is 299 px and the 95th is 999 px. That long tail is what I expect exfoliation sheets to look like, spanning a large part of the sheet, against figures at tens of pixels. So scale plus thickness carries the separation density could not, and the histogram of thickness is broad rather than a single mode.

I have not fixed the new cut yet, and I will fix it on the same calibration half, record the threshold and the half it came from, and only then look at any group size or rate. I am recording this as a deviation made before any scoring, not as a quiet substitution.

4. WHAT THIS RUN DID NOT DO
No G0, no motif rate, no group table under the corrected statistic. The palette table I sent stands as a palette table only.

Two method-note lines are now earned rather than rhetorical: a partial pass reversed a claim (1,310 images said 2015+ was black-only, the full 2,117 say the opposite), and a pre-registered statistic turned out to be unattainable in its own units and produced a single class. Both belong in the note as they happened.
