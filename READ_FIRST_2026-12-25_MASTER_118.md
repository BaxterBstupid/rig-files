# READ FIRST, 2026-12-25 (Master 20.13.118, written about 5:00 AM with him away)

**CANON (12-23):** we ALWAYS incorporate LiDAR at RealityScan. **CANON (12-25):** "USE THE LIDAR IF LOOKING FOR DIMENSIONS, this is your job to find this." The LiDAR is the ruler; never ask for a tape measure. Safeguard (his caution of 3:20 AM): a ruling over 5 cm is checked against the photos through RealityScan's own cameras before anything is built; no camera is re-aligned by us.

**STATE:** XMAS 114923 is placed, boxed and painted (direct_114923_half_lidar_box15). The fix loop round 1 was FAILS (12-24). Today's FIND measured the cause of the doubles and smears: **the camera priors we hand RealityScan are the L2's positions; the lens is 16.9 cm from the L2 (extrinsic_20260816.yaml). RealityScan's cameras sit 8.6 cm forward of the L2 points (half-way); the photos' geometry sits 9 to 13 cm inside the LiDAR's; the mesh mixes the two skins.** Proof: SIFT features on two walls land within 3 to 4 cm of the LiDAR lines when the cameras are at the calibrated optical centres; +9/-12 cm with RealityScan's; the lens changed by 6 % moves nothing. The two LiDAR takes agree within 1.3 %.

**THE FIX INPUT IS ON SHADOW, UNUSED:** `C:\rig\rs\lidar_into_rs_114923_cam\trajectory_114923_cam.csv` (md5 93c371a3…; 3,461 camera priors at the optical centres; `cam_traj_v1.py`). **HIS WORD FIRST**, on `XMAS_FIND_SHEET_1/2_2026-12-25.jpg`. Then OUTSIDE's exact run from step 10 with that file: new project (`direct_114923_cam_lidar`), Align line (1 h), **pass mark: the v8 camera export shows the cameras moved from the new priors by about 0 forward** (up 5 cm = flip the vertical sign; 16 cm = wrong sign, stop), THE BOX STEP (1 h), his eye.

**Research of tonight:** `RESEARCH_PHOTO_MODEL_SMALLER_THAN_LIDAR_2026-12-25.md` (routes if two skins remain: photos' Enable meshing off; grouping factor up to 10; the plane-fitted room imported).

**Files:** `for_repo_2026-12-25\` (CANON page, cam_traj_v1.py, the two sheets, the research, Master 118). He uploads Masters 116, 117, 118 and the CANON page to the repo himself.
