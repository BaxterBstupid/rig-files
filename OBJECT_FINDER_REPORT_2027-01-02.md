# THE OBJECT FINDER: 89 PHOTOS, GREEN, YELLOW, RED (January 2, 2027)

Written by the tally chat. His order, 12:38 PM: "Yes, GO. Make sure that this can all be documented and if it varies from OUTSIDE PROTOCOL then make a note on that too."

**Status: a finding. No PASS or FAIL given. Nothing on the model was changed. Nothing ran on Shadow. RealityScan was not used.**
**Place in the Pipeline (v10):** preparation for step 8, second item, the straighten system. Part FIND of FIND, MEASURE, REPLACE, RETURN, JUDGE.
**Forecast, given to him before the run:** agreement between photos should drop most of the bad outlines. Result: partly held (see below).

## What was done
1. **Photos:** 89 photos of XMAS (114923) that were already in the session and passed the camera check. Brightened copies were read; the originals were not touched.
2. **Outlining:** MobileSAM outlined shapes in each photo by itself. No object named, none picked by hand. 12:39 to 1:59 PM, 79 minutes of computing, 26 to 74 seconds a photo.
3. **Laying on the model:** every outline was laid on B with Mosaicing, from RealityScan's own camera for that photo. 5,115 outlines landed on the model.
4. **Agreement:** two outlines are the same object if they overlap by half or more of what both photos see.
5. **Sorting**
   - GREEN: at least 4 photos agree, from 3 standing places 25 cm or more apart, and at least 1 in 3 of the photos that see it.
   - YELLOW: does not reach that yet.
   - RED: floor or rug; on the mirror glass without agreement; too small to place; or several objects in one outline.

## Results
| | Count |
|---|---|
| Green | 112 lists, joined to 104 numbers |
| Yellow | 610 (352 of them seen by one photo only) |
| Red | 118: floor or rug 88, mirror 27, several in one 3 |

**Is the agreement chance?** Control: each photo's outlines were slid 60 to 120 pixels and run again. Green lists fell from 116 to 2 (both counted before the red rules). So the agreement is real.

**The 104 green numbers, sorted by Claude's eye (not measured, not his verdict):** 37 whole objects, 8 repeats of those 37 under a second number, 42 parts or groups, 17 not objects (wall, curtain strips, mirror reflections, gaps). List: straighten_system_v1/by_eye.json.

**Known answers**
| Object | Result |
|---|---|
| Mantel clock | Green, number 1. Overlap with hand marks 0.78 and 0.79 |
| Truck card | Green, but under two numbers: 36 (card alone) and 13 (in some photos joined to the pink card). Best overlap 0.82 |
| Blue vase | MISSED. Yellow; best overlap 0.66 in one photo, 0.01 in the other |

## What does not work yet
- Green means "the photos agree", not "this is an object". A strip of wall can be green.
- Eight objects still carry two numbers, and some are in parts (chair back, seat).
- The reflection of the arch is still green (21, 33, 47): nearby photos see it in nearly the same place on the glass.
- Patterned things are missed (the vase).
- Two sorting rules were changed after the first look: the size rule had thrown out the large dark bag, a real object, and a rule for "several objects in one outline" was added. The agreement rule was not changed.
- The mirror's place and the known answers were marked by hand.

## AGAINST THE OUTSIDE PROTOCOL
His words, December 31: "Once Reality has done its job, then we begin the OUTSIDE protocol: improvising from other photos (not ignoring our existing data), straightening things that are not straight (the mantle) if we have to use other photos."

| | OUTSIDE | This run | Same? |
|---|---|---|---|
| Who finds the faults | He picked the objects by eye | The program finds objects by itself | **VARIES**, by his order of January 2: "Instead of picking out individual objects, we need you to create a system..." |
| How many at once | One object at a time, his PASS or FAIL on each | All objects together | **VARIES** for finding only. Fixing still needs his PASS or FAIL |
| When | After RealityScan's tools are done (GF-16) | While the work chat is still on its board | **VARIES.** Only finding was done; nothing was built |
| Tool | Measured from photos in the session; no outlining program | MobileSAM, a new outside program | **VARIES**, by his "Yes." of 12:07 PM |
| Photos read | The photos as shot | Brightened copies | **VARIES.** For finding only; paint must come from the originals |
| Platform | Fixes built for Blender, by his word | The session; Blender not used | **NOT REACHED.** Applies when something is built |
| LiDAR | In the placing, and used to measure | In the placing. Not used to check the objects | **VARIES.** Owed: check object places against the LiDAR |
| Cameras and lens | RealityScan's own, from the same project as the model | RealityScan's own, from the same placing as the model | Same |
| Where the truth comes from | His photos, several at once, never a guess (GF-33) | 89 photos, 4 or more must agree | Same |
| RealityScan paints again, then his eye | Yes | Not reached | Not reached |

**GOLDEN FAIL checked:** GF-11, THE PICKER. The 89 photos feed the finder only. No list goes to RealityScan and no photo is taken out of any model.

## Files
In straighten_system_v1: m1_sam.py (outline), m2_run.py (89 photos), m3_agree.py (agreement; add the word control for the control), m4_sort.py (sort, number, score), m5_draw.py, m6_page.py (the page he looks at), by_eye.json. MobileSAM's weights and all pictures of the home are kept out of this public repo.
