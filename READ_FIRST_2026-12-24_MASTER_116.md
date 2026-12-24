# READ FIRST, 2026-12-24 (Master 20.13.116, written 1:55 PM at the day's end; Shadow shutting down)

**CANON (his words, 12-23): "We ALWAYS incorporate LIDAR at REALITY SCAN, this is a hard and solid rule: we ALWAYS USE LIDAR. This is canon."** No take goes into RealityScan without its L2 path and cloud.

## Where it stands
- **The take of record is XMAS 114923 (3:44)**, captured 12-24 with the LiDAR tile live. OUTSIDE's exact run (`OUTSIDE_RUN_EXACT_FOR_THE_NEW_CHRISTMAS_ROOM_2026-12-24.md`) is done through **step 11**: the RealityScan project `C:\rig\rs\lidar_into_rs_114923\direct_114923_half_lidar.rsproj` holds 3,489 photos (every second; f 15.9mm every row), the trajectory (3,461 rows) and the LiDAR import (3,461 scans). Saved by him 1:49 PM.
- **Next: step 12, Align** by the line that saves itself (Master 116 XLVII-8; compare with the 12-23 line in the ledger first). Forecast: one Component 0 with photos and scans. If RealityScan runs out of memory (err 5906), every THIRD is the fallback.
- **The full Master is `MASTER_REFERENCE_20_13_116_.md`** (chat; Shadow `for_repo_2026-12-24\` if the commit landed before shutdown; he uploads it to the repo at the start of the next session). Layer XLVII is the day; 115 and earlier verbatim below it.

## The two notes he asked for
- **The solver not trusted (XLVII-5).** The blur verdict for XMAS is GO AGAIN (21 holes, 80 % of frames marked blurry). His ruling, verbatim: "This was a very ambitious take. I am wary of the solver because of past issues and throwing out everything because of guidlines and faulty identification of blurs and smears (we lost a lot of useable data) and we can rectify this is RS and UE." The verdict is a flag, not a lock; nothing of ours thins by blur; every second by COUNT only; if the blur shows, the fix is in RealityScan and Unreal.
- **The trail cut is 0.3 m (XLVII-6).** 0.8 m (OUTSIDE's) was shown on the sheet to take 34 % of the cloud, the feet of the walls he walked beside and the furniture ("I'm more interested in the detail and furniture in the room"). 0.3 takes 10 %, mostly floor. The 0.8 build is discarded. To go back: `l2_traj_build_v1 --every 2 --trail <R>`; the trajectory file is the same whatever R.

## Also today
- The L2 tile fix (capture_raw v1.2 keeps a monitor Point-LIO; face v0.1.9 starts it) and **face v0.1.10: the tile follows the rig** (three.js in the browser, FOLLOW / ROOM, finger swing and pinch, STOP 300 x 64 at the right). His eye: "follows the action." Open: the red-to-green rule is a relative ranking (least-measured 30 % red, most-measured 30 % green); he will judge it on a quick sample.
- The LIDAR CHECK of XMAS and the L2 PATH AND CLOUD sheets are in `for_repo_2026-12-24\` and the chat.
- Lesson: a line listing hundreds of values goes to him as a .ps1 to run, never as text to copy (the typed "..." stopped the photo pull twice).
