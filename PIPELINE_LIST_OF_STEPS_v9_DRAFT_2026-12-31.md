# THE PIPELINE: LIST OF STEPS (v9 DRAFT, 2026-12-31)

**DRAFT. Not in force until the operator passes it.** v9 adds two tools by the operator's word ("Yes, add those."): the photo-consistency paint at step 6 and the rematch at step 4c. Written by the tally chat from v6, Master 124, the tally to row 37 and his rulings to the night of December 30. The day-by-day cross-check stays in v6.

**The goal, in his words:** "The goal is PHOTO REAL. Blender is a step in that direction, not the finish." "'Ready for Blender' is not a PASS. I give the PASS only on photo real."

## What changed since v6
1. **The lens.** RealityScan's own, a lens per photo, as on OUTSIDE. v6 said one shared lens; that room FAILED (GF-42). The lens-per-photo room FAILED too (GF-43), so the lens is closed as the main cause.
2. **Photos always lead the LiDAR.** Canon, December 30. Step 5 says what that means for the scans.
3. **The ladder.** No whole room before a corner has his PASS: corner, mantel wall, living room, both rooms.
4. **Place the whole walk.** A placing of ten separate stretches held two groups of photos pointing about 17 degrees apart. **Proposed; he has not ruled.**
5. **Two new checks after every placing:** the turn check, and RealityScan's misalignment detection.
6. **RealityScan paints again after Blender.** Its own step now (8b).

## THE NEW TOOLS: WHERE EACH ONE GOES
| Tool | Step | When it is used | Whose hand | What decides |
|---|---|---|---|---|
| **Turn check** (turn_check_v1.py) | 4b | **EVERY placing** | Work chat; reads only | A stretch over 6 degrees stops the work |
| **Misalignment detection** (RealityScan) | 4b | **EVERY placing,** once the first run shows it is useful | His, in the window | Cameras marked in the part being built |
| **Rematch** (Force component rematch) | 4c, first | **ONLY IF** a check at 4b fails near the object | Work chat, by a line, on his word | The same checks, run again |
| **Hand-placed points** (control points) | 4c, second | **ONLY IF** the rematch did not mend it | Work chat gives the spots; he clicks, or a file does | The same checks, run again |
| **Brightened copies** (image layers) | 5 | **TRIAL,** once, on the corner | Work chat makes copies on D:; the originals are never touched | His eye, against the same surface without them |
| **Hand masks** on mirror and window glass | 5 | **ONLY IF** false surfaces there spoil the picture | Work chat; every mask checked over its photo first (GF-24) | His eye |
| **Mesh quality paint** (-calculateQualityTexture) | 5b | **TRIAL** on B, then every surface if it helps | Work chat, by a line | Shows thin spots; it decides nothing |
| **Mosaicing** (one photo per area) | 6 and 8b | **TRIAL,** first, on B | He starts it | His eye: he keeps one paint, and 8b uses it |
| **Photo-consistency paint** (weighs whether the photos agree) | 6 and 8b | **TRIAL,** second, on B | He starts it | His eye, all three paints side by side |
| **Blender's manual and photo-camera view** | 8 | **EVERY** Blender step | Work chat | Parts placed from the photos (GF-33) |

**How a tool gets into the pipeline**
1. It runs once, on the corner, as the only change, on its own run card.
2. He sees it beside the same thing without it.
3. **He keeps it:** it gets a GP number and becomes part of its step. **He does not:** it gets a GF number and does not come back without his word.
4. A check that only reads needs no PASS to be used. It never gives one either.

**Held:** another lens model, AI masking, 16-bit photos, RealityScan 2.2, thinning or sorting photos (GF-11, GF-20).

## How to read the marks
- **PASSED:** your eye passed it, in your words.
- **CANON:** your standing rule.
- **MEASURED:** it worked by its figures. You have not ruled on it.
- **NOT YET:** not tried, or tried and not finished.
- **GP / GF:** the line in the Golden ledgers.

## Rules at every step
- Look the method up in GOLDEN FAIL first. If it has a GF number, it needs your word.
- One change per run. The forecast is written before the run.
- A number never counts as your PASS (GF-04).
- You judge in RealityScan's window, from where a person stands (GF-06, GF-18).
- A saved project is never saved over. Every run gets a new name.
- One chat drives Shadow at a time.
- **Before each step, name the tool or plug-in being used, or say why none.** The list is PLUGINS_AND_TOOLS_AUDIT_v1.
- **Processing first.** Your ruling, 12-29: "its never been the data that has been the problem: it has ALWAYS been the processing of the data." A poor result is first checked for a wrong setting or a step left out. The take is not blamed until every step has been run right once. Measured limits of a take are still written down.
- **No run without a RUN CARD** (in use since December 29: "No card, no run."): step number; GOLDEN FAIL looked up; the one change; the recipe written once; steps left out and by whose word; pass marks; time and what is lost if stopped; what happens next either way.

---

## 1. CAPTURE
**Do:** the golden capture method. Hand-held, on battery, dead still at the start, one stop, L2 off after.
**Record beside the take:** its length, the shutter used, how far the subject was.
**Mark:** MEASURED (GP-01). **Do not repeat:** the stand or a pan in place (GF-01); a live solve while recording (GF-03).
**STOP unless:** the camera ran the full length and all three streams are in the recording.

## 2. PULL AND LIDAR CHECK
**Do:** solve on the Jetson with the Rig Face closed. Copy the cloud, the path and every photo to Shadow. Then the LIDAR CHECK sheet.
**Mark:** CANON (LIDAR CHECK, 12-23); solve MEASURED (GP-03).
**Do not trust:** the solver's own word SUCCESS. It once said so holding 53 of 1,024 scans. Count them.
**STOP unless:** scans solved are close to scans recorded (XMAS: 2,664 of 2,686), and you have seen the sheet.

## 3. TRIM
**Do:** cut the take to the stretch that holds the subject, photos and LiDAR at the same frame. Thin by count only if memory needs it. Choose the operator's trail cut on the sheet.
**Mark:** CANON (GP-08, GP-06). OUTSIDE was cut to 76 of 150 seconds.
**Do not repeat:** the picker (GF-11); every photo at once (GF-19); keeping "blurry" frames out (GF-20).
**STOP unless:** you have chosen the cut and the trail radius.

## 4. PLACE (RealityScan)
**Do:** photos + L2 path + L2 cloud, all three, every time. The whole walk. RealityScan's own lens, one per photo. Align by a line that saves itself.
**Mark:** LiDAR always: CANON. RealityScan's own lens: PASSED on OUTSIDE (GP-19).
**Do not repeat:** our August lens (GF-34); one shared lens left Unknown (GF-41, GF-42); photos alone (GF-15); moving the path to the camera's place (GF-17); LiDAR with "Generate aerial poses" (12-18). Not a FAIL by his word, but measured: placing only separate stretches (row 37).

## 4b. THE PLACING CHECK
| Check | Look for | Best so far on XMAS |
|---|---|---|
| Photos in one piece with the scans | none missing in a bunch | 3,484 (12-24) |
| Photos from the L2 path, median | small, and none over 30 cm | 4.8 cm (12-29, shared lens; 497 photos left out) |
| Walls against the LiDAR | no wall far off | east 1 cm, but south 22 to 38 cm (12-29, lens per photo) |
| **Turn check** (turn_check_v1.py) | no stretch over 6 degrees | median 1.5, largest single photo 9.1 (12-24) |
| **Misalignment detection** (window, his hand) | cameras RealityScan marks | never run |

One piece and a small average error prove nothing (GF-04, and build C).
**STOP unless:** he has seen the check. A stretch over 6 degrees stops the work.

## 4c. MEND THE PLACING (only if 4b fails)
**First, the rematch:** place the whole walk again from the places already found, with Force component rematch on. No clicking. The one change. Saved under a new name. The setting's exact word for a command file is checked on Epic's page before the run card is written.
**Second, only if that did not mend it:** 4 to 6 hand-placed points on crisp corners seen by every pass: the red stocking's white band, both ends of the mantel shelf, the record player, the fire screen. Not the mirror, the stripes or the curtains. Align again, whole walk, under a new name.
**Mark:** both NOT YET on XMAS. **Do not touch** the L2 path or the scans (GF-17).
**STOP unless:** 4b, run again, is better than before.

## 5. SURFACE
**Do:** THE BOX STEP: 1.5 times for a whole room; for one object or corner, its own box, set in the same run (GF-23). High detail. For an object or corner, only near photos shape the surface (GP-15).
**The scans, by his canon of December 30:** "PHOTOS ALWAYS LEAD THE LIDAR." The LiDAR always goes in and gives every photo its place.
- **The XMAS corner and single objects:** scans OUT of the surface.
- **Walls, ceilings and whole rooms:** OPEN, "until I have seen one tested both ways". OUTSIDE, which passed, was built with no command switching its scans off.
**Mark:** box CANON, PASSED (GP-07). High detail MEASURED.
**On trial here:** brightened copies shape the surface, the originals paint it. Measured outside RealityScan: grey stocking 3.9 to 7.4 matches a pair, dark bag 0.0 to 0.6, so expect little for the bag. Prove on a copy that the placing stays when the copies are added.
**STOP unless:** the box and every switch are read back from the saved project.

## 5b. LOOK FOR THIN SPOTS
**Do:** the mesh quality paint, saved under its own name. **Mark:** NOT YET.

## 6. CLEAN, THEN PAINT
**Do:** RealityScan's five tools in one run (loose pieces, filler, holes, smooth, repair). Then unwrap from the settings file, with the texel fixed so two builds can be compared, and paint in 8-bit.
**On trial here, two runs, each the only change:** Mosaicing, then photo-consistency, in place of the present style (Visibility-based). Same surface, same unwrap, same photos. Then all three paints side by side: he keeps one.
**Mark:** tools MEASURED, 14 minutes on XMAS, **your verdict not given**. Paint settings MEASURED (GP-12).
**Do not repeat:** the bare unwrap that made Model 1 soft (43 % texture quality); a 16-bit paint of 17 sheets (GF-22); colour correction switched on (GF-37).
**STOP unless:** the painted area is sensible for the room. XMAS had about 1,000 square metres for a room of about 150.

## 7. YOUR EYE
**Do:** open it in RealityScan's window. On XMAS the yardstick is the red stocking. First raw render beside the last take's raw render.
**Each thing gets:** PASS, FAIL or NOT YET.

## 8. FIX
**In this order:**
1. RealityScan's own tools (your canon of 12-28).
2. **THE OUTSIDE PROTOCOL** (his word, December 31, 6:32 PM: "Once Reality has done its job, then we begin the OUTSIDE protocol: improvising from other photos (not ignoring our existing data), straightening things that are not straight..."), **built in Blender:** true edges, flat walls, thin parts, the halo cut away. CANON, GP-16. Write down the minutes each object takes.
3. What cannot be fixed goes on the Unreal List.

**Mark:** the fix loop PASSED on OUTSIDE over seven rounds (GP-10).
**Do not repeat:** hoping RealityScan will find thin dark legs (GF-24 to GF-30); a part placed by guess (GF-33); a rectangle patch (GF-32); our builds before RealityScan's tools (GF-16).
**STOP unless:** every object in the way of the big render has your PASS.

## 8b. REALITYSCAN PAINTS IT AGAIN
**Do:** bring the corrected model back in, unwrap, paint from the near photos in the style he kept at step 6. Then your eye: photo real or not.
**Mark:** MEASURED, about 100 to 160 seconds for the chair. The chair passed this way in one view (GP-18): the only PASS on XMAS.

---

## 9. WRITE OUT FOR UNREAL
**Do:** named pieces, ground at 0, true metres, the room's own left and right. The Unreal List goes in the same folder.
**Mark:** MEASURED: OUTSIDE 66 of 66 pieces, XMAS 7 of 7 (GP-20).
**Do not repeat:** flipping left and right ourselves (GF-35).
**STOP unless:** the pieces are checked against a photo of the real place, not only against our own file.

## 10. UNREAL: WALK AND LIGHT
**Do:** bring the pieces in, light by your cues, work the Unreal List, walk it.
**Mark:** OUTSIDE stands at night, parked by your word. Walking: NOT YET.

---

## WAITING FOR YOUR WORD
1. **A panorama at every step** (your rule of 12-12). It lapsed. Still in force?
2. **The photo-to-LiDAR matching step** you called "NOT optional" (12-07). It picks photos, which your canon of 12-15 forbids. Closed?
3. **The five cleaning tools.** You said they become automatic "IF these steps work". You have not ruled on them.
4. **The blur verdict.** v5 had it as a step. You put the blur test "on the back burner" (12-15), and on XMAS you overrode it. v6 leaves it out as a gate. Right?

5. **Place the whole walk, never separate stretches.** Make it a rule?

## NOT SETTLED, SO NOT WRITTEN AS FACT
- Whether B's placing passes the turn check. First job today.
- Whether the scans help or hurt on walls, ceilings and whole rooms.
- Why the same faults (blobs, haloes, doubles) stay when the lens changes.
- The camera's true place against the L2. August's figure passed by eye only.
- Whether fixing object by object in Blender can work for a whole room.

## WHERE THE WORK STANDS, December 31, 5:26 PM
- B is the base and is in motion, by the operator's word at 5:23 PM.
- **Updated 6:35 PM.** The day-to-day list is CORNER_ONE_GOAL_REALITYSCAN_TOOLS_v1_2026-12-31.md. In order: every RealityScan tool on its board (Mosaicing is the best so far; brightened copies running); then the OUTSIDE protocol (8); then RealityScan paints again (8b); then Unreal.
- The rematch (4c) runs whatever 4b says, by his rule: "We have to stay committed to using all of RS tools. No excuses."
