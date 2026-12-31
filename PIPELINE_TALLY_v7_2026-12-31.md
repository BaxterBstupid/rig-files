**Numbered copy v7 of the living page, taken December 31, 2026, 11:35 AM (page revision 144, ledger 2,600 lines). The living page wins: https://claude.ai/artifact/2GWHpXgqfQpewNkcjg4jyz**

# Pipeline tally

Dec 29, 2026 · @FASTERBYBAXTER

This page holds the wins and losses of the capture-to-Unreal pipeline, step by step, and the route that works so far, so the next object can follow it. It is the spine of the project: checked before any new problem is worked, and added to at each verdict. This is version 6 (v1 to v3 are files on Shadow in `C:\rig\rs\tally_chat\`).

It is a digest. The record behind it is the ledger on Shadow, `C:\rig\rs\LEDGER.jsonl` (2,600 lines at this version), and the Masters in the rig-files repo.

**Take:** XMAS 114923 (two rooms; 3,484 photos and 3,459 LiDAR scans placed). **Object:** the striped chair under the wreath window.

## A. What the words mean

A PASS or a FAIL is the operator’s alone, given in words. Everything else on this page is a measure or a sorting.

| Word | Meaning | Who gives it |
| --- | --- | --- |
| **PASS** | He said so in words about a picture or a model (“PASS”, “Its a pass”, “looks very good”). | The operator only |
| **FAIL** | He said so in words (“Fail”, “This is worse”, “not useable”). | The operator only |
| **Open** | He looked and spoke, but gave no pass or fail in words (“getting much better”, “closer”). Not counted as a PASS. | The operator’s words, unruled |
| **Gate pass / gate fail** | A tool’s own check or a measured mark. Never counted as his PASS: on 09-24 “every number passed, the picture failed”. | A measurement |
| **Win / Loss** | The tally’s sorting of a step for the route: kept, or struck with what it taught. Not a verdict. | The tally |
| **Finding** | A measured fact that changed the route. | A measurement |

## Check first: what has already failed

Before a new problem is worked, find it in this table. What stands in the second column has been tried and failed, and is not tried again unless something named has changed. A method is looked up by its name in the Golden ledgers below this table.

| The problem | Already failed | What worked, or stands | Rows |
| --- | --- | --- | --- |
| Soft or smeared paint | Keeping “blurry” frames out (SHARPMESH); our picker choosing photos; a 16384 request on a bare `-unwrap` | All photos by count; the near frames; `-unwrap <xml>`; GRASS PROTOCOL on OUTSIDE | 2a 1, 2, 5; B 23, 24 |
| A thin part missing (chair legs) | Masks made from a model that lacks the part; smoothing; noise filtering; the older depth-map engine | Model the part in Blender, placed from the photos; RealityScan paints it | 2b 13, 16, 19, 20; 2c 23, 24, 30 |
| A halo (penumbra) or a blob to the wall | The large-triangle filter; masks alone | A tight box that stops short of the wall, set in the same run; then delete in Blender | 2b 11, 14, 15, 17 |
| A surface missing (door, floor) | RealityScan’s own box; a box floor at the frame’s zero | THE BOX STEP; measure the floor’s true height first | B 25; 2b 18 |
| Geometry drawn twice | The lasso edit in RealityScan (“a total failure”); keeping the smaller copy | Cut the take to the stretch that holds the subject | B 26, 27 |
| Photos and LiDAR will not join, or sit apart | Three placings with the lever arm; photos set to unknown pose | OUTSIDE’s exact route: the L2 path as each photo’s place, the cloud “From camera pose priors” | B 28, 33 |
| A crash or a stall | A 16-bit paint of 17 sheets (23 GB); every photo of a take at once; saving on C: | 8-bit paint; every second or third photo by count; outputs on D: | 2a 6, 7; B 34 |
| Showing him a result | A texture sheet; grey previews; a first pass called “the render”; a view from straight above | RealityScan’s window from where a person stands; a render from the object’s own camera beside the photo | B 12, 22, 33; 2a 4 |
| Placing a modelled part | By my guess of the object’s axis (the pale leg) | From the photos: two sectors of cameras | 2c 30 |
| A hole the cut uncovers | A rectangle patch (seen in the drapes) | Fill from the room mesh’s own torn edge (not yet tried) | 2c 28 |
| My own builds in place of RealityScan’s tools | Measured mantel pieces, flattened planes, wall skins: four fails on 12-24, two on 12-25 | RealityScan’s tools first, then a build | B 32, 33 |
| Trusting the numbers | “every number passed, the picture failed”; good error figures beside a doubled wall | His eye | B 6, 26 |
| The LiDAR left out | CHRISTMAS ROOM ran a week on photos alone | Canon: always the LiDAR | B 31 |
| The capture itself | The stand; a pan in place; a live solve while recording; a tethered rig | Golden Capture: hand-held, a real walk; record raw, solve offline; on battery | B 1, 6, 7; the reasons below |
| Run mechanics | A box set in an earlier run; `-exportMasks <folder>`; a run name used twice; a wrong argument leaves RealityScan running unseen | Box in the same run; new name per run; the starter ends RealityScan on an early failure | 2b 10, 11 |

## The Golden ledgers: every success and every failure, by name

Every thing the project has tried has one numbered line here: GP for a success, GF for a failure. Before anything goes into the pipeline, or back into it, it is looked up here by its name.

- **A GF number means it was tried and it failed.** It goes back in only on his word. The new try then gets its own new line, which names the old number and says what is different.
- **No line is erased or reworded.** A later result is a new line. The numbers never change.
- **Each line says who ruled.** “His word” is a PASS or a FAIL in his own words. “The record’s word” is as the Master states it. “Measured” is the run’s own result, with no verdict asked.
- **The last column cross-references.** A GF line names the GP line that stands in its place; a GP line names the GF lines it replaced.

### GOLDEN PASS

Twenty-one lines: eighteen successes and three corrections entered from the tally chat’s check (GP-19 to GP-21). Ten rest on his own words or his canon, two on the record’s word, and six are measured wins that the route now rests on.

| ID | What passed | Date | What it was | Who ruled | Rows | Replaced, or see |
| --- | --- | --- | --- | --- | --- | --- |
| GP-01 | **GOLDEN CAPTURE**: take 180551, hand-held, dead still, then a real walk | 09-04 | Poses spanned 2.65 m; clean geometry. The recipe was written 09-08. | The record’s win; no verdict in his words found | B 2; B0 | GF-01, GF-02, GF-07 |
| GP-02 | **PANORAMA 114136**: a 309° pan with movement | 09-24 | The first 360 panorama to pass the eye | The record’s word: PASS | B 5 | GF-01 |
| GP-03 | **RECORD RAW, SOLVE OFFLINE** on the station | 09-26 on | XMAS: 99.1 % of scans solved | Measured | B 7 | GF-03, GF-13 |
| GP-04 | **PIPELINE #1, step 10** | 12-08 | Steps 1 to 10 of the first formal project | His word: “PASS” | B 18 | GF-12 |
| GP-05 | **THE L2 TILE** on the rig’s face | 12-10 | The room so far, seen from outside | His word: “Now the LIDAR tile tile is up and looks great.” | B 19 | GF-08 |
| GP-06 | **ALL PHOTOS TO REALITYSCAN**, thinned only by count | 12-15 | Every second or third photo; nothing of ours chooses a photo | His canon; carried by OUTSIDE (GP-09) | B 24 | GF-11, GF-19, GF-20 |
| GP-07 | **THE BOX STEP** | 12-17 | RealityScan’s own box made larger before every surface. It filled the white door’s place; measured with a control. | His canon; passed his eye | B 25 | None |
| GP-08 | **CUT THE TAKE** to the stretch that holds the subject | 12-19 | OUTSIDE cut at 75.95 s | His canon | B 27 | GF-14, GF-38 |
| GP-09 | **OUTSIDE GOOD RENDER**: the L2 path as each photo’s place, the cloud “From camera pose priors”, our fixed lens, THE BOX STEP, repainted in RealityScan’s window | 12-20 | 2,326 of 2,326 placed in one piece; mean error 0.54 px | His word: “It looks very good.” | B 28; The ideal | GF-05, GF-09, GF-12, GF-13, GF-15, GF-17, GF-34; corrected by GP-19 |
| GP-10 | **THE FIX LOOP and GRASS PROTOCOL** on OUTSIDE | 12-21, 12-22 | Seven rounds; smeared share 15.5 to 5.7 % | His words: “Now looks good.” “Its a pass, the windows are good.” “PASS.” “Pass.” | B 29, 30 | GF-16; see GP-19 |
| GP-11 | **REALITYSCAN’S OWN ERROR REPORT** per camera (X0b) | 12-27 | Placing healthy: median 0.67 px a photo | Measured; no verdict asked | 2a 3 | GF-04 |
| GP-12 | **UNWRAP FROM A SETTINGS FILE, 8-BIT PAINT** (X1b) | 12-27, 12-28 | Exit 0 after 111.6 min; 13 sheets of 8192 | Measured; not yet seen by him | 2a 5, 7 | GF-22 |
| GP-13 | **THE COMMAND FILE** through the starter (v19) | 12-28 | Runs of any length; each line logged | Measured | 2b 8 | GF-10 |
| GP-14 | **A ROOM-ALIGNED BOX**, set in the same run, the floor measured first | 12-28 | Third angle = minus the room’s yaw; the floor at the chair lies at about 6 cm below the frame’s zero | Measured | 2b 9, 11, 18 | GF-21, GF-23 |
| GP-15 | **NEAR FRAMES FOR THE MESHING**: 513 photos within 3.2 m | 12-28 | Pilaster whole; back and seat clean | His word: “The blob connecting to the wall is gone.” | 2b 17 | GF-20, GF-21, GF-28; corrected by GP-21 |
| GP-16 | **THE BLENDER STEP**: RealityScan, then Blender, then RealityScan paints, then Unreal | 12-28 | Legs modelled; the model taken back in place in 100 s and painted by RealityScan | His canon: “We should always go to Blender after RS and before Unreal Engine.” | 2c 22 to 24, 27 | GF-16, GF-21, GF-24 to GF-30 |
| GP-17 | **A FOOTPRINT CUT** of the room (ROOM\_CUT 2) | 12-28 | Curtain and pilaster stay; the hole behind the chair shows | Measured | 2c 26 | GF-31 |
| GP-18 | **THE CHAIR, take 12, from photo #2347** | 12-29 | Chair, wall patch and floor patch, painted by RealityScan | His word: “the third picture (upper right) is a PASS.” | 2c 28 | GF-32 |
| GP-19 | CORRECTION of GP-09 and GP-10: OUTSIDE’s passed fix rounds stand on REALITYSCAN’S OWN LENS, not our August lens | 12-21 | Base direct\_125424\_to76s\_lidar\_box15: LiDAR and photos, RealityScan’s own lens, THE BOX STEP. House against the LiDAR: 11.4 cm off with RealityScan’s lens, 27.6 cm with ours. The window repaint of GP-09 was withdrawn: 99.99 % of its pixels matched the run’s own paint. | His ruling: “Yes.” to going on from RealityScan’s own lens | Master 112; notes 7-A, 7-D | GP-09, GP-10, GF-34 |
| GP-20 | THE ROOM INTO UNREAL WITH ITS OWN y: one flip, made by Blender’s FBX | 12-25 | 7 of 7 pieces within 1 cm | Measured | Ledger 2268; note 7-3 | GF-35 |
| GP-21 | CORRECTION of GP-15: the near frames are a measured win; the take itself FAILED | 12-28 | His full words on take 7: “The blob connecting to the wall is gone. The leg is still missing. Fail.” | Measured win. His verdict on the take: FAIL (GF-28). | 2b 17; note 7-6 | GP-15, GF-28 |

### GOLDEN FAIL

Forty-three failures on record; GF-34 to GF-38 were entered from the tally chat’s check. THE PICKER is GF-11. A thing with a number here is not put back into the pipeline unless he rules so.

| ID | What was tried | Date | What happened | Who ruled | What stands instead | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| GF-01 | **THE STAND; A PAN IN PLACE** | Aug; 09-24 | Poses spanned centimetres. Take 141733: the window drawn three times. | The record’s word: “every number passed, the picture failed” | GP-01, GP-02 | B 1, 6 |
| GF-02 | **TAKE 130955**: three rooms, 3.6 min, raw camera | 09-23 to 11-29 | A 127 s hole in the odometry: “walked three rooms, mapped one”. Closed as a sample. | The record’s word: “EXHAUSTED ... Do not process it further” | GP-01 | B 4, 13 |
| GF-03 | **A LIVE SOLVE** while recording | 09-26 | The Jetson froze | Measured | GP-03 | B 7 |
| GF-04 | **A PASSING NUMBER taken as a pass** | 09-24; 12-18 | Numbers passed while the picture failed; good error figures beside a doubled wall | The record’s word; his eye | His eye rules. GP-11 is a measure, not a pass. | B 6, 26 |
| GF-05 | **THE MERGE of 130955**: the first merged mesh | 10-09 | Walls like sandpaper; the texture a grey-brown smear | His word: “Its so bad I can’t find the mantle” | GP-09 | B 10, 11 |
| GF-06 | **A TEXTURE SHEET shown as the result** | 11-27 | The model was judged on a sheet of its paint | His word: “not usable... not a win” | RealityScan’s window, from where a person stands | B 12 |
| GF-07 | **BUILDING ON A CAPTURE that had not passed its gate** | Oct, Nov; found 12-01 | Two months of work on a take that never passed the clean-capture gate | Measured from the record | GP-01 first | B 14 |
| GF-08 | **THE L2 TILE, first version** | 12-06 | A star instead of the room | Failed his eye, as the record states it | GP-05 | B 15 |
| GF-09 | **REALITYSCAN WITHOUT the photo-matching step** (sample 125927, twice) | 12-06 | Soft colour, reported to him as a limit | His word: “a fiasco” | GP-09 | B 16 |
| GF-10 | **A FIRST PASS shown as “the render”** | 12-11 | A hand-run first pass, never meant for the eye | His word: “very bad. We had clearer results earlier.” | GP-13 | B 22 |
| GF-11 | **THE PICKER**: our own tool choosing which photos go to RealityScan | 12-12; ruled 12-15 | It kept 62 of 7,045 photos, 45 of them pointing the same way. The walk round the room was left out; whole walls were missing. He found it on the panorama sheets. | His canon: “ALL PHOTOS GO TO REALITY SCAN AND THE PICKER IS OFFLINE FOR THE FUTURE” | GP-06 | B 23, 24 |
| GF-12 | **THE PHOTO-TIMING STEP** of Pipeline #1 (step 11) | 12-08 | Stopped: the timing was not consistent | Gate fail, measured | GP-04, GP-09 | B 18 |
| GF-13 | **OUR DRIVERS AND OUR SOLVER** standing ahead of RealityScan | December | The clocks and the solver were not trusted | His word: “our drivers, our picker and our solver have been total disasters.” | GP-03, GP-09: the offline solve’s path, used on OUTSIDE. See GF-36 | Reasons 2 |
| GF-14 | **DOUBLED GEOMETRY: the lasso edit; keeping the smaller copy** | 12-18 | OUTSIDE’s addition drawn twice at two scales | His word: “That was a total failure” (the lasso) | GP-08 | B 26 |
| GF-15 | **CHRISTMAS ROOM 115306**: a tethered take; a week on photos alone; then with the LiDAR | 12-10 to 12-23 | The room was taken again as XMAS | His words: “This render is worse than the last one without the LIDAR.” “We wasted a lot of time here.” | Canon: always the LiDAR. GP-09’s route. | B 21, 31 |
| GF-16 | **MY BUILDS in place of RealityScan’s tools**: measured mantel pieces, flattened planes, wall skins | 12-24 | Four builds on XMAS | His word: “Right now the fixes are FAILS.” | Canon: RealityScan’s tools first, then a build. GP-10, GP-16. | B 32 |
| GF-17 | **THE LEVER-ARM PLACINGS** (three) | 12-25 | All three failed the pass mark. RealityScan still sets the cameras 7 to 8 cm behind the lens centre. | Measured | GP-09 | B 33 |
| GF-18 | **GREY PREVIEWS** of walls | 12-25 | Round 2 walls shown as grey pictures | His words: “they are both FAIL.” “I need to see it RS, sheets tell me very little.” | RealityScan’s window | B 33 |
| GF-19 | **EVERY PHOTO OF A TAKE AT ONCE** | December | Shadow ran out of memory | Measured | GP-06 | Reasons 11 |
| GF-20 | **SHARPMESH**: the frames the gate marked BLURRY kept out of the meshing | 12-27 | Model 2, 4.2 M triangles | His words: “This is worse... a failure, pure and simple... not useable.” On 12-28 he ruled the focus argument “bogus”. | GP-06, GP-15 | 2a 1, 2 |
| GF-21 | **THE WHOLE-ROOM MODEL AS THE CHAIR** (Model 1 from its own cameras) | 12-27 | Back and seat, no legs, a blob to the wall | His word: “The second image is a FAIL.” | GP-14, GP-15, GP-16 | 2a 4 |
| GF-22 | **A 16-BIT PAINT** of 17 sheets (X1) | 12-27 | Crash, exit code 3, out of memory at 23.0 GB | Measured | GP-12 | 2a 6 |
| GF-23 | **RUN MECHANICS**: a box set in an earlier run; -exportMasks to a folder; a run name used twice | 12-28 | The saved project does not keep the box; the export wants a settings file; the starter refuses the name | Measured | GP-14 | 2b 10, 11 |
| GF-24 | **MASKS FROM A MODEL that lacks the part** (chair take 4) | 12-28 | The legs’ pixels were masked out | His word: “Fail. The legs are missing.” | GP-16 | 2b 12, 13 |
| GF-25 | **CHAIR TAKE 5**: masks off, a tighter box | 12-28 | Leg fragments only | His word: “Closer, but still a FAIL. Keep trying.” | GP-16 | 2b 14 |
| GF-26 | **THE LARGE-TRIANGLE FILTER** on the halo | 12-28 | Little change | Measured | GP-16 | 2b 15 |
| GF-27 | **MESHING SMOOTHING** lowered | 12-28 | No visible change | Measured; not shown to him | GP-16 | 2b 16 |
| GF-28 | **CHAIR TAKE 7**: the near frames | 12-28 | The blob went (GP-15); the legs did not come | His word: “The leg is still missing. Fail.” | GP-15, GP-16 | 2b 17 |
| GF-29 | **NOISE FILTERING** lowered | 12-28 | 276 of 921,600 pixels differ from the control | Measured; not shown to him | GP-16 | 2b 19 |
| GF-30 | **THE OLDER DEPTH-MAP ENGINE** | 12-28 | Edges only; the legs still a dark skirt | Measured | GP-16 | 2b 20 |
| GF-31 | **A CUT BOX LARGER THAN THE OBJECT** (ROOM\_CUT 1) | 12-28 | The cut took the curtain and the pilaster | Measured | GP-17 | 2c 25 |
| GF-32 | **A RECTANGLE PATCH** for the wall and floor | 12-29 | Short on the mantel side; a flat panel over the drapes; a ghost of the chair’s back | His word: “The others are FAILS... I can still see the patch in the drapes and the square where the patch was made.” | A fill from the room mesh’s own torn edge (not yet tried). GP-18 is the one view that passed. | 2c 28 |
| GF-33 | **A MODELLED PART PLACED BY MY GUESS** of the object’s axis | 12-29 | The chair was read as 12° off the room’s axis; it is about 60°. One leg stood on bright rug and was painted pale. | Measured. His word, unruled: “the leg on the front right needs to match the color on the front left.” | Place from the photos, two sectors of cameras (not yet rebuilt) | 2c 29, 30 |
| GF-34 | OUR AUGUST LENS FIXED IN REALITYSCAN, on OUTSIDE | 12-20; set aside 12-21 | The photos put the upstairs wall about 0.6 m nearer the yard than the LiDAR; the house 27.6 cm and 1.89 degrees off. CHRISTMAS ROOM with the LiDAR and XMAS were both placed with this lens. Whether it matters indoors is not known: the 12-25 test changed the focal length only, and the walls stayed put. | His ruling: “Yes.” to RealityScan’s own lens, which set ours aside | GP-19 | Master 112, 121; note 7-A |
| GF-35 | THE ROOM MIRRORED IN UNREAL: our step flipped y, and Blender’s FBX flipped it again | 12-25 | 0 of 7 pieces in place | Measured | GP-20 | Ledger 2264; note 7-3 |
| GF-36 | THE CLOCK MAP: the new L2 driver | 12-12 | Two real pairs of takes, two refusals by its own check: “THE CLOCK MAP DOES NOT WORK ON THIS TAKE. THE RIG STAYS ON THE OLD DRIVER.” | Measured | The old driver. See GF-13. | Ledger 609, 622; note 7-4 |
| GF-37 | REALITYSCAN’S “CORRECTING IMAGE COLORS” | 12-10 | Failed twice, the second time on an unchanged re-run: invalid or corrupted input data | Measured | Colour correction left off | Ledger 401, 403; note 7-5 |
| GF-38 | THE UNWRAP ON OUTSIDE’S FIRST PLACING (the uncut take) | 12-17 | Exit code 3 four times, with no word of its own; the control showed the box’s size was not the cause | Measured | GP-08: on the cut take the unwrap passes | Ledger 1103, 1113, 1119, 1127; note 7-5 |
| GF-39 | REALITYSCAN’S OWN LENS AS A LENS PER PHOTO (groupless, as on OUTSIDE), indoors on XMAS | 12-29 | One piece, but 75 photos left out against 5. The focal length wandered from photo to photo (834 to 888 px, extremes 307 and 1,131). 411 cameras more than 30 cm off the L2 path; 103 on one point while the path moved. The east wall came to 1 cm from the LiDAR’s (from 9); the south wall went to about 32 cm inside (from 4). The error figure fell all the same (0.805 px from 0.824). | Measured; his word not yet given | The 12-24 placing stays the base until he rules. Not yet tried: RealityScan’s own lens as ONE lens for all photos. See GP-19, GF-04, GF-34. | 2c 31 |
| GF-40 | THE WORK CHAT’S LENS FAILURE: XMAS placed and rendered with the wrong lens | 12-23 to 12-29; ruled 12-29 | His ruling of 12-21 set our August lens aside for RealityScan’s own. The step list v5 of 12-23 put the August lens back. CHRISTMAS ROOM with the LiDAR and XMAS were placed with it, and every XMAS render since stands on that placing. | His word: “work chat failed to use OUTSIDE lens, failed to use same lens on XMAS and failed to re render entire room with shared-lens.” | The shared-lens placing, then the entire room rendered from it (row 32; his “GO”). See GP-19, GF-34, GF-39. | 2c 31, 32; note 7-A |
| GF-41 | REALITYSCAN’S OWN LENS AS ONE SHARED LENS, with the LiDAR, on the whole XMAS take | 12-29 | The placing came apart: 57 pieces; 2,992 photos with the scans, 497 photos outside (12-24: 5). RealityScan did not hold one lens: 14 values, one per stretch of the take. The cameras that were placed sit well: 4.8 cm from the L2 path, none over 30 cm, east wall 7 cm inside, south 4 to 8 cm. | Measured; three marks of seven missed. His word waits for the render (2c 33). | The 12-24 placing stays the base until he rules. Not yet tried: the take cut to its subject before placing (GP-08; note 7-R). See GF-39, GF-40. | 2c 32 |
| GF-42 | THE WHOLE XMAS ROOM RENDERED FROM THE SHARED-LENS PLACING (GF-41’s Component 0: 2,992 photos + 3,459 scans; Model 1’s recipe) | 12-29 | Rendered whole, exit 0, 102.6 min; six paint pictures, Texture quality 100 % (Model 1: three, 43 %). Seen by him in RealityScan’s window in Color/Texture. In his view: the tree a mass of blobs; the striped chair a curled shell with a flap, no legs; a shapeless dark mass between tree and hearth; the sofa smeared; the mantel shelf and stockings drawn. | His word: “Look. Its a FAIL.” | Neither placing with RealityScan’s own lens has given a passing XMAS room (GF-39 measured, GF-41, GF-42), nor has our August lens (Model 1). A higher Texture quality figure did not make it pass. The one step of OUTSIDE’s route never done on XMAS: the take cut to the stretch that holds the subject before placing (GP-08; canon 12-19; note 7-R). Not yet tried. | 2c 33; GF-39, GF-40, GF-41 |
| GF-43 | THE WHOLE XMAS ROOM RENDERED FROM THE LENS-PER-PHOTO PLACING (OUTSIDE’s lens configuration; GF-39’s placing, 3,414 photos + 3,459 scans; Model 1’s recipe) | 12-29 | Rendered whole, exit 0, 110.8 min, six paint pictures. On the same-camera ruler beside GF-42: the doubling moved (south-wall painting once here, twice there; red lamp twice here, once there); tree, striped chair, dark chest, mirror off in both. | His words: “I am not seeing significant progress, even in the rendered chair.” (7:40 PM) and “This is a FAIL.” (7:46 PM, in the tally chat). His reasons, 12-30: “The last sample from last night was a FAIL: distortion, wobbles, double images, blurs, generally not close to a photo real image or OUTSIDE.” | The lens is closed as the main cause: August lens, shared lens and lens per photo have all failed on XMAS. This line answers GF-39’s “never rendered”. Leading suspect, no test behind it yet: the LiDAR shapes the surface while loaded as “Noise free” and its walls are about 7.6 to 7.9 cm thick (measured twice, two methods). Never done on XMAS: one box, the same photos, with and without the LiDAR shaping it. | 2c 35; GF-39, GF-40, GF-41, GF-42; notes XX to ZZ |

## The ideal: OUTSIDE, from capture to sample to render

OUTSIDE (take 125424) is the one take that went the whole way: photo real by his eye, and relit as night in Unreal. Every new take is measured against it. Its figures are from Masters 111, 112, 114 and 115.

**Capture**

1. A building front outdoors in daylight, taken 12-14. The rig hand-held and free, walked along the front at about 0.7 m/s.
2. 150 s; 4,643 photos; 1,808 LiDAR scans. The subject 5 to 30 m away: large flat walls, the L2’s working range.
3. The blur gate’s count: SHARP 23 %, moving 52 %, BLURRY 25 %. The gate said “go again”; the take placed all the same.

**Sample**

4. Cut to its good part at his frame, 75.95 s, after the loop he walked drew the addition twice (canon of 12-19). The LiDAR cut to the same frame.
5. Every second photo of the cut, by count: 1,163 photos. Nothing of ours chose a photo.
6. The L2’s path as each photo’s place (`trajectory_<take>.csv`). Path and cloud levelled together (3.522°). The operator’s trail removed from the cloud, 0.8 m about the path.
7. Into RealityScan: the photos, the path as a Trajectory, the cloud as Mobile LiDAR, Exact, “From camera pose priors”. Align by a line that saves itself.
8. Result of the placing: 2,326 of 2,326 in one piece (photos and scans together); mean error 0.54 px, median 0.35.

**Render**

9. THE BOX STEP (RealityScan’s box × 1.5), then surface and paint by the starter. Surface 0.97 M triangles.
10. Painted again in RealityScan’s window. His eye, 12-20: “It looks very good.” Saved by his hand as OUTSIDE GOOD RENDER. That render used our August lens. On 12-21 he ruled “Yes.” to RealityScan’s own lens, and the window repaint was withdrawn as not needed (GP-19).
11. The fix loop, seven rounds (12-21, 12-22), on the base with RealityScan’s own lens: he picks or the pass finds what is not photo real; it is fixed; RealityScan paints it. Round 1: “Now looks good.” Rounds 3, 4, 5, 7: four passes. Smeared share 15.5 → 5.7 %. GRASS PROTOCOL came from round 2.
12. The model now: `direct_125424_to76s_lidar_fix7`, 462,800 triangles, paint 16384.
13. Into Unreal and relit as night (12-22). His ruling on the day’s shadows in the paint: “the shadows are fine”. The night look is parked, not finished.

**Where OUTSIDE does not reach.** Its subject is big, flat and far, in daylight. His ruling of 12-28 stands over it: “We can’t tell a client that ‘we only do straight lines.’” The chair is the test of the same route on a small curved thing indoors.

## The rig and its current configuration

The rig is a hand-held frame carrying one LiDAR, one camera and its own computer, running on battery. The figures are as of the last take, XMAS 114923 (12-24), from Masters 116 to 119 and his rulings.

| Part | What it is | Current setting or figure |
| --- | --- | --- |
| LiDAR | Unitree L2 | 12 scans a second; its motion sensor about 251 readings a second. Mounted facing forward, on its side: face up put the beams on the ceiling. |
| Camera | Arducam B0578, global shutter | 1920 × 1200, about 31 photos a second, 2.8 mm lens, about 98° across. Exposure automatic (15.7 ms on XMAS). White balance removed; a Kelvin slider instead. |
| Lens calibration | August, “we spent a month calibrating” | `calib_intrinsics_20260813.yaml`. Given to RealityScan as a fixed lens through a small XMP file beside each photo. On OUTSIDE it was set aside on 12-21 for RealityScan’s own lens (GP-19, GF-34); CHRISTMAS ROOM with the LiDAR and XMAS were placed with ours. |
| Camera to LiDAR | Fixed: “LIDAR and camera will never change position on the rig.” | `extrinsic_20260816.yaml`: the lens sits 16.9 cm from the L2’s centre (0.0183, −0.0536, −0.1596 m). |
| Computer | Jetson Orin Nano, on the rig | On battery at 15 V since 12-10; no tether. |
| Screen | Waveshare touch screen | Rig Face v0.1.10: the L2 tile follows the rig; green = scanned, red = needs more time. |
| Recording | `capture_raw_v1_2.sh` | Records raw; a Point-LIO monitor runs beside it for the tile. A dead-still start, then walk. |
| Solve | `resolve_pointlio_v3_1.sh stock 0.5` | Offline, at half speed. XMAS: 99.1 % of scans, 5,086,034 points. |
| Station | Shadow, a cloud Windows PC | RealityScan 2.1.1, Blender 5.3.1, Unreal 5.8.2. 29.3 GB of memory. C: fills to zero during runs; outputs go to D:. |

**Known about the rig, and still true**

- The operator stands in the L2’s view behind the rig. Outdoors the trail was cut from the cloud (0.8 m); indoors that band holds furniture too.
- RealityScan places the cameras 7 to 8 cm behind the calibrated lens centre whatever places it is given (measured 12-25). Three tries to correct it failed.
- The L2 gives a few coarse points on small things at 1 to 2 m. On the chair it gave a blob and no legs.
- A turn in place blurs: on XMAS the gate counted 13 % SHARP; the first 30 s were 67 % sharp, later stretches 1 to 9 %.
- He does not accept the gate’s BLURRY mark as blur, and nothing of ours may throw photos away.

## Why progress stalled everywhere except OUTSIDE

OUTSIDE’s capture suited both sensors and its route was followed step for step; the indoor takes differ from it at the capture, and for months our own tools and my own builds stood between the data and RealityScan. Each reason below says how sure it is.

**The problems of turning the data into images**

| # | Reason | How sure | Where |
| --- | --- | --- | --- |
| 1 | **The capture decides more than the processing.** OUTSIDE was a free walk past big flat walls at 5 to 30 m in daylight. The indoor takes turned in place among small round things at 0.5 to 4 m under lamps. | Measured figures; the cause is inference | Master 115; B0 |
| 2 | **Our own tools before RealityScan did damage.** The picker kept 62 of 7,045 photos. The clocks and the solver were not trusted. | His word: “our drivers, our picker and our solver have been total disasters.” | B 23, 24 |
| 3 | **The clean capture was never passed first.** October and November were built on a take that had not passed its own gate. | Measured from the record | B 14 |
| 4 | **The LiDAR was left out.** CHRISTMAS ROOM ran a week as photos alone. | His word: “We wasted a lot of time here.” | B 31 |
| 5 | **The research came after the building.** RealityScan’s own tools were not read through first; its masks were never tried until 12-28. | His word: “If you had done the proper research we would be far ahead of today.” | B 24; 2b |
| 6 | **My builds in place of RealityScan’s tools failed.** Four builds on 12-24 and two previews on 12-25 failed on XMAS. | His verdicts | B 32, 33 |
| 7 | **Steps of the pipeline were skipped.** The operator left in the cloud; each photo not checked on the model; no side by side with the last good one. | His word: “So we did skip some important points.” | B 31 |
| 8 | **Results were judged on the wrong thing.** Numbers that passed while the picture failed; sheets and grey previews in place of RealityScan’s window. | His word: “I need to see it RS, sheets tell me very little.” | B 6, 12, 33 |
| 9 | **The indoor subject is harder.** Few right angles, glass, mirrors, lamps, thin dark parts. RealityScan’s depth maps did not give the chair’s legs by any setting. | Measured on takes 4 to 9 | 2b 21 |
| 10 | **The operator is in the cloud indoors.** On CHRISTMAS ROOM 27 % of the surface lay within 0.8 m of the path. | Measured; the effect is inference | Master 115 |
| 11 | **The station’s limits.** Every photo at once ran Shadow out of memory; sessions were cut off; C: fills to zero. | Measured | B 34; 2a 6 |
| 12 | **OUTSIDE was fixed seven times; the others were judged raw.** Its first render was not “very good”; its seventh was. | Measured from the record | Master 115 |

**What OUTSIDE had that the indoor takes did not** (the short form): a real walk, a far flat subject, daylight, the take cut to its subject, the operator cut from the cloud, the LiDAR setting every photo’s place, and seven rounds of fixes judged in RealityScan’s window.

## B. The history: passes and fails back to the first writing

The order of the pipeline was first written on 09-22 (the Rig Run Sheet), and the route through RealityScan to Unreal was chosen on 10-05. The history starts at Golden Capture (09-04) and its rows run to 12-26; section 2 carries on from 12-27.

**Source and its limit.** The rows are drawn from Master Reference 20.13.121, which carries every layer back to Master 80 (10-08) and a dated review of Masters 68 to 86. Masters 68 to 79 themselves were not read again. His verdicts were found by searching the Master for his quoted words; a verdict the search missed is not here yet.

### B0. Golden Capture, and the takes since beside it

Golden Capture is take 180551 of 09-04, the first capture with real movement through space; its recipe was written on 09-08 and its steps have not changed since. A new take is matched against the marks below.

**The marks of Golden Capture**

- The rig off the stand, held in the hand. A stand starves the odometry.
- Dead still at the start, then real movement through space, not a turn in place. Slow: about 0.7 m/s.
- All four sensors seen live at the wire before recording: LiDAR about 12 a second, motion sensor about 251, camera about 27.
- One stop. Afterwards: the camera spans the whole recording; the cloud file is whole.
- The L2 is powered down between runs. Heavy processing runs on the station, never on the Jetson.
- The picture is the gate: the data counts for nothing until an image passes his eye.

**The takes, side by side**

|  | Golden 180551 | 130955 | Pipeline #1 | CHRISTMAS ROOM 115306 | OUTSIDE 125424 | XMAS 114923 |
| --- | --- | --- | --- | --- | --- | --- |
| Date | 09-04 | 09-23 | 12-08 | 12-10 | 12-14 | 12-24 |
| Place | A room | Three rooms | A room | Living room, lamps on | Building front, daylight | Two rooms, lamps on |
| How the rig moved | Still, tip down, tip up, a 1 m walk | About 3.6 min walk | Hand-held | Tethered: the walk inside about 3 × 2 m | Free walk along the front | Hand-held on battery, through two rooms |
| Length | 81 s | About 216 s | 138.64 s | 227 s | 150 s (cut at 75.95 s) | 223.79 s |
| Photos | Camera died at 14 s | Raw, 40 GiB | 4,011 | 7,045 | 4,643 | 6,978 |
| LiDAR scans | Not in this record | Not in this record | 1,662 | 2,718 | 1,808 | 2,686 |
| Solve | Poses spanned 2.65 m; clean geometry | A 127 s hole in the odometry | 1,645 of 1,662 scans | Not in this record | Path fitted to the take’s clock | 2,664 of 2,686 scans (99.1 %) |
| Gate: SHARP / BLURRY | No gate then | No gate then | Not in this record | 17 % / 76 % | 23 % / 25 % | 13 % / 80 % |
| Distance to the subject | Not in this record | Not in this record | Not in this record | 0.5 to 4 m | 5 to 30 m | Not in this record (the chair’s nearest photo is at 1.8 m) |
| How it ended | The recipe | “EXHAUSTED” | Stopped at step 11, photo timing | Taken again as XMAS | **PASS**: “It looks very good.” | The chair: one PASS so far |
| Shutter (entered from tally note 7-J; a measured difference, not advice) | Not in this record | Not in this record | Not in this record | Automatic, read at 15.7 ms | Set by hand to 1.0 ms. At a turn of 23 degrees a second: 0.34 pixel of smear, against 5.3 pixels at 15.7 ms. Master 115’s “1/30 s” is wrong. | Automatic, 15.7 ms |

The row that separates OUTSIDE from every other take is the distance to the subject together with how the rig moved.

### B1. Capture and the first route (August to November)

| # | Date | Step | Result | His word, or the measure | Mark | Master |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Aug | Early captures on the stand or panning in place | Poses spanned centimetres; camera starved | Measured: a stand starves the odometry | Loss | 87 |
| 2 | 09-04 | 180551, hand-held, a 1 m walk | Poses spanned 2.65 m; clean geometry; camera died at 14 s | Became the Golden recipe (09-08) | Win | 87 |
| 3 | 09-22 | **The order first written:** the Rig Run Sheet: clean capture → pipeline → relightable asset → Unreal. Same day, the audit note: “LiDAR exists to set the dimensions of capture; the graphics are all photo.” | Review of 26 captures: 10 lost tracking in the first seconds | None | First writing | 87, 88 |
| 4 | 09-23 | 130955, raw camera, 3.6 min | 127 s hole in the odometry; “walked three rooms, mapped one” | Master 68: “EXHAUSTED … Do not process it further” | Loss | 87 |
| 5 | 09-24 | 114136, a 309° pan with movement | First 360 panorama to pass the eye | PASS, as the record states it | **PASS** | 87 |
| 6 | 09-24 | 141733, a pan on the stand | “every number passed, the picture failed (window drawn three times)” | Gate pass, picture fail | **FAIL** | 87 |
| 7 | 09-26 | 080826, live solve while recording | The Jetson froze | Record raw, solve offline | Loss | 87 |
| 8 | 09-30 | Bench | Blur traced to exposure time; the camera pad built | Measured | Finding | 87, 88 |
| 9 | 10-05 | **The route chosen** (`FORWARD_PLAN_2026-10-05`): RealityScan fuses, meshes and textures; Unreal is the stage | None | None | Route | 91 |
| 10 | 10-08 | THE MERGE: 130955’s photos and LiDAR in one RealityScan block | Merged | Measured, not seen | Gate pass | 80 |
| 11 | 10-09 | His eye on the first merged mesh | Walls like sandpaper; texture a grey-brown smear | “Its so bad I can’t find the mantle” | **FAIL** | 81 |
| 12 | 11-27 | Time offset solved; photos matched to the LiDAR; first walk-through | “The first model that is the room” (the record’s heading) | On the texture sheet shown to him: “not usable… not a win”. Rule: show views, never a texture sheet. | **FAIL** (the sheet) | 83, 84 |
| 13 | 11-29 | 130955 worked to its limit | Closed as a sample | None | Loss | 85 |
| 14 | 12-01 | Review of the record | The clean capture (Gate C) had never been passed; October and November were built on a capture that had not passed it | “we were repeating ourselves” (the Master’s heading) | Finding | 87 |

### B2. The formal pipeline (December)

| # | Date | Step | Result | His word, or the measure | Mark | Master |
| --- | --- | --- | --- | --- | --- | --- |
| 15 | 12-06 | The L2 tile on the rig’s face, live | A star instead of the room | Failed his eye | **FAIL** | 93 |
| 16 | 12-06 | Sample 125927 through RealityScan twice without the photo-matching step | Soft colour reported as a limit | His word: “a fiasco” | **FAIL** | 94 |
| 17 | 12-07 | 125927 through the whole bridge; views shown | Views of the room | “over all its getting much better, the pipeline seems to have held.” Not entered as a PASS. | Open | 96 |
| 18 | 12-08 | “Pipeline #1 · 2:18”: the first formal project | Steps 1 to 10 passed; step 11 (photo timing) stopped: not consistent | Step 10, his word: “PASS” | **PASS** (step 10); gate fail (step 11) | 98 |
| 19 | 12-10 | The L2 tile again | The room so far, from outside | “Now the LIDAR tile tile is up and looks great.” | **PASS** | 100 |
| 20 | 12-10 | His ruling on blur | A gate that stops blurry photos | “Undoubtedly there should be not blurs.” | Ruling | 100 |
| 21 | 12-10 | CHRISTMAS ROOM 115306 through the chain | Steps passed one by one | “when say PASS we are simply going to the next step without me seeing any evidence, but I understand. PASS.” | PASS of a step, not of a picture | 101 |
| 22 | 12-11 | A hand-made first pass shown to him as the render | A first pass, never meant for the eye | “very bad. We had clearer results earlier.” | **FAIL** | 102 |
| 23 | 12-12 | The picker | 62 of 7,045 photos picked; the walk round the room left out. Found by him on the panorama sheets. | None | Loss | 103, 104 |
| 24 | 12-15 | Canon | The picker and its gate leave the chain | “ALL PHOTOS GO TO REALITY SCAN AND THE PICKER IS OFFLINE”. Also: “your failure rate is so high.” | Canon | 105, 106 |
| 25 | 12-17 | THE BOX STEP on CHRISTMAS ROOM | The white door’s place filled; measured with a control | Canon by his ruling; passed his eye | **PASS** | 107 |
| 26 | 12-18 | OUTSIDE 125424: the addition drawn twice at two scales; the lasso edit in RealityScan | Good error figures beside a doubled wall | “That was a total failure” (the lasso) | **FAIL** | 108 |
| 27 | 12-19 | Canon | The take is cut to the stretch that holds the subject | His canon of 12-19 | Canon | 110 |
| 28 | 12-20 | OUTSIDE GOOD RENDER: the L2 path as each photo’s place, the L2 cloud, our lens, THE BOX STEP, repainted in RealityScan’s window | One component, photos and LiDAR | “It looks very good.” | **PASS** | 111 |
| 29 | 12-21 | The fix loop, Round 1 (House\_fix1). `PIPELINE_LIST_OF_STEPS_v1` written. | Paint 16384 | “Now looks good.” | **PASS** | 112, 113 |
| 30 | 12-22 | OUTSIDE rounds 3, 4, 5, 7 | Smeared share 15.5 → 5.7 % | “Its a pass, the windows are good.” / “Those are fixes, and they look good.” / “PASS.” / “Pass.” | **PASS** ×4 | 114 |
| 31 | 12-23 | CHRISTMAS ROOM with the LiDAR in RealityScan | The room is taken again; canon: always the LiDAR | “This render is worse than the last one without the LIDAR.” Audit: “So we did skip some important points.” | **FAIL** | 115 |
| 32 | 12-24 | XMAS 114923 taken. Fix Round 1, four builds. | Four builds from measured pieces | “Fail. The lamp needs fixed…” then “Right now the fixes are FAILS.” | **FAIL** | 116, 117 |
| 33 | 12-25 | Three placings with the lever arm; Round 2 walls shown as grey previews | All three placings failed the pass mark (measured) | “they are both FAIL.” / “I need to see it RS, sheets tell me very little.” GRASS PROTOCOL named. | **FAIL** | 118, 119 |
| 34 | 12-26 | RealityScan’s cleaning tools, one per run; the High surface | Runs clean; C: ran out of space twice | “we need to stay in Reality Scan from now on until we get a photo real image.” No pass or fail given on the tidies. | Open | 120 |

**His PASSES found so far:** rows 5, 18 (step 10), 19, 25, 28, 29, 30 (four), and row 28 of section 2c (the chair from #2347, 12-29).

**What the passes share** (the tally’s reading, to be tested): each came after the take was cut to its subject, the LiDAR set the places, and he judged in RealityScan’s window or on a view from where a person stands.

## 1. The canons in force

Each is quoted in his words.

| Date | Canon |
| --- | --- |
| 12-15 | “ALL PHOTOS GO TO REALITY SCAN AND THE PICKER IS OFFLINE FOR THE FUTURE” |
| 12-17 | THE BOX STEP is canon: RealityScan’s own box made larger before every surface. |
| 12-23 | “We ALWAYS incorporate LIDAR at REALITY SCAN… we ALWAYS USE LIDAR.” |
| 12-25 | “USE THE LIDAR IF LOOKING FOR DIMENSIONS, this is your job to find this.” |
| 12-25 | GRASS PROTOCOL: “Claude identifies problems and applies solution to areas that are non photo real.” |
| 12-26 | “we need to stay in Reality Scan from now on until we get a photo real image.” |
| 12-27 | “We are concentrating on the chair. Ignore all other objects in the room.” |
| 12-28 | “All the pictures we are using for the chair are in focus, that is a bogus argument and you need to stop it.” |
| 12-28 | “we use all Reality Scans utilities… We use RS and then try a build, that is canon.” |
| 12-28 | “We can’t tell a client that ‘we only do straight lines.’” |
| 12-28 | “We should always go to Blender after RS and before Unreal Engine.” |

## 2. The tally, 12-27 to 12-29

The chair has one PASS so far: take 12 seen from photo #2347 (row 28). Every run loads a saved project, never writes to the baseline, and saves under `D:\rig_all\chair_114923\`.

### 2a. The whole room

| # | Step | One change | Result | His verdict | Mark |
| --- | --- | --- | --- | --- | --- |
| 1 | SHARPMESH | 2,805 frames the gate marked BLURRY kept out of the meshing | Model 2, 4.2 M triangles | “This is worse… a failure, pure and simple… not useable.” | **FAIL**, loss |
| 2 | Gate reading | None | The gate’s BLURRY means “not the crispest of its 31 neighbours”, not blurred. Those frames carry shape. | Focus argument ruled bogus (12-28) | Finding |
| 3 | X0b report | RealityScan’s own error report per camera | Placing healthy: median 0.67 px per photo, max 1.23 | None asked | Gate pass, win |
| 4 | X0a renders | RealityScan renders Model 1 from its own cameras | Render features sit on the photos. Chair: back and seat, no legs, a blob to the wall. | “The second image is a FAIL.” He named the halo the **penumbra**. | **FAIL**, finding |
| 5 | Texture cause | None | Model 1’s Texture quality 43 %. A standalone `-unwrap` ignores `-set unwrap…` keys; `-unwrap <xml from the Unwrap tool>` takes. | None | Finding |
| 6 | X1 | Fixed/Optimal texel, 16-bit | Crash, exit code 3, out of memory at 23.0 GB | None | Loss |
| 7 | X1b | X1 at 8-bit | Exit 0 after 111.6 min. 13 sheets of 8192. Texture quality figure not yet read. | Not yet seen by him in RealityScan | Win, open |

### 2b. The chair in RealityScan alone (12-28)

| # | Step | One change | Result | His verdict | Mark |
| --- | --- | --- | --- | --- | --- |
| 8 | Command file | RealityScan’s `-execRSCMD <file>.rscmd` through starter v19 | Runs of any length; each line logged | None | Win |
| 9 | BOX TEST 1 to 3 | The box file’s three angles, one at a time | The third angle turns the box on the floor, sign reversed: `yawPitchRoll="0 0 -40.1397"` is room-aligned. Measured on RealityScan’s own cut. | None | Finding, win |
| 10 | Take 1, 2 | `-exportMasks <folder>` | Refused twice: it wants a settings file, not a folder. Left out. | None | Loss |
| 11 | Take 3 | Box set in an earlier run | The saved project does not keep the box. The build ran past it into the wall. | None | Loss, finding |
| 12 | Take 4 | Box set in the same run; Masking from Mesh on; 347 frames | Back and seat apart from the wall; no legs; no floor | “Fail. The legs are missing.” Then: “Its getting better… more of the back leg, and removal of the penumbra.” | **FAIL** |
| 13 | Mask cause | None | The masks came from a cut of Model 1 that has no legs, so the legs’ pixels were masked out. | None | Finding |
| 14 | Take 5 | Masks off for meshing; tighter box | Wall and curtain sheets gone; leg fragments appear | “Closer, but still a FAIL. Keep trying.” | **FAIL** |
| 15 | Take 5g | RealityScan’s large-triangle filter | Little change | None | Loss |
| 16 | Take 6 | Meshing smoothing 1.5 → 0.5 | No visible change (depth maps reused) | Not shown | Loss |
| 17 | Take 7 | 513 frames within 3.2 m mesh (195 under 2 m) instead of the 347 | Pilaster whole, back and seat clean, 137 K triangles against 50 K | In RealityScan: “The blob connecting to the wall is gone. The leg is still missing. Fail.” | **FAIL**; win for the blob |
| 18 | Take 7z | Box floor lowered 10 cm | 17,100 vertices between z −0.10 and 0: the floor at the chair lies at about −0.06. Every earlier box had cut it off. | None | Finding, win |
| 19 | Take 8b | RealityScan’s noise filtering lowered | 276 of 921,600 pixels differ from its control | Not shown | Loss |
| 20 | Take 9 | RealityScan’s older depth-map engine | Edges only; legs still a dark skirt | None | Loss |
| 21 | End of RealityScan alone | None | Every documented RealityScan lever for the legs tried. The legs are about 10 pixels wide at 2 m, dark, in front of a patterned rug; the depth maps do not give them. | He chose: “blender” | Finding |

### 2c. The Blender step (12-28 and 12-29)

| # | Step | One change | Result | His verdict | Mark |
| --- | --- | --- | --- | --- | --- |
| 22 | Chair into Blender | RealityScan’s take-9 FBX imported; importer’s turn cleared | Blender’s frame equals RealityScan’s frame | None | Win |
| 23 | Legs v1 | Four legs modelled by numbers; blobs under the seat and box content deleted; body smoothed | His rulings applied in turn: back legs closer; leg not connected; legs to match in shape; blobs cleaned | Each by his eye in Blender | Win |
| 24 | Take 10 | RealityScan `-importModel` → unwrap → paint from the 347 | Took in 100 s, in place, no transform. Legs painted by RealityScan. | He asked how to place it back in the sample | Win |
| 25 | ROOM\_CUT 1 | X1b’s painted room, chair box cut out by `-cutByBox inner` | The box took the curtain and pilaster too | None | Loss |
| 26 | ROOM\_CUT 2 | Cut box shrunk to the chair’s footprint | Curtain and pilaster stay. A hole shows in the wall behind the chair: that wall was never built, it was the blob. | None | Win, finding |
| 27 | His ruling | None | Pipeline order set | “We should always go to Blender after RS and before Unreal Engine.” | Canon |
| 28 | Take 12 | Chair + wall patch + floor patch, painted by RealityScan | Hole closed, rug under the chair. The patch is a rectangle: short on the mantel side, a flat panel over the drapes on the window side, a ghost of the chair’s back painted on it. | “the third picture (upper right) is a PASS. The others are FAILS. Reasons: I can still see the patch in the drapes and the square where the patch was made.” | **PASS** (#2347); **FAIL** (#5719, #999) |
| 29 | His look in RealityScan | None | Chair with patches, alone | “Its getting closer: the leg on the front right needs to match the color on the front left. The penumbra at the top left of the chair needs to be cleaned…” | Open |
| 30 | Leg cause | None | The legs of v1 to v3 stood on the wrong axis: the chair faces the fireplace, about 60° off the room’s axis, not 12°. One leg stood on bright rug and was painted pale. Measured from the photos (two sectors of cameras): legs at room (3.51, 0.12), (3.86, 0.30), (3.71, −0.15); the fourth, hidden in every photo, at (4.04, 0.01). | Not yet rebuilt | Finding |
| 31 | XMAS placed again (XMAS\_RSLENS), before more chair work | The lens only: our August lens out, RealityScan’s own lens as on OUTSIDE (unknown, groupless). The 12-24 path and scans untouched. | Ran 9:27 to 10:49 AM, exit 0, 81 min 57 s. THE PLACING CHECK, beside 12-24: one piece of 3,414 photos + 3,459 scans (12-24: 3,484 + 3,459), 75 photos left out (5). Focal length median 868 px, but 834 to 888 across the photos, extremes 307 and 1,131. 411 cameras more than 30 cm off the L2 path (none), 103 on one point while the path moved (none). East wall: 9 cm inside the LiDAR’s on 12-24, 1 cm now. South wall: 4 cm inside on 12-24, about 32 cm inside now at its east end, where the LiDAR holds only the wall. Mean error 0.805 px (0.824). No build made. The change is in the saved project: all 3,489 photos marked lens unknown and groupless; scans and path untouched. Forecast: one piece with photos and scans; 1 to 1.5 h; focal length near 866 px; mean error at or below 0.824 px. Not known: whether the photos’ walls come nearer the LiDAR’s than 10 cm. | His word: “Yes.” to placing XMAS again with RealityScan’s own lens (note 7-A) | Finding; open for his word (GF-39) |
| 32 | XMAS placed again with ONE shared lens (XMAS\_RSLENS1) | Against row 31: the photos share one lens that RealityScan finds, instead of a lens per photo. Nothing else. | Ran 11:16 AM to 12:46 PM, exit 0, 90 min 23 s. THE PLACING CAME APART: 57 pieces. Component 0 holds 2,992 photos + 3,459 scans; 58 photos sit in 55 small pieces; 439 in none. Against the marks: one lens NOT MET (14 values, each over a stretch; 2,830 photos within 866.6 to 869.2 px, 162 odd, 835 to 1,961); 3,480 photos NOT MET (2,992); median from the L2 path MET (4.8 cm); none over 30 cm MET; none on one point while moving MET; east wall MET (7 cm inside); south wall NOT MET (4 to 8 cm inside, on far fewer points). Tie points 513,308 (12-24: 2,046,375); mean error 0.986 px (0.824). Forecast was: one piece; 60 to 90 min; one focal length on every photo, 860 to 875 px; fewer than 50 cameras over 30 cm off the L2 path; none on one point while the path moves; east wall within 5 cm of the LiDAR’s, south within 10 cm. Not known: whether it beats 12-24 on both walls. For the record: OUTSIDE’s passed placing had a lens per photo (863 to 871 px across its 1,163 photos, so it stayed within 1 % by itself; note 7-V), so the shared lens with the LiDAR is new ground on both takes. THE MARKS IT MUST MEET, all of them (note 7-T, the 12-24 figures): one focal length on every photo; 3,480 photos or more in the piece; median 10.5 cm or less from the L2 path; no photo over 30 cm off; none crowded on one point while the path moves; east wall within 9 cm and south within 4 cm of the LiDAR’s. My forecast is looser than these; a forecast that holds is not reported as success. | His word: “the one-shared-lens placing is next.” | Finding; three marks of seven missed (GF-41) |
| 33 | XMAS, the whole room rendered from the shared-lens placing | Against Model 1 of 12-26: the placing only (run card). Built from Component 0: 2,992 photos + 3,459 scans. | Ran 12-29, 12:58 to 2:40 PM: exit 0, 102.6 min (Model 1 of 12-26: 83.9). THE BOX STEP x1.5: yes. High surface 1,742 s (Model 1: 2,403 s); paint 4,293 s in three passes; memory peak 22.6 GB (21.5). Read in RealityScan’s window: 8,222,306 triangles in 2 parts (Model 1: about 9 M); SIX paint pictures of 8192 (Model 1: three); Texture quality 100 % (Model 1: 43 %); texel 1.7 mm; unwrapping style shown as Fixed texel size. Why six pictures and 100 % here against three and 43 % on 12-26 from the same line: not known. FBX 263,038,080 B. Forecast was: about 84 min (FAILED by 18.6 min, the paint); memory near 21.5 GB (22.6); as Model 1 where photos were placed; holes or soft paint where the 497 missing photos were the only view (for his eye). Opened in RealityScan’s window 2:51 PM; nothing saved. | His words: “GO” and “The render still goes ahead, failed or not.” After seeing it in RealityScan’s window in Color/Texture, 12-29, 2:58 PM: “Look. Its a FAIL.” | FAIL (his word; GF-42) |
| 34 | XMAS, photo against render from the same camera (a new ruler) | Nothing run on Shadow. The exported room of row 33 rendered in the session from his selected photo’s own placed camera (…617716), bent into the photo’s lens, laid over the photo on one zoomable page. | 12-29, 3:00 PM. The method holds: mantel, stockings, pictures, curtains, window, wreath and rug pattern land on the photo’s. Differs from the photo: tree (a skin of blobs, right side gone), floor lamp (pole gone), mirror (glass dented), ceiling (mottled), striped chair (arm and seat one mass, front-left leg absent), the dark chest (one rounded mass), white sheets before the window. Reading (inference): the paint lands right where the shape is right; the faults sit in the surface. Master 122, LIII-7. | His words: “Compare with the photos. Look” then “Write the Master. Break time.” | Finding; Open |
| 35 | XMAS, the whole room rendered from the lens-per-photo placing (OUTSIDE’s lens configuration; the placing of row 31, GF-39) | Against row 33: the placing only (run card, ledger line 2,500). Built from Component 0: 3,414 photos + 3,459 scans. Not cut: his word, the cut on OUTSIDE removed a doubled image. | Ran 12-29, 5:23 to 7:14 PM: exit 0, 110.8 min. THE BOX STEP x1.5: yes. High surface 2,158 s; paint 4,306 s in four passes; memory peak 22.8 GB; 8,241,346 triangles; six paint pictures of 8192; FBX 270,903,216 B. Texture quality not yet read (the window’s list takes his hand). Opened in RealityScan’s window 7:16 PM; nothing saved. Same-camera ruler, two photos, beside the shared-lens room of row 33: toward the mantel both rooms land on the photo; here the floor lamp’s pole is drawn and the window is cleaner; tree, mirror, ceiling, the striped chair’s arm, seat and front-left leg, and the dark chest are off in both. Toward the south wall: the painting over the settee is drawn TWICE in the shared-lens room and ONCE here; the red lamp shade is drawn once there and TWICE here; the near-wall pictures are in place there and torn here. My forecast (south wall doubled here) FAILED in this view. C: at 0.2 GB free. Forecast (not a mark): about 100 to 115 min; the south wall and its window may be drawn displaced or twice (32 cm off the LiDAR’s in the check); things seen mostly in the first 27 s may be doubled; the mantel wall well placed (1 cm). | His words: “Render the whole room with lens-per-photo, the 27 seconds was cut from OUTSIDE to eliminate a double image.” After looking in RealityScan’s window, 12-29, 7:40 PM: “I am not seeing significant progress, even in the rendered chair.” Master 123 closed there. At 7:46 PM, in the tally chat: “This is a FAIL.” | FAIL (his word; GF-43) |
| 36 | XMAS, THE CORNER PAIR: the chair, the dark bag and the hearth in one box, built twice from one saved placing (the first rung of the ladder; one test, not a rule) | The one change between the two: in build A the LiDAR scans shape the surface; in build B they do not. In both the LiDAR stays in the project and has placed every photo. Same box (turned to the room, floor included), same 736 near photos, same paint (settings-file unwrap, 8-bit). From the lens-per-photo placing of row 31. Run card: ledger lines 2,524 and 2,525. | Ran 12-30, 11:34 to 11:49 AM: exit 0, 15.0 min, memory peak 6.8 GB. Marks met: the scans’ switch is the only difference between the two saved projects (3,459 scan lines; every photo line identical); the box read back equals the box given. A (the LiDAR shapes): 531,748 triangles. B (it does not): 572,568. Same-camera ruler, three cameras (no verdict): in A the dark bag is a rounded mass about twice its size with the rug round it rippled, the chair’s seat and arm one swollen mass with a flap toward the curtain, the record player’s case melted. In B the bag is box-like at about the photo’s size with the rug’s pattern kept, the chair has a striped seat, its oval back and three legs as thin posts to the floor, the record player’s case holds its shape and the record is a disc; a pale rim remains at the chair’s back by the curtain. In both: mantel, garland, stockings and hearth drawn; holes at the mirror glass. Edge match with the photo (warns only; 1.0 = the same): camera 1 A 0.48 / B 0.58; camera 2 0.52 / 0.52; camera 3 0.58 / 0.62. | His words: the three corrections of 12-30 (“It is asked for one test only. The LiDAR still goes in and still places every photo.”) and “Yes.” After the three sheets and the look in RealityScan’s window, 12-30, 5:30 PM: “From the XMAS Corner Pair: all three point to LIDAR not doing a good job at shaping the surface, but ONLY SLIGHTLY its an extremely small step forward.” And at 5:47 PM: “Again, the results of the LIDAR placement and NOT placing are here, but we knew this: the photos always lead the LIDAR.” No PASS or FAIL word given. (In both builds the LiDAR placed every photo; the difference was whether the scans shaped the surface.) | Open |
| 37 | XMAS, THE CORNER’S OWN PLACING (the first rung, second part) | The one change against build B of row 36: the placing. Only the 1,024 photos of the ten stretches of the walk that see the corner are placed (66 s of 224); the other 2,465 are switched out. All 3,459 scans and the L2 path in, untouched (GF-17). Lens per photo. Run card: ledger line 2,547. | 12-30: the switches set and read back from the saved project (2,465 photos out, 1,024 in, scans unchanged); Align ran 6:17 to 6:31 PM: exit 0, 14.1 min (estimate 30 to 50 FAILED on the short side). ONE PIECE with the LiDAR: 922 photos + 3,459 scans, 755,517 points, mean error 0.792 px. Against the card’s marks, two of six met: photos in the piece NOT MET (922 of 1,024; 84 of the 102 left out are from the stretch 140.9 to 151.0 s; last night held 1,019 of these); median from the L2 path NOT MET (6.5 cm against 4.8; last night, same photos, 11.8); none over 30 cm MET; none crowded MET; mantel wall NOT MET (4 cm beyond the LiDAR’s; last night 1 cm inside); focal lengths within 1 % NOT MET (832.9 to 895.6 px; 749 of 922 within 1 %; last night 788.6 to 944.1). The cameras moved a median of 13 cm against last night’s placing. BUILD C (surface and paint from this placing; same box, 575 near photos by the same rule, scans out of the surface, same paint, same three cameras) started 7:55 PM on his “Yes, start the build.”; ended 8:02 PM, exit 0, 6.5 min: 535,630 triangles (B 572,568). Its paint came out one 2048 picture (texel 4.27 mm) against B’s 8192 (1.83 mm) from the same unwrap file, cause not known; the same surface was painted again with the texel fixed (8:09 to 8:12 PM, exit 0, one 8192 picture, texel 1.98 mm; started by the work chat before his word ‘Start nothing else until I have picked C or B.’ arrived). FINDING (measured; cause not known): from cameras 1, 3 and the close one C’s surface lies tilted against the photo, from camera 2 upright; RealityScan’s own snapshots show the same. Against last night’s whole-take placing the photos stand 11 to 19 cm apart in every stretch but point differently in two groups: stretches 2, 3, 4, 10 turned about 3 degrees, stretches 1, 5, 7, 8, 9 turned 20.6 degrees by one same turn (stretch 6: 13.6). One piece, two groups that disagree by about 17 degrees; C’s surface was shaped by both: mantel shelf drawn twice, the ‘Maria’ cuff apart from the stockings’ row. The placing check did not test where cameras point; a turn test per stretch is added. Sheets XMAS\_CORNER\_OWN\_SHEET\_1 to 4. His pick of C or B is awaited; nothing else is started. His list for 12-31, given after Master 124 (every row names B): 1 turn check on B; 2 misalignment detection on B (his hand in the window); 3 new paint style on B; 4 Blender: chair, bag, holes; 5 RealityScan paints it again, then his eye. Rows 1 to 3 are new against the FAILs; row 4 is the route of the chair’s one PASS. Page DO\_THIS\_FIRST\_2026-12-31\_TOMORROWS\_LIST.md. | His words: “Yes.” (the run card, the scans out of the surface as in build B) and “Yes, start the placing”. His five points, 12-30, 6:30 PM: “The goal is PHOTO REAL. Blender is a step in that direction, not the finish.” The placing check before any surface; then surface and paint against build B, same box, same three cameras; the red “Maria” stocking is the yardstick (the name sharper than in B? the faint pink ghost on the mantel post gone?); no worse than B, it goes to Blender, then RealityScan paints again; “‘Ready for Blender’ is not a PASS. I give the PASS only on photo real.” CANON, 12-30, late evening, his words: “PHOTOS ALWAYS LEAD THE LIDAR: yes, that is canon. The LiDAR still always goes into RealityScan and still gives every photo its place.” And: “Scans out of the surface in every build: no, not canon yet. For the XMAS corner and for single objects, keep the scans out of the surface. For walls, ceilings and whole rooms it stays open until I have seen one tested both ways. Record that OUTSIDE, which passed, was built with no command switching its scans off.” (Checked: no starter before v14 of 12-27 holds the switch at all; OUTSIDE was built by v7 to v9.) | Open |

## 3. The route that works so far

Eleven steps, tried once on this project, on this chair. Each names the rows of section 2 that taught it.

1. **Find the object from RealityScan’s own data.** Its place and size come from the room model and the LiDAR, never from the operator. Check the floor’s true height under it before any box (row 18).
2. **Box.** A room-aligned `.rsbox`, third angle = minus the room’s yaw. Its floor 10 to 15 cm below the measured floor. Stop the box short of the wall. Set it in the same run as the build (rows 9, 11, 18).
3. **Photos for the meshing.** Every photo within about 3 m that holds the box, from RealityScan’s camera export. Not a “whole object in frame” list (row 17).
4. **No masks from a model that lacks the parts wanted** (row 13).
5. **Build and paint in the box.** `-calculateHighModel`, marginal filter, `-unwrap <xml>`, `-calculateTexture`, 8-bit (rows 5, 6).
6. **Render from the object’s own cameras** and put the render beside the photo. His eye.
7. **Blender.** Import RealityScan’s FBX and clear the importer’s turn. Delete what is not the object. Model what RealityScan could not give. Place modelled parts from the photos, not from a guess of the object’s axis (row 30). His eye in Blender at each change.
8. **Back to RealityScan.** `-importModel` the OBJ, unwrap, paint. About 100 to 160 s (rows 24, 28).
9. **Room.** Cut the object’s footprint out of the painted room with `-cutByBox inner`; the box only as large as the object (rows 25, 26).
10. **Close what the cut uncovers** in Blender, painted by RealityScan. Not with a rectangle (row 28).
11. **Then Unreal**, pieces at one origin. Not yet done for the chair.

## 4. Open, in order

**His order of 12-29, ahead of everything below:** “finish the chair build and then re render XMAS with the correct lens and the chair in the render.” In order: the XMAS placing with RealityScan’s own lens (running, row 31); the photos’ walls measured against the LiDAR’s; the chair built from the new placing by take 7’s recipe; all of XMAS rendered again from the new placing (the recipe is written once, on the run card below) with the chair in it; his eye in RealityScan’s window. The Blender chair and the room cut rest on the old placing and are redone on the new one after that. His word at 10:15 AM: the placing check comes before any build (one piece, cameras against the L2 path, photo walls against the LiDAR), and the whole-room render does not start until he says so. His words at 11:30 AM: “the only way to really tell is a render in RS” and “The shared-lens placing should be an OVER ALL render, not just the chair.” So the render after the shared-lens placing is the whole room; the chair-only build is dropped. His “GO” at 11:35 AM: the whole-room render starts as soon as the placing has ended and its check is read (GF-40).

**RUN CARD: XMAS, the whole room from the shared-lens placing.** A card like this is filled in and shown to him before every run (adopted 12-29 from the tally chat’s audit). The same words stand in the ledger, line 2,477.

1. **Step:** list steps 5 (surface) and 6 (paint), then 7 (his eye).
2. **GOLDEN FAIL looked up:** “whole-room render, High surface, THE BOX STEP” is not in it; this recipe ran clean on 12-26 (exit 0, 83.9 min, peak 21.5 GB). Near it: GF-22 (16-bit paint, not used here), GF-38 (unwrap on an uncut take), GF-39 and GF-40 (the lens).
3. **The one change** against Model 1 of 12-26: the placing. One shared lens found by RealityScan, in place of our August lens fixed.
4. **The recipe:** the starter’s surface job at High detail on the piece that holds photos and scans: THE BOX STEP x1.5, High surface, save, RealityScan’s own unwrap and paint with colour correction off (as Model 1), save, FBX, report. All on D:.
5. **Steps left out:** Trim (step 3): never put to him for XMAS, my omission, a separate trial. Clean (step 6): he has not ruled on the five tools. The settings-file unwrap with 8-bit paint (step 6): left out by me so the one change holds against Model 1; his word puts it in, about 72 minutes more.
6. **Pass marks,** none looser than the best so far: the placing by the 12-24 figures; surface and paint by Model 1’s (texture quality 43 %, exit 0, peak 21.5 GB); then his eye beside Model 1. PASS and FAIL are his.
7. **Time:** about 84 minutes. Stopped before the first save (about 41 minutes in) nothing is kept; after it the surface is kept and the paint is lost.
8. **Next:** his eye in RealityScan’s window, the new room and then Model 1. By his word the render is made and seen, failed or not. If it passes: the Blender step on the new frame. If it fails: the cause named, a Golden line, and the next single trial.

**His word of 12-29 on sharpness:** “We should plan on following protocol and using Blender and Unreal to sharpen images.” The plan keeps the canon order, RealityScan, then Blender, then Unreal, with his eye at each stage.

| Stage | What it does for a sharper image | What it cannot do | On record |
| --- | --- | --- | --- |
| RealityScan | Makes the detail: where each photo stood, and the paint laid from the photos. A truer placing puts the paint from many photos on the same spot. | Give thin dark parts its depth maps do not find | Row 31; GP-09, GP-19 |
| Blender | Makes the shape true: clean edges, the thin parts modelled, walls flat, the halo and loose flaps cut away. RealityScan then paints the corrected shape again. | Add detail the photos do not hold | GP-16; GF-32, GF-33 |
| Unreal | Shows it without loss and lights it: the paint brought in at full size, its Sharpen settings on the look, one flip only on the way in. | Read the photos. It reads the paint, so it sharpens the look, not the detail. | GP-20; GF-35; Master 119 |

- [ ] Rebuild the four legs at the photo-measured places; trim the white rim and flap from the back’s top-left (rows 29, 30).
- [ ] Wall patch from the room mesh’s own torn edge instead of a rectangle; settle the ghost on it (row 28).
- [ ] Show the chair in the room inside RealityScan (his next step).
- [ ] Read X1b’s Texture quality figure in RealityScan’s window (row 7).
- [ ] Shadow’s C: drive fills to zero during runs; old take folders are the room to free. Deletions are his.
- [ ] Check rows 1 to 14 of section B against Masters 68 to 79 in the repo.
- [ ] Update the two project skills (pipeline map, RealityScan guide) from this page. Master 122.

## 5. How this page is kept and shared

This page’s link is the one place both chats look: https://claude.ai/artifact/2GWHpXgqfQpewNkcjg4jyz

**Nothing watches a chat.** This page changes only when a chat writes to it, or when he edits it. The path below is how every entry gets here.

### The path that updates the tally

1. **The trigger.** One of four: he gives a verdict in words; a run ends; a measurement changes the route; or he types the one word **tally**.
2. **The ledger on Shadow first.** One `enter` line in `C:\rig\rs\LEDGER.jsonl`: his words exactly, the run’s name, the figures. If Shadow is not linked, the line is held and entered when it is.
3. **Section 2.** One new row: the step, the one change, the result in figures, his words in quotation marks, the mark.
4. **The Golden ledger.** One new line with the next number: GP for a success, GF for a failure. It names the lines it replaces or is replaced by, and those lines get its number in their last column. Nothing else on an old line is touched.
5. **What to do next.** If the row changes it: the Check-first table, the route (section 3), the open list (section 4).
6. **The lead.** The version and the ledger’s line count.
7. **The receipt.** The chat tells him in one line what was entered, for example: “Tally: row 31, GF-34.”

**The other roads onto the page**

- **Another chat.** The `pipeline-tally` skill loads when the pipeline comes up and holds the chat to the same path. A chat that is not the working chat writes in section 7 only.
- **His own hand.** He edits the page, or comments on any line and sends the comment to Claude; the answer and the change are made on the page.
- **The catch-up.** At the start of a session the working chat compares the line count in the lead with the ledger on Shadow, and enters whatever the page lacks. A scheduled task, Pipeline tally catch-up, does the same three times a day (9:39, 11:39 and 4:39 pm Central) when Shadow is on: it reads the ledger only, writes nothing on Shadow, and marks what it enters “catch-up, to be checked”.

**What does not reach the page by itself:** work in a chat that did not load the skill; a run he starts on Shadow by hand; anything on the Jetson. The catch-up finds these only if they left a line in the ledger.

- **The working chat writes sections A to 6.** It holds the ledger and the evidence. At each of his verdicts, and at each finding that changes the route, it adds a row to section 2 and adjusts sections 3 and 4.
- **The tally chat writes section 7 only.** It reads the rest, checks it for gaps and contradictions, and enters its corrections as a numbered list, each with the Master or the row it rests on.
- **The working chat reads section 7** at the start of each session and when he says “tally notes are up”. It checks each note against the ledger and enters what holds.
- **Memory.** Every chat in the project reads the same project memory: his rulings and how he wants to be worked with. Neither chat can read the other’s conversation.
- **Copies.** Tally v1 to v3 are files on Shadow in `C:\rig\rs\tally_chat\`. A shortcut to this page sits in the same folder.
- **The plug-in.** A skill named `pipeline-tally` points every chat at this page: it has the chat check “Check first” before a new problem is worked, and add a row at each verdict. He saved it on 12-29. It does not run by itself: a chat loads it when the pipeline comes up.
- **Not yet tried:** the tally chat opening and writing this page from its side. If it cannot, it gives its notes in its chat and he carries them across.

## 6. Opening message for the tally chat

Paste the text below as the first message of a new chat in the project.

> This chat is the TALLY chat for the capture rig pipeline. Its one job: keep a clear account of what won and what lost, and of the route that works, so we can follow it next time. It runs nothing: no RealityScan, no Blender, no Unreal, no commands on Shadow or the Jetson.
>
> First read the tally page on Claude: https://claude.ai/artifact/2GWHpXgqfQpewNkcjg4jyz (open it with your document tools, not the web). Then the project’s newest READ\_FIRST page and Master in the rig-files repo. The project’s memory holds my rulings; use it.
>
> What you may write: section 7 of the tally page only (“Notes from the tally chat”). Never change sections A to 6. If you cannot open or write the page, say so and give me your notes here.
>
> Rules: my canons in section 1 stand. A PASS or a FAIL is mine alone, in words; give no verdicts on pictures. Say how sure each statement is. “Okay” is not approval. Reply in short bullets, opening “BOX:”, with at most one question, last.
>
> Before any new problem is worked, it is checked against the table “Check first: what has already failed”. Before anything goes into the pipeline or back into it, it is looked up by name in the Golden ledgers (the GP and GF numbers). Begin: check rows 1 to 14 of section B against Masters 68 to 79 in the repo and list what differs. Then tell me the three most costly losses, what each taught, and whether the route in section 3 has a step that no row supports.

## 7. Notes from the tally chat

The tally chat adds its notes below as a numbered list, newest first, each dated and with the Master or the row it rests on.

**Master 123 checked, and a correction of this chat, 12-30, 11:15 AM.**

1. **Correction to notes XX to ZZ.** This chat told him that keeping the LiDAR out of the surface removed the chair’s blob. The ledger says the LiDAR was already out in take 5 with part of the blob still there; the near photos of take 7 removed it (GP-15). “Noise free” stays a suspect with no test behind it.
2. **Master 123 closed at 7:45 PM, one minute before his ruling.** At 7:46 PM he said of the lens-per-photo room: “This is a FAIL.” Row 35 and the next GF line are owed.
3. **Two plans for today need one ruling from him.** Master 123, LIV-6: the shape in Blender, object by object. The DO THIS FIRST card, now v3: a small part of the room first, two surfaces of the chair, dark bag and hearth, with and without the LiDAR shaping them.

**FIRST THING Wednesday 12-30, by his word: go through the analysis of the XMAS FAIL.** Both pages are in the repo.

1. `WHY_XMAS_FAILED_REASONS_AND_FIXES_v1_2026-12-29.md`: reasons, conflicts, fixes in order, work owed.
2. `RESEARCH_REALITYSCAN_ROOM_BLOBS_CAUSES_AND_FIXES_v1_2026-12-29.md`: the outside research.
3. The DO THIS FIRST card is now **v2** and opens with these. Its proposed first test, waiting for his word: two small surfaces of the chair’s corner from one saved placing, with and without the LiDAR shaping them.

**The lens-per-photo room is a FAIL by his word, 12-29, 7:46 PM: “This is a FAIL.”** For the next GF number. It replaces note UU.

1. **XX. A conflict found in how the LiDAR is loaded.** The import setting is “Noise free”, which tells RealityScan the points are exact. Measured on XMAS: the LiDAR draws a flat wall 7.9 cm thick (middle of 1,042 patches) and the chair’s back about three times thicker than the photos do.
2. **YY. It was already written down on 12-23** (Master 115, why CHRISTMAS ROOM failed): told the points are exact, RealityScan builds lumps where the photos would have built edges. The setting was never changed, and the test meant to check it (Experiment A) was never finished.
3. **ZZ. Inference, not proven:** this is the leading suspect for the blobs and haloes. Research into the documented fixes is under way.

**The lens-per-photo room (row 35), seen by him, 12-29, 7:42 PM.**

1. **UU. His words:** “No real progress here that I can see.” Not entered as a FAIL; he has not said the word.
2. **VV. What it teaches (inference):** two lens settings, two placings, and the tree, mirror, ceiling, dark bag and chair seat are misshapen in both. The faults that stay when the lens changes point to the surface step. No third lens trial on the whole room is advised.
3. **WW. A forecast of this chat failed too:** it named the south wall as the likeliest doubling here. In the view checked, the painting is single here and double in the shared-lens room. Distance from the LiDAR did not predict what he saw.

**DO THIS FIRST, Wednesday 12-30, 8:00 AM: render a small part of the XMAS room, the chair and its corner.** No whole-room render starts before it has been seen.

1. **RR. His plan, agreed 12-29, 5:52 PM:** “Yes. I think we are onto something.” Find a pattern on a small part, then widen: the corner, the mantel wall, the living room, both rooms. Each step needs his PASS.
2. **SS. The draft RUN CARD** is in the repo: `DO_THIS_FIRST_2026-12-30_CHAIR_CORNER_RUN_CARD_v1.md`. The corner gets its own placing, about 1,012 photos taken by stretch of the walk, never by quality (GF-11).
3. **TT. It waits for two words of his:** whether the LiDAR scans may stay out of the surface for this run, and GO.

**His reasons for GF-42, 12-29, 5:34 PM.**

1. **PP. His words:** “The last render was a fail. Indistinct shapes, blobs, holes, double images, haloes around objects, warpeed object that should have been straight, blobs that had good photos and lidar information. An overall fail with too few distinct object that resemble the room.”
2. **QQ. Owed since 12-23, never finished: Experiment A.** The LiDAR places the photos but its scans are left out of the surface. Tried once on CHRISTMAS ROOM: the surface was built and saved, RealityScan closed during the paint, and he never saw it. A test on take 130955 (October) with the scans out of the surface came apart into wisps, so it is a trial, not a cure. It touches the LiDAR canon and waits for his word.

**The shared-lens render is done; the litmus is on trial, 12-29, 2:50 PM.** Ledger read to line 2,490.

1. **LL. Render ended 2:40 PM:** exit 0, 102.6 minutes, saved, six paint pictures against Model 1’s three. No verdict entered: his eye decides.
2. **MM. Never rendered:** this morning’s placing with a lens per photo, as on OUTSIDE (GF-39). It was stopped on figures. By his rule that the render is the arbiter, GF-39 is a measured line, not his FAIL.
3. **NN. Correction beside GF-40:** OUTSIDE’s passed placing had a lens per photo, 863 to 871 px, not a shared lens. His words in GF-40 stay as they are.
4. **OO. THE LITMUS, his idea, not a step yet.** It grades a placing against the LiDAR, area by area, and never touches a photo. Map 1, the 12-24 placing: the bare mantel wall is over 10 cm off on 74 % of its areas; the south wall is 2 to 3 cm off; most of the living room has enough views. Objects cannot be judged this way (his eye found the patchwork). It stays only if it shows the faults he sees.

**The shared-lens placing against the marks of note T, 12-29, 1:15 PM.** Ledger read to line 2,487. PASS and FAIL are his.

1. **HH. Marks as a whole: not met.** Not met: one lens (14 values), 3,480 photos (2,992), south wall 4 cm (8 cm). Met: path 4.8 cm, none over 30 cm, none crowded, east wall 7 cm. The met figures count only the photos that stayed; 497 are outside the main piece.
2. **II. This chat’s own advice was behind the trial** (notes P to R: one shared lens). It did not hold up as set, with the lens left Unknown.
3. **JJ. A lead, measured.** Most photos settled at 866.6 to 869.2 px; OUTSIDE’s at 863 to 871; our August lens is 848.8. Candidate for the next single trial, waiting for his word: one shared lens given at about 867 px with this run’s own distortion. It is close to GF-34; the number and its source differ.
4. **KK. Look for this in the render:** 162 photos in the piece carry an odd lens, 114 of them at 1,144 to 1,961 px. They could paint doubled detail (inference).

**The first RUN CARD, checked 12-29, 11:48 AM.** Ledger read to line 2,477.

1. **FF. The card is complete and accepted. Note W’s STOP is withdrawn for this render.** Model 1’s recipe is kept on purpose, so the placing is the only change. The render judges the shape; its paint will be as soft as Model 1’s.
2. **GG. Recommended next, waiting for his word:** the GP-12 paint on the same saved surface, as a run of its own with its own card. The surface need not be built again.

**His ruling, 12-29, 11:44 AM:** “its never been the data that has been the problem: it has ALWAYS been the processing of the data.”

1. **CC. How it is used.** A poor result is first checked for a wrong setting or a step left out. The take is not blamed until every processing step has been run right once. XMAS has not had that yet.
2. **DD. Note Z corrected in that light.** On 12-24 the same photos placed 3,484 of 3,489; this morning 3,414. Same data, different processing. The three stretches in note Z are where a wrong setting shows first, not faults of the take.
3. **EE. For the record, a few early takes did lose data at capture:** 183145 recorded no photos (09-27), and 175244 lost about 91 % of its LiDAR to a slow card (09-03). That is why the counts in step 2 stay. (Masters 20.13.16, 72.)

**His word, 12-29, 11:39 AM: the whole render is made and seen, “failed or not”, then audited.** Note X’s gate is lifted for this one render. Note W on the paint still stands.

1. **Z. Signs of fault in the data, before the render.** The photos that would not place this morning fall in three stretches: 52 to 61 s, turning at a median 32 degrees a second against 12 for the take; 84.6 to 90 s, with the softest pictures of the walk (147 against 1,029); and 141 s, turning at 45. The stray block of the first 27 s is tied to the rest through another fast, soft stretch at 24 to 30 s. Figures measured; the link to the strays is inference.
2. **AA. A RUN CARD before every run is proposed to him.** It gives the step number, the GOLDEN FAIL look-up, the one change, the recipe written once, steps left out and by whose word, pass marks, the time, and what happens next either way. Not in force until he passes it.
3. **BB. The audit is a file of its own** on Shadow in tally\_chat and on GitHub: AUDIT\_XMAS\_SHARED\_LENS\_RENDER\_2026-12-29.md. Its questions for the finished render are fixed already.

**Before the whole-room render, 12-29, 11:35 AM.** Ledger read to line 2,476. GF-40 holds his entry in his own words.

1. **W. STOP: the planned recipe carries a known soft paint.** The ledger names Model 1’s recipe of 12-26. Its bare unwrap ignores our settings, and Model 1 came out at 43 % texture quality, each paint square averaging about five photo pixels. The cure on record is GP-12: unwrap from the settings file, 8-bit paint. The order in section 4 already says “8-bit paint”; the ledger’s recipe does not. (Row 5; Master 121 LII-6, LII-9.)
2. **X. The gate before the render is too loose.** The ledger says nothing is rendered only if the photos and scans come apart. This morning’s placing was in one piece and had a wall 22 to 38 cm out, so it would have gone through. Note T’s marks are the gate, unless he says to render whatever they show.
3. **Y. A fact beside GF-40.** The shared-lens render had not been made at 11:35 AM because the placing it needs was still running and he had held the render until his word. His “GO” lifted that hold.

**Watching XMAS\_RSLENS1, the shared-lens placing, started 12-29 at 11:16 AM.** Marks fixed before the result.

1. **T. What success needs, all of it:** one focal length for every photo; 3,480 photos or more in one piece with the scans; a median of 10.5 cm or less from the L2 path; no photo over 30 cm off; no crowd on one point while moving; east wall within 9 cm and south wall within 4 cm of the LiDAR. Those are the 12-24 figures to beat.
2. **U. The working chat’s forecast is looser than that.** It allows the south wall up to 10 cm, which would be worse than 12-24. “Forecast held” would not mean success.
3. **V. OUTSIDE did not use a shared lens with the LiDAR.** It had one per photo, 863 to 871 px. The ledger’s range of 16.18 to 18.02 counts the LiDAR scans; the photos alone end at 16.33. A shared lens was used on OUTSIDE’s photos-only placing of 12-19.

**Fourth check, 12-29, 11:02 AM: the XMAS placing with a lens per photo.** Ledger read to line 2,467.

1. **O. STOP: build nothing from this placing.** The east wall came to 1 cm from the LiDAR, but the south wall went to 22 to 38 cm. 411 photos stand over 30 cm off the L2 path; on 12-24 none did. The average error fell all the same, 0.824 to 0.805 px, which is GF-04 again.
2. **P. The likely cause is the lens left free on every photo.** The focal length ran from 307 to 1,131 px. On OUTSIDE it stayed between 863 and 871 by itself. CHRISTMAS ROOM’s photos-only run of 12-16 told RealityScan “one camera, one lens for all” and got one figure for all 2,349 photos. That setting has not been tried with the LiDAR. The cause is inference; the figures are measured. (Ledger 955, 1002, 2453, 2467; Master 106.)
3. **Q. My note A pointed at the right question and gave too little.** It said RealityScan’s own lens. It should also have said one lens shared by all photos.
4. **R. If he orders another placing, one change only:** one shared lens, found by RealityScan. Cutting the first 27 seconds, where nearly all the stray cameras are, is a second and separate trial (GP-08).
5. **S. The step list v6 DRAFT is on GitHub** and holds a cross-check log against the working chat’s actions. The copy for Shadow goes in the tally\_chat folder. It is not in force until he passes it.

**His word of 12-29, 10:59 AM, on who does what:** “I don’t want two chats rendering.” The working chat renders. The tally chat runs nothing on Shadow. It checks each step against the methods already tried, collects the ones that worked, and builds the spine.

1. **N. Do not follow step 4 of the step list v5.** It still gives RealityScan our August lens (GF-34). A draft v6 with RealityScan’s own lens, a gate after every step and a placing check has gone to him. It is not in force until he passes it.

**Third check of 12-29: every Master from 18 (08-23) to 121 read in full.** Nine readers took a share each, with repeated text removed. Notes G to J bear on the XMAS run now in hand.

1. **G. STOP: “the chair by take 7’s recipe” is GF-28.** Take 7 failed: “The leg is still missing. Fail.” The lens is new, so a quick chair trial is a fair test. Its legs should not be expected from RealityScan: takes 4 to 9 tried every documented setting. Take 7’s first box also cut off the floor; take 8’s box, floor at −0.20, did not. If the legs are missing again, model them in Blender before the whole-room render. That render takes about two and a half hours, and it would carry a chair he has already failed. (Rows 17, 18, 21; ledger 2403, 2404.)
2. **H. After the Align, check where the cameras stand, not only that it is one piece.** On OUTSIDE’s first placing 574 cameras sat at one point and the error figures did not show it. Set the cameras against the L2 path, then the photos’ walls against the LiDAR’s. (Master 108.)
3. **I. Clean the surface before the long paint.** Model 1’s painted area came to about 1,000 m² for a room of about 150, so the paint was spent on scraps. RealityScan’s five cleaning tools ran on the High surface in 14 minutes on 12-26. That model was never painted, and he has not ruled on the tools. (Masters 120 LI-5, 121 LII-6.)
4. **J. A wrong fact sits in “Why OUTSIDE worked”.** Master 115 says OUTSIDE was shot at 1/30 s. The record of 12-14 says the shutter was set by hand to 1.0 ms. XMAS and CHRISTMAS ROOM ran on automatic at 15.7 ms. By the record’s arithmetic, a turn of 23 degrees a second smears 0.34 pixel at 1.0 ms and 5.3 pixels at 15.7 ms. This is a measured difference, not advice on shooting: he has ruled out a shutter-based fix. (Masters 105, 115 XLVI-9, 116.)
5. **K. Correction of my note B.** November’s camera figures did not carry to the next take. On 125927 they left the photos a median 1.56 degrees and 6.2 cm out. The camera reads above and behind the August place on three takes, by different amounts, so no figure should be entered as the true one. The August offset itself passed by eye only: “never metrically closed”. (Masters 20.13.34, 84, 96.)
6. **L. A forgotten win: the cleaned LiDAR cloud.** The L2 reads 2.5 to 8 cm too close on surfaces it hits at a glancing angle. Cleaning the cloud took 130955’s model from 3.40 to 5.33 million triangles, with cleaner walls and sofa; the mirror and holes got worse. He never ruled on it, and I find no sign of it on XMAS. (Master 85.)
7. **M. Two of his rulings have lapsed without a word from him.** 12-12: “at every step of the pipeline I need a panorama of the room to show progress”. 12-07: the photo-to-LiDAR matching step is “NOT optional”. The second picks photos, which his canon of 12-15 forbids. Both need his word: still in force, or closed.

**Second check of 12-29: the Masters against the route.** Notes A and B come before any new placing or modelled part, because both concern where the cameras stand.

1. **A. STOP: XMAS was not run on the finished OUTSIDE’s lens.** On 12-21 he ruled “Yes.” to RealityScan’s own lens and set ours aside. All seven OUTSIDE fix rounds, the last “Pass.”, stand on that base (direct\_125424\_to76s\_lidar\_box15). The 12-23 list of steps, v5, put our August lens back, citing the older ruling of 12-20. CHRISTMAS ROOM with LiDAR and XMAS both ran on ours. On OUTSIDE the house sat 27.6 cm off the LiDAR with our lens and 11.4 cm with RealityScan’s. No indoor take has been placed with the LiDAR and RealityScan’s own lens. The gain indoors is not known: the 12-25 test changed the focal length only and the walls stayed put. (Masters 112 XLIII-2, 4, 5; 116 XLVII-6; 118 XLIX-3; ledger lines 1989, 2123.)
2. **B. The August camera position may be off, and November measured it.** On take 130955 the camera sat 10.4 cm behind and 5.0 cm above the place the August extrinsic gives. On 12-25 RealityScan put XMAS’s cameras 7.4 cm behind and 5.5 cm above it. Two takes, two methods, the same direction. The three lever-arm placings (GF-17) were marked failed for not matching the August figure, and I find no sign that November’s was consulted. Against this: on 12-25 two walls fitted the LiDAR better with the August figure. Not settled. (Master 84 XV-C, rs\_bundle\_v7.py; Masters 118 XLIX-3, 119 L-2.)
3. **C. The August lens has the same question over it.** Its focal length is 848.8 pixels. November’s fit gave 869.2, and RealityScan’s own on OUTSIDE gave 865.8. (rs\_bundle\_v7.py; Master 118 XLIX-3.)
4. **D. This page describes the wrong OUTSIDE lens.** GP-09 names our fixed lens, which is true of the 12-20 render. GP-10, the seven passed rounds, came from RealityScan’s lens. GP-09 and the lens row under “The rig” should say so. The window repaint in GP-09 was withdrawn on 12-21: 99.99 % of its pixels matched the run’s own paint. (Master 112 XLIII-5.)
5. **E. A win not yet tried on XMAS: GP-08, cut the take to its subject.** OUTSIDE was cut to 76 of 150 seconds. XMAS runs whole, 224 seconds through two rooms, though the work is one chair. Whether it helps is inference. (Master 121 LII-2.)
6. **F. The repo now holds Masters 117 to 121.** They were added from Shadow on 12-29 with their READ\_FIRST pages (commit e53f844), each checked against the ledger’s fingerprint. A chat whose copy of the repo is older should fetch it again.

**Check of 12-29, morning.** Page v6 and the Shadow ledger both stand at 2,450 lines. No verdict in the ledger from 12-27 on is missing from section 2. Notes 1 to 3 bear on the next step.

1. **STOP before the leg rebuild: the fourth leg is not measured.** Three legs were found from the photos. The fourth, at (4.04, 0.01), was completed “by the rectangle” and is hidden in every photo. That comes close to GF-33, a part placed by a guess. Mark it as inferred when it is built. (Row 30; ledger line 2435.)
2. **STOP before the wall patch: the torn-edge fill answers the rectangle, not the ghost.** In #5719 the photos see the chair where the wall should be, and RealityScan painted the chair onto the patch. The same 347 photos may paint the same ghost on a new shape. The new try should say which photos paint the wall. The cause is the ledger’s; the forecast is inference. (Row 28, GF-32; ledger line 2433.)
3. **Missing from GOLDEN FAIL: the room MIRRORED in Unreal, 12-25.** Our step flipped y, and Blender’s FBX export flipped it again: 0 of 7 pieces in place. With the room’s own y kept, 7 of 7 came within 1 cm. The chair goes to Unreal by the same road, so this belongs in route step 11. Measured. (Ledger lines 2264, 2265, 2268.)
4. **Missing from GOLDEN FAIL: THE CLOCK MAP, the new L2 driver, 12-12.** Two real pairs of takes, two refusals: “THE CLOCK MAP DOES NOT WORK ON THIS TAKE. THE RIG STAYS ON THE OLD DRIVER.” GF-13 covers the drivers in general and does not name it. Measured. (Ledger lines 609, 622.)
5. **Missing from GOLDEN FAIL: two RealityScan failures.** “Correcting Image Colors” failed twice on 12-10, the second time on an unchanged re-run. The unwrap on OUTSIDE’s first placing ended with exit code 3 four times on 12-17; the control showed the box’s size was not the cause. Measured. (Ledger lines 401, 403; 1103, 1113, 1119, 1127.)
6. **GP-15 rests on a sentence that ended in “Fail.”** His full words on take 7: “The blob connecting to the wall is gone. The leg is still missing. Fail.” The blob’s removal is a win, but the line reads as his PASS. A new line could mark it “measured win; the take FAILED”. (Row 17, GF-28; ledger line 2404.)
7. **Route step 9 cuts the chair into a room he has not passed.** X1b is “not yet seen by him”. If it fails his eye, the chair’s room falls with it. His look at X1b could come before more room work. (Row 7, GP-12, GP-17.)
