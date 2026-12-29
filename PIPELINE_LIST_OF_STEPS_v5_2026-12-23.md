# THE PIPELINE: LIST OF STEPS (v5, 2026-12-23 evening)

v5 against v4 (the audit of 12-23, his order "go back and check"): THE BLUR VERDICT is back in as step 1b (his order of 12-12; v4 had lost it); the LIDAR CHECK comes after the path is pulled and carries the path's figures; the operator's removal (2.5) is a named choice with a radius, not an unspoken default; our lens is in step 4; the first raw render is judged beside the last take's RAW render (6.2).

## THE HARD RULE (your canon of 2026-12-23)
**We ALWAYS use LiDAR at RealityScan.** Every take goes in with its L2 path and cloud (steps 2 to 4). A photos-only RealityScan run is never made and never offered. If the take's solve does not exist, the solve is the next step.

From standing in front of the place to lighting it in Unreal.

**YOU** = your hand or your eye. **CLAUDE** = done in the session. **LINE** = one line you type; the machine does the rest.

## PASS OR FAIL, ALL THE WAY UP (your rule of 2026-12-22)
- Each thing we fix ends as a PASS or a FAIL. Your eye decides.
- **PASS:** it is done.
- **FAIL:** it cannot be fixed or modified here. It goes on the **Unreal List**, with the reason and what Unreal should do.
- The list travels with the model, step by step. Nothing on it is dropped.
- OUTSIDE's list: `C:\rig\rs\for_unreal_125424\UNREAL_LIST_OUTSIDE_125424.md`

## 1. CAPTURE (the rig) - works
1. YOU: rig checked, L2 switched on.
2. YOU: record the take, photos and LiDAR together.
3. YOU: stop once. Check that the camera ran the full length. L2 off.

## 1b. THE BLUR VERDICT (your order of 2026-12-12) - works on the Jetson
1. LINE, straight after rig down, before anything else: the gate and the verdict tool run on the Jetson on the new recording; the fixed words come back to your screen: CLEAR, or THESE IMAGES ARE TOO BLURRY. WE NEED TO GO AGAIN. (CHRISTMAS ROOM 115306: 76 % BLURRY, GO AGAIN, said on 12-11 and not acted on.)
2. GO AGAIN ends the take there. CLEAR goes on to step 2.

## 2. PULL (Jetson to Shadow), WITH THE LIDAR CHECK - works; the check is new (your step of 2026-12-23)
1. LINE: the solver on the Jetson turns the LiDAR into a cloud (resolve_pointlio v3.1, stock, half rate); its verdict says scans solved of scans recorded.
2. LINE: the cloud and the verdict copied to Shadow; the path pulled (l2_path_extract_v1 on the solve's recording and the take: path_thin.csv, photos.csv, path_report.txt).
3. LINE: all the photos are copied to Shadow, untouched. None is picked or thrown out.
4. **LIDAR CHECK.** CLAUDE reads the solve AND the path and puts the figures on a sheet for YOU before anything goes to RealityScan: scans solved of scans recorded; points in the cloud; the path's length and time against the take's, where it went, how high the rig was; the room's size and height in metres; the stretches of the walk with no scans; photos inside the path's span. A thin or broken LiDAR is caught here. (First one: CHRISTMAS ROOM, 12-23.)
5. CLAUDE: the path gives each photo its position; the cloud and the path are levelled together (floor = 0, metres). **The operator's removal is a CHOICE made on the sheet:** the sheet shows in red what a cut of R m about the path would take; OUTSIDE used 0.8 m (nothing of value stood that close outdoors); CHRISTMAS ROOM used none, and 27 % of its surface then lay in that band. Tool: l2_traj_build_v1 (--trail R, 0 = off).

## 3. TRIM (only when needed) - works
1. Too many photos for Shadow's memory: take every second or every third, by count. No picture is judged.
2. The take has a fault (OUTSIDE's loop made a double): YOU choose the last good frame. The photos and the LiDAR are cut at the same frame.

## 4. PLACE (RealityScan) - works, partly by hand. ALWAYS WITH THE LIDAR.
0. CLAUDE + LINE: our vetted lens beside copies of the photos (one small .xmp per photo, your ruling of 12-20); the project reads the copy folder. Check on import: every photo shows f 15.9mm.
1. YOU and CLAUDE: a new project in RealityScan's window: the photos (the _cal copy), then the path (Trajectory, local:1 Euclidean, 0.15 m), then the LiDAR (Mobile, Exact, From camera pose priors; the Output path dialog does not take a typed path: the scans land where RealityScan puts them; recorded). All three, every time. Save As before Align.
2. LINE: Align. RealityScan finds where every photo was taken, with its own lens, and saves itself.
3. Good when all photos and the LiDAR come out as ONE piece.
4. CLAUDE, new: check that each placed photo sits on the model. In CHRISTMAS ROOM 75 of 2,067 did not. That is one cause of smears.

## 5. THE BOX STEP (RealityScan) - works, canon
RealityScan's working box is made 1.5 times larger, so no wall is cut off. It runs by itself inside the line of step 6.

## 6. SURFACE AND PAINT (RealityScan) - works
1. LINE: RealityScan builds the solid surface and paints it from the photos.
2. YOU: look. Color/Texture; the triangle report; **side by side with the last take's RAW render from the same viewpoints** (never a raw against a finished one: that was 12-23's mistake); Quality Analysis. 4.4 (photos on the model) before this.

## 7. SIZE, LEVEL, DIRECTION - done on OUTSIDE
Real metres and level come from the LiDAR. The ground is put at 0 and north is set when writing out (step 9). A tape has not confirmed the size yet. CHRISTMAS ROOM is level in the session; its true size is not set.

## 8. FIX IT - two ways
**8A. THE FIX LOOP: you pick. Run on OUTSIDE, 7 rounds; the last one passed.**
1. YOU: pick the objects and say what is wrong.
2. CLAUDE: fixes the whole list. Shadow is not touched.
3. YOU: look at a sheet, before and fixed.
4. CLAUDE: puts the fixed file on Shadow.
5. LINE: RealityScan brings it in with its paint (about 1 minute). Close its window first.
6. YOU: look. Each thing gets a PASS or a FAIL.
7. CLAUDE: a FAIL goes on the Unreal List. One that can be tried again goes back to 1.

**8B. THE WHOLE-ROOM PASS: no picks. New, run on CHRISTMAS ROOM only, your eye still to come.**
1. LINE: all the photos are packed for the session.
2. CLAUDE: builds the shape and the paint of the whole room again, in one pass, from all the photos.
3. YOU: look at the sheet.
4. Then as in 8A, from 4 on.

What 8B does by itself: measures how crisp every photo is; takes the ones that see each spot best; leaves out or re-places the misplaced ones; takes the noise down; measures distances between the photos; builds the surface; removes junk; carries floor and walls on behind things; paints each piece from its best photo; scores the result.

What 8B does not do by itself yet: the red lamp. Its own step used the lamp shade as a known shape, and that was made by hand for this room.

## 9. WRITE OUT FOR UNREAL - done on OUTSIDE
1. CLAUDE: cuts the model into named pieces (house, ground, objects, every window pane its own piece), sets the ground to 0, north and real size, and writes one FBX and its paint pictures.
2. YOU: look at the sheet.
3. LINE: the pack is unpacked on Shadow.
4. The Unreal List leaves in the same folder.

## 10. UNREAL: WALK IT AND LIGHT IT - begun on OUTSIDE
1. YOU: a new, empty project for the take.
2. LINE (in Unreal's own command box, left on Cmd): the pieces come in and are measured against our file.
3. LINE: `night`, `day` or `photo` brings a look up. You give the cues in stops, Kelvin and fixtures.
4. Work the Unreal List: each FAIL gets its own PASS or FAIL there, by your eye.
5. Walk it. Not done yet.

## WHERE THE TWO TAKES STAND
- **OUTSIDE (125424):** steps 1 to 9 done. Step 10: it stands at night in Unreal with your lamp A, lit rooms and moon. Parked by your word.
- **CHRISTMAS ROOM (115306):** done again with the LiDAR on 12-23: one piece, true metres (direct_115306_third_lidar_box15); his eye: worse than fix2. Causes in Master XLVI-9 (blur 76 %, tethered rig, operator in the cloud, L2 at its near edge). **His ruling: CHRISTMAS ROOM IS CAPTURED AGAIN on 12-24, from step 1.** 115306 and all its models are record.

## RULES THAT HOLD AT EVERY STEP
- Your eye decides. A sheet comes before anything is built.
- All the photos go to RealityScan. The picker is offline.
- The LiDAR is as important as the photos. ALWAYS in at RealityScan.
- A saved project is never saved over. Every run gets a new name.
- One line at a time.

## THE TOOLS AND FILES BEHIND EACH STEP (for Claude and the record)
| Step | Tool or file |
|---|---|
| 1 | The golden capture method (skill) |
| 2 | The Jetson's Point-LIO solve; `photo_pull_v1.py`; `l2_path_extract_v1.py` |
| 3 | `l2_cloud_cut_v1.py`; a plain Windows copy for every second photo |
| 2 (check) | LIDAR CHECK: the solve's verdict and cloud (`resolve_<take>_stock_verdict.txt`, `..._scans.pcd`) read in the session; sheet `LIDAR_CHECK_<take>` |
| 4 | Trajectory: local:1 Euclidean, 0.15 m. LiDAR: Mobile, Exact, From camera pose priors. OUTSIDE's result: `C:\rig\rs\lidar_into_rs_125424\direct_125424_to76s_lidar_aligned.rsproj` |
| 5, 6 | `rs_direct_start_v8.py --job surface` (box step by default). OUTSIDE: `C:\rig\rs\direct_125424_to76s_lidar_box15\`. CHRISTMAS ROOM: `C:\rig\rs\direct_115306_third_box15\` |
| 8A | `C:\rig\rs\fix_loop_v1\` (README first); `C:\rig\rs\for_repo_2026-12-22\rs_direct_start_v9.py`, `--job bring` (already painted) or `--job fix` (RealityScan paints); `C:\rig\rs\fix_125424_round<N>\`. Current: `direct_125424_to76s_lidar_fix7` |
| 8B | `C:\rig\rs\smears_115306\` (photos and camera places); `C:\rig\rs\fix_loop_v1\room_pass_115306\` (the tools, round 1 and round 2) |
| 9 | `C:\rig\rs\for_unreal_125424\OUTSIDE_125424_for_Unreal.zip` and `pieces\` |
| 10 | `C:\rig\rs\for_unreal_125424\ue_import_v1.py`, `ue_look_v6.py`; Unreal project OUTSIDE_125424, level L_OUTSIDE |
| 8, 9, 10 | The Unreal List: `C:\rig\rs\for_unreal_<take>\` (.md to read, .csv for Unreal) |
