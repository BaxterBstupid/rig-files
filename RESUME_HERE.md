# RESUME HERE (written 2026-12-03 close) — one command first: the clap on 125927; then the checklist

**Update 2026-12-03, later (read this before the entry below): the clap has been run and it worked.** See `MASTER_PENDING_2026-12-03b_clap_result.md`. On 125927 the photos are on the gyro's clock in two stretches (31.4593 photos per second; 3,505 of 3,584 timed; agreement within 4.9 ms). At +32.5 s the camera node had fallen about a second behind and about 7 photos were lost before it; the clock jumps 216 ms there and 79 photos around the break are left untimed. `clap.py` is now **v1.1** (stretches and breaks; md5 `a0110a8a23ac7491236b89540040b914`), on Shadow in `C:\rig\rs\tools`; the result is `C:\rig\rs\clap_125927_v11.json`. **The first action below is done. Checklist lines 1.1 and 1.2 are done. Next is line 1.3, mine: bundler v7**, reading photo times from the stretches in that file, leaving out untimed photos and the first seconds of the solve; then one command for the operator (1.4, re-bundle). In the Anaconda Prompt on Shadow there is no `Tee-Object`: save output with `> file 2>&1`.

**Read first, in this order:** Master 20.13.89, layer XX: the header, XX-1 (the priorities and the checklist), XX-5 (the camera's clock), XX-9 (the clap), XX-14 (the first action and how to read it). Before any Jetson work: Masters 70 to 74 and `HUD_REVIEW_2026-12-02.md`.

**State.** Jetson benched, **L2 off**. Shadow is up and holds `fusioncap_125927`, its solve and its cloud under `C:\rig\out\r125927\` (verified by MD5). The session reads and writes `C:\rig\rs` on Shadow directly. Nothing has been captured since 12-02. Nothing of the HUD has been changed; nothing new is blessed.

**What was found on 12-03.** The camera node's time stamps count 1/30 s per photo while the camera delivers 31.41 photos per second. On 125927 they ran 7.3 s ahead of the Jetson's clock at the first photo and 12.6 s at the last. The LiDAR and the IMU are steady on the Jetson's clock. **No single time offset fixes this. `C:\rig\rs\rsbundle_125927_v6` is void; do not align it.** The answer chosen by the operator is the clap: photo times found from the motion itself (`clap.py` v1, tested on synthetic recordings only).

**The first action** (Shadow, the `(rigstation)` window, not the SSH window; L2 off; read-only). If the prompt shows `(base)`: `conda activate rigstation` first.

```
python C:\rig\rs\tools\clap.py C:\rig\out\r125927\fusioncap_125927 --out C:\rig\rs\clap_125927.json | Tee-Object C:\rig\rs\clap_125927.txt
```

A minute or two. It saves `clap_125927.json`, `.npz` and `.txt` into `C:\rig\rs`; read them there with the device tools ("done" is enough from the operator). Expect about 31.41 photos per second, a stamp error near +7.2 s at the first photo and +12.5 s at the last, six parts agreeing within 10 ms, VERDICT CONSISTENT. How to read every line: Master 89 XX-14. If it is NOT CONSISTENT, fit again here from the `.npz` (`clap.py <file>.npz --from-cache`) before asking for another run.

**The operator's three goals (12-03), and the order I recommend** (Master 89 XX-1; the full checklist with gates is there):

1. **Phase 1, the clap on the sample we have** (Shadow, no rig): run it (1.1); read it (1.2); bundler v7 built here, taking photo times from `clap.json`, leaving out the first seconds of the solve, choosing photos where the rig turned least (1.3); re-bundle 125927 (1.4); the capped pass, align then `poses`, with RealityScan's rotations as a second witness for the times (1.5). No meshing, cleaning or honing on 125927.
2. **Phase 2, the HUD for a sample by touch** (alongside Phase 1): the three questions open since 12-02, with my defaults if unanswered (2.1); one read-only fingerprint command on the Jetson, compared with the repository's copies in Master 89 XX-7 (2.2); Tier 1 of the HUD review built and tested here (2.3); installed one self-checking line per turn (2.4); the benched trial with the keyboard untouched (2.5). The single camera-first face waits until after the first rigged sample.
3. **Phase 3, the rigged sample**: Jetson on the rig, cable straight in, mirror covered, white balance Manual; **more light** (the operator, 12-03: "I can add more light in the next sample for sure"), shutter by eye on the pad; capture by touch, Golden method, turning slowly; solve; the clap; bundler v7; align.
4. **Phase 4, what is left of the smear**, measured part by part on the new sample; per-photo matching to the LiDAR surface; mesh; the eye.

**The smear is three things** (Master 89 XX-1.3): (a) blur inside a photo = slow turning times shutter time, cured by a shorter shutter and slower turning, which is where more light helps; (b) colour laid in the wrong place because the photo has the pose of another moment, cured by the clap; (c) about 1° of attitude wander in the solve plus cloud noise, cured by per-photo matching and the cloud cleaner, which exist.

**Parked, not to be re-opened without the operator:** the sync light; the hardware trigger; changing the camera node's stamps (the clap reads its frame count); the isolation head (it stays on); Point-LIO settings for the start-up transient; whether the 09-25 "backlog" was this same fault; the form of a live odometry meter.

**Corrections to carry.** GitHub **is** reachable: plain `git clone https://github.com/BaxterBstupid/rig-files` works from these sessions (public repository; the GitHub tool's login and the API do not). The repository holds files the project lacks, among them the HUD scripts and the camera notes of 09-05/06. Leave out the first seconds of every solve downstream (start-up transient, about 2 s). The −0.308 s offset belongs to the old raw camera path only.

**The project's knowledge store** has room for about one more Master after 89 (Master 89 XX-16). Masters 79, 81, 82 and 84 to 88 are also in GitHub and are each contained whole in 89; removing some of those copies from the project would free the room. The operator's decision; nothing was removed.

**Rules that bit today.** Test a claim about access before repeating it. A time stamp is not a time until checked against another clock. Every command names its machine and its window. PowerShell takes no `&&`. Save a command's output where the session can read it. A tool that loops must be shown unable to loop for ever before it is handed over. One command per turn. L2 off until a clear command. Image settings are the operator's, by eye.

---
*Previous RESUME entries follow as written.*

# RESUME HERE (written 2026-12-02 close) — one command first: the odometry check, v1.1

**Read first, in this order:** Master 20.13.88 (layer XIX: header, XIX-0, XIX-4.5a, XIX-8, XIX-9), then `HUD_REVIEW_2026-12-02.md` and `ODOMETRY_STATUS_2026-12-02.md` if the session goes on to the HUD. Before any Jetson work beyond the first command: Masters 70 to 74.

**State.** Jetson benched, **L2 off**. The dry run of 12-02 worked end to end: `fusioncap_125927` on the SSD (116.56 s, full rates), solved offline, top-down passed the operator's eye. Shadow was still down at last word. Nothing of the HUD has been changed; nothing new is blessed.

**The first action** (Jetson terminal, L2 off, read-only). Operator, 12-02: "Lets start with this script next session."

Give the operator, in one code block and unchanged, the single line stored in the project as **`claude/odom_check_v11_install_line.txt`** (7,213 characters; file md5 `cb6fc37b467cbe037a350e1404033253`). Read it with `project_read`; do not retype or rebuild it. It installs `~/odom_check.py` v1.1 (md5 `4e52119c62f2c56fdc3019b6061cda78`), prints "PASS odom_check.py v1.1 installed", runs it on `/mnt/rigdata/resolve_fusioncap_125927_stock`, and saves `~/Desktop/odom_check_125927_v11.txt`. The operator pastes the output.

**Why.** Version 1 found no holes and good short-term rotation (0.35°), but during the 14 s standstill at the start the solve moved 30 cm and turned 12.7° while the gyro read still. Either the solve jumped or wandered at start-up, or the rig really moved slowly and v1 hid it. v1.1 tells the two apart. How to read its output: Master 88 XIX-9.

**Ask with it** (one question): in the first seconds after the capture was started on 12-02, was the rig already held, or still being picked up or settled?

**Do not** declare odometry solved, or design the odometry meter, before that result is read.

**After it, in order** (Master 88 XIX-8):
1. Read the result; decide what the start-up finding means.
2. One read-only gather on the Jetson: `~/rig_stop.sh`, `~/rig_start.sh`, `~/reset_odom.sh`, and the screen's resolution.
3. The operator's choices, asked on 12-02 and not yet answered: a true-size mock-up of the single camera-first face for the Waveshare; the form of the meter when there is no live solve; how a capture was stopped on the rig before.
4. Build and test here, then onto the Jetson one self-checking line at a time: the five script changes (HUD review section 5, Tier 1) and the face.
5. A benched trial with the keyboard untouched, before the rig.
6. Shadow when it is back: transfer, zip 11-29b, `rosbags`, one capped pass of 125927.

**What the operator settled on 12-02.** The camera leads the LiDAR; the HUD follows from that. On the pad, Hue, Sharpness, Backlight and Powerline go to a second page. The odometry meter is to be integrated, after odometry is confirmed.

**Rules that bit today.** Read the thing before advising on it. A check must not take its reference from the period it is testing. One command per turn. L2 off until a clear command. Files onto the Jetson only as a self-checking line tested here first. Image settings are the operator's, by eye.

---
*Previous RESUME entries follow as written.*

# RESUME HERE (written 2026-12-01) — the dry run, on the bench, is next

**Read first, in this order:** Master 20.13.87 (layer XVIII), then Masters 70 to 74 (triad, camera gates, pad, profile), then `SAMPLE_METHODS_REVIEW_2026-12-01.md`. The method for the sample is settled there. **Do not redesign it, and do not diagnose from scratch before checking the Masters.**

**State.** Jetson benched, L2 off. Rig Check green (11-29). `~/capture_raw.sh` v1 installed, never run on live sensors. Camera pad works: picture, save and load proven today. **No camera profile is active** (the test one is set aside as `~/arducam_profile.json.test_20261201`). Shadow is down until 12-02. No capture is on record since late September.

**Before anything:** camera cable straight into the Jetson, **no 8 ft extension** (the extension is today's "no camera feed"; Master 73 V-B). If the camera is ever silent again: `~/cam_preflight_gate.sh` first, then `journalctl -k -n 20 --no-pager`.

**The dry run** (60–90 s; one command per turn; chat on the phone from step 3):
1. `~/camctl_launch.sh` → shutter and white balance by eye → Lock for capture → Save profile → close the pad.
2. `cat ~/arducam_profile.json`
3. Chat to the phone; close every browser on the Jetson.
4. Power the L2; wait 15 s.
5. Terminal A: `~/rig_start_compressed.sh` (leave running). Expect "COMPRESSED BRINGUP DONE".
6. Terminal B: `~/capture_raw.sh`. After "MOVE NOW": tip down, tip up, a short slow walk within cable reach, back to the start, still 15 s.
7. **One** Ctrl-C in terminal B. Expect "STOP 4/4: SUCCESS" and rates near 12 / 251 / 27 Hz.
8. Stop Rig, then **L2 off**.
9. `grep storage_identifier /mnt/rigdata/fusioncap_<stamp>/metadata.yaml`
10. Nothing else running: `~/resolve_pointlio_v2.sh /mnt/rigdata/fusioncap_<stamp> stock 0.5`
11. On 12-02 with Shadow: transfer, sharpness, time offset, top-down for the eye.

**If a step fails:** stop, paste or photograph what it printed, L2 off. The failure is the finding.

**After the dry run:** corrected capture card and `capture_raw.sh` v1.1 (owed by me); capture slot pointed at the raw script for touch start; mirror cover; Jetson back on the rig; then the room sample in two short passes.

**Rules that bit today.** Read the Masters before acting on a surprise (Master 68, P4). One command per turn. No browser on the Jetson during a capture. Files onto the Jetson as a self-checking line, never a download.

---
*Previous RESUME entries follow as written.*

# RESUME HERE (written 2026-11-29 night close) — the Jetson is prepared; next: camera pad test, then the capture

**Read first:** Master 20.13.86 (layer XVII), then the capture plan `CAPTURE_PLAN_same_room_2026-11-29.md`.

**State.** L2 was off all session; nothing captured. On the Jetson: SSH active, SSD 582 G free, **Rig Check ALL GREEN**, `~/capture_raw.sh` v1 installed (md5 `515ea570…`; raw streams only, no live Point-LIO; refusal proven with the L2 off; live sensors not yet; not blessed; start it from a terminal), camera pad repaired but not yet launched, no camera profile saved (by design: dial by eye on capture day, Lock, Save profile). Solve with `~/resolve_pointlio_v2.sh` by name. Shadow was offline: transfer test, zip 11-29b and the `rosbags` check are still open. Shadow's latest model is unchanged (`S4_mesh_pl2_clean_photostex`); the operator's eye has not ruled on it.

**First action** (Jetson terminal, L2 OFF): connect the camera's USB, then
```
ls -la /dev/arducam
```
Then launch the pad and confirm a live preview; then establish how `rig_start_compressed.sh` is launched (the kiosk's START buttons do not run it). Full order: Master XVII-8.

**Rules that bit today.** Files go onto the Jetson as one self-checking gzip+base64 line, never a download or a paste of script text. Jetson commands go in a regular terminal. No browser on the Jetson during a capture: the chat goes to the phone. One command per turn.

---
*Previous RESUME entries follow as written.*

# RESUME HERE (written 2026-11-29 close) — sample 130955 is at its limit; next is a new sample of the same room

**Read first:** Master 20.13.85 (layer XVI). It folds in `MASTER_PENDING_2026-11-28_cloud_findings.md` and corrects Masters 84 and 82.

**State.**
- Latest model: `C:\rig\rs\out_130955\S4_mesh_pl2_clean_photostex.rsproj` (5.34 M triangles). Video: `C:\rig\rs\room_130955_lens_centre_walkthrough_2026-11-29.mp4`. Shape clearly better than 11-27; colour slightly better; not usable yet. **The operator's eye has not ruled on it.**
- Found this week: the shape limit is the LiDAR cloud (2 cm point noise + surfaces at a glancing angle reading 2.5–8 cm too close); RealityScan reads the sidecar's vertical lens centre in width units (fixed).
- What is left on 130955 comes from how it was walked, not from processing.

**Update 2026-11-29, evening (Jetson prep):** see `MASTER_PENDING_2026-11-29_jetson_prep.md`. On the Jetson, L2 off: SSH active, SSD 582 G free, Rig Check ALL GREEN (six swept kiosk files restored from the vault). **`~/capture_raw.sh` v1 installed** (md5 `515ea570…`; raw streams only, no live Point-LIO; refusal proven with the L2 off; not yet proven on live sensors; not blessed; start it from a terminal). Camera pad repaired (server was swept off the Desktop; now `~/camctl_server.py`), not yet launched. No camera profile is saved: dial by eye on capture day and press Save profile. Solve with `~/resolve_pointlio_v2.sh` by name (`~/resolve_pointlio.sh` is an older file). Shadow was offline: transfer set-up, zip 11-29b and the `rosbags` check still to do. On the Jetson, files go over as a self-checking gzip+base64 line, never a download or a paste of the script.

**Before the next sample, in this order** (Master XVI-19):
1. **Transfer set-up**, Jetson on, **L2 off**, one command at a time: direct Tailscale connection, one small file pulled to Shadow with `scp`, checksum. Connect `C:\rig` to the Claude session.
2. On Shadow, extract the tools zip that is already there (PowerShell, one line):
   `tar -xf C:\rig\rs\rs_tools_update_2026-11-29b.zip -C C:\rig\rs\tools`
   then `python C:\rig\rs\tools\test_rs_merge.py` (expect 137 PASS) and `python C:\rig\rs\tools\rs_photolidar.py --selftest`.
3. The capture: `CAPTURE_PLAN_same_room_2026-11-29.md`. Golden Capture Method gates unchanged.
4. **First processing step on the new capture: measure the time offset** (`align --priors draft`, then `poses`). −0.308 s belongs to the old raw-camera pipeline. Then `rs_bundle_v6.py --tau <measured>`.

**Not done:** `rs_bundle_v6.py` has never read a real bag (its bag reader is v5's, unchanged; the test uses a synthetic capture). The cloud cleaner is still sandbox prototype code. The viewer page still shows the 11-27 model. GitHub is behind (Masters 78, 80, 83–85, zips since 10-09d).

**If Claude is installed on the Jetson:** closed during capture and solve; one command at a time; L2 off until a clear command; that session reads this file and Master 85 first.

**Rules in force.** Unchanged. RealityScan GUI closed before any headless stage (File → Exit, don't save). One command per turn; no `&&` in PowerShell.

---
*Previous RESUME entries follow as written.*

# RESUME HERE (written 2026-11-28, session stopped part-way) — the cloud is the shape limit; finish the cleaner in the sandbox

**Read first:** `MASTER_PENDING_2026-11-28_cloud_findings.md`. It corrects Master 84 and Master 82 and holds today's measurements. Master 20.13.85 is not written yet.

**State.** Nothing was run on Shadow today. Yesterday's model (`S4_mesh_pl_photostex`) is unchanged and still the latest.
- **Withdrawn:** "shape from all 900 LiDAR positions". The 900-position and 245-position models have nearly the same shape (`shape_900_vs_245_2026-11-28.jpg`).
- **The shape limit is the LiDAR cloud.** Part A: the L2's own point noise, about 2 cm, same standing still as moving; it averages out (random halves agree to about 2 mm). Part B: double layers of 2–10 cm that depend on where the rig looked from.
- **Found:** a surface hit at a glancing angle reads 2.5–8 cm too close to the sensor. Correcting by that measured law takes the far floor from 33 to 15.5 mm spread and the far ceiling from 28 to 13 mm.
- **Open:** from the start/end viewpoint, surfaces near the rig still disagree by 3–9 cm. Cause not known.
- **Not finished:** the "look consensus" step (align every separate look at a patch onto the consensus of all looks). No result yet.

**Update 2026-11-29:** the look consensus works (pending note section 11) and the cleaned cloud is on Shadow at `C:\rig\rs\clean_130955\cloud_clean.ply`. Next: the `lidar` stage on it (tag `_pl_clean`), then `mesh`, then the eye. Commands are in section 11.

**Update 2026-11-29, later:** both stages ran. `S4_mesh_pl_clean_photostex` = 5.33 M triangles (3.40 M before). Shape clearly better (ceiling, walls, sofa), colour about the same, mirror and far-room holes worse (pending note section 12). Waiting for the operator's eye on the video and the comparison pictures. Candidates after that: re-run `rs_photolidar` against the new surface; holes and mirror; build `cloud_snap.py` v2.

**Update 2026-11-29, last:** found that RealityScan reads the sidecars' vertical lens centre in width units; our tools wrote height units, so every photo's colour was placed about 15 px (1 degree) off since October (pending note section 13). `rs_photolidar.py` v1.1 fixes it; zip `rs_tools_update_2026-11-29.zip` is on Shadow. Next four commands are in section 13 (residecar, align `_pl2`, lidar `_pl2_clean`, mesh). Before the next sample: section 14 (transfer set-up, `rs_bundle_v6.py`, capture plan).

**Update 2026-11-29, close:** the lens-centre fix ran (`_pl2_clean`, pending note section 15): align 70,743 points at 0.76 px median, offset against the photos gone, colour now on the right shapes; the gain is small at room scale. Latest model: `S4_mesh_pl2_clean_photostex` (5.34 M triangles). This sample is at its limit. Next is section 14: transfer set-up, `rs_bundle_v6.py`, capture plan; and Master 20.13.85 is owed.

**First action next session (as written 11-28): nothing on Shadow.** In the sandbox: restore the prototypes if the sandbox was reset (read `C:\rig\rs\cloud_prototypes_2026-11-28.zip` and `rsbundle_130955_v3\cloud_color.ply` from Shadow), then pending-note section 10: finish and score the look consensus, smooth, render depth views, make the cleaned cloud here and write it to Shadow. Then two existing stages, one command per turn (`lidar --from S1_align_pl.rsproj --cloud <cleaned cloud>` on a new tag; `mesh --texture-from photos`), and the eye. The tool (`cloud_snap.py` v2) is built only if the eye passes.

**Rules in force.** Unchanged from the entry below. RealityScan GUI closed before any headless stage (File → Exit, don't save).

---
*Previous RESUME entries follow as written.*

# RESUME HERE (written 2026-11-27 night close) — shape next: 900 LiDAR positions, colour from the 245

**State (Master 20.13.84, XV).** The photos are matched to the LiDAR surface one by one by a script (`rs_photolidar.py` v1): mismatch through the surface 29.6 → 2.4 px on held-out matches, 245 sharp photos written to `out_130955\images_pl\`. RealityScan with exact priors agrees: 273 points per photo at 0.97 px median, one piece, LiDAR frame (`S1_align_pl`). Merge (490 cameras) → mesh → `S4_mesh_pl_photostex.rsproj`, 3.40 M triangles. It reads as the room; colour is mostly where it belongs. What is left is mainly shape: ragged arch, lumpy furniture, holes in doorways, a ceiling tear — the shape came from 245 LiDAR positions, not 900. Operator: "It moves well" / "Okay, good work." Not usable yet.

**See it.**
- Model page (walks by itself; has a Full-detail video button): https://claude.ai/artifact/J9xXaukTZvwByHD6joYyRy
- Video page: https://claude.ai/artifact/MPLXDeejibbn2fGj8pF4XQ
- MP4 on Shadow: `C:\rig\rs\room_130955_full_detail_walkthrough_2026-11-27.mp4`

**First action.** Nothing to run on Shadow yet: the tools there are current (zip d, 137 PASS; zip e, selftest PASS). If RealityScan is still open: File → Exit, **don't save**. The next stage is built and tested in the sandbox first, then one command:

1. **Shape from all 900 LiDAR positions, colour from the 245 matched photos only** (Master XV-I item 1). Expected: the ceiling tear closes; first true answer on triangle count.
2. Then what limits the shape, one variable per run: LiDAR view size (480 × 300 now), Normal vs High detail, cloud density, snap band. Why the texture is 8192² when 16384 is allowed.
3. Rig constants into `rs_bundle.py` (tau −0.308 s, mounting rotation, lens 16.30 mm with k1 / k2, camera-centre offset +0.024 / −0.050 / −0.104 m), then re-bundle from the bag on the Jetson.

**Do not re-mesh** `S2_lidar_snap.rsproj` / `S4_mesh_snap_photostex.rsproj` (Master XIV-G item 4).

**How results are checked.** Views and walk-throughs rendered here from the exported model. Never a texture sheet; not the RealityScan viewport (it shows an interior from outside). To open a project in RealityScan, pick the **file** `…\S4_mesh_pl_photostex.rsproj`, not the folder of the same name.

**Rules in force.** GUI closed before any headless stage (File → Exit, don't save). One command per turn; commands with `&&` in the Anaconda Prompt. A stage reads a saved project and writes a new one (ADR-005); every lidar run has its own cloud folder. Tools update in place; the suite is the gate; a stage that changes nothing must FAIL loudly. Before going further on any result: is it the room and not a still, does it scale, is this step the photo-to-LiDAR match or a side step. The eye is the ultimate arbiter.

---
*Previous RESUME entries follow as written.*

# RESUME HERE (written 2026-11-27 close) — more triangles, less smear

**State (Master 20.13.83, XIV).** The smear was time. The bundle gave every photo the SLAM pose from 0.488 s too late (bundle tau +0.180 s, measured −0.308 s); at this capture's turn rate that aimed the photos a median 16° off. Measured from RealityScan's own photo solve (`poses` stage, `out_130955\tau_draft\tau.json`, CONSISTENT, spread 0.002 s). With the poses re-timed and a 2.3° camera–LiDAR mounting rotation applied, the usual merge + mesh gave `S4_mesh_retime_mount_photostex.rsproj`: 3.78 M triangles, LiDAR shape, photo colour. It is the room, in the right place and scale, and it is soft. Operator on the 3D view: "great progress." Not usable yet.

**First two commands** (Shadow, **Anaconda Prompt** — not PowerShell, which rejects `&&`; RealityScan GUI closed; paste once):
```
tar -xf C:\rig\rs\rs_tools_update_2026-11-27d.zip -C C:\rig\rs\tools && python C:\rig\rs\tools\test_rs_merge.py
```
Expect `137 checks, 0 failed -> PASS`. This installs the fix that gives every LiDAR import its own folder. Then:
```
robocopy C:\rig\rs\rsbundle_130955_v3\images C:\rig\rs\photos_130955 *.jpg
```
Plain copies of the 900 photos (381 MB). The session's link to Shadow cannot read the hard-linked originals. Robocopy's exit code 1 means "files copied" — that is success.

**Then the work, in this order (Master XIV-J):**
1. Per-photo matching to the LiDAR surface, built and scored in the sandbox on 130955 first. This is the destination: the smear is the photo-to-LiDAR mismatch.
2. Texture only from sharp photos (the 142 that fell out of the refine block are the blurred ones).
3. More triangles: test what limits geometry one variable at a time (LiDAR view size, High detail, cloud density, snap band); 16k or several texture sheets.
4. On the Jetson, when the above shows a gain: `rs_bundle.py --tau -0.308` with the mounting rotation on the bag (exact poses, re-coloured cloud).

**Do not re-mesh** `S2_lidar_snap.rsproj` / `S4_mesh_snap_photostex.rsproj` (10-09): their LiDAR views were overwritten by today's import (Master XIV-G item 4). Their exported FBX and texture are intact.

**How results are checked now.** I read the exported model from Shadow and render views from positions the rig stood in, plus a 3D viewer page. Never judge the flattened texture sheet: it looks like a collage for any model.

**Rules in force.** GUI closed before any headless stage (File → Exit, don't save). One command per turn. A stage reads a saved project and writes a new one (ADR-005); every lidar run now has its own cloud folder. Tools update in place; the suite is the gate; a stage that changes nothing must FAIL loudly. Before going further on any result: is it the room and not a still, does it scale, and is this step the photo-to-LiDAR match or a side step. The eye is the ultimate arbiter.

---
*Previous RESUME entries follow as written.*

# RESUME HERE (written 2026-10-09 close) — mesh the snapped merge, then the eye

**State (Master 20.13.82, XIII).** The cloud's fuzz was measured: core σ 17–26 mm on every wall/floor/ceiling with parallel copies 2–5 cm apart = translation drift between passes of the offline solve (walls square to 3°). `cloud_snap.py --snap-band 0.05` put 74.4 % of the points exactly on 16 planes (`C:\rig\rs\snap_130955\cloud_snapped.ply`); furniture untouched. The LiDAR stage on that cloud, reusing the 10-08 photo-only S1, **MERGED**: `S2_lidar_snap.rsproj`, Component 0 (1) = 1800 cameras, 666,534 points, LSP frame check 0.000 m. The recipe reproduced on a second cloud. Tools on Shadow: rs_merge v8 with `--from / --mesh-from / --texture-from / --cloud` (suite 70 PASS, `rigstation`); `cloud_snap.py` v1.1 and `planar_shell.py` (`fusion` env).

**First command tomorrow** (RIGSTATION, `C:\rig\rs\tools`, GUI closed; set `B`/`O` first in a new window: `set "B=C:\rig\rs\rsbundle_130955_v3"` then `set "O=C:\rig\rs\out_130955"` on separate lines):
```
python rs_merge.py %B% %O% mesh --from %O%\S2_lidar_snap.rsproj --tag _snap --texture-from photos
```
~10 min → `S4_mesh_snap_photostex.rsproj`, `S4_room_snap_photostex.fbx`, gate PASS expected, guard line "texture … different" (the base-tag baseline `S4_room_snap.fbx` does not exist, so the guard will simply find nothing to compare — that is fine).

**The eye.** RealityScan → open `C:\rig\rs\out_130955\S4_mesh_snap_photostex.rsproj` → double-click Model 1 → untick Cameras → Model Render **Solid**, stand at the fireplace wall → `4Mesh_snap_mantel_solid.png`; **Color/Texture** same spot → `4Mesh_snap_mantel_tex.png`; then arch, windows, top-down. Into Project Files, "new screenshots".

| what you see | meaning | next |
|---|---|---|
| flat walls in Solid + pale-blue readable texture (mirror frame, mantel edge) | chain proven; only solve quality remains | UE 5.8 import (Uniform Scale 100, Nanite ON, Lightmap UVs OFF, two-sided); then the solve |
| flat walls, texture still smeared | photos carry the same 2–5 cm pose drift and misregister across passes | the solve is the fix (GLIM loop closure / tighter Point-LIO); `cloud_snap` core σ is now the metric |
| still rippled | unsnapped 26 % dominates, or LSP depth coarseness | `--snap-band 0.08` second data point; `lasNoiseProfile` experiment; then the solve |

**Rules in force.** GUI closed before any headless stage (File → Exit, don't save). Never a New Scene while a saved project holds an aligned block (ADR-005). Tools update in place; the sandbox suite is the gate; a stage that changes nothing must FAIL loudly. Dated zips, `tar -xf … -C C:\rig\rs\tools`. The eye is the ultimate arbiter.

---
*Previous RESUME entries (2026-10-09 ~17:00, ~12:00; 2026-10-08) are preserved in Master 20.13.81/82 session logs and the earlier RESUME text below.*

# RESUME HERE (written 2026-10-09 ~17:00) — the eye FAIL is root-caused; next move is on the cloud

**Where we are (banked in Master 20.13.81, XII).** THE MERGE holds (one component, 1800 cams, 0.000 m both sides). The mesh of it FAILS the eye on both counts, and the two were split the same day with three headless meshes of the same project:
- Geometry is rippled (uniform cm-scale sandpaper on every surface, Solid render). Photos alone give 905 K triangles of wisps — they cannot carry geometry. **The LiDAR is the geometry; the ripple is the cloud's surface noise.**
- Texture is a grey smear. Not LiDAR colour (LSP texturing weight is 0.01 by default; photos-only texture = same smear). It is sharp, colourful photos averaged across rippled geometry.
- RealityScan is not the suspect. The recipe stays; add `--texture-from photos` to the mesh step.

**Facts that cost a run each (now in the emulator):** `-selectImage` regex must be `g/…/` — a bare pattern is a path and silently selects nothing; so every earlier `lidar` run locked zero photos (the merge held on priors alone — lineage correction). `-enableMeshing` / `-enableTexturingAndColoring` act on the selection. Mesh stage has `--from`, `--mesh-from`, `--texture-from`, and fails if the FBX/PNG is within 0.5 % of the baseline.

**Files on Shadow `C:\rig\rs\out_130955\`:** `S4_mesh_georef.*` (baseline), `S4_mesh_georef_photosmesh_photostex.*` (905 K wisps), `S4_mesh_georef_photostex.*` (LiDAR mesh, photo texture), now also `S2_lidar_snap.*`. Screenshots of the eye in Project Files (2026-10-09 103210 … 165116, `1bMesh_georef_mantel_solid.png`).

**Rules in force.** GUI closed before any headless stage. Never a New Scene while a saved project holds an aligned block (ADR-005). Tools update in place; the sandbox suite is the gate. The RealityScan project file is the unit of progress. The eye is the ultimate arbiter.
