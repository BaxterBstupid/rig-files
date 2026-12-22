# THE PIPELINE: LIST OF STEPS (v1, 2026-12-21)

From standing in front of the place to lighting it in Unreal.

**YOU** = your hand or your eye. **CLAUDE** = done in the session. **LINE** = one line you type; the machine does the rest.

## 1. CAPTURE (the rig) - works
1. YOU: rig checked, L2 switched on.
2. YOU: record the take, photos and LiDAR together.
3. YOU: stop once. Check that the camera ran the full length. L2 off.

## 2. BRING IT IN (Jetson to Shadow) - works
1. LINE: the solver on the Jetson turns the LiDAR into a cloud and the path you walked.
2. LINE: all the photos are copied to Shadow, untouched. None is picked or thrown out.
3. CLAUDE: the path gives each photo its position. The cloud is levelled and you, the operator, are taken out of it.

## 3. TRIM (only when needed) - works
1. Too many photos for Shadow's memory: take every second or every third, by count. No picture is judged.
2. The take has a fault (OUTSIDE's loop made a double): YOU choose the last good frame. The photos and the LiDAR are cut at the same frame.

## 4. PLACE (RealityScan) - works, partly by hand
1. YOU and CLAUDE: a new project in RealityScan's window: the photos, then the path (Trajectory), then the LiDAR.
2. LINE: Align. RealityScan finds where every photo was taken, with its own lens, and saves itself.
3. Good when all photos and the LiDAR come out as ONE piece.

## 5. THE BOX STEP (RealityScan) - works, canon
RealityScan's working box is made 1.5 times larger, so no wall is cut off. It runs by itself inside the line of step 6.

## 6. SURFACE AND PAINT (RealityScan) - works
1. LINE: RealityScan builds the solid surface and paints it from the photos.
2. YOU: look. Color/Texture; the triangle report; side by side with the last good one; Quality Analysis.

## 7. SIZE, LEVEL, DIRECTION - size and level work, direction not begun
Real metres and level come from the LiDAR. Still to do: put the ground at height 0 when writing out, and set which way is north.

## 8. THE FIX LOOP - works, new 2026-12-21, tried on OUTSIDE only
1. YOU: pick the objects and say what is wrong.
2. CLAUDE: fixes the whole list. Shadow is not touched.
3. YOU: look at a sheet, before and fixed.
4. CLAUDE: puts the fixed file on Shadow.
5. LINE: RealityScan paints it from all the photos. Close its window first.
6. YOU: look. More to fix: back to 1. Good: on to step 9.

## 9. WRITE OUT FOR UNREAL - not begun
The fixed model and its paint leave RealityScan as files (FBX and PNG) at the end of every fix run. Not yet checked: that they arrive in Unreal at true size and the right way up.

## 10. UNREAL: WALK IT AND LIGHT IT - not begun
1. Bring the model in and walk it.
2. Take the daylight out of the paint.
3. Turn day into night and place your own lights.

## WHERE OUTSIDE STANDS NOW
- Steps 1 to 6: done.
- Step 8: round 1 (roofline, windows, splotch) passed your eye. Round 2 (the grass) is being painted.
- Next after the fixes: step 9.

## RULES THAT HOLD AT EVERY STEP
- Your eye decides. A sheet comes before anything is built.
- All the photos go to RealityScan. The picker is offline.
- The LiDAR is as important as the photos.
- A saved project is never saved over. Every run gets a new name.
- One line at a time.

## THE TOOLS AND FILES BEHIND EACH STEP (for Claude and the record)
| Step | Tool or file |
|---|---|
| 1 | The golden capture method (skill) |
| 2 | The Jetson's Point-LIO solve; `photo_pull_v1.py`; `l2_path_extract_v1.py` |
| 3 | `l2_cloud_cut_v1.py`; a plain Windows copy for every second photo |
| 4 | Trajectory: local:1 Euclidean, 0.15 m. LiDAR: Mobile, Exact, From camera pose priors. OUTSIDE's result: `C:\rig\rs\lidar_into_rs_125424\direct_125424_to76s_lidar_aligned.rsproj` |
| 5, 6 | `C:\rig\rs\for_repo_2026-12-21\rs_direct_start_v8.py --job surface` (box step by default). OUTSIDE's result: `C:\rig\rs\direct_125424_to76s_lidar_box15\` |
| 8 | `C:\rig\rs\fix_loop_v1\` (README first); `rs_direct_start_v8.py --job fix`; `C:\rig\rs\fix_125424_round<N>\` |
