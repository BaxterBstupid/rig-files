# Why XMAS failed: reasons and fixes (v2)

> **Corrected December 30. The tally chat gave the LiDAR credit it has not earned.** v1 said that keeping the LiDAR out of the surface removed the blob between the chair and the wall. The ledger says otherwise. The LiDAR was already out of the surface in chair take 5, and part of the blob was still there. It went in take 7, when 513 near photos replaced 347 (GP-15). The halo filter did little too, with the LiDAR out (GF-26). **So "Noise free" is still a suspect, but it has no test behind it yet.** The outside report leans on the same wrong statement.

**The render:** XMAS 114923, the whole room, lens per photo, December 29, 5:23 to 7:14 PM. **Your word: "This is a FAIL."** (7:46 PM)

**In one line:** the leading suspect is step 5, the surface. RealityScan is told the LiDAR is exact, and the LiDAR is several centimetres thick. **Inference until one test proves it.**

The outside research is in `RESEARCH_REALITYSCAN_ROOM_BLOBS_CAUSES_AND_FIXES_v1_2026-12-29.md`.

## What should have happened, and what did
- **Expected:** a room of distinct objects.
- **Got:** a melted tree, a dented mirror and ceiling, a blob for the dark bag, a lumpy chair with a halo and a missing leg.
- **What came out recognizable:** mantel, stockings, curtains, pictures. All flat, with clear detail.

## What we can rule out
- **The lens, as the main cause.** Two lens settings gave the same blobs.
- **A crash or a bad run.** Exit code 0, saved.

## The conflicts found

| # | Conflict | How sure |
|---|---|---|
| 1 | The LiDAR is imported as **"Noise free"**. Its flat walls are a middle 7.9 cm thick (1,042 patches). It draws the chair's back 8.9 cm thick; the photos draw it 3.3 cm (only 53 photo points). | Setting and thickness measured. That it causes the blobs: inference |
| 2 | The photos and the LiDAR disagree on where things are, and both shape the same surface. In the December 24 placing the mantel wall was about 12 cm apart. Tonight's placing differs wall by wall: mantel wall 1 cm, south wall 22 to 38 cm. | Measured |
| 3 | RealityScan is given the **LiDAR's path** as the photos' places. The camera sits about 17 cm from it. | Measured by us in August, by eye only. The try at correcting it failed on December 25: no photo was placed (GF-17) |
| 4 | The LiDAR goes in as about 3,460 small, coarse scans, one per photo. | Measured. Harm: inference, nothing published |
| 5 | The photos also disagree with each other. In the December 24 placing, points on flat areas spread 7.7 cm when many photos are combined, 5.2 cm within one pair. | Measured here with a rough method |

**What this does not explain:** the chair. In the takes of December 28 the LiDAR was out of the surface. The legs did not come, and part of the blob stayed until the photos were changed to the near ones.

## The fixes, in order
One change at a time, on the chair's corner, never the whole room.

1. **The LiDAR out of the surface.** It still goes in and still places the photos. Two small surfaces from one saved placing, same box, same near photos: one with the LiDAR, one without. The box holds the chair, the dark bag and the hearth, because the bag and the hearth have never been built without the LiDAR. Only one thing differs, so the pair answers the question.
2. **The corner with its own placing,** as in the DO THIS FIRST card.
3. **Tie the photos to the LiDAR** with 4 to 8 hand-placed points, such as mantel and window corners.
4. **If plain walls or the ceiling fail without the LiDAR:** clean and thin the cloud first, keep only walls, floor and ceiling, and let it shape those alone.
5. **What may never come from the surface step:** chair legs, mirror glass, the lit tree, the dark bag. Blender or a stand-in object (GP-16).

## Where the outside report meets your rulings
These are yours to decide. Nothing here has been changed.
- **"We ALWAYS USE LIDAR."** Fix 1 keeps the LiDAR for placing and takes it out of the surface only.
- **"It's never been the data."** The report says the legs, mirror, tree and bag are limits of the photos, and suggests shooting objects again, close up. That goes against your ruling. The test in fix 1 comes first either way.
- **All photos go to RealityScan; no PICKER (GF-11).** The report suggests thinning to 800 to 1,200 photos and keeping the sharpest. Choosing by sharpness is the PICKER. Not proposed.
- **THE BOX STEP.** The report says a bigger box does not help here. It is canon for rooms; the chair takes used their own box.
- **"Update to 2.1.1."** Already done; we run 2.1.1.

## Work we owe ourselves (technical debt)
Score = (slows us + risk) x ease, each from 1 to 5. The scores are my judgement.

| Owed | Since | Score |
|---|---|---|
| **Findings written in a Master and never acted on.** The "Noise free" fault was written down on December 23. Each finding needs an owner and a test. | Dec 23 | 50 |
| **Experiment A never finished:** the LiDAR out of the surface. Built, never painted, never seen. | Dec 23 | 50 |
| **C: nearly full** (0.2 GB free on December 29). | Dec 28 | 45 |
| **What worked on the chair was not carried to the room.** | Dec 28 | 40 |
| **Quality Analysis in RealityScan's window, never run on XMAS as far as I found.** | Dec 23 | 28 |
| **The camera-to-LiDAR offset, never confirmed.** | August | 16 |

## So it does not happen again
- Before any run, search the Master for the subject, not only the GOLDEN FAIL list.
- The RUN CARD gets a line: **which inputs shape the surface.**
- A whole room only after a corner has your PASS.

---
*Measured in the tally chat on December 29 from the December 24 placing, the XMAS LiDAR and 175 photos. Not checked in RealityScan's window: it was minimized. The import setting is read from the ledger and the Master.*
