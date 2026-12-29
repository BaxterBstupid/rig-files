# AUDIT: XMAS, WHOLE ROOM, SHARED LENS (2026-12-29)

Kept by the tally chat, which renders nothing. **Your word: the whole render is made and seen, failed or not.** PASS and FAIL are yours alone.

- **Part 1:** the data, looked at before the render. Filled in, 11:40 AM.
- **Part 2:** the plan against the pipeline. Filled in, 11:40 AM.
- **Part 3:** the finished render. The questions are fixed now; the answers come after it ends.

---

## PART 1. WHERE THE PROCESSING HAS TO WORK HARDEST

**Your ruling, 11:44 AM:** "its never been the data that has been the problem: it has ALWAYS been the processing of the data."

**What XMAS itself shows (measured):** on 12-24 these same photos placed 3,484 of 3,489. This morning, with a lens per photo, 3,414 placed. Same data, different processing. So the stretches below are not a fault of the take. They are where a wrong setting shows first.

**The run now:** the Align with one shared lens, started 11:16 AM. At 22 minutes: no error words, memory 16.4 GB, in step with this morning's run. The render comes after it.

### 1. The weak stretches of the walk (measured)
This morning 75 photos were in no piece or alone. They fall in three stretches:

| Seconds into the take | Turning speed, middle photo | Picture crispness | What happened this morning |
|---|---|---|---|
| Whole take | 12 degrees a second | 1,029 | - |
| 52 to 61 | **32** | **369** | photos not placed |
| 84.6 to 90 | 15 | **147** | photos not placed |
| 141 | **45** | **281** | photos not placed |
| 24 to 30 | **21** | **435** | the end of the stray block |

**Reading (inference):** these are the stretches that give RealityScan the least to hold on to. The first 20 seconds are dead still; about 284 photos stand on one spot. What ties that block to the rest is the fast, soft stretch at 24 to 30 seconds. That could be why nearly all the 411 stray photos sat in the first 27 seconds.

**What to expect:** a shared lens may steady these stretches. It cannot make a soft photo crisp.

### 2. The start of the L2 path (measured, small)
The path jumps 12 cm in its first instants while the rig was still. The first photo's place is 13 cm out; by the second it is under 4 cm. It touches a handful of photos.

### 3. Known faults carried into this run
| Fault | How sure | Effect to look for |
|---|---|---|
| The take is not cut to its subject: 224 seconds, two rooms | Measured | Paint and triangles spent on the dining room |
| The operator's trail was cut at 0.3 m, not 0.8 m | Your choice | Rounded shapes near the walk |
| The LiDAR holds small things as blobs | Measured on the chair | Thick chair back, no legs |
| Automatic shutter, 15.7 ms | Measured | Soft paint where the rig turned |

---

## PART 2. THE PLAN AGAINST THE PIPELINE (v6 DRAFT)

| Step | Asked by the list | What is happening | Followed? |
|---|---|---|---|
| 3 Trim | Cut to the subject | Whole take used | **No.** Never put to you for XMAS |
| 4 Place | One shared lens, LiDAR in | Yes | Yes |
| 4b Check | Figures shown before a build | Ready; the render goes ahead by your word | Yes |
| 5 Surface | Box step, High detail | Planned | Yes |
| 6 Clean | Five tools before the paint | Not planned | **No.** Waits for your verdict on the tools |
| 6 Paint | Unwrap from the settings file, 8-bit | The ledger names Model 1's own unwrap | **No.** It gave 43 % texture quality |
| 7 Your eye | Raw beside the last raw | Model 1 is the partner | To do |

### Why the method looks chaotic (from today's ledger)
- **The order changed four times in one morning:** chair, then placing, then chair by take 7's recipe, then the whole room. Some changes were yours, some followed my notes.
- **Two recipes were written for one render.** The tally says 8-bit paint; the ledger says Model 1's recipe.
- **The gate was set after the plan,** and it was loose enough to let a bad placing through.
- **What was done well:** one change per run, forecasts written first, the 12-24 project never touched, and no build when told to wait.

### THE RUN CARD (proposed)
The working chat fills this in and shows you **before every run**. No card, no run.

1. **Step number** in the pipeline list.
2. **GOLDEN FAIL looked up:** the method's name and the answer.
3. **The one change** against the last run.
4. **The recipe, written once,** the same words in the ledger and on the tally.
5. **Steps left out,** each with whose word left it out.
6. **Pass marks,** never looser than the best run so far.
7. **How long it takes,** and what is lost if it is stopped.
8. **What happens next** if it passes, and if it fails.

---

## PART 3. THE FINISHED RENDER (questions fixed before it exists)

### A. Placing, by figures (filled in 1:15 PM, from the ledger, line 2,483)
**Marks as a whole: NOT MET.** PASS or FAIL is yours.

| Check | 12-24, to beat | Shared lens, 12-29 | Mark |
|---|---|---|---|
| Focal length | one, ours | 14 different values, though one was asked for | **Not met** |
| Photos in one piece with the scans | 3,484 | 2,992 | **Not met** |
| Median from the L2 path | 10.5 cm | 4.8 cm | Met |
| Photos over 30 cm off | none | none (furthest 17.1 cm) | Met |
| Crowded on one point while moving | none | none | Met |
| East wall off the LiDAR | 9 cm | 7 cm | Met |
| South wall off the LiDAR | 4 cm | 8 cm, on fewer than half the points | **Not met** |
| Photos outside the main piece | 5 | 497 | Worse |

**Where the 497 went (long gaps):** 33-36, 46-51, 54-61, 83-87, 89-98 and 217-224 seconds.
**Caution:** the 4.8 cm counts only the photos that stayed. It is not a like-for-like win over 12-24's 3,484.
**Inside the render:** 162 photos carry an odd lens: 48 at 835 to 839 px and 114 at 1,144 to 1,961 px, against about 867 for the rest. They could paint doubled or misplaced detail (inference).

### B. Paint and surface, by figures (2:50 PM; ledger line 2,488)
| Check | Model 1 | Result |
|---|---|---|
| Texture quality | 43 % | To be read in RealityScan's window |
| Painted area, for a room of about 150 square metres | about 1,000 | To be read in RealityScan's window |
| Triangles | about 9 million | To be read; the model file is 263 MB against 296 MB |
| Paint pictures | 3 | **6** |
| Time | 83.9 min | 102.6 min (forecast 84: missed by 18.6) |
| Exit code, memory peak | 0, 21.5 GB | 0, 22.6 GB |

### C. For your eye, in RealityScan's window, beside Model 1

**YOUR VERDICT, 12-29: FAIL (GF-42).** Your words, 5:34 PM: "The last render was a fail. Indistinct shapes, blobs, holes, double images, haloes around objects, warpeed object that should have been straight, blobs that had good photos and lidar information. An overall fail with too few distinct object that resemble the room."

1. The mantel: one line or two?
2. The south wall and its window: flat, or drawn twice?
3. The lamp and the mirror's edges: single or doubled?
4. The striped chair: the back, the halo, the legs.
5. The sofa and the tree.
6. The places the camera saw in the weak stretches of Part 1.

### D. What it taught
- What caused each fault: the placing, the surface, the paint, or a step left out. Nothing is put down to the take until every processing step has been run right once.
- The Golden line to enter, GP or GF.
- The one next step.
