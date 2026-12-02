<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.88, 2026-12-02 close) *****       -->
<!-- Additive layer on 20.13.87 (Stone Clause: nothing lost; 87 is verbatim below).       -->
<!-- NEXT = ONE COMMAND: odom_check.py v1.1 on today's solve (Jetson, L2 OFF, read-only). -->
<!--   The exact line is the project file claude/odom_check_v11_install_line.txt          -->
<!--   (script md5 4e52119c62f2c56fdc3019b6061cda78). Operator, 12-02: "Lets start with   -->
<!--   this script next session." Hand it over from that file, unchanged.                 -->
<!-- THREE THINGS HAPPENED ON 12-02:                                                      -->
<!--  1. THE FIRST CAPTURE SINCE SEPTEMBER, AND IT WORKED END TO END ON THE JETSON.       -->
<!--     fusioncap_125927 (benched dry run, 116.56 s): 12.0 / 251.1 / 30.7 Hz, offline    -->
<!--     solve clean, top-down passed the operator's eye. Photos dark by his own choice.  -->
<!--  2. THE HUD CANNOT TAKE A RAW CAPTURE BY TOUCH. Pre-Flight, Rig Check and the pad    -->
<!--     are sound; the Rig Kiosk still belongs to the old pipeline (raw camera, live     -->
<!--     solve), and nothing on any screen can end a capture. OPERATOR'S PRINCIPLE:       -->
<!--     "the camera LEADS the LIDAR". The kiosk is the LiDAR-leads HUD; the pad is the   -->
<!--     first piece of the camera-leads one; the second piece was never built.           -->
<!--  3. ODOMETRY: SOLVED AT THE GROSS LEVEL, NOT CONFIRMED AT THE FINE LEVEL. First run  -->
<!--     of the new check: no holes, short-term rotation good (0.35 deg), BUT during the  -->
<!--     14 s start standstill the solve moved 30 cm and turned 12.7 deg while the gyro   -->
<!--     read still. Cause not known: v1 could not tell a start-up fault of the solve     -->
<!--     from a real slow movement of the rig. v1.1 can. DO NOT BUILD ON THE ODOMETRY     -->
<!--     METER, OR DECLARE ODOMETRY SOLVED, BEFORE THAT RESULT IS READ.                   -->
<!-- ALSO MEASURED: at the 1/30 s shutter, today's turning smeared the moving frames by a -->
<!--   median 7.8 px (p90 23.6). The shutter is the operator's call, by eye, on the pad.  -->
<!-- NOTHING IS BUILT YET FOR THE HUD. Five script changes are proposed (XIX-3.5 Tier 1); -->
<!--   a single camera-first face for 1024x600 is proposed and not ratified (XIX-3.8).    -->
<!-- CORRECTION TO 87: Pre-Flight does not start the rig. It only prints the name of      -->
<!--   rig_start_compressed.sh. No touch control starts the compressed start-up.          -->
<!-- L2 OFF at the close. Shadow still down at last word. Jetson benched.                 -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  20.13.88 — THE DRY RUN WORKED; THE HUD REVIEWED; THE CAMERA LEADS; ODOMETRY CHECKED AND ONE FLAG RAISED (2026-12-02)
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

One session on the benched Jetson, chat in the Jetson's browser except during the capture and the solve. The L2 was on only for the dry run. Shadow was down all day.

## XIX-0. THE SESSION IN ONE TABLE

| # | what | result |
|---|---|---|
| 1 | Camera pad: set by eye, Save profile | `~/arducam_profile.json` saved 12:26:55: exposure Manual, 334 (1/30 s), gain 100, gamma 95, brightness 0, white balance Auto |
| 2 | `~/rig_start_compressed.sh` | passed its gates: LiDAR 12.010 Hz, camera 31.724 Hz, "anchored capture clock", "COMPRESSED BRINGUP DONE" |
| 3 | `~/capture_raw.sh` v1, first run on live sensors | "STOP 4/4: SUCCESS". `fusioncap_125927`, 116.56 s, 795 MB. LiDAR 1,398 msgs 12.0 Hz; IMU 29,271 msgs 251.1 Hz; camera 3,584 msgs 30.7 Hz. `storage_identifier: sqlite3` |
| 4 | Stop Rig, camera node stopped by hand, **L2 off** | clean |
| 5 | `~/resolve_pointlio_v2.sh /mnt/rigdata/fusioncap_125927 stock 0.5` | SUCCESS, 0 warnings. `resolve_fusioncap_125927_stock_scans.pcd`, 90,447,133 B, 2,826,465 points |
| 6 | `top_down.py` on the Jetson → the eye | operator: "It is fairly accurate. The walls and the furniture look solid, there is more clutter than before (the holidays) but overall a good top down." |
| 7 | `contact_sheet.py` v1 on the Jetson → the eye | operator: "somewhat sharp … some of it is surprisingly sharp given the conditions." Dark interior, clipped windows, blue cast in some frames |
| 8 | Operator's question: keep this sample, or a full unbenched sample using the HUD on the Waveshare? | "For that to happen you need to look over the HUD: and all its steps: Rig Kiosk, Rig Check, Pre Flight and Camera Pad." |
| 9 | HUD review: 23 files gathered from the Jetson, read; both faces drawn here at 1024×600 | XIX-3. The HUD cannot take a raw capture by touch |
| 10 | Operator's principle and instructions | the camera leads the LiDAR; four pad controls to a second page; integrate the odometry meter, but confirm odometry first |
| 11 | Odometry: the record read; `odom_check.py` v1 built, tested, run on the Jetson | XIX-4. One flag at the start standstill; v1.1 built and tested, not yet run |
| 12 | Operator: "Lets start with this script next session, write the Master." | this Master; RESUME_HERE |

## XIX-1. THE DRY RUN (the sequence of Master 87 XVIII-5, steps 0 to 11)

Every step ran as written, on the bench, camera cable straight into the Jetson. It is the first capture on record since late September, and the first ever taken with the shutter locked, with raw-only recording, and solved offline from the start.

**Proven today, on live sensors** (each was "not proven" in XVIII-5):

- `rig_start_compressed.sh` brings both sensors up and its hard gates pass.
- `capture_raw.sh` v1: pre-flight, the recorder in its own process group, the 15 s countdown, one Ctrl-C, the bag closed, the counts read from the real `ros2 bag info` text, the three rates.
- Raw-only recording holds the sensor's full rates on the Jetson: 12.0 / 251.1 / 30.7 Hz. The archive captures taken with the live solve recorded the LiDAR at 1.4–8.6 Hz (Master 79 X-A).
- `resolve_pointlio_v2.sh` solves a bag that has no live-solve topics in it. Solve log: stock launch (`use_imu_as_input False`, `init_map_size 10`, `filter_size_surf 0.1`, `filter_size_map 0.1`), "IMU Initializing: 100.0 %".
- A floor plan and a contact sheet can be made on the Jetson with no ROS tools, so the eye can rule while Shadow is down.

**The cloud.** 2,826,465 points. Extent x −7.79…6.81, y −7.50…13.84, z −1.37…2.42 m; the middle 98 % of points lie in x −3.93…4.02, y −5.19…8.02, z −1.19…1.55. Top-down 12.4 × 15.1 m: single-line walls, square corners, several rooms seen through openings.

**The operator on the sample:** "From my point of view it was physically an OK sample. The couch area is brightest because the L2 lingered on that the longest. This is a BENCHED SAMPLE, so I am limited by the length of the USB cable."

**Gaps the run showed.**

- `rig_stop.sh` does not stop the camera node; it had to be stopped by hand before the solve. The solve script refuses to start while it runs.
- `capture_raw.sh`'s closing hint names `resolve_pointlio.sh`; the script to use is `~/resolve_pointlio_v2.sh`. No `storage_identifier` check in it yet. Both are in v1.1 (XIX-3.5).
- The whole chain needed a keyboard: two terminals, Ctrl-C, Enter.

## XIX-2. THE CAMERA ON THE DRY RUN

- **What was set.** The operator tried Lock for capture (1/50 s, 5000 K, gain 0: preview dark), then Auto ("seems fine"), then chose by eye: "I have 1/30 full gain and a decent picture, a bit dark, but well see for the sample." White balance was left on Auto.
- **What the photos show** (`contact_sheet.py`: 3,584 frames over 114.1 s; 12 evenly spaced frames, whole and as 1:1 centre crops). Brightness on a 0–255 scale: lowest 19, middle 33, highest 87. No heavy smear in the 12 frames. Windows clipped. A blue cast in the frames looking into the beamed room (54, 70, 88 s), as expected with white balance on Auto. Frames taken standing still are no sharper than the moving ones.
- The sheet's sharpness number (variance of the Laplacian) was not meaningful here: still frames scored lowest. At this light level it measures noise and scene content. Do not gate on it for dark captures.
- **The operator's framing:** "this sample reflects a real world sample as far as darkness goes: we will not always have the lighting we need to sample, so this may be a good exercise in making non ideal conditions work." And: "We really didnt calibrate the exposure for the room, it was high contrast and I did it knowing that it was an imperfect sample."
- **Measured later the same day** (XIX-4.5a): at 1/30 s the turning of this walk smears the moving frames by a median 7.8 px, 23.6 px at the 90th percentile. Smear in pixels = turn rate × shutter time × about 15 px per degree. This is arithmetic on the gyro, not a prescription; the shutter is set by eye on the pad.
- **Levers not yet tried:** the camera's own gamma and backlight controls; stop-and-go with a longer shutter at the stops; brightened copies of the photos for matching on Shadow; white balance on Manual.

## XIX-3. THE HUD REVIEW (banked whole from `HUD_REVIEW_2026-12-02.md`)

Section numbers inside this block refer to the block itself: "section 5" is XIX-3.5.

Requested by the operator before a full unbenched sample "using the HUD on the Waveshare": "you need to look over the HUD: and all its steps: Rig Kiosk, Rig Check, Pre Flight and Camera Pad."

**Read for this:** the 23 files gathered from the Jetson today (`hud_bundle_20261202.txt`; every fingerprint matches the one recorded in the bundle, and the vault manifest where the file is listed); Masters 20.13.17 (the kiosk's build), 68, 70, 72, 73, 74, 87; the pad hand-off. **Not in hand:** the text of `~/rig_stop.sh` (read on 12-02, not in the bundle), `~/reset_odom.sh`, the Jetson's copy of `~/rig_start.sh` (the project copy was used). **Not seen:** the Waveshare itself. Nothing in this review was run. Sections 2 to 4 are read from the files, with line numbers; anything about how windows behave on the touchscreen is marked *assumed*.

## XIX-3.1 The short answer

The HUD as it stands cannot take the raw capture by touch. Three findings carry that:

1. **No touch control starts the compressed start-up.** The kiosk's START RIG runs `~/rig_start.sh`, the old raw-camera start with the two fusion nodes. None of the four big desktop buttons runs `rig_start_compressed.sh`. Pre-Flight only prints its name.
2. **The kiosk's CAPTURE runs the live-solve capture**, `~/point_lio_capture.sh`, not `capture_raw.sh`.
3. **Nothing on any screen can end a capture.** Both capture scripts end on Ctrl-C in their terminal window and then wait for Enter. With no keyboard the bag is never closed, and the lock is never released for a second pass.

Pre-Flight, Rig Check and the Camera Pad are sound, with two smaller faults in the pad. The kiosk is the gap. It was built in late August and early September for the pipeline of that time (raw camera, live solve). The link-up of 09-28 (Master 73 V-A) joined Pre-Flight, Rig Check and the start script to the compressed pipeline and stopped at the kiosk. Master 72 opened that as "Front 2, Waveshare integration begins"; Masters 73 and 74 carry it as next; it was never done.

## XIX-3.2 What each step does today

| step | button | runs | what it does | state |
|---|---|---|---|---|
| RIG PRE-FLIGHT | blue desktop button | `rig_launch.sh` in a terminal | Stage 1: Rig Check, stops only on a critical red. Stage 1.5: `cam_preflight_gate.sh` grabs 5 frames from `/dev/arducam`, stops if it cannot. Stage 2: asks whether the kiosk server answers on :8080, and prints what to run next. It starts nothing | sound. Its closing text still says "run point_lio_capture.sh" |
| RIG CHECK | green desktop button | `rig_check.sh` in a terminal | compares 13 deployed files with the vault by fingerprint; green, amber or critical red, and names the fix | sound. See 2.1 for what it does not cover |
| CAMERA PAD | pink desktop button | `camctl_launch.sh` | starts the camera node if it is not running, starts the pad server on :8081, opens the pad full screen in its own Firefox. Sliders act on the camera at once; Save profile writes `~/arducam_profile.json`; the camera node applies that file every time it starts | sound for setting and saving (proven 12-01 and 12-02). Two faults, 3.5 |
| RIG KIOSK | amber desktop button | `rig_kiosk_launch.sh` | restores the six kiosk files from the vault, restarts the kiosk server on :8080, opens the kiosk full screen in its own Firefox | launches correctly; what it shows and what its buttons run belong to the old pipeline, sections 3 and 4 |
| START RIG | kiosk | `~/rig_start.sh` in a terminal | raw camera through gscam on a hard-coded `/dev/video0`, plus the overlay and colorized fusion nodes; no gates | **wrong pipeline** |
| CAPTURE | kiosk | `~/point_lio_capture.sh` in a terminal | live Point-LIO plus recording; ends on Ctrl-C | **wrong capture; no touch stop** |
| STOP RIG | kiosk | `~/rig_stop.sh` in a terminal | stops the LiDAR driver and the old nodes. As read on 12-02 it does not stop the camera node or a recorder, and reports clean either way | **gap** |
| RESET ODOM | kiosk | `~/reset_odom.sh` | belongs to the live solve | no use in a raw capture |

All four desktop buttons start by themselves at login (four autostart entries).

### XIX-3.2.1 What Rig Check does not cover

Its green covers the six kiosk files, the compressed start-up, the camera node, the camera gate, and four advisory scripts. It does not look at: the three pad files (`camctl_server.py`, `camctl_launch.sh`, `camctl_button.py`), `capture_raw.sh`, `rig_start.sh`, the offline solve script, `mesh_check.py`, or the launchers themselves (`rig_launch.sh`, `rig_kiosk_launch.sh` and `rig_check.sh` are in the manifest but have no deployed path mapped, so they print as "skipped"). The pad server was swept off the Desktop and Rig Check stayed green; that was found by hand on 11-29. The pad hand-off (§8) said to bless the pad files as advisory. Not done.

## XIX-3.3 Where the HUD conflicts with the chain that worked today

Today's proven chain: pad → `rig_start_compressed.sh` → `capture_raw.sh` → stop → offline solve.

### XIX-3.3.1 Start

`rig_kiosk_server.py` lines 32–38 fix what the buttons run: `start` → `~/rig_start.sh`, `capture` → `~/point_lio_capture.sh`, `stop` → `~/rig_stop.sh`. The server takes no setting to change them. So START RIG brings up the pipeline that ADR-002 retired (40 GiB in 3.6 minutes), on `/dev/video0`, which is the wrong device whenever the camera has re-enumerated (Master 72).

### XIX-3.3.2 Capture

CAPTURE starts the live solve. ADR-004 D1 and Master 70 II-B settle raw recording with the solve done afterwards.

### XIX-3.3.3 Stop

- A capture ends only on Ctrl-C in its own terminal (`capture_raw.sh` line 156; the old script is the same). No page sends it.
- STOP RIG during a capture would stop the LiDAR and leave the recorder running. The bag stays open until something sends Ctrl-C.
- After a capture, `capture_raw.sh` waits at "Press Enter to close this window" and frees its lock only when that returns (lines 29 and 153; seen on 11-29). With no keyboard the next capture is refused: "A capture is ALREADY RUNNING".
- A tap on START RIG while the rig is up begins by killing the LiDAR driver; both start scripts open that way, and `rig_start_compressed.sh` drops its own lock before it waits, so nothing refuses a second run. During a capture that would cut a hole in the bag.

### XIX-3.3.4 Leaving the kiosk

The kiosk page in the vault (360a1f1f) has no exit control. The server still has the exit route (lines 446–461) and the launcher still records the browser's process number, but no button calls it. The August page had a tap-to-exit ✕ (Master 17). *Assumed:* with no keyboard, once the kiosk is open the desktop buttons cannot be reached again.

### XIX-3.3.5 Camera Pad

- **No exit control** in the pad page either. Same trap.
- **It leaves the camera node running.** `cam_preflight_gate.sh` (f61cc30b, deployed and vault) tests the camera by grabbing frames from the device, and its own header says that fails once the node owns the camera. So Pre-Flight run *after* the pad would report "NO video node streams — Arducam truly wedged … UNPLUG", a false alarm. Not run; taken from the gate's header. Order that avoids it: Pre-Flight first, pad second. Start-up is not affected: `rig_start_compressed.sh` stops any running camera node and starts a fresh one (Master 74 VI-B).

### XIX-3.3.6 The no-browser rule

Master 70 II-I: "keep Firefox (and any browser) OFF the Jetson during capture regardless." The kiosk on the Waveshare is a browser on the Jetson, with a 3D view that redraws continuously (`cloud.html` line 275).

The II-I diagnosis named three loads on the same graphics and memory budget: the 3D view on the 24-inch monitor, the camera's JPEG decoder, and Point-LIO. The chain proven today has no decoder (the camera node passes the camera's own JPEG through) and no live Point-LIO, and the Waveshare is 1024×600. So most of the stated reason may be gone. **That is assumed, not measured.** One 60-second benched capture with the kiosk open measures it: `capture_raw.sh` prints the three rates at stop, against today's 12.0 / 251.1 / 30.7.

The fix ratified in II-I, server on the Jetson and the picture drawn on another machine, has still never been tested.

### XIX-3.3.7 Desktop buttons on a 1024×600 screen

The buttons are 420×420 windows placed at x = 40, 480 and 920 (top row) and y = 480 (CAMERA PAD). On 1024×600 that puts most of RIG PRE-FLIGHT past the right edge and most of CAMERA PAD below the bottom. Arithmetic from the files; whether the desktop moves them into view I cannot tell. To be checked by eye on the Waveshare.

## XIX-3.4 What the Waveshare would show during a raw capture (kiosk unchanged)

| on screen | shows | true? |
|---|---|---|
| banner | RIG ON for the whole capture, never CAPTURING | **misleading.** CAPTURING is switched by live odometry above 35 Hz (line 386); a raw capture has none |
| banner clock | 02:14 | a fixed placeholder; no code updates it |
| odometry strip | "Hold still — IMU init." throughout; translated 0.00 m | **misleading** |
| LiDAR bar | 12 Hz | true |
| IMU bar | 251 Hz | true |
| Camera bar | 0 Hz, red | **false alarm.** The server watches `/image_raw` (line 44); the compressed start-up publishes `/camera/image_raw/compressed` |
| Odom bar | waiting | true |
| Card | GB free on the SSD | true |
| Jetson and L2 temperature | live | true |
| coverage panel | empty grid, 0 voxels | the red-to-green map is fed by `/cloud_registered` (lines 94, 344), which only a live solve publishes |
| coverage panel, SCAN tapped | the live LiDAR sweep, sensor's-eye, fading | true. Fed by `/unilidar/cloud` (lines 299–308). Shows what the L2 sees now, not what has been covered |
| after STOP RIG | banner still RIG ON | misleading: the flag is never cleared (lines 279, 432) |

**Not shown anywhere on the kiosk:** that recording is running, how long it has run, the 15-second still countdown, "MOVE NOW", the stop report with its rates, the camera picture.

Those are all in the capture's terminal window, which opens in front of the kiosk when CAPTURE is tapped (line 469). *Assumed:* which window ends up in front after the next tap, and whether the kiosk's buttons stay reachable, has to be seen on the screen.

## XIX-3.5 Smallest set of changes

Principle (Golden method): the script in a slot may change; the sequence does not. Tier 1 changes only what the slots run. The kiosk page and server stay byte-identical, so nothing critical goes red and Pre-Flight keeps passing.

### Tier 1 — needed to take a capture by touch at all

| # | file | change | Rig Check | tested here by |
|---|---|---|---|---|
| 1 | `capture_raw.sh` v1.1 | records its process number; ends cleanly on a stop signal from another script; frees its lock as soon as the bag is closed; the closing "Press Enter" gives up after a minute. Plus the two owed fixes: the solve hint names `~/resolve_pointlio_v2.sh`; a `storage_identifier` check | not in the vault | the existing 14 tests, plus: stop by signal, a second capture straight after, no Enter pressed |
| 2 | `rig_stop.sh` v2 | if a capture is running, end it properly and wait for its report; then stop the LiDAR driver **and** the camera node; look for anything left and report truthfully; last, close the kiosk browser so the desktop returns | advisory, amber | stand-in processes: with a capture, without, with a leftover |
| 3 | capture slot, `~/point_lio_capture.sh` | becomes a small switch: no capture running → start `capture_raw.sh`; capture running → stop it. A second tap inside the first 20 s is ignored. The live-solve original stays in the vault | advisory, amber (as Master 87 XVIII-3.8 already expects) | start, double tap, stop |
| 4 | start slot, `~/rig_start.sh` | hands over to `rig_start_compressed.sh`; refuses while a capture is running. Original kept beside it | not in the vault | with and without a capture running |
| 5 | pad, `camctl_server.py` | a DONE button: closes the pad's browser; stops the camera node if the rig is not up, so Pre-Flight stays truthful in either order | not in the vault | pad server run here against a stand-in camera |

With Tier 1 the touch sequence is: PRE-FLIGHT → CAMERA PAD (set by eye, Save profile, DONE) → RIG KIOSK → START RIG → CAPTURE → CAPTURE again to stop → (CAPTURE … CAPTURE for a second pass) → STOP RIG, which also returns the desktop.

The kiosk would still show what section 4 lists: a red camera bar that is false, and no CAPTURING banner. The truth during the capture is in the terminal window.

### Tier 2 — so the kiosk tells the truth

Camera bar on the compressed topic; CAPTURING and an elapsed clock driven by the recorder; a STOP CAPTURE button of its own; the exit ✕ back; the panel opening on SCAN when there is no map feed; and Master 72's camera tile with capture lockout. These edit two critical files. They cannot be tried through the RIG KIOSK button until blessed, because the launcher restores the vault copies at every launch (`rig_kiosk_launch.sh` line 5). So: prove them on the bench by starting the edited server by hand, then bless.

### The no-software alternative

A small keyboard on the rig for set-up and stop removes findings 3.3, 3.4 and the pad's exit at a stroke. It leaves start and capture pointing at the old pipeline (Tier 1 items 3 and 4 are still needed), and it is not "rigged" as the operator defines it.

## XIX-3.6 The trial before the rig

Benched, keyboard not touched, the mouse standing in for a finger, the Waveshare connected if it can be so sizes are real. Tier 1 installed. Run the whole touch sequence with a 60-second capture. It answers, by measurement and by eye:

1. Does every step work without a key press?
2. Do the rates hold with the kiosk open (against 12.0 / 251.1 / 30.7)? This is the no-browser question of 3.6.
3. Which windows end up in front, and are the buttons reachable (3.4, 3.7, section 4)?
4. Is the kiosk worth having on screen as it is, or is Tier 2 wanted first? The operator's call.

If the rates do not hold with the kiosk open, the record's answer is the kiosk drawn on another screen (II-I), and the Waveshare carries the desktop buttons and the terminal.

## XIX-3.7 Where the Masters and the files disagree

| Master says | the files say |
|---|---|
| 73 V-A: `cam_preflight_gate.sh` "is v3 (NODE-AWARE) … Re-blessed" | deployed and vault copy (f61cc30b) is the device-only version dated 09-27; no topic check in it |
| 73 V-A: "Pre-Flight → Start Rig → Rig Kiosk now run as ONE whole" | true from a terminal. The kiosk still starts the raw pipeline and watches the raw camera topic |
| 70 II-A: start from the kiosk, never by hand | 70 II-I, same Master: no local browser during capture |
| 17: kiosk has a tap-to-exit ✕ | the current page has none |
| pad hand-off §8: bless the pad files as advisory | not in the manifest |

## XIX-3.8 Addendum, same day: the two faces at Waveshare size

Operator: "There have been many versions of this trying to integrate the Waveshare … The current Camera Pad version is shifted to the camera, the older versions were more focused on odometry and capture ready lidar. There is definitely a feeling that the HUD is not quite complete as is … Compare it to Camera Pad and think about the size of the Waveshare."

**Method.** Both pages were run here from the Jetson's own files and drawn at 1024×600: the kiosk server in its mock mode with the readings a raw capture would give, and its 3D library (three.js r128, same fingerprint as the vault's); the pad server against stand-in camera controls carrying today's saved values. Drawn in Chromium; the Jetson uses Firefox, so expect small differences. 1024×600 on a 7-inch panel is 154 × 90 mm, 0.15 mm per pixel; that resolution is taken from the kiosk file's own header and is not yet confirmed on the device. Picture: `HUD_two_faces_at_Waveshare_size.png`.

| | RIG KIOSK | CAMERA PAD |
|---|---|---|
| built for | the Waveshare: fixed 1024×600, nothing scrolls | a desktop or phone browser: the page is 1002 px tall, the screen 600 |
| era | September: live odometry, coverage map | 09-30: camera exposure |
| shows the LiDAR, IMU, SSD, temperatures | yes | no |
| shows the camera | no picture; its rate bar watches the old topic | picture and every control |
| shows that recording is running | no (only through live odometry) | no (its REC is a camera-only clip) |
| starts and stops things | start, stop, capture (old scripts) | nothing |
| way to the other face, or out | none | none |
| main touch targets | START / STOP / CAPTURE 16 × 10.5 mm, 1.2 mm apart | shutter chips 10 × 6 mm; Lock / Reset / Save 6.6 mm high; Auto / Manual 10 × 5 mm |
| on screen without scrolling | everything | header, picture, REC, shutter chips, Exposure, White balance, Gain, Lock / Reset / Save. Below the edge: Load profile, Brightness, Contrast, Saturation, Gamma, Hue, Sharpness, Backlight, Powerline |

**What the size does to each.**

- Kiosk: the odometry band and the coverage panel take about half the screen (51 %) and both stay empty in a raw capture. The part that works in a raw capture is the right-hand column, a fifth of the screen. The 3D view is 648 × 280 px; its settings box is 272 × 297, so it covers 42 % of the view and its last row is cut off. SCAN / MAP / MESH are 11.5 × 4.7 mm.
- Pad: the camera picture, the thing the eye judges, is 67 × 42 mm, a fifth of the screen. Brightness and colour can be judged at that size; focus and motion blur cannot. Gamma (changed today) and Backlight (an untested lever) are below the edge. *Assumed:* whether a finger drag scrolls the page in Firefox on this desktop, or moves whatever slider is under it, has to be tried on the screen. The number boxes need a keyboard.
- Both give 74 px of 600 to a title bar.

**Reading.** The feeling of incompleteness has a plain cause: the HUD is two halves built a month apart for two different questions, and neither knows the other exists. The kiosk answers "is the odometry tracking and where have I covered", which the raw capture no longer asks on the rig. The pad answers "what is the camera doing", on a page not laid out for this screen. Nothing answers the question a raw capture does ask: am I recording, for how long, are all three streams arriving, and how do I stop. One note from the record: Master 17 (August) kept the camera picture on the kiosk as the coverage reference, because without it "the operator can't tell what's been scanned"; September replaced it with the 3D coverage map. In a raw capture the map has no feed, so the camera picture is again the only live reference, and the pad's server already relays it without decoding and without a 3D view.

**The operator's principle (stated 12-02, after seeing the comparison).** "This iteration was based on the assumption that the LIDAR was leading info gatherer and the camera was following (imagine the LIDAR as a frame that the cloth of the camera lays on). We discovered that we were backwards, the camera LEADS the LIDAR and hence the camera pad."

The record carries the same turn, with dates. The kiosk face in the vault was finished on 09-08/09 (Master 68, the 20.13.41 and 20.13.45 notes). The inversion was written down on 09-22 (`PIPELINE_AUDIT_fork_and_inversion`: "LiDAR exists to set the dimensions of capture; the graphics are all photo", so "every photo's pose becomes load-bearing"). Exposure blur was proven the root of the alignment problem on 09-30 and the pad was built that day (Master 73). On 11-27 the RealityScan order was found to be photos aligned first, LiDAR joined to them after (`MASTER_PENDING_2026-11-27_refine_stage`). The kiosk was never revised after 09-22. So the kiosk is the LiDAR-leads HUD and the pad is the first piece of the camera-leads one; the second piece was never built.

**Direction this points to (not built, not ratified).** One camera-first face laid out for 1024×600, three states. SET UP: the camera picture as large as the screen allows, shutter chips, gain, white balance, Save. CAPTURE: the camera picture stays the main thing on screen, with the recording state and elapsed time, the three rates, and one large STOP; the LiDAR is reported as a health reading, not drawn. DONE: the stop report. It would replace Tier 2 of section 5; Tier 1 is needed under it either way. The first step, if wanted, is a mock-up at true size for the operator's eye on the Waveshare, as the kiosk itself was first validated (Master 17).

**Operator's instructions since (12-02).** (1) On the pad, Hue, Sharpness, Backlight and Powerline go to a separate page or menu. (2) The odometry meter of the Rig Kiosk is to be integrated into the new face, but only after odometry is confirmed solved. The record and the check are in `ODOMETRY_STATUS_2026-12-02.md`; section 6 there lists three ways to carry the meter forward when there is no live solve.

## XIX-3.9 Still open after this review

- `~/rig_stop.sh` and `~/rig_start.sh` as they are on the Jetson now (needed to write items 2 and 4).
- How a capture was stopped on the rig before. Every record I read assumes Ctrl-C in a terminal.
- The Waveshare's working resolution and what the four buttons look like on it.
- Whether the kiosk open on the Jetson costs anything with the new chain (section 6, question 2).

## XIX-4. ODOMETRY: THE RECORD, THE CHECK, THE FIRST RESULT (banked whole from `ODOMETRY_STATUS_2026-12-02.md`)

Section numbers inside this block refer to the block itself: "section 5a" is XIX-4.5a.

Requested by the operator: "Can you get familiar with the problems that we had with odometry? I think that we have mostly overcome them, but there may be some unfinished business that translated into the blurs on the last render we did in RS … double check that odometry has been solved before we move on."

**Read for this:** ADR-004 in full; Masters 20.13.79 (X-A), 82 (XIII), 83 (XIV), 84 (XV), 85 (XVI) from the working copy; Master 68 and Masters 20.3–20.12 by search; `bag_health.py`. **Not read:** Masters 20.13.18 to 20.13.67 line by line. Nothing in sections 1 to 4 was measured today; it is the record.

## XIX-4.1 The short answer

- **The gross problems are solved, by method.** Lost tracking, the hole in the odometry, the runaway heading and the freezes all belonged to the live solve on a loaded Jetson. Recording raw and solving afterwards removed them. Proven on four captures, the longest 209 s.
- **Fine accuracy has never been measured.** The only check on record is "within 5° of the gyro over the whole capture". One degree is about 15 px in a photo. Whether the solve is good to a few tenths of a degree is not known.
- **The record does not put the blur of the last render on odometry.** In that model the photos were placed by matching each one to the LiDAR surface, not by the odometry. But one item was left "not attributed" on 11-27 and one "cause open" on 11-28, and odometry is a candidate for both.
- **A check exists as of today** (`odom_check.py`, section 5). It runs on today's solve, on the Jetson, with the L2 off.

## XIX-4.2 The problems, in order

| when | what was seen | cause found | what fixed it | state |
|---|---|---|---|---|
| August | odometry published about 5.5 s of a 50 s run, then silent; header stamps frozen (Masters 20.3–20.12) | read then as IMU–LiDAR sync; rig on a stand | hand-held, real translation (180551, 09-04) | not seen since; never separately root-caused |
| 09-07/08 | odometry died mid-capture; the map looked full on garbage poses (202126) | live solve | the kiosk's odometry strip and RESET (Master 68, 20.13.37 note) | the strip was built for this fault of the live solve |
| 09-22 | 10 of 26 captures lost tracking in the first 1 to 5 s | start-up | 15 s dead-still start (09-26) | ratified; held on 180728 and on today's 125927 |
| 09-23 | 127 s hole; odometry frozen at one spot while three rooms were walked (130955) | recording the raw camera choked the recorder | compressed camera (ADR-002) | fixed |
| 09-24 | heading ran away on a pan in place: up to 157° off the gyro (141733) | the live solve let a sparse LiDAR match outvote the gyro, and it snowballed (ADR-004) | offline solve | the live case is gone. **A pan in place solved offline has never been tested** |
| 09-26 | drift from a moving start (080826); Jetson froze three times | live solve + recorder + kiosk together | record raw, solve afterwards (Master 70 II-B, ADR-004 D1) | fixed by method |
| 10-05 | — | — | offline stock Point-LIO at half speed: 080826, 115614, 130955 clean; gyro against odometry within 5° over each capture (Master 79 X-A) | "geometry of record" |
| 10-05 | `use_imu_as_input` tried as the fix | diverged to −3400 m in 15 s | retracted | negative result on record |
| 10-09 | every surface 2 to 3 times thicker than expected, with copies 2–5 cm apart (Master 82) | read as "translation drift between passes of the offline solve" | — | **reading withdrawn 11-28** (next row) |
| 11-28 | the same thickness, measured again (Master 85 XVI-3 to 5) | not drift: a time-smooth pose correction did not tighten held-out planes. It is the L2's own noise, about 2 cm, plus surfaces hit at a glancing angle reading 2.5–8 cm close | cloud cleaning | explained, on one capture |
| 11-27 | photos pointed a median 16° off | the camera time offset was wrong (+0.18 s against a measured −0.308 s) | measured and corrected (Master 83) | camera timing, not odometry |
| 11-27 | about 1° per photo still left after timing and mounting were corrected; 11 cm in position | **"Not yet attributed (SLAM attitude noise, tremor lost between 0.17 s samples, or the photo solve)"** (XIV-E). Position: mostly a fixed camera offset of about 10 cm, scatter about 3 cm per axis (XV-C) | worked around: each photo matched to the LiDAR surface (`rs_photolidar`) | **open** |
| 11-28 | surfaces near the rig, as seen from the standstill at the start and end, sit 3–9 cm from where the walking looks put them (XVI-6) | "Cause open". A pose correction tightened the floor, worsened other patches, did not help held-out planes | not adopted | **open** |

## XIX-4.3 Proven and not proven

**Proven**

- No holes, no lost tracking, no runaway with raw recording and the offline stock solve: four captures (080826, 115614, 130955 in October; 125927 today), single-line walls to the operator's eye.
- Rotation within 5° of the gyro over the whole capture, on three of them.
- On 130955, surfaces measured in the first half of the walk and in the second half agree to 4–11 mm (median per patch; 12–35 mm at the 90th percentile). That bounds how far the solve slid over that walk.

**Not proven**

1. Attitude finer than 5°. Never measured.
2. Position over a real walk. On 130955 the camera stayed inside about 3 × 2 m for the whole capture (XIV-C).
3. Anything longer than 209 s, or a loop through several rooms and back.
4. A pan in place, solved offline. ADR-004's test capture (D5) was never taken, GLIM (D4) was never installed, and the ADR still reads "Proposed".
5. Whether the solve wanders while the rig stands still. It is a known complaint about Point-LIO on the L2 (ADR-004 F2) and has not been measured on our captures.

## XIX-4.4 Did odometry put the blur in the last render?

The last model is `_pl2_clean` (11-29). What the record says about it:

- **Its photos were not placed by the odometry.** `rs_photolidar` moved each of the 245 photos to fit the LiDAR surface (median move 1.39°, 0.118 m), to a held-out mismatch of 2.4 px; RealityScan then aligned them at 1.00 px mean. Whatever the odometry had wrong per photo was taken out at that step.
- **What Master 85 gives as the remaining causes:** 245 usable photos out of 900, glancing views, rooms seen only through openings, stray LiDAR points at edges. 130955 was shot on auto exposure a week before the shutter lock; "the photos that fell out are the blurred ones" (XIV-C).
- **Where odometry could still reach the picture:** through the cloud itself (it is assembled with the solve's poses), through the one match in ten that stayed over 36 px (never broken down), and through the open item of XVI-6.

**My reading, not a measurement:** if the solve's attitude were noisy by 1°, surfaces 3 m away would be smeared by about 5 cm. After the glancing-angle correction the far floor and ceiling spread 13–16 mm. So the unexplained 1° per photo is more likely on the camera side than in the solve. The check below measures this directly instead of arguing it.

## XIX-4.5 The check: `odom_check.py` v1

Reads a solved recording (`/aft_mapped_to_init` and `/unilidar/imu`), needs only numpy, changes nothing. v1: md5 `87033da6a4ae228ec327a9a52d2735af`, 10,205 bytes. Superseded the same day by v1.1 (section 5a); the project copy is v1.1.

| it reports | which open question |
|---|---|
| longest silence in the odometry | holes |
| position and attitude wander during the standstill at the start and at the end | not-proven 5 |
| the solve's rotation against the gyro over 0.2 s, 1 s and 5 s windows, and over the whole capture, with the best time shift between them | not-proven 1; the "not attributed" 1° |
| speed spikes and jitter about a smooth path | jumps; position noise |
| predicted smear in pixels from the turn rate at the shutter that was set | the camera side of the blur |

**Tested here on six synthetic recordings with known faults**, written by an independent library (`rosbags`): clean (reads 0.00–0.02°); attitude noise of 0.3° per axis (reads 0.65°, expected 0.65°); a 3 s hole (found, 3.08 s at the right time); a heading that over-rotates by 40 % (128° over the capture); a solve that creeps 8 cm while still (found); odometry at 2,000 Hz (handled). A time shift of +0.030 and −0.060 s was recovered exactly.

**Limits.** The gyro is not a fully independent witness, because the solve also reads the IMU; in the stock set-up the gyro is weighted lightly (ADR-004), so the comparison still has force. It cannot see slow position drift; that takes revisited surfaces. It says nothing about captures we have not taken (not-proven 2, 3, 4).

## XIX-4.5a First run on the Jetson (v1, `resolve_fusioncap_125927_stock`, 12-02)

Read: 29,078 IMU samples; 40,301 odometry poses (1 in 69 of 2,777,599).

| measure | value | reading |
|---|---|---|
| longest silence in the odometry | 0.02 s | no holes |
| standstill at the end (11.9 s) | position 12 mm, attitude 0.56° | quiet |
| **standstill at the start (14.0 s)** | **position 301 mm, attitude 12.68°** | **flag**, see below |
| rotation against the gyro, 0.2 s windows | median 0.35°, 90th percentile 0.71°, max 5.67° | short-term agreement about 5 px; one sudden event |
| 1 s windows | median 0.84°, p90 2.13°, max 12.58° | grows with window length |
| 5 s windows | median 2.44°, p90 5.39° | cannot be read yet, see below |
| whole capture, largest disagreement | 14.3° | includes the start event; not comparable with October's "5° or less" |
| per 10 s, 1 s windows, median | 0.63 0.49 / 1.04 0.95 1.18 1.50 1.39 1.16 1.61 / 0.38 0.31 0.29 | still – moving – still |
| time shift, solve against gyro | +0.008 s | none to speak of |
| position jitter about a smooth path | median 3.3 mm, p90 6.4 mm, max 204 mm | fine, with one jump |
| turn rate | median 11.9°/s, p90 44.7, max 99.5 | |
| smear at the set shutter, 1/30 s | median 7.8 px, p75 15.5, p90 23.6, max 50; under 2 px for 24 % of the moving time, under 5 px for 39 % | the camera side of the blur, measured |

**What is clear.** No holes. The solve is quiet at the end standstill. Over a fifth of a second the solve and the gyro agree to about a third of a degree, which is about the size of the solve's own wobble at rest; that is not the 1° per axis left unexplained on 11-27. At 1/30 s, with this turning, most moving frames carry more than 5 px of smear.

**The flag.** During the 14 s the gyro read as still, the solve's pose moved 30 cm and turned 12.7°, and somewhere there is a change of at least 5.7° inside 0.2 s that the gyro did not see. Two explanations, and v1 cannot tell them apart:

1. The solve wandered or jumped at start-up. This is the known behaviour of Point-LIO on the L2 (ADR-004 F2) and would put the first seconds' LiDAR points and photo poses in the wrong place. It would also fit the open item of Master 85 XVI-6.
2. The rig really did move slowly, under the 2°/s stillness threshold, and v1 hid it: v1 takes the gyro's zero from that same period, so a slow steady turn is absorbed into the zero.

**What v1 cannot say.** Whether the growth over 1 s and 5 s is the solve drifting or the gyro's own scale and axis errors (a 2 % scale error alone gives about 3° over 5 s in the synthetic test).

**Faults in v1, mine.** "path 45.5 m" is wrong: it sums the jitter between poses 3 ms apart. From the speed figure the true path is roughly 15–20 m. The whole-capture figure includes the start event. The gyro zero should not come from a standstill that is itself in question.

**v1.1** (md5 `4e52119c62f2c56fdc3019b6061cda78`, 13,133 bytes) answers these: gyro zero from the quieter standstill, with what the gyro then says about the other one; the accelerometer's tilt change in each standstill; the start second by second (solve moved, solve turned, gyro turned); the five largest sudden disagreements with their times; the gyro's scale and axes matched to the solve before the long windows are compared; path from 0.2 s steps; smear at four shutter speeds from the same turning. Tested here on ten synthetic recordings: the six of v1, plus a start-up jump of 12° and 30 cm (found, at the right second), a real slow turn of 0.9°/s during the "standstill" (gyro and solve agree, so it reads as real motion), a gyro with 2–3 % scale error and 1° axis error (5 s disagreement 3.16° as read, 0.31° once matched), and a solve that wanders (matching does not remove it).

## XIX-4.6 For the HUD

- The kiosk's odometry strip reads a live solve. A raw capture has none.
- The record against running one during the capture: the archive captures recorded the LiDAR at 1.4–8.6 Hz against the sensor's 12, because the live solve loaded the Jetson (Master 79 X-A). Today's raw-only capture recorded 12.0 Hz.
- Three ways to carry the meter forward, for the operator to choose after the check:
  1. **After the capture:** the solve's verdict (this check) as part of the DONE state. Costs twice the capture time, L2 off.
  2. **During the capture, from the IMU alone:** still or moving, turn rate, and the smear that turn rate gives at the set shutter. No solve needed; it is the camera-leads form of the meter.
  3. **During the capture, a live solve as a monitor only:** to be allowed only if a bench run shows the recorded LiDAR rate stays at 12 Hz with it running.
- Operator's instruction on the pad, same day: Hue, Sharpness, Backlight and Powerline go to a separate page or menu.

## XIX-5. THE OPERATOR'S QUESTIONS, STATEMENTS AND DECISIONS (2026-12-02)

- **"do we keep this not so good sample and see what we can make from it --OR-- do a full unbenched sample using the HUD on the Waveshare?"** My advice: the unbenched sample; keep 125927 for one capped pass on Shadow when it is back (does the bundler read a real raw bag, the time offset on this pipeline, do dark frames align). Operator: "For that to happen you need to look over the HUD."
- **On the HUD:** "There have been many versions of this trying to integrate the Waveshare, and also making sure we were getting a good capture. The current Camera Pad version is shifted to the camera, the older versions were more focused on odometry and capture ready lidar. There is definatley a feeling that the HUD is not quite complete as is."
- **The principle:** "This iteration was based on the assumption that the LIDAR was leading info gatherer and the camera was following (imagine the LIDAR as a frame that the cloth of the camera lays on). We discovered that we were backwards, the camera LEADS the LIDAR and hence the camera pad."
- **Instruction, pad:** "There is a lot of unnecessary stuff on the Arducam Control, Hue, Sharpness, Backlight and Powerline can be put in a separate page or another menu."
- **Instruction, odometry:** "the odometry meter on the RIG KIOSK is something that we should integrate, but double check that odometry has been solved before we move on."
- **Close:** "Lets start with this script next session, write the Master."

**Asked by me and not yet answered:**

1. Whether a mock-up of the single camera-first face, at true size for the Waveshare, is wanted before anything is built (XIX-3.8).
2. Which form the odometry meter takes when there is no live solve (XIX-4.6: after the capture; from the IMU alone during it; or a live solve as a monitor if a bench run allows it).
3. How a capture was stopped on the rig before now. Every record assumes Ctrl-C on a keyboard.
4. Whether, in the first seconds after the capture was started today, the rig was already held, or was still being picked up or settled. It bears on the flag of XIX-4.5a.

## XIX-6. CORRECTIONS (stated plainly)

1. **Master 87 XVIII-3.3 says the bring-up is "RIG PRE-FLIGHT button → `rig_launch.sh`: Rig Check → camera gate → `rig_start_compressed.sh`".** Pre-Flight runs the first two and only prints the name of the third. Nothing on a touch screen starts the compressed start-up (XIX-3.1).
2. **Master 87 XVIII-7 item 4 lists "capture slot pointed at `capture_raw.sh` (touch start)" as what the rigged session needs.** It understated the gap: there is no touch stop, the capture's lock is held until Enter, and the start button runs the old pipeline.
3. **I advised the unbenched sample before I had read the HUD.** The review should have come first.
4. **I thought the pad's Save was failing** (the file showed gain 0 and 200 while the pad showed 100 and 334). The file had been saved correctly at 12:26:55; the photograph had caught an earlier state.
5. **I guessed project paths for the contact sheets.** They were not in the project; the operator attached them.
6. **`odom_check.py` v1 printed "path 45.5 m".** Wrong: it summed the jitter between poses 3 ms apart. The true path is roughly 15–20 m. v1 also took the gyro's zero from the start standstill, the one period in question, and its whole-capture figure includes the start event. Fixed in v1.1.
7. **Master 73 V-A against the files** (five items, XIX-3.7): chiefly, the camera gate deployed and in the vault is the device-only version of 09-27, not the "v3 node-aware" one that Master records as blessed.

## XIX-7. STATE OF THE JETSON AT THE CLOSE

- **L2 off.** Jetson benched, camera cable straight in.
- **On the SSD:** `/mnt/rigdata/fusioncap_125927` (795 MB); `/mnt/rigdata/resolve_fusioncap_125927_stock_scans.pcd` (90,447,133 B, md5 `fd02984c…`); `/mnt/rigdata/resolve_fusioncap_125927_stock/` (the solved odometry, IMU and registered cloud).
- **Installed today, home folder:** `~/top_down.py` (md5 `8b9ae4d72784c15ace35fe6b5f0e391a`), `~/contact_sheet.py` (`74bf7ed446d31dcb0e08f384ab1a137b`), `~/odom_check.py` **v1** (`87033da6a4ae228ec327a9a52d2735af`). v1.1 is not on the Jetson; its line installs over v1.
- **Camera profile:** `~/arducam_profile.json` as in XIX-0 row 1. It is this sample's profile, not a standing one (Master 74: a profile is per location, set on the day).
- **Desktop:** `topdown_125927/`, `contact_125927/`, `hud_bundle_20261202.txt`, `odom_check_125927.txt`.
- **Possibly still running:** the kiosk server and its Firefox (the operator opened RIG KIOSK for the screenshot at 13:58); the pad server. `rig_start_compressed.sh` and the solve script both clear or refuse what they need to.
- **Unchanged:** every blessed script; the vault; `capture_raw.sh` v1 (`515ea5703325bcdd1f361b87afb94f64`). Nothing of the HUD was edited.
- **None of today's tools is in the vault or blessed.**

## XIX-8. OPEN, IN ORDER

1. **`odom_check.py` v1.1 on `resolve_fusioncap_125927_stock`** (XIX-9), and the operator's answer to question 4 of XIX-5. Read the result before anything else is decided about odometry or the meter.
2. If the solve did jump or wander at the start: what it means for the first seconds of every capture (LiDAR points and photo poses from the standstill), whether it is the open item of Master 85 XVI-6, and which of ADR-004's untried settings bears on it (`init_map_size 10` is one). Decide from the reading, not before it.
3. One read-only gather on the Jetson, owed since the HUD review: `~/rig_stop.sh`, `~/rig_start.sh`, `~/reset_odom.sh` as they are now, and the screen's resolution.
4. The operator's answers to questions 1 to 3 of XIX-5.
5. Then build, each piece tested here before it goes onto the Jetson: the five script changes of XIX-3.5 Tier 1; the face, in the form chosen.
6. The benched trial with the keyboard untouched (XIX-3.6), before the rig.
7. Shadow, when it is back: reachable over Tailscale; transfer; zip 11-29b extracted; `rosbags` in `rigstation`; one capped pass of 125927.
8. Standing: the corrected one-page capture card; mirror cover; white balance on Manual; stop-and-go or continuous, one pass or two, settled by test; the operator's eye verdict on `_pl2_clean`; GitHub (not reachable from these sessions; Masters 78, 80, 83–88 and the tools since 10-09 are not there); everything standing in XVIII-7 item 6.

## XIX-9. FIRST ACTION NEXT SESSION (one command; L2 OFF; nothing else needed)

Hand the operator the single line stored in the project as **`claude/odom_check_v11_install_line.txt`** (7,213 characters, md5 of the file `cb6fc37b467cbe037a350e1404033253`), unchanged, in a code block. It writes `~/odom_check.py`, checks its fingerprint (`4e52119c62f2c56fdc3019b6061cda78`), prints "PASS odom_check.py v1.1 installed", runs it on `/mnt/rigdata/resolve_fusioncap_125927_stock`, and saves the report as `~/Desktop/odom_check_125927_v11.txt`. On "FAIL fingerprint mismatch" nothing is run.

**How to read it.**

| in the report | means |
|---|---|
| section 3: "by that zero the gyro says the rig turned N deg during the start standstill" — N near 12 | the rig really turned; the solve followed it; no fault |
| N near 0, and section 4 shows the solve's column stepping or creeping while the gyro's stays near 0 | the solve moved on its own at start-up: a step is a jump, a slope is a wander |
| section 5, "largest sudden disagreements" | when the sudden events happened. All in the first seconds = a start-up matter only |
| section 5, "gyro matched": 5 s windows fall to a few tenths of a degree | the long-window disagreement of v1 was the gyro's own scale, and the solve's attitude is sound |
| they stay near 2° with the scale inside a few per cent | the solve's attitude wanders while moving |
| scale far from zero (tens of per cent) | the solve over- or under-rotates: the September fault |
| section 5, "rig still at the end" | the solve's own wobble at rest; v1 read about 0.3° |

## XIX-10. RULES ADDED OR SHARPENED TODAY

- **The camera leads the LiDAR.** Screens, meters and checks are judged by what the camera needs first.
- **Read the thing before advising on it.** The HUD was a set of files on the Jetson; a recommendation to use it came before they were read.
- **A check's own reference must not come from the period under test.** v1 zeroed the gyro on the standstill it was judging.
- **Where Shadow is not needed, do not wait for it.** Floor plan, contact sheet and odometry check all ran on the Jetson from the recording alone, L2 off.
- **Faces for the Waveshare are judged at 1024×600**, drawn from the files, before the rig.
- A project file holds any install line that a later session must hand over unchanged.
- Standing rules unchanged: one command per turn; L2 off until a clear command; files onto the Jetson only as a self-checking line tested here first; no browser on the Jetson during a capture or a solve; nothing blessed until a good capture proves it; the eye is the arbiter and image settings are not prescribed.

## XIX-11. FILES OF THIS SESSION (project `claude/` and chat downloads unless noted)

| file | md5 | note |
|---|---|---|
| `MASTER_REFERENCE_20_13_88_.md` | — | this Master |
| `RESUME_HERE.md` | — | new top entry |
| `HUD_REVIEW_2026-12-02.md` | `1b064404a3b60108156207b73716b3fb` | banked whole as XIX-3 |
| `ODOMETRY_STATUS_2026-12-02.md` | `fc3694cc39f36dd06f8f38a26a908a52` | banked whole as XIX-4 |
| `odom_check.py` v1.1 | `4e52119c62f2c56fdc3019b6061cda78` | 13,133 B; not yet on the Jetson |
| `odom_check_v11_install_line.txt` | `cb6fc37b467cbe037a350e1404033253` | the line of XIX-9 |
| `contact_sheet.py` v1 | `74bf7ed446d31dcb0e08f384ab1a137b` | on the Jetson |
| `top_down.py` | `8b9ae4d72784c15ace35fe6b5f0e391a` | on the Jetson; not re-banked today |
| `HUD_two_faces_at_Waveshare_size.png` | `d7de7bf184c95c8ec6fb121c6afc9d7d` | chat download only |
| `hud_bundle_20261202.txt` | `053c41d3fcb4a5653170310cd362b3db` | the 23 HUD files as gathered; Jetson Desktop and the session |
| `topdown_walls.png` | — | project file, uploaded by the operator |

The project's knowledge store stood at 1,642,622 of 2,000,000 before this Master. Each Master since 78 carries the earlier layers whole; at this rate a few more fit.

## SESSION LOG LINE
- **2026-12-02 (Jetson, benched; L2 on for the dry run only; Shadow down):** The dry run of Master 87 ran end to end: pad set by eye and saved (1/30 s, gain 100, white balance Auto); compressed start-up passed its gates; `capture_raw.sh` v1 recorded `fusioncap_125927` (116.56 s, 12.0 / 251.1 / 30.7 Hz, 795 MB); offline stock solve clean (2,826,465 points); top-down passed the operator's eye; photos dark by his choice and "somewhat sharp". Asked whether to go unbenched with the HUD, the operator had the HUD reviewed first: 23 files read, both faces drawn at 1024×600. Finding: no touch control starts the compressed start-up, the kiosk's capture is the live-solve one, nothing on screen can end a capture; the kiosk predates the 09-22 inversion and was never revised. Operator: "the camera LEADS the LIDAR". Five script changes and a single camera-first face proposed; nothing built. Odometry read from the record and checked with a new tool: no holes, short-term rotation 0.35°, smear at 1/30 s a median 7.8 px; one flag — the solve moved 30 cm and turned 12.7° during the start standstill while the gyro read still; cause not known. `odom_check.py` v1.1 built and tested to settle it. NEXT: that one line; then the operator's choices on the face and the meter.

<!-- ============================================================================ -->
<!-- ##  END 20.13.88 LAYER. 20.13.87 follows VERBATIM (Stone Clause).              ## -->
<!-- ============================================================================ -->


<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.87, 2026-12-01) *****             -->
<!-- Additive layer on 20.13.86 (Stone Clause: nothing lost; 86 is verbatim below).       -->
<!-- NEXT = THE DRY RUN, BENCHED, TODAY OR NEXT SESSION. 60-90 s. Sequence in XVIII-5 and -->
<!--   in RESUME_HERE. It is the first capture attempt since late September.              -->
<!-- TWO FINDINGS OF 12-01:                                                               -->
<!--  1. WE WERE REPEATING OURSELVES (operator's call, confirmed by reading Masters 68-86):-->
<!--     (a) eight things re-derived this week that the Masters already record;           -->
<!--     (b) the same "one clean moving capture" has been the next step since 09-23 and   -->
<!--         has never been taken. THE METHOD IS SETTLED (XVIII-3.3). Do not redesign it. -->
<!--  2. "NO CAMERA FEED" = THE USB RUN. VIDIOC_STREAMON -> Protocol error with an 8 ft   -->
<!--     extension in line; clean without it. Master 73 V-B recorded this fault on 09-30. -->
<!--     LEAVE THE EXTENSION OUT. On the rig the camera plugs in directly.                -->
<!-- BEFORE ANY JETSON WORK: read Masters 70-74 (triad, gates, pad, profile) and the      -->
<!--   SAMPLE_METHODS_REVIEW. A silent camera -> ~/cam_preflight_gate.sh FIRST, then      -->
<!--   `journalctl -k` and the direct v4l2-ctl stream test.                               -->
<!-- CORRECTED: the capture plan of 11-29 (mirror, pass length, gates) - see XVIII-3.5.   -->
<!-- Camera pad WORKS (picture, save, load). No profile is saved now: the test profile    -->
<!--   (1/1000 s) is set aside as ~/arducam_profile.json.test_20261201.                   -->
<!-- Shadow DOWN until 12-02. L2 OFF at the time of writing. No browser on the Jetson     -->
<!--   during a capture: the chat goes to the phone.                                      -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  20.13.87 — THE PAD PROVEN, THE USB FAULT FOUND AGAIN, AND THE REVIEW: WE WERE REPEATING OURSELVES (2026-12-01)
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

One session on the benched Jetson, L2 off throughout, chat in the Jetson's browser. It began as the camera-pad test of Master 86 XVII-8 and turned, at the operator's instruction, into a review of every sample method on record.

## XVIII-0. THE SESSION IN ONE TABLE

| # | step | result |
|---|---|---|
| 1 | Camera USB connected; `ls -la /dev/arducam` | `/dev/arducam -> video0` (10:51) |
| 2 | `~/camctl_launch.sh` | pad opens full screen ("a full screen with the HUD including lock"). The 11-29 repair holds |
| 3 | Pad preview | "no camera feed". Gain to maximum made no difference |
| 4 | Test save with nothing dialled | `~/arducam_profile.json` written (13 controls). Save path proven. It held manual exposure 10 (= 1/1000 s), set on the pad |
| 5 | Diagnosis, one command per turn (XVIII-1) | the camera would not start streaming with the 8 ft extension in line; clean without it |
| 6 | Pad again, camera cable direct | picture ("Gain all the way up, exposure set to 1/30. Have an image.") |
| 7 | Operator: "Do you know the difference between benched and on the rig (rigged)?" | I did not fully; recorded in XVIII-2 |
| 8 | Test profile set aside | `~/arducam_profile.json.test_20261201`; no active profile |
| 9 | Start-up script read (`rig_start_compressed.sh`, pasted) | brings up LiDAR + camera with hard gates, no live solve: what `capture_raw.sh` needs |
| 10 | Operator: "I need you to take a deep dive into the Masters and look at the sample methods over time, I think we maybe repeating ourselves here. Are you linked to Github?" | Review written (XVIII-3). GitHub: not linked to this session |
| 11 | Operator: "are we good to run the sample benched?" / "What would you like to do with the L2?" | Dry run benched: yes. Room sample: no, it needs the rig. Use the L2 for the dry run although Shadow is down until 12-02 (XVIII-4, 5) |

## XVIII-1. "NO CAMERA FEED" — THE EVIDENCE IN ORDER

| time | event | reading |
|---|---|---|
| 10:51:10 | camera enumerates, high speed, `video0` | — |
| ~10:55 | pad launched; camera node logs "no camera profile … -> device default", "publishing NATIVE JPEG"; then **no** "anchored capture clock" and no frame counts | the node was running and received nothing |
| 10:56 | screenshot: preview says "no camera feed – start the camera node"; shutter 1/1000, exposure Manual, gain 0 | not a dark picture: no frames |
| 11:02:52 | kernel, untouched: `USB disconnect`; `Device not responding to setup address` ×2; `device not accepting address 9, error -71`; reconnects twice more; now `video1` | the link itself was failing |
| 11:05:45 → 11:09:46 | unplugged and replugged (extension still in line); fresh node applies the profile (12 ok, 1 refused: white-balance temperature while on Auto) | still no feed |
| ~11:12 | same stream by hand (`gst-launch-1.0`): "Failed to allocate required memory … Buffer pool activation failed" | a generic message; I read it as memory |
| ~11:14 | `free -h`: 3.8 GiB available, swap unused, up 29 min | **not memory.** Withdrawn |
| ~11:15 | `fuser`: nothing holds the device. `v4l2-ctl --stream-mmap`: **`VIDIOC_STREAMON returned -1 (Protocol error)`** | the kernel's own reason: USB level |
| 11:16:01 → 11:17:07 | operator takes the **8 ft extension out**; camera cable straight into the Jetson | — |
| ~11:18 | same `v4l2-ctl` command: 30 frames | cured by removing the extension |
| ~11:25 | soak, no extension: **1800 of 1800 frames**, no kernel entries | sound |
| 11:31:11 → 11:31:38 | extension put back for the test; soak: 1800 of 1800, clean | intermittent, not dead |

**Conclusion.** The fault is in the USB run with the extension in it. It failed across two plug-ins, was cured the moment the extension came out, and ran clean once when the extension went back. Master 73 V-B (09-30) records the same failure and the same error text for a passive run that is too long ("tops out ~16 ft"; the 15 ft cable streams clean). If the camera's own cable is that 15 ft cable, the extension made about 23 ft. [NOT CONFIRMED: the length of the camera cable in use today. Asked, not yet answered.] **Rule: no extension. If reach is needed, an active extension.**

My wrong turns, for the record: (1) I took the re-enumeration for the cause (Master 72's fault) and prescribed a replug, which did not cure it; (2) I took "Failed to allocate required memory" for the memory scar of 09-22, which the measurement disproved; (3) after the 11:31 soak I told the operator the extension "passed" and the fault was "a poor seating", and that it need not be replaced. The record gives the better explanation. `~/cam_preflight_gate.sh` (Master 73 V-A, v3) was the tool for the first look and I did not use it.

## XVIII-2. BENCHED AND RIGGED (operator's definition, 12-01)

"The Jetson is plugged directly into the L2, the Arducam and is connected to an onboard power supply. This is also where the Waveshare comes into play." That is **rigged**: every capture so far was meant to be taken that way; there is no keyboard. **Benched** (today, and 11-29): the Jetson off the chassis with monitor, keyboard and mouse. What I still do not know: how the L2 is cabled and powered on the bench, and whether it is connected now.

## XVIII-3. THE REVIEW: SAMPLE METHODS OVER TIME (banked whole from `SAMPLE_METHODS_REVIEW_2026-12-01.md`)

**Read for it:** Masters 20.13.68 to 20.13.86 in full, ADR-004, `GOLDEN_CAPTURE_RECIPE_180551.md`, `PERFECT_ROOM_CAPTURE_v2.md`, `WATERTIGHT_CAPTURE_CHECKLIST.md`, `CAPTURE_METHOD_9STEP_SOP.md`, the Arducam pad hand-off, and the Rig Run Sheet artifact the operator linked. Masters 20.3 to 20.13.17 (August) were searched, not read line by line. **Not read:** the GitHub repository (no access from this session; the project syncs one file from it).

## XVIII-3.1 The short answer

Yes. Two kinds of repetition.

1. **This week I re-derived things the Masters already record.** Eight cases, listed in XVIII-3.4. The largest was today: about an hour and a half finding a camera fault whose exact error text and cause are in Master 73.
2. **The project has been preparing for the same capture since 23 September and has not taken it.** Masters 68 to 76 each name one clean moving capture as the next step; from 77 on it is carried as a standing item. Each rig or bench session found one more thing to fix first. No capture is on record since late September, and the pipeline work of October and November was done on 130955, a capture Master 68 had set aside.

## XVIII-3.2 The samples, in order

| date | capture | how it was taken | result | what the record drew from it |
|---|---|---|---|---|
| August | the early captures | mostly on the stand or panning in place; full start-up with fusion nodes | poses spanned centimetres; camera starved to 13 Hz | a stand starves the odometry; lean start-up (08-29) |
| 09-04 | 180551 | **handheld**: still 5 s, tip down, tip up, walk about 1 m; 81 s | poses spanned 2.65 m; clean geometry (later the control floor plan); camera died at 14 s | the Golden recipe (09-08) |
| 09-22 | review of 26 captures | — | 10 of 26 lost tracking in the first 1 to 5 s; none traversed enough of its room | `PERFECT_ROOM_CAPTURE_v2`, the Rig Run Sheet |
| 09-23 | **130955** | lean start-up, **raw camera on auto exposure**, about 3.6 min | 40 GiB; 127 s hole in the recorded odometry; "walked three rooms, mapped one". Master 68: "EXHAUSTED … Do not process it further" | record the camera compressed (ADR-002); the odometry must be seen to move |
| 09-24 | 114136 | compressed camera, a 309° pan with 60 × 87 cm of movement, 87 s | first 360 panorama to pass the eye | Golden 360 recipe. No raw cloud recorded, so it cannot be re-solved |
| 09-24 | 141733 | same set-up, 275° pan on the stand | every number passed, the picture failed (window drawn three times) | Point-LIO loses heading when rotating in place. Operator: pans must be accepted, not forbidden. 9-step SOP |
| 09-26 | 080826 | 51.6 s walk, moving start, live solve + raw record + kiosk | **Jetson froze**; bag recovered by reindex | record raw, solve offline (Master 70 II-B); the triad |
| 09-26 | 180728 | static, 15 s still start, 31.7 s | clean and level | 15 s dead-still start ratified |
| 09-26 late | multi-position attempt | — | Jetson froze three times at bring-up | kiosk drawn on Shadow, no browser on the Jetson (ratified, **never tested**) |
| 09-26 or 27 | 183145 | compressed, moving | **0 camera frames** | camera re-enumerates on USB; `/dev/arducam`; camera gates (Master 72) |
| 09-28 to 09-30 | none (bench) | — | triad linked; long-cable fault; pad built; blur traced to exposure time; profile loading | lock the shutter short (Masters 73, 74) |
| 10-01 to 10-05 | none | — | ADR-004; offline solves of 080826, 115614, 130955 all clean | offline stock solve at half speed is the geometry of record |
| 10-05 to 11-29 | none | RealityScan and cloud work on 130955 | model improved step by step; judged at its limit on 11-29 | — |
| 11-29, 12-01 | none (bench) | — | raw capture script built; pad repaired; USB fault found again | — |

Two things stand out. The three captures that worked each proved one thing: 180551 the walk, 114136 the compressed camera, 180728 the still start. **No capture has yet combined them**, and none has been taken with the shutter locked or with raw-only recording. The date of 115614 is not in what I read.

## XVIII-3.3 What the record already says the next sample is

Every element is settled somewhere. The method does not need designing again.

| element | settled as | source |
|---|---|---|
| Bring-up | the triad: RIG PRE-FLIGHT button → `rig_launch.sh`: Rig Check → camera gate → `rig_start_compressed.sh` | Master 70 II-A; Master 73 V-A |
| Screen | no browser on the Jetson; kiosk server on the Jetson, viewed from Shadow | Master 68 §9; Master 70 II-I (untested) |
| Camera | by eye on the pad: shutter short, white balance locked, Save profile | Masters 73, 74 |
| Recording | raw only: LiDAR, IMU, compressed camera; no live solve | Master 70 II-B; ADR-004 D1 |
| Start | hand-held, 15 s dead still | Master 70 II-G |
| Motion | tip down, tip up; walk about 0.7 m/s; orbit 1.0 to 1.5 m off the walls with the sensor turned to them; tilt bands for floor and ceiling; small orbits round the fireplace and furniture; end where you started | Golden recipe; `PERFECT_ROOM_CAPTURE_v2` |
| Length | two overlapping passes of about 50 s from the same corner | `PERFECT_ROOM_CAPTURE_v2` §3 |
| Mirror, windows | cover the mirror for the LiDAR pass; windows are accepted holes | `PERFECT_ROOM_CAPTURE_v2` §1 |
| First | a 60 to 90 s dry run through the gates before the real capture | `WATERTIGHT_CAPTURE_CHECKLIST` Part B |
| After | bag finalized with a non-empty `storage_identifier`; odometry moved; `frame_qc` sharpness; offline stock solve at 0.5×; top-down to the eye | Master 71 III-C; WATERTIGHT B; Master 79 X-A |
| Time offset | per pipeline; must be solved again on a compressed, hand-held, moving bag | Master 71 III-E; Master 76 VIII-B |
| Transfer | Tailscale: Taildrop of a tar (2 GB verified by md5) or `scp` | Master 70 II-D; Master 76 VIII-C |

## XVIII-3.4 What I repeated this week

| what I did | where it already was |
|---|---|
| 12-01: about 1.5 h diagnosing "no camera feed" down to `VIDIOC_STREAMON … Protocol error` | **Master 73 V-B**, 09-30: the same error text, cause given as a passive USB run that is too long ("tops out ~16 ft"); the 15 ft cable streams clean |
| 12-01: diagnosed a silent camera by hand | Master 72 IV-D and 73 V-A: `cam_preflight_gate.sh` exists for exactly this and prints which layer is at fault |
| 11-29: copied six swept kiosk files back by hand; found the pad's server swept the same way | Master 71 III-A: the Desktop sweep, `restore_kiosk.sh`, the self-healing launcher. The pad hand-off §8 warned to keep its files out of the Desktop |
| 11-29, 12-01: asked for scripts to be printed to learn how the rig starts | Master 73 V-A describes `rig_launch.sh` stage by stage |
| 11-29: "found" that `~/resolve_pointlio.sh` is the old version | Master 79 (Part X), NEXT item 2 (10-05): "Replace Jetson `~/resolve_pointlio.sh` with v2" |
| 11-29: warned that −0.308 s may not hold on the compressed pipeline | Master 71 III-E (09-27) says so in terms |
| 11-29: proposed Shadow pulling with `scp`, as if new | ratified 09-26; Taildrop proven 09-30 |
| 11-29: wrote `CAPTURE_PLAN_same_room` and proposed a short proving capture | `PERFECT_ROOM_CAPTURE_v2` (09-22) and the WATERTIGHT dry run (09-24) |

The project's own rule (Master 68, P4): "READ THE REPO + THE MASTERS AT EVERY DECISION POINT, ESPECIALLY WHEN SURPRISED." I read the recent layers and the capture documents I already knew, and did not go back to Masters 70 to 74 before starting on the Jetson. That is the cause of every row above.

## XVIII-3.5 Corrections to what I told you

1. **The extension cable.** I said today it "passed" and the fault was "a poor seating". Master 73 gives a better explanation: a passive USB-2 run past about 16 ft enumerates but will not reliably stream. If the camera's own cable is the 15 ft one, adding the 8 ft extension made about 23 ft. A run that long working one minute and failing the next is what a marginal link does. **Treat the extension as the cause and leave it out**, or use an active one. On the rig the camera plugs in directly, so this does not reach the capture. [The camera cable's length today is not confirmed.]
2. **The capture plan of 11-29** differs from the ratified recipe in three places, and I did not say so:
   - **Mirror.** I wrote "nothing to do". The recipe says cover it for the LiDAR pass. The pitted mirror in our model is what the recipe predicted.
   - **Length.** I wrote one walk of 6 to 8 minutes. The recipe says two passes of about 50 s, to bound drift. The longest capture ever solved is 209 s.
   - **Gates.** I left out `frame_qc` and the gate order.
3. **Where it adds something measured since:** go into every room (130955's holes), face surfaces square-on (the glancing-angle finding of 11-28), raw-only recording with a script that now exists.

## XVIII-3.6 Contradictions inside the record, still open

| question | one place says | another says |
|---|---|---|
| Keep moving, or stop and go? | "never a static hold … never dwell static" (v2 recipe; Master 68 §5) | "stop-and-go" (9-step SOP); "stop-and-shoot the hero surfaces" (WATERTIGHT); dwell at 3 or 4 spots (Master 70 II-H) |
| Does a static rig see the whole room? | yes, 360° (Master 70 II-H) | no, the forward half only (ADR-004 F5). This week's cloud work agrees with ADR-004 |
| One pass or several? | two short overlapping passes (v2 recipe) | one pass once the odometry cutoff is fixed; the offline solve may have removed that reason. Untested beyond 209 s |
| Started how? | "from the kiosk, never hand-run from the terminal" (Master 70 II-A) | I chose a terminal on 11-29. On the rig there is no keyboard, so the capture slot has to point at the raw script |

The "never dwell" rule came from the live solve dropping out during pauses. With an offline solve that reason may be gone, but no capture has tested it.

## XVIII-3.7 What was new this week, not repetition

- `capture_raw.sh`. Called for on 10-01, 10-05 and in the October forward plan, and never built until 11-29.
- The pad could not start (server swept); repaired. The save and load path proven today.
- The glancing-angle finding and the cleaned cloud; the lens-centre units fix; `rs_bundle_v6.py`.
- The kernel log and the direct stream test as the first look at a silent camera. `cam_preflight_gate.sh` should have been that first look.

## XVIII-3.8 Where this leaves the Rig Run Sheet

The run sheet's order is: clean capture (Gate C, Goal 1) → pipeline (Gate D) → relightable asset → Unreal. Gate C has never been passed. October and November were Gate D and later work, done on a capture that never passed Gate C. That work was not wasted: the offline solve, the RealityScan merge, the time-offset method, the photo-to-LiDAR match and the cloud cleaning are all needed on any capture. But it is why each result was hard to judge, and why 130955 ended "at its limit".

**The one step that is not a repeat is the capture itself**, taken by the method in XVIII-3.3. What stands between here and it, on the record:

1. Jetson back on the rig, camera plugged in directly.
2. The capture slot pointed at `capture_raw.sh` (shows as an advisory red in Rig Check until a capture proves it; `rig_launch.sh` blocks only on a critical red).
3. RIG PRE-FLIGHT button; camera pad: shutter and white balance by eye, Save profile; pad and every browser closed.
4. The dry run: 60 to 90 s, 15 s still, tip down, tip up, a short walk, stop. Then its gates.
5. If the dry run passes: the two-pass capture of the room.

Everything else (transfer test, tools zip on Shadow, kiosk viewed from Shadow) can follow the dry run, because none of it is needed to take it.

## XVIII-4. DECISIONS OF 12-01

- **Dry run benched: yes.** It is the watertight checklist's 60–90 s run. The bench suits it: keyboard and monitor are there, so `~/capture_raw.sh` starts from a terminal with no rewiring. **Room sample benched: no**; it needs free walking, so it waits for the rig.
- **Use the L2 for the dry run even with Shadow down** (operator asked "What would you like to do with the L2?"). Everything most likely to fail is on the Jetson. The bag waits on the SSD; Shadow judges it on 12-02 (sharpness, time offset, top-down for the eye).
- **`capture_raw.sh` stays v1 for the dry run.** It is the version tested. v1.1 (solve hint; the `storage_identifier` check of Master 71 III-C) after it has proven itself.
- **Start-up for the dry run: `~/rig_start_compressed.sh` directly.** The PRE-FLIGHT button runs the same script through `rig_launch.sh`, which I have not read; Master 73 V-A says its stage 2 routes to the old capture script as well.
- **Chat on the phone during the capture.** No browser on the Jetson (Master 68 §9; Master 70 II-I).
- The settled method is XVIII-3.3. The capture plan of 11-29 is superseded where XVIII-3.5 says so; a corrected one-page card is owed.

## XVIII-5. THE DRY RUN — SEQUENCE (one command per turn; each result pasted or photographed before the next)

| # | where | action | expect |
|---|---|---|---|
| 0 | bench | camera cable straight into the Jetson, **no extension**; L2 cabled, **off** | — |
| 1 | Jetson | `~/camctl_launch.sh` → shutter and white balance by eye → Lock for capture → Save profile → close the pad | — |
| 2 | Jetson terminal | `cat ~/arducam_profile.json` | the saved controls; exposure Manual |
| 3 | — | chat to the phone; every browser on the Jetson closed | — |
| 4 | bench | power the L2; wait 15 s | — |
| 5 | terminal A | `~/rig_start_compressed.sh` (leave it running) | "LiDAR data confirmed flowing", "Compressed camera confirmed flowing", "OK: capture-clock anchored", "COMPRESSED BRINGUP DONE" |
| 6 | terminal B | `~/capture_raw.sh` | pre-flight 1/3, 2/3, 3/3 OK → "RECORDING. HOLD THE RIG DEAD STILL for 15 s" → countdown → "MOVE NOW" |
| 7 | in hand | tip down slowly, tip up slowly, a short slow walk within cable reach, back to the start, still 15 s | — |
| 8 | terminal B | **one** Ctrl-C | "STOP 4/4: SUCCESS", three rates near 12 / 251 / 27 Hz, bag path |
| 9 | Jetson | Stop Rig (`~/rig_stop.sh`), then **L2 off** | — |
| 10 | terminal | `grep storage_identifier /mnt/rigdata/fusioncap_<stamp>/metadata.yaml` | not empty |
| 11 | terminal, nothing else running | `~/resolve_pointlio_v2.sh /mnt/rigdata/fusioncap_<stamp> stock 0.5` | a fresh `resolve_…_stock_scans.pcd` |
| 12 | 12-02, Shadow | transfer; `frame_qc`; `bag_health`; `top_down` for the eye; time offset (`align --priors draft`, `poses`) | — |

Not proven before this run, so each may be where it stops: steps 5 to 8 on live sensors with this script; the real `ros2 bag info` text the end check parses (it prints "NOT VERIFIED" and keeps the bag if the format differs); `rig_stop.sh` (not read by me); step 11 on a bag with no live-solve topics in it.

## XVIII-6. STATE OF THE JETSON AT THE CLOSE

- Changed today: only `~/arducam_profile.json` → `~/arducam_profile.json.test_20261201`. Everything of 11-29 stands (Master 86 XVII-2).
- Possibly still running from the pad tests: `camctl_server.py`, and a camera node if the pad was relaunched. `rig_start_compressed.sh` kills and restarts the camera node itself.
- Whether the 8 ft extension is in or out of line now is not confirmed: it was put back for the 11:31 test.
- Not read: `rig_launch.sh`, `rig_stop.sh`, the desktop buttons (asked for, overtaken by the review).

## XVIII-7. OPEN, IN ORDER

1. The dry run (XVIII-5).
2. Shadow (12-02): reachable; transfer; zip 11-29b extracted; `rosbags` in `rigstation`; judge the dry run.
3. From me, no machine needed: the corrected capture card; `capture_raw.sh` v1.1.
4. For the rigged session: capture slot pointed at `capture_raw.sh` (touch start); mirror cover; battery; SSD on the rig.
5. Then the room sample by XVIII-3.3. Open choices to settle from the dry run, not by argument: stop-and-go or continuous; two short passes or one.
6. Standing: everything in XVI-18 to XVI-20 and XVII-7; the operator's eye verdict on `_pl2_clean`; GitHub (not linked to this session; Masters 78, 80, 83–87 and the tools since 10-09 are not there).

## SESSION LOG LINE
- **2026-12-01 (Jetson, benched, L2 off):** Pad opens; "no camera feed" traced over about 1.5 h to the USB run with the 8 ft extension (`VIDIOC_STREAMON` Protocol error; clean without it; intermittent with it) — the fault Master 73 V-B already records. Pad then gave a picture; save and load proven; test profile set aside. Operator: "I think we maybe repeating ourselves here." Review of Masters 68–86 and the capture documents: eight things re-derived this week; the one clean capture named since 09-23 never taken; the method is settled. Two of my statements corrected (extension cable; capture plan of 11-29). Decision: dry run on the bench with the L2, Shadow down until 12-02. NEXT: the dry run.

<!-- ============================================================================ -->
<!-- ##  END 20.13.87 LAYER. 20.13.86 follows VERBATIM (Stone Clause).              ## -->
<!-- ============================================================================ -->


<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.86, 2026-11-29 night close) ***** -->
<!-- Additive layer on 20.13.85 (Stone Clause: nothing lost; 85 is verbatim below).       -->
<!-- THE JETSON IS PREPARED FOR THE NEXT SAMPLE. L2 was OFF all session; nothing captured.-->
<!--  1. capture_raw.sh v1 IS ON THE JETSON (~/capture_raw.sh, md5 515ea570...). Raw      -->
<!--     streams only, NO live Point-LIO (ADR-004 D1; the script 77 called for and that   -->
<!--     was never built). Refusal with the L2 off PROVEN on the Jetson. NOT yet proven   -->
<!--     on live sensors. NOT blessed. Start it from a TERMINAL for the proving capture.  -->
<!--  2. The camera pad could not start: its server had been swept off the Desktop.       -->
<!--     Repaired (~/camctl_server.py; launcher repointed, backup kept). NOT yet launched.-->
<!--  3. No camera profile is saved. By design (Master 74): dial BY EYE on capture day,   -->
<!--     Lock, Save profile. Without it the camera runs on AUTO.                          -->
<!--  4. Rig Check ALL GREEN (six swept kiosk files restored from the vault).             -->
<!--  5. Solve with ~/resolve_pointlio_v2.sh BY NAME. ~/resolve_pointlio.sh is OLDER.     -->
<!--  6. Shadow was OFFLINE: transfer test, tools zip 11-29b, rosbags check still open.   -->
<!-- FILES GO ONTO THE JETSON AS A SELF-CHECKING gzip+base64 LINE. Never a download,      -->
<!--   never a paste of the script text (it ran in the terminal tonight; no harm done).   -->
<!-- NEXT: camera connected, L2 off -> pad opens with live preview -> how the compressed  -->
<!--   start-up is launched -> the capture (CAPTURE_PLAN_same_room_2026-11-29.md).        -->
<!--   No browser on the Jetson during the capture: the chat goes to the phone.           -->
<!-- The operator's eye verdict on _pl_clean / _pl2_clean is still NOT on record.         -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  20.13.86 — THE JETSON PREPARED: RAW CAPTURE SCRIPT, CAMERA PAD REPAIRED, RIG CHECK GREEN (2026-11-29 evening)
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

One session, on the Jetson for the first time since October. The operator worked in a Jetson terminal with the chat in the Jetson's browser; the L2 stayed off; the camera was not connected. Every step was one command, pasted back. Sections XVII-1 to XVII-6 are `MASTER_PENDING_2026-11-29_jetson_prep.md` as written, with the section numbers prefixed. XVII-0 and XVII-7 onward were written at the close.

## XVII-0. THE SESSION IN ONE TABLE

| # | step | result |
|---|---|---|
| 1 | Step 1 delivered (Master 85, capture plan, `rs_bundle_v6.py`, zip 11-29b). Operator: "Are these downloads for the Jeston?" | No. All for Shadow or for reading. The Jetson's scripts were untouched by that work |
| 2 | Operator: "Is the plan still to access Claude via browser on the Jetson?" | Yes for now. The Jetson's work is short text; an install costs memory on an 8 GB capture machine. Once Shadow can pull from the Jetson, its files are readable through the PC's session. Options recorded in XVI-17 are untried |
| 3 | Operator: "a regular terminal on the Jetson? Was there an advantage of Anaconda?" | Regular terminal (bash; `&&` works). Anaconda matters only on Shadow (the tool environments; `&&`) |
| 4 | `tailscale status`, `systemctl is-active ssh` | Jetson on the tailnet, SSH active. **Shadow offline.** Operator: "Having trouble connecting to Shadow right now. Can we continue with prepping the Jetson?" |
| 5 | Disk, capture scripts, the capture script read in full | SSD 582 G free. The slot script still runs Point-LIO live. `capture_raw.sh` never built |
| 6 | `capture_raw.sh` v1 built, sandbox-tested (14 of 14), installed, run with the L2 off | Installed (PASS by md5). Refuses correctly. One paste incident on the way (XVII-4) |
| 7 | Camera profile, camera node, camera pad | No profile (by design). Node is the blessed profile-loading version. **Pad server swept off the Desktop → pad could not start.** Repaired |
| 8 | Offline solve script | v2 present as `~/resolve_pointlio_v2.sh`; the plain name in `~` is an older file |
| 9 | Kiosk wiring, Rig Check | CAPTURE → the live-solve script; no action runs the compressed start-up. Rig Check RED (six swept kiosk files) → restored from the vault → **ALL GREEN** |
| 10 | Operator: "Write the Master and we will start again tomorrow." | This layer |

## XVII-1. What was checked (all read-only unless listed in XVII-2)

| # | check | result |
|---|---|---|
| 1 | `tailscale status` | Jetson up at 100.85.175.10. Shadow (`shadow-qinc8ae6`, 100.109.61.120) **offline, last seen 4 h**. Health warning: the kernel lacks the `connmark` iptables match. Expected to be harmless for device-to-device traffic; NOT proven until a transfer runs |
| 2 | `systemctl is-active ssh` | `active` — the Jetson accepts the connection Shadow will pull with |
| 3 | `df -h /mnt/rigdata ~` | SSD `/dev/sda1` mounted at `/mnt/rigdata`, 582 G free of 938 G. SD card 141 G free |
| 4 | capture scripts in `~` | `point_lio_capture.sh` (8879 B, 09-28, md5 `4578c8c5bd908703546ffc3c6a710f3e`), `point_lio_capture_lean.sh`, `capture_walk.sh`, `rtab_capture_with_images.sh`. **No `capture_raw.sh`** — ADR-004 item 5 / Master 77 NEXT 3 was never built |
| 5 | `point_lio_capture.sh` read in full | Launches Point-LIO live (`rviz:=false`), waits 10 s, records 5 topics (`/aft_mapped_to_init /camera/image_raw/compressed /unilidar/imu /unilidar/cloud /cloud_registered`). The 09-28 change is the inline camera gate. It is the vault's blessed copy (Rig Check GREEN). It is still live solve + raw recording, the combination that froze the Jetson on 09-26 (Master 70 II-B) |
| 6 | `~/arducam_profile.json` | **absent**, and no `arducam_profile*` anywhere in `~`. Per Master 74 this is by design: the profile is per-location, dialled by eye on the day, saved with "Save profile". Not a fault |
| 7 | camera node | `~/rig_camera_compressed.py` md5 `894328fd6bae0fa5d7e165705952ac46` = the blessed profile-loading version of Master 74 |
| 8 | camera pad | `~/camctl_launch.sh` and `~/camctl_button.py` present. The launcher pointed at `~/Desktop/camctl_server.py`, which **did not exist**: it had been swept to `~/Desktop/Sept 30th/` (second identical copy in `~/Downloads`, md5 `76ba64d1f6293f3418e9d4a354e4c989`). So the pad could not start. The server is one self-contained file and writes `~/arducam_profile.json` |
| 9 | offline solve script | v2 (md5 `65b3a617d2d947038ec178c0cae144c4`) is at `~/resolve_pointlio_v2.sh`, `~/Desktop/resolve_pointlio.sh`, `~/Downloads/resolve_pointlio_v2.sh`. **`~/resolve_pointlio.sh` is a different, older file** (md5 `d95c76453e780c40dc57cdf7301b4583`). Use `~/resolve_pointlio_v2.sh` by name |
| 10 | kiosk wiring (`~/rig_originals/rig_kiosk_server.py`) | `capture` → `~/point_lio_capture.sh`; `start` → `~/rig_start.sh`; `start_lean` → `~/rig_start_lean.sh`. No action runs `rig_start_compressed.sh`. An action is `gnome-terminal -- bash -c <script>` (line 469). "Capturing" is read from `/aft_mapped_to_init` (line 46), which a raw capture does not publish |
| 11 | `~/rig_check.sh` | First run RED: six kiosk display files missing from `~/Desktop` (swept). GREEN: `rig_start_compressed.sh`, `cam_preflight_gate.sh`, `rig_camera_compressed.py` (CRITICAL), `point_lio_capture.sh`, `rig_start_lean.sh`, `rig_stop.sh`, `restore_kiosk.sh`. After the fix in XVII-2: **ALL GREEN** |

## XVII-2. What was changed on the Jetson (three changes, each reversible)

1. **`~/capture_raw.sh` v1 installed** (md5 `515ea5703325bcdd1f361b87afb94f64`, 7938 B), by a gzip+base64 line that checks its own md5 (PASS). New file; nothing overwritten. Not in the vault; not wired to the kiosk.
2. **Camera pad repaired.** `~/Desktop/Sept 30th/camctl_server.py` copied to `~/camctl_server.py` (md5 `76ba64d1…`, the location Master 73 V-C names). `~/camctl_launch.sh` line 26 now runs `$HOME/camctl_server.py`; the launcher as it was is kept at `~/camctl_launch.sh.bak_20261129`. NOT yet launched: needs the camera connected.
3. **Six kiosk files restored to `~/Desktop` from the vault** with `cp -n` (`map_accumulator.py rig_kiosk_server.py cloud.html launch.html rig_kiosk.html three.min.js`), exactly the FIX lines Rig Check printed.

## XVII-3. `capture_raw.sh` v1

Built from the `point_lio_capture.sh` the operator pasted. Records `/unilidar/cloud /unilidar/imu /camera/image_raw/compressed` and nothing else (ADR-004 D1).

- Kept unchanged in construction: the single-instance lock (the same lock path, so the two capture scripts cannot run together), the SSD mountpoint guard, the LiDAR pre-flight with patient retries, the camera rate gate, `setsid ros2 bag record` with no `set -m`, one Ctrl-C, the pause before the window closes.
- Removed: the Point-LIO launch, the 10 s init wait, the PCD copy, `/aft_mapped_to_init`, `/cloud_registered`.
- Added: IMU pre-flight; refusal of an existing bag folder; a check that the recorder is alive after 4 s; a 15 s dead-still countdown then "MOVE NOW"; after the stop: `metadata.yaml` present, the three message counts read from `ros2 bag info`, rates printed against 12 / 251 / 27 Hz with a LOW flag, FAIL on an empty stream, "NOT verified" if the counts cannot be read.

**Proven:** sandbox suite 14 of 14 against a stand-in `ros2` (normal run; Ctrl-C during pre-flight, recorder start, countdown and capture; LiDAR, IMU, camera missing; recorder not starting; bag not finalized; empty stream; low rate; unreadable info; second instance; existing name). On the Jetson with the L2 off: refuses at pre-flight 1/3, "nothing captured", lock released.
**Not proven:** anything against live sensors — the real `ros2 bag record` stop, the real `ros2 bag info` text (the count check prints "NOT verified" and keeps the bag if the format differs), a full-length walk.
**Known flaw in v1:** the closing hint says `resolve_pointlio.sh`; on this Jetson that name in `~` is the old script. The line to run is `~/resolve_pointlio_v2.sh <bag> stock 0.5`. Correct the hint in v1.1.

Test files: `jetson/test/fake_ros2`, `jetson/test/run_tests.py` (sandbox). A stand-in recorder written in bash cannot be used: a background job in a non-interactive shell starts with SIGINT ignored and bash cannot trap it; the real recorder installs its own handler.

## XVII-4. Incident

The operator pasted the script's text into the terminal instead of saving the file. The interactive shell ran it line by line: it took the lock, sourced ROS, and stopped at pre-flight 1/3 (L2 off). Nothing captured, nothing killed. `!!!` in the messages was rewritten by history expansion. Pressing Enter exited that shell and released the lock (checked: no lock, no recorder). Cause on my side: I asked for a browser download on a machine where the Master already records that downloads and pastes fail (20.13.17 "FILE-TRANSFER LESSON"). The gzip+base64 self-checking line is the method for the Jetson.

## XVII-5. Decisions and corrections

- **This capture starts from a terminal** (`~/capture_raw.sh`), not the kiosk button. It is what the button does. Bless and wire to the kiosk slot only after it proves a good capture (vault rule).
- No browser on the Jetson during the capture (ADR-004 D1). The chat is in that browser, so the operator works from the capture plan or a phone during the capture.
- Correction to my own statement in chat: I said the missing profile meant the save "didn't happen or didn't stick". Master 74 says a profile is per-location and saved on the day. The actual defect was the pad not being able to start.
- Correction to the capture plan (11-29), item 2: the script in the slot does record the three streams, but with live Point-LIO; the raw script now exists as `capture_raw.sh`. Item 4: v2 is `~/resolve_pointlio_v2.sh`, not `~/resolve_pointlio.sh`.

## XVII-6. Open, in order

1. Camera connected, L2 off: launch the pad (desktop button or `~/camctl_launch.sh`), confirm it opens with a live preview. On capture day: dial by eye, "Lock for capture", "Save profile"; confirm `~/arducam_profile.json` exists.
2. How `rig_start_compressed.sh` is launched (button or terminal) and what it starts; read the project copy against the blessed one.
3. Shadow: back online; `tailscale status` shows a direct connection; pull one small file with `scp`; checksum. Extract zip 11-29b; check `rosbags` is installed in `rigstation`.
4. `capture_raw.sh` v1.1: the solve hint.
5. The capture (CAPTURE_PLAN_same_room_2026-11-29.md) → `~/resolve_pointlio_v2.sh <bag> stock 0.5` → transfer → measure the time offset first.

## XVII-7. WHERE THE JETSON STANDS AT THE CLOSE

| item | state |
|---|---|
| Incoming connection for the transfer (SSH over Tailscale) | ready on the Jetson side; untested end to end (Shadow offline) |
| Capture disk | `/mnt/rigdata`, 582 G free |
| Rig Check | ALL GREEN |
| `~/capture_raw.sh` v1 | installed; refusal proven; live sensors not yet; not blessed; not on a button |
| `~/resolve_pointlio_v2.sh` | present, md5 `65b3a617…` |
| Camera node | blessed profile-loading version |
| Camera pad | repaired; not yet launched |
| Camera profile | none; to be saved on capture day by the operator's eye |
| How `rig_start_compressed.sh` is launched | **not established.** The kiosk's START buttons run `rig_start.sh` / `rig_start_lean.sh` |

Unchanged on Shadow: everything in XVI-18 to XVI-20. Zip 11-29b is still not extracted. The latest model is still `S4_mesh_pl2_clean_photostex` and the operator's eye has still not ruled on it.

## XVII-8. FIRST ACTIONS NEXT SESSION (one command per turn; L2 OFF until a clear command)

1. Connect the camera's USB. `ls -la /dev/arducam` → the symlink exists.
2. Launch the pad (`~/camctl_launch.sh` or its desktop button). It opens a separate full-screen Firefox on port 8081 and starts the camera node if it is not running. Confirm a live preview. [How the full-screen pad is closed has not been read from its code; Alt+F4 is the expectation.]
3. Read how the compressed start-up is launched (`rig_launch.sh`, the desktop buttons, `rig_start_compressed.sh` against the project copy).
4. `capture_raw.sh` v1.1 (solve hint → `resolve_pointlio_v2.sh`), delivered as a self-checking line.
5. Capture day, in the room's light: pad → dial by eye → Lock for capture → Save profile → `cat ~/arducam_profile.json`. Close the pad and every browser. Then the Golden gates with `rig_start_compressed.sh` and `~/capture_raw.sh` in the capture slot, the walk of the capture plan, one Ctrl-C.
6. A short proving capture first (the 15 s still, tip down and up, a few steps, stop) is the cheap way to prove the script on live sensors before the 6–8 minute walk. [Proposed here; not yet put to the operator.]
7. L2 off → `~/resolve_pointlio_v2.sh <bag> stock 0.5` with nothing else running.
8. Shadow when reachable: transfer test, zip 11-29b, `rosbags` in `rigstation`, then XVI-19 items 4 and 5 (time offset first).

## XVII-9. RULES ADDED OR SHARPENED TODAY

- **Jetson file transfer:** a single gzip+base64 line that writes the file and prints PASS or FAIL on its md5. Tested in an interactive shell in the sandbox before it is given. Never "download this", never the script text in a code block the operator might paste.
- **Jetson commands** are for a regular terminal (bash). The Anaconda Prompt and the PowerShell `&&` rule are Shadow matters.
- **A name is not a version on the Jetson:** `resolve_pointlio.sh` exists in three places with two different contents. Call scripts by the path whose md5 was checked.
- **Files on the Jetson's Desktop get swept** into dated folders. The pad server and six kiosk files were both found this way. Anything a launcher depends on lives in `~` or is restored from the vault.
- **Read the project before calling something a fault:** the missing camera profile was by design (Master 74).

## XVII-10. FILES OF THIS SESSION

| file | md5 | where |
|---|---|---|
| `capture_raw.sh` v1 | 515ea5703325bcdd1f361b87afb94f64 | Jetson `~/`; project `claude/capture_raw.sh`; chat download |
| `camctl_server.py` | 76ba64d1f6293f3418e9d4a354e4c989 | Jetson `~/` (copy of the swept file) |
| `camctl_launch.sh` (edited, line 26) | not taken | Jetson `~/`; previous version `~/camctl_launch.sh.bak_20261129` |
| `MASTER_PENDING_2026-11-29_jetson_prep.md` | — | project; chat download; folded in here |
| test harness (`fake_ros2`, `run_tests.py`) | — | sandbox only (`/home/claude/jetson/test/`) |

Not in GitHub: everything listed in XVI-19 "Standing", plus `capture_raw.sh` and this Master.

## SESSION LOG LINE
- **2026-11-29 (evening, Jetson):** First Jetson session since October, L2 off. Tailscale and SSH ready on the Jetson; Shadow offline. Found the capture slot still runs Point-LIO live and that `capture_raw.sh` was never built; built it from the operator's script, tested 14 of 14 in the sandbox, installed it by a self-checking line, proved its refusal with the L2 off. Found the camera pad unable to start (server swept off the Desktop) and repaired it; no profile saved, by design. Rig Check RED → six kiosk files restored from the vault → ALL GREEN. Solve script v2 confirmed under `~/resolve_pointlio_v2.sh`. One paste-into-terminal incident, no harm. NEXT: camera connected, pad test, how the compressed start-up is launched, then the capture.

<!-- ============================================================================ -->
<!-- ##  END 20.13.86 LAYER. 20.13.85 follows VERBATIM (Stone Clause).              ## -->
<!-- ============================================================================ -->


<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.85, 2026-11-29 close) *****       -->
<!-- Additive layer on 20.13.84 (Stone Clause: nothing lost; 84 is verbatim below).       -->
<!-- THREE THINGS FOUND IN THREE DAYS (28-29 Nov), ALL ON CAPTURE 130955:                 -->
<!--  1. THE SHAPE LIMIT IS THE LIDAR CLOUD. 2 cm of point noise (the L2's own) plus       -->
<!--     layers of 2-10 cm: A SURFACE HIT AT A GLANCING ANGLE READS 2.5-8 cm TOO CLOSE.    -->
<!--     Cleaned cloud (angle law + look consensus + smoothing, no plane snap):            -->
<!--     3.40 M -> 5.33 M triangles; ceiling, walls, sofa clean. Mirror and holes worse.   -->
<!--  2. REALITYSCAN READS THE SIDECAR'S VERTICAL LENS CENTRE IN WIDTH UNITS. Our tools     -->
<!--     wrote height units: every photo's colour was placed 15-20 px (1 deg) off in       -->
<!--     every run since October. Fixed (rs_photolidar v1.1+, rs_bundle v6). Align         -->
<!--     0.97 -> 0.76 px median. Visible gain in close-ups, small at room scale.           -->
<!--  3. THIS SAMPLE IS AT ITS LIMIT. What is left comes from the walk: 245 usable photos, -->
<!--     glancing views, rooms seen only through openings.                                 -->
<!-- CORRECTIONS to 84 and 82 are in XVI-1. 84's "shape from 900 LiDAR positions" plan is  -->
<!--   WITHDRAWN: 900 and 245 positions give the same shape.                               -->
<!-- LATEST MODEL: C:\rig\rs\out_130955\S4_mesh_pl2_clean_photostex.rsproj  (5.34 M tris)   -->
<!--   video: C:\rig\rs\room_130955_lens_centre_walkthrough_2026-11-29.mp4                  -->
<!--   The operator's eye verdict on _pl_clean and _pl2_clean is NOT on record.            -->
<!-- NEXT = A NEW SAMPLE OF THE SAME ROOM, WALKED DIFFERENTLY. Before it (XVI-19):         -->
<!--   transfer set-up Jetson -> Shadow; tools zip 11-29b on Shadow (not yet extracted);   -->
<!--   CAPTURE_PLAN_same_room_2026-11-29.md. THE TIME OFFSET MUST BE RE-MEASURED on the    -->
<!--   new capture (-0.308 s belongs to the old raw-camera pipeline).                      -->
<!-- Rig state unchanged: L2 OFF; Jetson not used; Shadow only.                            -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  20.13.85 — THE CLOUD CLEANED; THE LENS-CENTRE SLIP; THE SAMPLE AT ITS LIMIT (2026-11-28 and 29)
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

Two sessions. 11-28 was stopped part-way at the operator's request and its findings were banked as `MASTER_PENDING_2026-11-28_cloud_findings.md`; 11-29 continued. Sections XVI-1 to XVI-15 are that note as it was written, in order, with the section numbers prefixed. Where a later section overtakes an earlier one, the later one stands (XVI-10's plan was carried out in XVI-11 and 12; XVI-13's "owed" item is done in XVI-16). XVI-16 onward were written at the close.

## XVI-0. THE TWO DAYS IN ONE TABLE

| # | day | step | result |
|---|---|---|---|
| 1 | 11-28 | Plan of 84 tested against the two existing models before building anything | 900 and 245 LiDAR positions give nearly the same shape. Plan withdrawn (XVI-1, 2) |
| 2 | 11-28 | The original cloud measured in the sandbox | 2 cm point noise, same standing still as moving; layers of 2–10 cm that depend on the viewpoint (XVI-3) |
| 3 | 11-28 | Four explanations tested and rejected | time-smooth pose correction; angle bias / scale; range bias / scale; field-of-view position (XVI-4) |
| 4 | 11-28 | Per-point timing recovered; error measured against range and angle | **glancing-angle law**: 2.5–8 cm too close beyond 50° (XVI-5) |
| 5 | 11-29 | Look consensus, then smoothing; cleaned cloud written to Shadow | floor and ceiling flat to ±3 mm over the walk (XVI-11) |
| 6 | 11-29 | `lidar` + `mesh` on the cleaned cloud (`_pl_clean`) | MERGED; **5,328,070 triangles** (3,402,984); shape clearly better, colour the same, mirror and holes worse (XVI-12) |
| 7 | 11-29 | Operator: how long was the sample; sample again or keep honing? | 209 s. Advice: sample again, walked differently, after one more check here (XVI-17) |
| 8 | 11-29 | Operator: machines and transfer; "make sure we do that install before the next sample" | Tailscale stays; Shadow pulls with `scp` (XVI-17, 19) |
| 9 | 11-29 | Re-match rehearsed in the sandbox; edge-shadow filter tried | no gain; little change. Neither run on Shadow (XVI-13) |
| 10 | 11-29 | RealityScan's textured model compared with the photos it was made from | **lens-centre units slip**, 13–17 px in all 16 cases (XVI-13) |
| 11 | 11-29 | `--residecar`, `align`, `lidar`, `mesh` (`_pl2`, `_pl2_clean`) | align 70,743 points at 0.76 px median; offset gone; gain visible in close-ups (XVI-15) |
| 12 | 11-29 | "Let's do step 1": bundler, capture plan, this Master | `rs_bundle_v6.py`, `rs_photolidar.py` v1.2, capture plan (XVI-16, 18, 19) |

## XVI-1. Corrections to Master 20.13.84 (stated plainly)

1. **"The shape came from only 245 LiDAR positions; that is the cause of the ceiling tear" is wrong.** The 900-position model of 27 Nov midday (`_retime_mount`) and the 245-position model of the evening (`_pl`), rendered with colour off from the same viewpoints, have nearly the same shape: same ragged arch, same lumpy furniture, same rough ceiling patch. Picture: `shape_900_vs_245_2026-11-28.jpg`. The plan "shape from all 900 LiDAR positions" (XV-I item 1) is withdrawn; it would have cost three runs and changed almost nothing.
2. **XV-D says `S4_mesh_pl_photostex` took its geometry "from the LiDAR views only". Wrong.** The mesh log shows only `-enableTexturingAndColoring false` on the LSP views. Photos and LiDAR views both fed the shape (`--mesh-from both`); only colour was restricted to photos. The same holds for `_retime_mount`. Because the shape barely changed while photo registration changed a great deal, the shape is evidently LiDAR-driven anyway.
3. **Master 82 (XIII-A) reads the cloud's thickness as "translation drift between passes of the offline solve" and says "sensor noise would be σ ≤ 8 mm". Both need correcting** (XVI-3 and XVI-5).

## XVI-2. Where the model is rough

- **Flat and clean** wherever October's `cloud_snap` moved points onto a plane (74.4 % of points).
- **Rough at the centimetre scale** everywhere else: furniture, arch edge, mantel, patches of ceiling and wall the snap missed.
- **The "ceiling tear" is a snap edge.** Points within 5 cm of a plane were moved onto it; points just beyond stayed where they were. A surface that leaves the plane gradually gets a cliff where it crosses 5 cm.

So the shape limit is the LiDAR cloud, not RealityScan and not the number of views.

## XVI-3. The cloud's error has two parts

**Part A — per-point noise of the L2, about 2 cm.**

| measure | value |
|---|---|
| spread of points across a surface, per 10 cm patch (half the 16–84 % width) | 16–26 mm on the main planes |
| core σ with the rig standing still (first 8 % of points) / moving / standing still at the end | floor 15.1 / 18.8 / 15.1 mm; ceiling 14.5 / 19.1 / 14.8; walls 20–27 in all three |
| scatter inside one burst of 500 consecutive points (about 15 ms) | 21 mm |
| two random halves of the points, surface per 10 cm patch | agree to **1.7–2.6 mm** median (p90 5–8 mm) |

It is the same size standing still as moving, so it is not SLAM drift. It averages out. (The Unitree L2 is specified at ±2 cm.)

**Part B — double layers of 2–10 cm that depend on where the rig was looking from.**

Seen from the rig's start/end position, compared with the same surface measured while walking near it: far floor about 5–7 cm high, far ceiling about 4–5 cm low (the room reads 8–10 cm shorter at 3 m), the near side wall 6–9 cm close. First half of the walk against second half, per 10 cm patch: 4–11 mm median, p90 12–35 mm.

## XVI-4. What does NOT explain the layers (tested, negative)

| hypothesis | test | result |
|---|---|---|
| Pose drift over time (Master 82's reading) | a time-smooth rigid correction of the cloud (6 numbers every 0.06–0.3 s), planes as landmarks, three planes held out | held-out planes did not tighten (19→20, 33→32, 34→36 mm); repeated with duplicate planes merged and a wide capture band: floor improved only partly, held-out planes still not |
| L2 angle bias or angle scale about its axis | standing-still data, exact geometry, scan of the parameter | 28.8 → 24–25 mm at best |
| L2 range bias or range scale | same | no gain |
| Error tied to position in the L2's field of view | residual by off-axis angle and by direction around the axis, after XVI-5's law | flat: 0 ± 3 mm and ± 7 mm |

## XVI-5. What does explain most of it — the glancing-angle law

**Per-point timing first.** The `.ply` keeps the points in time order but carries no time. Spreading them evenly over the 209 s is wrong by up to 16 s. Recovered instead: the L2 on this rig sees only the half-space in front of it (ADR-004 F5), so for each stretch of 20,000 points I found the time at which the bundle's pose track has the sensor facing them, and fitted one never-backwards timeline through all stretches. With it **99.88 % of all points lie in front of the sensor** (0.57–0.68 with even spreading). Sensor position, range and angle are then known for every point. [APPROXIMATE: built from the bundle's 900 poses; ambiguous by a fraction of a second where the rig neither turns nor moves.]

**The law.** Reference for each 10 cm patch of each plane = its close, square-on looks (range < 2 m, under 45° from square-on). Displacement of all other looks, towards the sensor, median mm:

| range \ angle from square-on | 0–20° | 20–35° | 35–50° | 50–60° | 60–70° | 70–80° |
|---|---|---|---|---|---|---|
| 1.0–1.5 m | −5 | −2 | +10 | +24 | +41 | . |
| 1.5–2.0 m | −6 | −2 | +6 | +23 | +36 | . |
| 2.0–2.5 m | −15 | −9 | +9 | +27 | +45 | +56 |
| 2.5–3.0 m | −23 | −12 | +4 | +48 | +47 | +84 |
| 3.0–4.0 m | −23 | −2 | +4 | +5 | +68 | +70 |

**A surface hit at a glancing angle reads 2.5–8 cm too close to the sensor.** It depends mainly on the angle, weakly on range. 27 % of the cloud's points were measured at more than 60° from square-on. Cause not established (beam footprint at glancing incidence is the likely kind of cause). [MEASURED on one capture, one room; 2.39 M on-plane points.]

**Effect of correcting by this law** (each point moved along its local surface normal by the table value):

| | before | after |
|---|---|---|
| on-plane points, spread about the reference | 30.6 mm | 23.3 mm (about the noise of part A) |
| floor, far end of room, spread | 33.3 mm | **15.5 mm** |
| ceiling, far end, spread; height over the walk | 27.9 mm; −39 … −103 | **13.2 mm; −102 … −114** |
| median by angle band 50–60° / 60–70° | +26.7 / +51.0 mm | −0.4 / +0.5 mm |

## XVI-6. What the law leaves — open

From the start/end viewpoint only, surfaces near the rig still disagree with the walking-phase looks: floor at room centre 3–4 cm (−37 against about 0), floor near the arch about 2.5 cm, side wall 7 by 7–9 cm, side wall 4 by 3–5 cm in the first and last 15 s. Ceiling and the far surfaces agree. A time-dependent pose correction applied after the law tightened the floor (37.6 → 19.3 mm at room centre) but worsened other patches and again did not help held-out planes. Not adopted. Cause open.

## XVI-7. Smoothing prototype (part A)

Local-surface smoothing (points in 2 cm cells; a plane fitted to the neighbours, weighted along the surface, scale 35 mm, wider where points are thin; a second pass for flat sheets that never averages across a crease).

- Synthetic flat sheet with 20 mm noise: 1.1 mm after one pass, 0.3 mm after the flattening pass.
- Real ceiling patch (single layer): 13.0 → 2.1 → 0.7 mm.
- Real floor patch at room centre, picture wall, window wall: stay 11–43 mm thick. Smoothing cannot merge the layers of part B, and curtains and frames are real relief.

So smoothing works on noise and must come after the layers are dealt with.

## XVI-8. In progress when the session stopped (not evaluated — no result to report)

"Look consensus": split the points of each 15 cm surface patch into separate looks (5 s of the walk each), take each look's offset across the surface, and move every look onto the weighted median of all looks. It needs no model of the cause. The code ran once and failed on a bookkeeping error; the fixed run was stopped before it finished.

## XVI-9. Files

- `cloud_prototypes_2026-11-28.zip` (md5 ddafbcc32e503b4195809ed495eaf6b7): all prototype scripts of today, the measured law (`bias_table.npy`) and the recovered timeline (`timewarp2.npz`). Chat download; also written to `C:\rig\rs\` so a later session can read it back. **Prototypes, not tools: nothing in it belongs in `C:\rig\rs\tools`.**
- `shape_900_vs_245_2026-11-28.jpg`: chat download.
- Asked for and refused by the session (not by the operator): read access to `C:\rig\out\r130955` (re-solved scans and pose track). Worked from the bundle's 900 poses instead.

## XVI-10. Plan from here

1. Finish and score the look consensus on top of the law (floor/ceiling/wall tables over the walk; half-against-half per patch).
2. Smooth; render the before/after as depth views from rig positions.
3. Make the cleaned cloud here and write it to Shadow; then two existing stages, one command per turn: `lidar --from S1_align_pl.rsproj --cloud <cleaned cloud>` on a new tag, then `mesh --texture-from photos`. The eye judges.
4. Only if the eye passes: build it into `cloud_snap.py` (same name, v2) with a selftest and the suite; and re-run `rs_photolidar` against the new surface.
5. Carry upstream: the glancing-angle error is a property of the sensor on this rig. It belongs in capture planning (look at surfaces square-on, from close) and, if it holds on a second capture, in the solve.

Status of the scale question: every step above is automatic and uses only the cloud and the bundle's poses. Proven on one room only.

---

## XVI-11. Continued 2026-11-29 — the look consensus works; a cleaned cloud is on Shadow

**Look consensus, scored** (surface height in mm over the walk, 15 s bins, true time; start/end viewpoint is the first and last two bins):

| patch | after the glancing-angle law only | after the law + look consensus |
|---|---|---|
| floor, room centre | −37 … +15, spread 25.5 | **−7 … −13, spread 16.6** |
| floor, far end | −15 … +14, spread 15.5 | **−2 … −4, spread 12.1** |
| floor, near arch | −41 … −5, spread 23.6 | **−17 … −24, spread 19.1** |
| ceiling, room centre / far end / near arch | spread 14.1 / 13.2 / 13.3 | 13.1 / 12.2 / 12.5 |
| side walls 4 and 7 | 6 … 62 ; −95 … −4 | 24 … 58 ; −92 … −8 (unchanged) |

Round 1 look offsets: median 4.9 mm, p90 16.7, p99 33.6 mm; round 2: median 0.8 mm. The remaining spread (12–19 mm) is the L2's point noise, which smoothing removes. The two side-wall patches did not move: a look 7–9 cm from the rest is treated as a separate surface. It may be real (objects in front of the wall seen only from the start position). Open.

**Cleaned cloud** `C:\rig\rs\clean_130955\cloud_clean.ply` (79,093,471 B, md5 5be0ef83756e0642e71f76b4cec3cd49; `report.txt` beside it): timing → glancing-angle law → look consensus (2 rounds) → smoothing (35 mm; flat sheets at 90 mm, never across a crease; 45.7 % of points on a sheet smooth to 6 mm) → 1,884 isolated points dropped. 5,272,886 points, order and format kept. Total move from the measured cloud: median 25.4 mm, p90 69.0, p99 106.8 mm. **No plane snapping.** Made in the sandbox by prototype code and written to Shadow through the session link. Picture: `cloud_before_after_2026-11-29.jpg` (depth views of October's snapped cloud and the new cloud from four rig positions).

Tested and not adopted: dropping points that smoothing moved more than 6 cm (3 % of points) — no visible change in the depth views.

**Rehearsed against the emulator** (names and arguments only): `lidar --from S1_align_pl.rsproj --cloud …\clean_130955\cloud_clean.ply --merge-georef --lidar-params lidar_import_georef.xml --tag _pl_clean` → `S2_lidar_pl_clean.rsproj`, views in `out_130955\cloud_pl_clean\cloud_clean\`; then `mesh --from S2_lidar_pl_clean.rsproj --tag _pl_clean --texture-from photos` → `S4_mesh_pl_clean_photostex.rsproj`, `S4_room_pl_clean_photostex.fbx`. One variable against `_pl`: the cloud.

## XVI-12. 2026-11-29 — the cleaned cloud through RealityScan (`_pl_clean`)

Two commands on Shadow, one variable against `_pl` (the cloud):

| stage | result |
|---|---|
| `lidar --from S1_align_pl.rsproj --cloud clean_130955\cloud_clean.ply --merge-georef --lidar-params lidar_import_georef.xml --tag _pl_clean` | **MERGED**: Component 0 (1) = 490 cameras, 422,696 points, 1.15 / 0.98 px. Laserscan component 245 views, **368,830 points** (220,624 on the snapped cloud). LSP frame check 0.000 m. The gate prints "GATE FAIL (lidar): MERGED … go straight to 'mesh'" — that wording is the merged case, as on 11-27 |
| `mesh --from S2_lidar_pl_clean.rsproj --tag _pl_clean --texture-from photos` (388 s; Normal detail 175 s) | **GATE PASS (mesh)**. `S4_room_pl_clean_photostex.fbx` 162,139,232 B, texture 8192² (58,867,636 B) |

| | `_pl` (snapped cloud, 11-27) | `_pl_clean` (cleaned cloud, 11-29) |
|---|---|---|
| triangles / vertices | 3,402,984 / 2,167,918 | **5,328,070 / 3,183,222** |
| LiDAR-view points | 220,624 | 368,830 |

**What the renders show** (ray-cast here from the exported models, same six viewpoints; `model_shape_fri_vs_today_*.jpg`, `model_colour_fri_vs_today_*.jpg`; walk-through `room_130955_clean_cloud_walkthrough_2026-11-29.mp4`, 17,981,223 B, md5 3ba361c6f3c17aa7f513eaeb783d6e90, same path as the 11-27 video):

- **Shape, better:** the ceiling is one clean surface (the rough patch and its snap edge are gone); walls and wall–ceiling corners are clean; the sofa back is a smooth surface; curtains show folds; less pocking everywhere.
- **Shape, not better:** the picture-wall area around the frames is still rough; the arch edge and the lamp and chairs by it are still ragged.
- **Shape, worse:** the mirror over the mantel is now pitted with holes (the LiDAR does not measure a mirror; the snap used to paper over it); the doorway hole and the holes in the room beyond the arch are larger.
- **Colour:** nearly the same as 11-27 in these views. Flat surfaces were already in place; the soft areas (mantel, arch edge, clutter) are still soft.
- The dark crack lines on the ceiling near the arch are in the colour only; the shape is clean there. They are a gap in photo coverage of that ceiling, not a tear in the shape. (11-27 called it a ceiling tear.)

**Verdict pending: the operator's eye.** Mine: a clear gain in shape, little gain in colour, two regressions (mirror, larger holes).

Not yet done: `rs_photolidar` re-run against the new surface (the 245 photos were matched to the old, lumpier one); the viewer page still shows the 11-27 model; `cloud_snap.py` v2 not built.

## XVI-13. 2026-11-29, later — two dead ends closed in the sandbox, and a units slip found in the sidecars

**Dead end 1: re-matching the photos to the cleaner surface.** Rehearsed here on the first 50 photos with identical settings against three surfaces. Held-out mismatch after the solve: `_retime_mount` model 2.0 px (p90 16.4), `_pl` model 2.0 px (p90 14.7), `_pl_clean` model **1.9 px** (p90 16.7). Lens and camera offset the same on all three (16.38–16.41 mm; about +0.02 / −0.06 / −0.10 m). No gain: not worth a run on Shadow. It also shows the rig constants did not depend on the cloud's glancing-angle error.

**Dead end 2: removing "edge shadow" points** (consecutive LiDAR points whose step runs along the viewing ray, 8° and 10° thresholds; 9–11 % of points). Little visible change around object edges in the depth views. Not adopted.

**Finding: RealityScan reads `xcr:PrincipalPointV` in units of the image WIDTH. Our tools wrote it in units of the height.**

- Test: RealityScan's own textured model rendered from 8 photo poses, compared with the photos themselves (phase correlation), on both the `_pl` and the `_pl_clean` model. With the lens centre as `rs_photolidar` solved it (cy 575.1): the model sits **13.1–16.6 px below** the photo in every one of the 16 cases, sideways error under 1.6 px. With the width reading (cy 560.2): **within 1.4 px** in all 16. Picture: `lens_centre_check_2026-11-29.jpg`.
- Meaning: RealityScan placed every photo's centre 14.9 px too high, about 1° of pitch. Each photo's colour lands that far off along its own vertical: about 3.4 cm on a wall 2 m away, and a different amount at a different distance, so photos disagree with each other.
- Since when: `rs_bundle.py` v1–v5 writes `(cy − H/2) / H`; for the bundle's lens that is a 20.4 px error in every RealityScan run since October. `rs_photolidar.py` v1 copied the form (14.9 px with its solved lens). `PrincipalPointU`, focal length and aspect are right.
- [MEASURED on RealityScan 2.1.1's output; not taken from documentation.]

**Tool:** `rs_tools_update_2026-11-29.zip` (md5 2afc36062ae8076a29cad133f3dd536c) = `rs_photolidar.py` **v1.1** (file md5 00ee0da779871b01bb844acde3965147): writes `(cy − H/2) / W`; new mode `--residecar <v1 output folder> --out <new folder>` copies the photos and rewrites the sidecars without a new solve (source only read; fails if nothing would change); selftest gains 4 checks, PASS; suite 137 PASS. Written to `C:\rig\rs\`.

**Plan (one variable against `_pl_clean`: the sidecars' lens centre), one command per turn:**
1. Anaconda Prompt: `tar -xf C:\rig\rs\rs_tools_update_2026-11-29.zip -C C:\rig\rs\tools && python C:\rig\rs\tools\rs_photolidar.py --residecar C:\rig\rs\out_130955\images_pl --out C:\rig\rs\rsbundle_130955_pl2\images`
2. `rs_merge.py C:\rig\rs\rsbundle_130955_pl2 C:\rig\rs\out_130955 align --tag _pl2`
3. `… lidar --from …\S1_align_pl2.rsproj --cloud C:\rig\rs\clean_130955\cloud_clean.ply --merge-georef --lidar-params …\lidar_import_georef.xml --tag _pl2_clean`
4. `… mesh --from …\S2_lidar_pl2_clean.rsproj --tag _pl2_clean --texture-from photos`

**Owed:** the same fix in `rs_bundle.py` (as `rs_bundle_v6.py`, with the rig constants).

## XVI-14. Before the next sample (operator's instruction, 2026-11-29: "make sure we do that install before the next sample")

- **Transfer set-up Jetson → Shadow:** Tailscale stays the link; Shadow pulls with `scp` over it, into a folder the session can read, with a checksum at the end. Check `tailscale status` for a direct connection first. Connect `C:\rig` as a whole to the Claude session.
- `rs_bundle_v6.py`: lens-centre units, time offset −0.308 s, mounting rotation, lens 16.30 mm with k1 / k2, camera-centre offset.
- A one-page capture plan for the same room: square-on from 1–2 m, into every room, slow turns, shutter lock.

## XVI-15. 2026-11-29 — the lens-centre fix through RealityScan (`_pl2`, `_pl2_clean`)

Four commands on Shadow (PowerShell; the first needed `;` in place of `&&`). One variable against `_pl_clean`: `PrincipalPointV` in the 245 sidecars.

| stage | result |
|---|---|
| `rs_photolidar.py --residecar out_130955\images_pl --out rsbundle_130955_pl2\images` | 245 photos copied, 245 sidecars rewritten; V −0.020747 → −0.012967; DONE |
| `align --tag _pl2` (exact priors) | **70,743 points, mean 1.00 / median 0.76 px** (`_pl`: 66,848, 1.15 / 0.97). GATE PASS |
| `lidar --from S1_align_pl2.rsproj --cloud clean_130955\cloud_clean.ply --merge-georef … --tag _pl2_clean` | MERGED: 490 cameras, 422,165 points; Laserscan 369,958 |
| `mesh --from S2_lidar_pl2_clean.rsproj --tag _pl2_clean --texture-from photos` (398 s) | GATE PASS. 5,336,264 triangles; FBX 162,165,312 B; texture 8192², 61,192,884 B |

**Check on the result** (RealityScan's textured model rendered from the same 8 photo poses, lens centre as solved): offset against the photos now **−0.7 … +0.4 px vertical** (was +13 … +17), sideways under 1.6 px. The fault is gone.

**What the renders show** (`model_lens_centre_closeups_2026-11-29.jpg`, `model_lens_centre_views_*_2026-11-29.jpg`): colour now sits on the shape it belongs to — clearest on the lamp by the arch, the small frames, and the edges of the picture frames. The gain is visible in close-ups and small at room scale. Edge agreement with the photos (8 views): median 0.453 → 0.481, better in 6 of 8. Softness at the mantel, the ragged arch edge, the holes and the pitted mirror are unchanged.

**Reading.** The lens-centre slip was real and is fixed, and RealityScan's own align confirms it. It was not the main cause of the remaining softness. With the timing, mount, lens, cloud and lens-centre corrections all in, what is left on this sample is what the walk itself fixed: 245 usable photos at 2.3 MP, glancing views, rooms seen only through openings.

## XVI-16. `rs_bundle_v6.py` AND `rs_photolidar.py` v1.2 (built 2026-11-29; sandbox only — not yet extracted on Shadow)

**`rs_bundle_v6.py`** (md5 478e94dc2aaa82dd779c64b944592350; from v5, md5 e5e3279f…):

| change | detail |
|---|---|
| Lens-centre units | `PrincipalPointV = (cy − H/2) / W` |
| Time offset | default −0.308 s (was +0.180). **Belongs to the raw-camera pipeline of 130955**; the tool prints a note. On a capture from the compressed camera node, measure first and pass `--tau` |
| Mounting rotation | x −0.536, y +1.689, z +1.479° in the camera frame, applied after `R_L2C` |
| Lens | fx 869.239, fy 877.928, cx 919.286, cy 575.103, k1 +0.014764, k2 −0.003088 (16.298 mm). Raw frame → final pinhole in **one** remap; sidecars carry that pinhole |
| Camera-centre offset | (+0.024, −0.050, −0.104) m in the camera frame |
| New outputs | `lidar_poses.csv` (every re-solved pose), `bundle.json` (what was applied) |
| Safety | refuses a non-empty `--out` without `--overwrite` (v1–v5 deleted the folder; saved projects point at their bundle) |
| `--constants FILE.json` | replaces any constant without a new version |

`test_rs_bundle.py` (new; a synthetic capture: pose bag, compressed-image bag, PCD): 19 checks PASS. v6 with neutral constants equals v5 except the unit; v6 poses equal the analytic pose at stamp + tau with mount and offset (under 0.05°, 3 mm); one-pass rectification equals undistort-then-rectify; a second run into the same folder is refused. [NOT TESTED on a real bag: none is on Shadow or in the sandbox. The bag-reading code is v5's, unchanged.]

**`rs_photolidar.py` v1.2** (md5 51374cc5a8993f65028c78546ece570d): the starting lens is read from the sidecars (width units); sidecars carrying exactly the v1–v5 bundle lens are recognised and read as that lens. Selftest PASS (6 new checks since v1); suite 137 PASS.

**Rehearsal of what a v6 bundle gives** (first 50 photos, prepared as v6 would write them, against the `_pl2_clean` model):

| input | held-out mismatch before matching | after matching |
|---|---|---|
| old-style (re-timed + mount, old lens) — regression against v1 | 27.1 px | 1.9 px, 38 of 40 placed |
| v6-style (lens, mount, timing, camera offset in the bundle) | **23.0 px** | **1.6 px**, 40 of 40 placed; residual camera move 0.077 m (0.132) |

Reading: the constants help a little at the start. **Each photo still needs about 1.5° of its own correction**, so per-photo matching stays necessary. No steady extra rotation is left over (mean under 0.4° against a scatter of 1–2°), so the mounting rotation stands. The cause of the per-photo scatter is still open (XIV-E); jitter in the camera's time stamps at 35° per second is a candidate, and slower turns would shrink it either way.

**Carrier:** `rs_tools_update_2026-11-29b.zip` (md5 4ee1efbd06742e4e580db32bd40ffd85) = `rs_photolidar.py` v1.2, `rs_bundle_v6.py`, `test_rs_bundle.py`. Written to `C:\rig\rs\`. **Not yet extracted.** Extract before processing the next capture: `tar -xf C:\rig\rs\rs_tools_update_2026-11-29b.zip -C C:\rig\rs\tools`.

## XVI-17. THE OPERATOR'S QUESTIONS AND DECISIONS (2026-11-29)

- **"Can you tell me how long the original sample was? … should we do a longer sample … Or, should we continue honing?"** 209 s. Advice given: more time walked the same way would give more of the same; what limits the picture is how it was walked. Sample again, differently.
- **"Shadow is on a PC, the Jetson does the capturing… what would be the best method to transfer information between the two? Is Tailscale still the best tool?"** Tailscale stays as the link. Taildrop (used for the October bundle) is still labelled alpha, sends files not folders, resumes for about an hour. Proposed instead: Shadow pulls with `scp` over Tailscale into a folder the session can read, with a checksum. Scripts and Masters stay on GitHub.
- **"Lets make sure we do that install before the next sample. Continue with the progress on the present sample."** Recorded as XVI-19 item 1.
- **"So the next step is jumping back on the Jetson?"** Order agreed: (1) preparation with no machines, (2) transfer set-up with the Jetson on and the L2 off, (3) the capture, (4) the offline solve. **"Let's do step 1."**
- **"I'm going to install Claude on the Jetson, so we can continue the conversation there."** Advice given from the documentation: the desktop app for Linux is a beta that supports arm64 on Ubuntu 22.04+, but Cowork there runs in a virtual machine (the heaviest option on an 8 GB capture machine; whether the Jetson's kernel supports it is not known). Lighter: Claude Code on the Jetson. Lightest: the desktop app on the PC opening an SSH session to the Jetson, which needs the same SSH connection as the transfer set-up. Whatever is chosen: closed during capture and solve; one command at a time; L2 off until said. Whether this conversation can be linked to a second computer is not stated in the documentation.
- The session could not get read access to `C:\rig\out\r130955` (refused by the session, not by the operator). Connecting `C:\rig` as a whole would let a session read every capture, solve and bundle.

## XVI-18. WHERE THE SAMPLE STANDS

Corrected on 130955 this week: the exact priors (83), the time offset (83), the mounting rotation (83), per-photo matching to the LiDAR (84), the lens and camera offset (84), the cloud (85), the lens-centre units (85). The models, in order: `_retime_mount` (3.78 M triangles) → `_pl` (3.40 M) → `_pl_clean` (5.33 M) → **`_pl2_clean` (5.34 M, the latest)**.

What is left and why this sample cannot fix it:

| defect | cause |
|---|---|
| Holes in the rooms beyond the arch and doorway | the rig never entered them |
| Soft mantel, ragged arch edge and objects by it | 245 usable photos at 2.3 MP; stray LiDAR points at object edges |
| Pitted mirror | a LiDAR does not measure a mirror |
| Dark lines on the ceiling near the arch | no usable photo covers that ceiling |

**The operator's eye has not ruled on `_pl_clean` or `_pl2_clean`.** My read: shape clearly better than 11-27; colour slightly better; not usable yet.

Not updated: the viewer page (https://claude.ai/artifact/J9xXaukTZvwByHD6joYyRy) still shows the 11-27 `_pl` model.

## XVI-19. BEFORE THE NEXT SAMPLE, AND THE NEXT SAMPLE

1. **Transfer set-up** (Jetson on, L2 off; one command at a time): `tailscale status` from Shadow shows a direct connection; pull one small file with `scp`; confirm its checksum. Connect `C:\rig` to the Claude session.
2. Extract zip 11-29b on Shadow; run `test_rs_merge.py` (137) and `rs_photolidar.py --selftest`.
3. **The capture:** `CAPTURE_PLAN_same_room_2026-11-29.md` (project). Same room; square-on from 1–2 m; into every room; slow, stop-and-go turns; shutter lock; raw record. Jetson checks before powering the L2 are listed there (capture slot script by md5, the camera profile, disk, `resolve_pointlio.sh` v2).
4. **First processing step on the new capture: measure the time offset** (`align --priors draft`, `poses`), then bundle with `rs_bundle_v6.py --tau <measured>`.
5. Then: align → clean the cloud → lidar → mesh → `rs_photolidar` → align, lidar, mesh. The cloud cleaning is still prototype code run in the sandbox (`cloud_prototypes_2026-11-28.zip` + `final.py`); `cloud_snap.py` v2 is not built. A second capture is the test of whether the glancing-angle law is a property of the sensor.

**What scales and what does not (updates XV-H):** every step is automatic from the cloud, the photos and the bundle's poses. Proven on one room, one walk. The time offset is known to be pipeline-specific; the glancing-angle law and the look consensus are untested on a second capture; the cloud cleaner is not yet a tool on Shadow.

**Standing** (unchanged): UE 5.8 import on a pass; `frame_qc` gate; GitHub gaps (Masters 78, 80, 83, 84, 85, RESUME_HERE, ADR-001/005, decision tree, room geography, every zip since 10-09d, `rs_bundle_v6.py`). Do not re-mesh `S2_lidar_snap` / `S4_mesh_snap_photostex` (XIV-G item 4).

## XVI-20. TOOLS AND FILES OF THESE TWO DAYS

| carrier | md5 | contents | status |
|---|---|---|---|
| `cloud_prototypes_2026-11-28.zip` | ddafbcc32e503b4195809ed495eaf6b7 | prototype scripts, `bias_table.npy`, `timewarp2.npz` | on Shadow `C:\rig\rs\`; **not tools** |
| `rs_tools_update_2026-11-29.zip` | 2afc36062ae8076a29cad133f3dd536c | `rs_photolidar.py` v1.1 (`--residecar`) | **extracted on Shadow and used** |
| `rs_tools_update_2026-11-29b.zip` | 4ee1efbd06742e4e580db32bd40ffd85 | `rs_photolidar.py` v1.2, `rs_bundle_v6.py`, `test_rs_bundle.py` | on Shadow `C:\rig\rs\`; not yet extracted |

Added on Shadow — `C:\rig\rs\`: `clean_130955\cloud_clean.ply` + `report.txt`; `rsbundle_130955_pl2\` (`images\` 245 jpg + 245 xmp, `photolidar.json`, `report.txt`); the three zips; `room_130955_clean_cloud_walkthrough_2026-11-29.mp4`; `room_130955_lens_centre_walkthrough_2026-11-29.mp4`. `C:\rig\rs\out_130955\`: `cloud_pl_clean\`, `cloud_pl2_clean\`; `S2a_imported_pl_clean.html`, `S2_lidar_pl_clean.*`, `S2b_lidar_lsp_pl_clean.*`, `S4_mesh_pl_clean_photostex.*`, `S4_room_pl_clean_photostex.fbx` (+ texture); `S1_align_pl2.*`; `S2_lidar_pl2_clean.*`, `S4_mesh_pl2_clean_photostex.*`, `S4_room_pl2_clean_photostex.fbx` (+ texture).

Project docs: `MASTER_PENDING_2026-11-28_cloud_findings.md` (now folded in here), `CAPTURE_PLAN_same_room_2026-11-29.md`, `rs_bundle_v6.py`, `RESUME_HERE.md`, this Master.

Chat downloads: `shape_900_vs_245_2026-11-28.jpg`; `cloud_before_after_2026-11-29.jpg`; `cloud_clean.ply`; `model_shape_fri_vs_today_1/2`, `model_colour_fri_vs_today_1/2`; `lens_centre_check_2026-11-29.jpg`; `model_lens_centre_closeups`, `model_lens_centre_views_1/2`; the two walk-through MP4s; the three zips; `rs_bundle_v6.py`; the capture plan; the pending note; RESUME_HERE; this Master.

## SESSION LOG LINES
- **2026-11-28:** Master 84's plan tested first and withdrawn: 900 and 245 LiDAR positions give the same shape. The cloud measured: 2 cm point noise (the L2's own; not drift) plus viewpoint-dependent layers. Time-smooth pose correction and simple sensor models rejected by held-out tests. Per-point timing recovered from the bundle's poses (99.88 % of points in front of the sensor). **Glancing-angle law found.** Stopped part-way; banked as a pending note.
- **2026-11-29:** Look consensus + smoothing → cleaned cloud → `_pl_clean`: 5.33 M triangles, shape clearly better, colour the same, mirror and holes worse. Re-match and edge-shadow filter rehearsed and dropped. **Lens-centre units slip found** (RealityScan reads `PrincipalPointV` in width units; 15–20 px in every run since October); fixed in `rs_photolidar.py` v1.1; `_pl2_clean`: align 0.76 px median, offset gone, modest visible gain. Sample judged at its limit. Operator: transfer set-up before the next sample; step 1 done: `rs_bundle_v6.py`, `rs_photolidar.py` v1.2, capture plan, this Master. NEXT: transfer set-up, then a new sample of the same room, time offset measured first.

<!-- ============================================================================ -->
<!-- ##  END 20.13.85 LAYER. 20.13.84 follows VERBATIM (Stone Clause).              ## -->
<!-- ============================================================================ -->


<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.84, 2026-11-27 night close) *****  -->
<!-- Additive layer on 20.13.83 (Stone Clause: nothing lost; 83 is verbatim below).       -->
<!-- THE PHOTOS ARE NOW MATCHED TO THE LIDAR SURFACE, ONE BY ONE, BY A SCRIPT.            -->
<!--   rs_photolidar.py: mismatch through the LiDAR surface 29.6 px -> 2.4 px (held-out    -->
<!--   matches, whole capture, 245 photos). RealityScan agrees: 273 points per photo at    -->
<!--   0.97 px median with EXACT priors (was 44 at 1.52 px as bundled).                    -->
<!-- THE MODEL FROM THOSE PHOTOS (S4_mesh_pl_photostex) reads as the room: walls, ceiling, -->
<!--   rug, curtains, fireplace, picture frames in place, at scale, picture wall readable. -->
<!--   COLOUR IS MOSTLY WHERE IT BELONGS. WHAT IS LEFT IS MAINLY SHAPE: ragged arch, lumpy -->
<!--   furniture, holes in doorways, a ceiling tear (shape came from 245 LiDAR positions,  -->
<!--   not 900). Operator: "It moves well" / "Okay, good work." Not usable yet.            -->
<!-- SEE IT:  model page  https://claude.ai/artifact/J9xXaukTZvwByHD6joYyRy                -->
<!--          video page  https://claude.ai/artifact/MPLXDeejibbn2fGj8pF4XQ                -->
<!--          MP4 file    C:\rig\rs\room_130955_full_detail_walkthrough_2026-11-27.mp4     -->
<!-- START HERE: nothing to run on Shadow yet. Tools there are current (zips d + e).       -->
<!--   RealityScan GUI CLOSED first (File -> Exit, DON'T SAVE). Next step is built in the  -->
<!--   sandbox: SHAPE from all 900 LiDAR positions, COLOUR from the 245 matched photos.    -->
<!--   Then one command. Rig state unchanged: L2 OFF; Jetson not used; Shadow only.        -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  20.13.84 — THE PHOTOS MATCHED TO THE LIDAR; THE FIRST WALK-THROUGH (2026-11-27, second session)
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

Same day as 20.13.83, after the operator's "Okay, lets begin." This layer covers that second session. It carries out item 1 of XIV-J ("less smear": per-photo registration to the LiDAR surface) and shows the result as a walk-through.

## XV-A. THE SESSION IN ONE TABLE

| # | step | result |
|---|---|---|
| 1 | Zip d extracted on Shadow, suite run | **137 checks, 0 failed → PASS** (rs_merge v12 now installed; XIV-I said "not yet") |
| 2 | `robocopy rsbundle_130955_v3\images photos_130955 *.jpg` | 900 plain copies; the session can read them |
| 3 | `rs_photolidar.py` v1 built and scored in the sandbox on 130955 | 50-photo test: 29.3 → **1.6 px** (40 chosen, 39 written) (XV-B) |
| 4 | Zip e to Shadow; `--selftest` in the `fusion` env | **SELFTEST PASS** (numpy 2.5.3, scipy 1.18.1, opencv 5.0.0, open3d 0.19.0) |
| 5 | **Full run on Shadow** (all 900 photos offered, about 8 min) | 249 chosen, **29.6 → 2.4 px**, 245 written, **GATE PASS** (XV-C) |
| 6 | `robocopy` of `images_pl` into a bundle folder | 490 files (245 jpg + 245 xmp) → `rsbundle_130955_pl\images\` |
| 7 | `align`, tag `_pl` (exact priors, 38.7 s) | 245 cameras, **66,848 points (273 per photo), mean 1.15 / median 0.97 px**, GATE PASS (XV-D) |
| 8 | `lidar`, tag `_pl` (snapped cloud, its own folder `cloud_pl\`) | **MERGED**: Component 0 (1) = 490 cameras, 278,140 points |
| 9 | `mesh`, tag `_pl`, texture from photos (332.7 s) | 3,402,984 triangles, texture 8192², FBX 103,132,016 B, **GATE PASS (mesh)** (XV-E) |
| 10 | Viewer page: walk-through, then the model's own texture | Operator: "It moves well" (XV-F) |
| 11 | Operator opens an S4 project in the RealityScan GUI, sends a screenshot | view from outside, 15 m back: nothing can be judged from it (XV-F) |
| 12 | Full-detail walk-through rendered here from the exported model | 30 s MP4 (XV-F). Operator: **"Okay, good work. Write the Master…"** |

## XV-B. THE TOOL — `rs_photolidar.py` v1 (photo-to-LiDAR registration)

What it does, in order (the numbered lines of its `report.txt`):

1. Reads every photo with a sidecar; keeps the sharpest photo in each time slot (`--max-photos 300` slots, sharpness ≥ `--min-sharp 40`). Blurred photos never reach the texture (XIV-J item 2).
2. Loads the LiDAR-shaped model (the FBX of the previous mesh stage) as the surface. It checks that the cameras look at it.
3. Matches photos to each other (SIFT, ratio 0.78, geometric check), each photo against its neighbours in time (`--window 4`) and against revisits (`--loops 4`).
4. Scores the starting poses: each match is followed from one photo onto the LiDAR surface and back into the other photo; the distance from where the match really is, in pixels, is the mismatch. 20 % of matches are held out and used only for scoring.
5. Solves every photo's position and rotation and one shared lens (fx, fy, cx, cy, k1, k2) so that the matches agree **through the LiDAR surface**. Three rounds; the surface is re-cast each round. A weak pull to the starting pose keeps a photo with few matches from wandering.
6. Scores again on the held-out matches.
7. Writes re-rectified photos (lens distortion removed from the pixels) and sidecars with **exact** priors, the solved lens, zero distortion; `report.txt`, `photolidar.json`, three before/after previews.

- **Gates:** held-out median ≤ 4 px (`--gate`) **and** at least 3× better than the start, or the run FAILS; a photo whose own median is over 8 px (`--photo-gate`) is not written. An output folder that is not empty is refused without `--overwrite`.
- **It is the destination, not a side step:** the LiDAR surface is what the photos are fitted to. Scale and position stay the LiDAR's. Nothing here is a rendered-down still; the output is 245 posed photos for the same merge + mesh chain.
- **Selftest** (`--selftest`): a box room, 14 cameras started 1.2° and 4 cm off with the wrong lens; the solve must bring the held-out mismatch under 1.5 px and recover the lens, the rotations (0.2°) and the positions (3 cm). PASS in the sandbox and on Shadow.
- [PROVEN] on one capture, one room. [ASSUMED] that the same settings hold on a capture with real translation and several rooms.

Sandbox scores on the test subset before the tool existed (held-out mismatch, median): as bundled **252 px**; re-timed 31.8 px; re-timed + mounting rotation 26.0 px. Timing was the large error; matching removes what is left.

## XV-C. THE FULL RUN ON SHADOW (`out_130955\images_pl\report.txt`)

Inputs: photos `C:\rig\rs\photos_130955`; sidecars `out_130955\images_retime_mount`; surface `S4_room_retime_mount_photostex.fbx` (3,778,244 triangles).

| measure | value |
|---|---|
| photos with a sidecar / chosen | 900 / **249** (median sharpness 160) |
| surface straight ahead of the cameras | median 1.83 m; 96 % of cameras hit it |
| features | median 3,926 per photo |
| pairs kept | 1,166 of 1,631; median 125 matches per pair |
| **before**, held-out (32,143 matches) | median **29.6 px** (p75 61.0, p90 122.2) |
| round 1 / 2 / 3 (about 115,000 matches) | 25.82 → 3.29 / 2.95 → 2.32 / 2.25 → 2.16 px |
| **after**, held-out (32,124 matches) | median **2.4 px** (p75 6.2, **p90 36.0**) |
| cameras moved | rotation median 1.39° (max 6.06°); position median 0.118 m (max 0.195 m) |
| photos within 8 px (own median) | **245 of 249** → written |

**Rig constants this run measured** (one capture; not yet in the bundler):

| constant | value | note |
|---|---|---|
| Lens | fx 869.2, fy 877.9, cx 919.3, cy 575.1, k1 +0.0148, k2 −0.0031 | bundle had 848.8 / 849.2, 921.0 / 566.0, no distortion |
| 35 mm equivalent | **16.298 mm** | bundle 15.914; RealityScan's free solve gave 16.31 (XIV-C). Two methods agree: the bundle's focal length is about 2.5 % short |
| Camera-centre offset, camera frame (x right, y down, z forward) | **(+0.024, −0.050, −0.104) m**, scatter (0.028, 0.022, 0.029) | steady across photos → a mounting offset of the rig. The lead in XIV-E was (+0.022, −0.140, −0.071); x agrees, y and z do not, and this is the better-constrained number |
| Rotation still needed per photo | median 1.39° | the same ~1° scatter XIV-E reported; still not attributed |

The 50-photo sandbox test gave lens 16.413 mm and offset (+0.015, −0.066, −0.109) m: same answer from a fifth of the data.

**The tail is real.** One held-out match in ten is still over 36 px after the solve. Likely places: mirror and window reflections, clutter the LiDAR surface does not carry, the far rooms. Not yet broken down.

## XV-D. REALITYSCAN CONFIRMS (exact priors every time — RealityScan is not allowed to move the photos)

| align | photos | points | pts/photo | reproj mean / median |
|---|---|---|---|---|
| as bundled (10-08, `S1_align_georef`) | 900 | 39,286 | 44 | 1.52 px |
| re-timed (`S1_align_retime`) | 900 | 116,245 | 129 | 1.49 px |
| re-timed + mounting rotation (`S1_align_retime_mount`) | 900 | 119,493 | 133 | 1.47 px |
| **matched to the LiDAR (`S1_align_pl`)** | **245** | **66,848** | **273** | **1.15 / 0.97 px** |

273 points per photo is what RealityScan reached when it was free to move the photos itself (the refine run, XIV-C: 273 per photo on 758 photos, in six pieces, 214 mm off the SLAM frame). The matched photos reach it in **one piece, in the LiDAR frame, at LiDAR scale**.

Then the usual chain (ADR-005: each stage reads a saved project and writes a new one):

- `S2_lidar_pl.rsproj`: Component 0 (245 photos, 66,848 points) + Laserscan component (245 views, 220,624 points) → **Component 0 (1), 490 cameras, 278,140 points**, 1.15 / 0.97 px. LiDAR views are 480 × 300 (a quarter of the photo size), written to `out_130955\cloud_pl\cloud_snapped\` — this run's own folder (the v12 fix of XIV-G item 4 held).
- `S4_mesh_pl_photostex.rsproj`: geometry from the LiDAR views only, colour from the photos only; Normal detail 138 s, unwrap 15 s, texture 125 s.

## XV-E. THE MODEL (`S4_room_pl_photostex.fbx` + `_u1_v1_diffuse.png`, 66,594,574 B)

| | `_retime_mount` (83) | `_pl` (this layer) |
|---|---|---|
| photos / LiDAR views | 900 / 900 | 245 / 245 |
| triangles | 3,778,244 | **3,402,984** (2,167,918 vertices) |
| texture | 8192² | 8192², 87,362 pieces; 2.6 mm per texel in the main room |
| triangle edge, main room | — | 6.7 mm |
| total surface | — | 518 m² |
| LiDAR points behind the shape | 654,339 | 220,624 |

**What the eye gets** (views rendered here from the exported model, and the walk-through):

- **Good:** the room reads as the room. Walls, ceiling, rug, curtains, fireplace surround and the picture frames are in the right place and at the right scale. The picture wall is readable; flat surfaces are crisp. The doubled frames of 83 are gone.
- **Arch and furniture:** the arch edge is ragged; the sofa, chairs and the red lamp are lumpy or melted.
- **Mantel and mirror:** still soft (reflections change with the viewpoint; clutter the shape does not carry).
- **Holes:** black holes in the doorways and in the room beyond the arch; a tear in the ceiling near the arch.

**Reading.** Colour is now mostly where it belongs. What is left is mainly **shape**. The triangle count went *down* (3.78 M → 3.40 M) because only 245 LiDAR positions fed the shape instead of 900; that is also the cause of the ceiling tear. "More triangles" has not been started.

**The operator's question on record:** "how is it that we have more points (triangles) but that doesn't translate to a fully photo real image?" Answer given: triangles are shape only. What makes a view look real is (1) each photo's colour landing on the right surface — fixed this session for flat surfaces; (2) the shape being right where it is not flat — not fixed; (3) the photo itself: 2.3 MP behind a 110° lens is about 2.4 mm per pixel at 2 m, so the texture cannot be finer than that; (4) things that change with the viewpoint (mirror, glass, shine), which one fixed texture cannot hold. And the browser page showed a reduced copy.

## XV-F. SEEING IT — LINKS

| what | where |
|---|---|
| **Model page** — walkable 3D model, starts walking by itself; buttons for five views, colour / shape only / rig positions, and **Full-detail video** | https://claude.ai/artifact/J9xXaukTZvwByHD6joYyRy (private page "Room 130955 Model", version 5) |
| **Video page** — the full-detail walk-through only, plays on opening | https://claude.ai/artifact/MPLXDeejibbn2fGj8pF4XQ (private page "Room 130955 Video") |
| **MP4 file, original** | `C:\rig\rs\room_130955_full_detail_walkthrough_2026-11-27.mp4` on Shadow; also a chat download of the same name. 17,484,996 B, md5 72a0752e38cedc18666ba71e744aa45b |
| MP4, web copy carried by both pages | `walkthrough.mp4`, 10,182,541 B, md5 4841095d0cbe8133505c1b77f5249e63 (same frames, stronger compression: the page host takes files up to 15 MB) |
| Full-detail model for RealityScan / Unreal | `C:\rig\rs\out_130955\S4_mesh_pl_photostex.rsproj`; `S4_room_pl_photostex.fbx` + `S4_room_pl_photostex_u1_v1_diffuse.png` |

Both pages are private to the operator's account until shared from the page's Share menu.

- **The MP4:** 1280 × 720, 20 frames per second, 600 frames, 30 s, no sound. Every frame is ray-cast from the complete model (all 3,402,984 triangles, the full 8192² texture), 94° wide, from positions the rig stood in: a full turn on the spot, then picture wall, arch, mantel, windows. It is a recording of the 3D model, not a photo.
- **The model page** carries the model's own texture on a simplified shape: 500,000 of 3.40 M triangles (the browser limit). Surfaces are drawn from the room side only, so from above it opens like a doll's house. The walk-through runs between rig positions and stops on touch.
- **RealityScan GUI.** The project is the **file** `S4_mesh_pl_photostex.rsproj`; a **folder** of the same name sits beside it and holds its data. Pointing RealityScan at the folder gives "The folder name is not valid". My `explorer "…rsproj"` suggestion did not work for the operator; they opened an S4 project another way.
- **The operator's screenshot** (`S4 Mesh 2026-11-27 181559.png`, Project Files): a textured model seen from outside, about 15 m back, in a small window — the whole 15 × 13 m scan box, the ground grid cutting through it, the point cloud drawn over it. No title bar or triangle count in frame, so **which S4 project it was is not confirmed**. Nothing about quality can be judged from that view. RealityScan orbits an object from outside; it is not the place to judge an interior.
- **Rule (extends XIV-F):** results are shown as views and walk-throughs rendered here from the exported model, never as a texture sheet, and not by sending the operator into the RealityScan viewport.
- The project file was not saved over: `S4_mesh_pl_photostex.rsproj` is still 82,434 B and dated by the mesh stage (01:39 UTC), 37 minutes before the screenshot.

## XV-G. CORRECTIONS AND NOTES (stated plainly)

1. **A second page was made by mistake.** Adding the video to the model page published a new page instead of updating the old one (the first publish after the session's memory was compacted did not carry the old address). The model page was then updated at its own address, and the stray page was turned into the video-only page above. Nothing was deleted.
2. **The session's own record was shortened mid-way.** The exact `rs_merge.py` command lines for the `_pl` align, lidar and mesh stages are not on record in this layer. The stages, tags, inputs and results are, read back from Shadow's logs and reports (`S1_align_pl.log`, `S2_lidar_pl.html`, `S2b_lidar_lsp_pl.html`, `S4_mesh_pl_photostex.log`, `images_pl\report.txt`). The pattern is XIV-A rows 7–10 with bundle `rsbundle_130955_pl` and tag `_pl`.
3. `unwrapMaxTexResolution=16384` is set by the mesh stage; the texture came out 8192². Why is not known. It is on the list in XV-I.
4. Files I wrote to Shadow through the session's link this session: `C:\rig\rs\rs_tools_update_2026-11-27e.zip` and the MP4. The operator can tell me to stop writing there.
5. The lidar stage ran from a PowerShell prompt without trouble: a single command with no `&&` works in either shell. Commands with `&&` remain Anaconda Prompt only (XIV-G item 6).
6. XIV-I listed zip d as "not yet installed on Shadow". It is installed (row 1 above).

## XV-H. WHAT SCALES AND WHAT DOES NOT (updates XIV-H)

| scales | does not, yet |
|---|---|
| **Per-photo matching to the LiDAR now exists**, is scripted, gated, and ran on the whole capture in about 8 minutes | Proven on one room from a 3 × 2 m patch. A capture walked through several rooms is untested |
| Sharp-photo selection is built in; no hand picking | Matching pairs photos by time neighbours and revisits; a long walk may need a different pairing rule |
| The lens and the camera-centre offset are rig constants: measured once, they belong in the bundler | They are **not in `rs_bundle.py` yet** (nor tau −0.308, nor the mounting rotation). Every new capture would repeat today's errors until they are |
| Views and video are rendered here from the exported model | The shape step: 900 LiDAR positions with 245 photos is not built |
| | One 8192² sheet for the whole model |

## XV-I. NEXT — "more triangles and less smear", shape first

1. **Shape from all 900 LiDAR positions, colour from the 245 matched photos only.** Built and tested in the sandbox first (emulator + suite), then one command. Expected: the ceiling tear closes; the first true answer on triangle count.
2. Then what limits the shape, one variable per run, views rendered here after each: LiDAR view size (480 × 300 observed); Normal vs High detail; the 5.27 M-point cloud itself; the snap band.
3. Texture: why 8192² when 16384 is allowed; several sheets.
4. The 10 % tail over 36 px: where those matches are (mirror, windows, far rooms, clutter).
5. **Rig constants into the bundler** (`rs_bundle.py`: tau −0.308 s, mounting rotation, lens 16.30 mm with k1 / k2, camera-centre offset), then re-bundle from the bag on the Jetson. That also re-colours the cloud.
6. Fold-in still owed: nothing from this layer is on GitHub.

**Standing** (unchanged from XIV-J): the solve; next capture under the shutter lock, **walked into every room**; UE 5.8 import on a pass; `frame_qc` gate; GitHub gaps (Masters 78, 80, 83, 84, RESUME_HERE, ADR-001/005, decision tree, room geography, every zip since 10-09d). Do not re-mesh `S2_lidar_snap` / `S4_mesh_snap_photostex` (XIV-G item 4).

## XV-J. TOOLS AND FILES

| carrier | md5 | contents | status |
|---|---|---|---|
| `rs_tools_update_2026-11-27d.zip` | a7d542ce4c6f26f98dc6a58d3c0c3692 | rs_merge v12 and the rest of XIV-I | **installed on Shadow, 137 PASS** |
| `rs_tools_update_2026-11-27e.zip` | e913db8a91fa882ee8c2dfcba9327cd3 | `rs_photolidar.py` v1 (file md5 b2924e1dd523572df1dffb574e4de60d) | installed on Shadow (`C:\rig\rs\tools`), selftest PASS, `fusion` env |

Other tool files unchanged since XIV-I (rs_merge.py c07760fc…, rs_gate.py e55f1b35…, rs_tau.py 937211a6…, fake_rs.py 407d87ba…, test_rs_merge.py 73e7dd2d…).

`rs_photolidar.py` options: `--photos <jpg folder> --sidecars <xmp folder> --mesh <fbx> --out <new folder>` and `[--max-photos 300] [--min-sharp 40] [--lens free|fixed] [--window 4] [--loops 4] [--per-pair 80] [--preview 3] [--gate 4] [--photo-gate 8] [--overwrite] [--selftest]`.

Added on Shadow this session — `C:\rig\rs\`: `photos_130955\` (900 jpg), `rsbundle_130955_pl\images\` (245 jpg + 245 xmp), zip e, the MP4. `C:\rig\rs\out_130955\`: `images_pl\` (245 photos + sidecars, `report.txt`, `photolidar.json`, previews); `S1_align_pl.*`; `S2a_imported_pl.html`, `S2_lidar_pl.*`, `S2b_lidar_lsp_pl.*`; `cloud_pl\cloud_snapped.ply` + `cloud_pl\cloud_snapped\*.lsp`; `S4_mesh_pl_photostex.*`; `S4_room_pl_photostex.fbx` (+ `.rsInfo`, `_u1_v1_diffuse.png`, `_u1_v1_unwrap.png`).

Chat downloads this session: zip e; `photo_to_lidar_before_after_2026-11-27.jpg`; `model_before_after_2026-11-27.jpg`; `room_130955_full_detail_walkthrough_2026-11-27.mp4`; this Master; RESUME_HERE.

## SESSION LOG LINE
- **2026-11-27 (second session):** Zip d installed (137 PASS). `rs_photolidar.py` v1: each sharp photo fitted to the LiDAR surface through photo-to-photo matches; held-out mismatch 29.6 → 2.4 px on the whole capture, 245 photos written; lens 16.30 mm and a (+0.024, −0.050, −0.104) m camera-centre offset measured. RealityScan with exact priors: 273 points per photo at 0.97 px median, one piece, LiDAR frame. Merge (490 cameras) → mesh 3.40 M triangles → the room, colour mostly in place, shape ragged with a ceiling tear (245 LiDAR positions). Viewer page walks through by itself and carries the real texture; a 30 s full-detail MP4 rendered from the complete model. Operator: "It moves well" / "Okay, good work." Not usable yet. NEXT: shape from all 900 LiDAR positions, colour from the 245.

<!-- ============================================================================ -->
<!-- ##  END 20.13.84 LAYER. 20.13.83 follows VERBATIM (Stone Clause).              ## -->
<!-- ============================================================================ -->


<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.83, 2026-11-27 close) *****      -->
<!-- Additive layer on 20.13.82 (Stone Clause: nothing lost; 82 is verbatim below).       -->
<!-- THE SMEAR HAD A CAUSE AND IT WAS TIME. The bundle gave every photo the SLAM pose     -->
<!--   found 0.488 s TOO LATE (bundle tau +0.180 s; measured -0.308 s). At this capture's  -->
<!--   turn rate that aimed the photos a median 16.1 deg (~245 px) off. Measured from      -->
<!--   RealityScan's own photo solve, rotations, four subsets agreeing to 0.002 s.         -->
<!-- WITH THE POSES RE-TIMED (+ a 2.3 deg camera<->LiDAR mounting rotation) the same       -->
<!--   merge + mesh recipe gives a model that IS THE ROOM: LiDAR shape, photo colour,      -->
<!--   things in the right place and scale. It is SOFT (frames doubled, nothing readable). -->
<!--   Operator, on the 3D view: "I think this is great progress." Not usable yet.         -->
<!-- NEXT, in the operator's words: "more triangles and less smear."                       -->
<!-- START HERE (Shadow, ANACONDA PROMPT not PowerShell, RealityScan GUI closed):          -->
<!--   1. tar -xf C:\rig\rs\rs_tools_update_2026-11-27d.zip -C C:\rig\rs\tools && python C:\rig\rs\tools\test_rs_merge.py   -> 137 PASS -->
<!--   2. robocopy C:\rig\rs\rsbundle_130955_v3\images C:\rig\rs\photos_130955 *.jpg       -->
<!--      (plain copies: the session can read them; it cannot read hard-linked files)      -->
<!-- Rig state unchanged: L2 OFF; Jetson not used today; Shadow only.                      -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  20.13.83 — THE TIME OFFSET; THE FIRST MODEL THAT IS THE ROOM (2026-11-27)
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

Nothing was recorded between 2026-10-09 and 2026-11-27. This layer covers one session.

## XIV-A. THE DAY IN ONE TABLE

| # | step | result |
|---|---|---|
| 1 | Twenty-point report from Masters 73–82 + the whole GitHub repo | `PROJECT_REPORT_20_POINTS_2026-11-27.md` |
| 2 | Best sample | `fusioncap_130955`; `080826` is a second sample of the same house, top-downs agree at room scale |
| 3 | Question: data fine, RS/UE images terrible — why? | The sidecars said `PosePrior="exact"`: RealityScan was forbidden to move the photos off the SLAM poses (XIV-B) |
| 4 | **Refine stage** `align --priors draft` (298 s) | GATE FAIL — six components, largest 758/900, photos a median 214 mm from their SLAM poses (XIV-C) |
| 5 | Shadow linked to the session; `C:\rig\rs` granted; report + manifest read directly | residual = time offset: about −0.45 s from positions (XIV-D) |
| 6 | **`poses` stage** (rotations) | **d = −0.488 s, CONSISTENT**; pointing 16.07° → 1.04° (XIV-D) |
| 7 | `align --retime auto` (exact priors, right time) | 39,286 → **116,245** points, 1.49 px |
| 8 | `align --retime auto --mount auto` | 119,493 points, 1.47 px — the fixed rotation is real but is not what limits matching (XIV-E) |
| 9 | `lidar --merge-georef … --cloud cloud_snapped.ply --tag _retime_mount` (346 s) | **MERGED**: Component 0 (1), 1800 cameras, 749,633 points, 0.000 m both sides |
| 10 | `mesh --from S2_lidar_retime_mount.rsproj --tag _retime_mount --texture-from photos` (729 s) | 3,778,244 triangles, texture 8192², FBX 111,779,040 B |
| 11 | The eye (XIV-F) | texture sheet judged a collage (my error: a texture sheet is not a view); true views and the 3D viewer: the room, soft; "great progress" |

## XIV-B. THE FINDING THAT STARTED IT — exact priors

- `rs_bundle.py` (v3–v5) writes `xcr:PosePrior="exact"`, `xcr:CalibrationPrior="exact"` (hardcoded), `CalibrationGroup="-1"`, `DistortionGroup="-1"`.
- RealityScan XMP help: draft "subject to adjustment during the alignment process"; exact "ensures that the cameras maintain their relative positions"; locked "remain fixed and are not adjusted". (Master 79 §2 item 7 already had this reading.)
- So the 10-08 result "900/900 at 0.000 m, 1.52 px with the 3 px cap binding" meant: RealityScan never tested the SLAM poses against the pictures. Whatever was wrong with them stayed in.

## XIV-C. THE REFINE RUN (`S1_align_draft.rsproj`, 130955, 900 photos)

Sidecars rewritten into `out_130955\images_draft\` (photos hard-linked): PosePrior exact → initial, CalibrationPrior exact → initial, groups −1 → 1. The bundle is not written.

| Component | Cameras | Points | Reproj mean / med / max px |
|---|---|---|---|
| Component 2 | 758 | 207,150 | 0.85 / 0.65 / 3.00 |
| Component 1 | 16 | 1,490 | 0.89 / 0.72 / 2.96 |
| Component 0 | 7 | 1,131 | 0.82 / 0.63 / 2.99 |
| Component 4 | 6 | 326 | 0.95 / 0.74 / 2.99 |
| Component 3 | 3 | 374 | 0.85 / 0.66 / 2.94 |
| Component 5 | 3 | 286 | 0.98 / 0.83 / 2.93 |

All georeferenced; 107 photos in none. Gate `refine` FAIL on three counts: 758 < 90 % of 900; largest is Component 2, not Component 0; median 214 mm from the SLAM poses (p90 404, max 588). Track report: 621,786 projections = 820 tie points per photo, track length 3.00. Solved calibration: f 0.4532 (16.31 mm; prior 15.914), px −0.0207, py −0.0165 (prior −0.0284), k1 +0.0124, k2 −0.0008, k3 +0.0003.

**This block is a measuring stick, not a product.** Away from the LiDAR the photo solve wandered ~11 cm and its best-fit scale against SLAM was 0.86–1.07 depending on the fit. Its poses are not used for the model.

Two facts from the same run:
- **The photos that fell out are the blurred ones**: sharpness (Laplacian variance) median 42 outside the block, 115 inside; 20 short runs, longest 18 photos at t = 115–117 s.
- **The camera stayed inside about 3 × 2 × 1.1 m** for the whole 219 s (net turn 715°, total turning 5,195°). The 14.8 × 13.5 m top-down is LiDAR range through doorways.

## XIV-D. THE TIME OFFSET (`rs_tau.py`, `out_130955\tau_draft\tau.json`)

Model: `R_photo(i) = E · R_slam(t_i + d) · Gᵀ` — d a time shift, G the rotation between the two world frames, E a fixed rotation in the camera frame. d scanned, E and G fitted at each d.

| measure | value |
|---|---|
| d from rotations | **−0.488 s** |
| cross-check, angle turned between consecutive photos (726 pairs, no frame fit) | −0.478 s |
| first half / second half / odd / even photos | −0.487 / −0.489 / −0.489 / −0.488 → spread 0.002 s |
| pointing error as bundled → at d | median **16.07° → 1.04°** (p90 27.48° → 2.04°); ~245 px with this lens; median turn rate 35°/s |
| position error as bundled → at d | median 0.219 → 0.113 m |
| bundle tau → corrected tau | **+0.180 s → −0.308 s** (`rs_bundle.py --tau -0.308` on the bag is the exact fix) |
| rotation convention | RealityScan's `R00..R22` = `xcr:Rotation` as written; exact-prior block agrees to 0.000° |

Independent check from positions alone, before the rotation run: minimum at −0.46 s (0.215 → 0.111 m); eight separate time slices all negative (−0.46 … −0.72 s); implied shift −0.43 / −0.41 / −0.42 s turning left / right / not turning, negative in 89–95 % of photos; a lever-arm error alone explains little (0.215 → 0.199 m).

**Origin of the +0.18.** Master 75 records it as the pano anchor's default (`PAN_TAU_S`), a value of the old raw-camera pipeline in bag-record time. It was never solved on the compressed pipeline in header-stamp time (Master 76: tau WEAK on a stand pan; the handheld TAU-360 was never captured). `rs_bundle.py` carried it as its default.

**Standing consequence.** Tau is a property of the capture pipeline and must be measured per pipeline. This method needs no special capture: any walk that turns will do.

## XIV-E. AFTER THE TIMING FIX — what remains

| align (exact priors, 900 photos) | points | pts/photo | reproj mean |
|---|---|---|---|
| as bundled (10-08, `S1_align_georef`) | 39,286 | 44 | 1.52 px |
| re-timed (`S1_align_retime`) | 116,245 | 129 | 1.49 px |
| re-timed + mounting rotation (`S1_align_retime_mount`) | 119,493 | 133 | 1.47 px |

- **Mounting rotation E** (camera frame: x right, y down, z forward): x **−0.54°**, z **+1.48°** — both hold to 0.05° across halves, odd, even. y **+1.69°** is loosely held (1.5–2.5°; with G anchored on positions it reads 2.47°): this walk is 83 % panning and a pan cannot separate E_y from a turn of the frame. An error in y shifts the picture sideways; it does not smear it.
- **About 1° of per-photo scatter remains** (rms per axis 0.73 / 0.99 / 0.87°; slow part ≈ fast part). It does not depend on turn rate or on the spacing between bundle photos. Not yet attributed (SLAM attitude noise, tremor lost between 0.17 s samples, or the photo solve).
- A camera-centre offset of (+0.022, −0.140, −0.071) m in the camera frame also fits; positions are weak on this capture, so it is a lead, not a number.
- **Reading:** fixed SLAM poses, however well timed, do not get under ~1° on this capture — about 15 px, a few centimetres on a wall. The 3 px matcher sees that as failure; the eye sees it as blur. Pixel-level registration has to come from matching each photo to the LiDAR surface.

`--retime` reads the bundle's own pose sequence at t + d, interpolated between photos a median 0.17 s apart. It is a stopgap for a fast test.

## XIV-F. THE MODEL AND THE EYE

`S4_mesh_retime_mount_photostex.rsproj` / `S4_room_retime_mount_photostex.fbx` (+ `_u1_v1_diffuse.png`, 64,330,115 B). Geometry from the merged block (900 photos + 900 LiDAR views, snapped cloud); colour from the photos only.

- **Extent** (SLAM frame): x −5.67…5.28, y −5.27…3.29, z −1.94…1.54 m. Main room a closed rectangle ≈ 5.7 × 3.4 m, floor −1.42, ceiling +1.19 (2.6 m). The yellow room through the arch is partly built; the hallway is stretched triangles. The rig stood only in the main room.
- FBX axes: `fbx(x, y, z) = slam(y, z, x)`, Y up. RealityScan closes the model with flat plates at z = −1.94 and +1.54; surfaces face the room.
- **Texture sheet vs view.** I first sent the flattened texture sheet beside October's. The operator judged it as the result: "a cacophony of different images from the room without scale or relation to each other… not usable… not a win", failure rate "in the 85 to 90 percent range". A texture sheet looks like that for any model. **Rule: never put a texture sheet in front of the eye; show views.**
- **True views** (ray-cast from the FBX + texture, from positions the rig stood in, and a look-at view no photo had): the arch wall with the red lamp, all seven frames in the arrangement of the operator's phone photo, the doorway, the sofa; the mantel; the arch into the yellow room. Operator: "This is a much better render."
- **Operator's standing check (ratified):** make sure it is the room and not a rendered-down still; make sure nothing is done that cannot be replicated to scale; say whether removing the smear is the destination or a side step. Answers on record: (1) it is a 3D model — shown from above with the ceiling off; (2) the LiDAR is already in it — it is the shape; (3) the smear *is* the photo-to-LiDAR mismatch, so removing it is the destination; (4) what scales and what does not is in XIV-H.
- **3D viewer** (private page, "Room 130955 Model"; browser copy 564,685 of 3,778,244 triangles, colour sampled every 2.4 cm, closing plates removed): views from above and from four rig positions, shape-only mode, rig positions. Operator: **"Yes. I think this is great progress. Write the Master and we'll try to get more triangles and less smear."**
- **Verdict on record:** placement solved, sharpness not. Not usable yet. Eye-verdict on the 10-09 `S4_mesh_snap_photostex` was never given and is now moot (see XIV-G item 4).

## XIV-G. CORRECTIONS AND DAMAGE (stated plainly)

1. In chat I said 163005 was "aligned freely" at ~2,800 tie points per photo. Master 79's timeline says 422 PNG + **locked** XMP. The freely aligned capture was 141733.
2. I compared "44 tie points per photo" with "2,800". Different counts (component points ÷ cameras vs per-image tie points); 163005 by the first measure was 23. Withdrawn. The refine stage now reports both for the same photos.
3. Master 82 and RESUME_HERE called the `_snap` mesh "pending". It was run on 10-09 after the Master closed (`S4_room_snap_photostex.fbx`, 108,971,184 B).
4. **A saved project had its inputs overwritten.** RealityScan writes the 900 `.lsp` views of an import into `<cloud folder>\<cloud name>\` (`snap_130955\cloud_snapped\img_*_1_color.lsp`), named after the photos. Today's `_retime_mount` import of the same `cloud_snapped.ply` rewrote all 900 (now dated 2026-11-27 19:05–19:08, 1.34 GB). `S2_lidar_snap.rsproj` and `S4_mesh_snap_photostex.rsproj` (10-09) therefore point at views rendered from today's poses. Their exported FBX and texture are untouched; the projects themselves should not be re-meshed. My guard (v9–v11) looked for `.lsp` files *beside* the `.ply` and found none. Fixed in v12: every lidar run imports its own link from `<out>\cloud<tag>\`, no detection. The 10-08 `_georef` projects use `rsbundle_130955_v3\cloud_color\` and were not touched.
5. The refine tools hard-link photos. The session's file link refuses hard-linked files, including the bundle's originals now that they have a second name. One `robocopy` gives readable copies (first command of the next session).
6. `&&` is not valid in Windows PowerShell 5; commands are for the Anaconda Prompt. A command pasted twice end-to-end runs its first half.

## XIV-H. WHAT SCALES AND WHAT DOES NOT

| scales | does not, yet |
|---|---|
| The chain is scripted end to end: measure timing → re-time → merge → mesh → render | 130955 is one room from a 3 × 2 m patch; other rooms need the rig walked into them (parallax rule) |
| The timing measurement works on any capture that turns | `--retime` interpolation; the real fix is tau in the bundler, on the bag (Jetson `/mnt/rigdata`) |
| The mounting rotation is a rig constant: measure once well, put it in the bundler | One 8192² texture sheet for the whole model; several rooms need several sheets (setting, untested) |
| Views are rendered here from the exported model: no screenshots needed to check a step | **Per-photo matching to the LiDAR surface does not exist yet** |

## XIV-I. TOOLS (in place, same names, `C:\rig\rs\tools`)

| carrier | md5 | contents | suite |
|---|---|---|---|
| `rs_tools_update_2026-11-27.zip` | c6deaa05944bc4a6d7425f41df730993 | rs_merge v9 (`align --priors draft`, `--calibration`), rs_gate v8 (stage `refine`, `tracks()`), `rs_tracks.html`, emulator draft scenarios | 103, PASS on Shadow |
| `rs_tools_update_2026-11-27b.zip` | b2dacd7603a455a7f618aaa9100b8880 | `rs_tau.py` v1 (measure, retime), `rs_pose.html`, rs_merge v10 (stage `poses`, `align --retime`) | 128, PASS on Shadow |
| `rs_tools_update_2026-11-27c.zip` | 9021b1fc728e5cbc49a4187c7a6ac488 | rs_merge v11 (`--mount auto\|x,y,z`), rs_tau v2, emulator carries the day's observed numbers | 136, PASS on Shadow |
| `rs_tools_update_2026-11-27d.zip` | a7d542ce4c6f26f98dc6a58d3c0c3692 | rs_merge v12 (own cloud folder per lidar run — XIV-G item 4), emulator writes views where RealityScan does | 137, sandbox only — **not yet installed on Shadow** |

File md5 after d: rs_merge.py c07760fc…, rs_gate.py e55f1b35…, rs_tau.py 937211a6…, fake_rs.py 407d87ba…, test_rs_merge.py 73e7dd2d…, rs_pose.html 5a517999…, rs_tracks.html 79d358ec….

The sandbox was reset between 10-09 and 11-27. Tools were rebuilt from the delivered zips in order (v7, 10-08, 08b, 08c, 10-09, 09b, 09c, 09d) and the 70-check suite passed before any edit. Zips b, c and d were also written directly to `C:\rig\rs\` through the session's link to Shadow; the operator extracts and runs the suite.

**Observed on RealityScan 2.1.1 today (now in the emulator):** draft sidecars are read and the cameras move; calibration group "1" is honoured; `componentTotalProjection` / `componentAverageTrackLength` evaluate; `R00..R22`, `k1..k3`, `px`, `py` evaluate in `$ExportCameras`; the merge-by-georeference recipe holds with the photo lock really applied; the six-component split of XIV-C; 39,286 / 116,245 / 119,493 points for the three exact aligns; where the `.lsp` views are written.

Files on Shadow `C:\rig\rs\out_130955\` added today: `images_draft\`, `images_retime\`, `images_retime_mount\`; `S1_align_draft.*`, `S1_align_tracks_draft.*`, `S1_poses_draft.html`, `S1_poses_ref.html`, `tau_draft\tau.json` + `tau_curve.csv`, `S1_align_retime.*`, `S1_align_retime_mount.*`, `S2a_imported_retime_mount.html`, `S2_lidar_retime_mount.*`, `S2b_lidar_lsp_retime_mount.*`, `S4_mesh_retime_mount_photostex.*`, `S4_room_retime_mount_photostex.fbx` + texture. In `C:\rig\rs\`: the three zips b, c, d.

## XIV-J. NEXT — "more triangles and less smear"

**Less smear** (the destination: photo matched to LiDAR)
1. Per-photo registration to the LiDAR surface: render the LiDAR model from the believed pose, align the photo to that render, correct the pose. Built and scored in the sandbox on 130955 before anything runs on Shadow. Needs the photos readable (START HERE step 2).
2. Texture only from sharp photos: the 142 that fell out of the refine block are the blurred ones; `frame_qc` as a gate (debt since Master 79).
3. The exact timing fix: `rs_bundle.py --tau -0.308` with the mounting rotation, on the bag on the Jetson; that also re-colours the cloud. Then E_y pinned against the LiDAR (step 1 gives it).

**More triangles**
4. What limits geometry now, in order to test: the LiDAR views RealityScan renders at 1/8–1/4 size (Master 80); Normal vs High detail reconstruction; the 5.27 M-point cloud itself; the snap band. One variable per run, views rendered here after each.
5. Texture resolution: 16384 or several sheets.

**Standing** (unchanged): the solve (≤ 1 cm consistency; GLIM / Point-LIO sweep; `cloud_snap` core σ as metric); next capture under the shutter lock, raw record, **walked into every room**; UE 5.8 import on a pass; GitHub gaps (Masters 78 and 80, RESUME_HERE, ADR-001/005, decision tree, room geography, every zip since 10-09d, this Master).

## SESSION LOG LINE
- **2026-11-27:** Twenty-point report; best sample 130955. Root cause of the smear found and measured: exact priors held the photos on SLAM poses read 0.488 s too late (bundle tau +0.180, measured −0.308; pointing 16.07° → 1.04°). New stages `align --priors draft`, `poses`, `align --retime`, `--mount` (rs_merge v9 → v12, rs_tau v2, suite 70 → 137). Shadow linked to the session. Re-timed + mount → MERGED (1800 cameras) → mesh 3.78 M triangles → the first model that is the room, soft. Operator on the 3D view: "great progress"; not usable yet. One saved project's LiDAR views overwritten by a wrong assumption in my guard; fixed in v12. NEXT: more triangles, less smear.

<!-- ============================================================================ -->
<!-- ##  END 20.13.83 LAYER. 20.13.82 follows VERBATIM (Stone Clause).              ## -->
<!-- ============================================================================ -->


<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.82, 2026-10-09 close) *****      -->
<!-- Additive layer on 20.13.81 (Stone Clause: nothing lost; 81 is verbatim below).       -->
<!-- THE CLOUD WAS MEASURED, SNAPPED, AND MERGED AGAIN. cloud_snap.py: every wall/floor/   -->
<!--   ceiling of 130955 has core sigma 17-26 mm (3x sensor noise) and parallel copies    -->
<!--   2-5 cm apart = translation drift between passes of the walk; walls square to 3 deg. -->
<!--   74.4 % of the cloud now lies exactly on 16 planes (snap band 5 cm); objects         -->
<!--   untouched. The LiDAR stage on that cloud, reusing the 10-08 photo-only S1, MERGED:  -->
<!--   one 1800-camera component, 0.000 m. The recipe reproduces on a second cloud.       -->
<!-- START HERE TOMORROW (GUI closed, RIGSTATION, C:\rig\rs\tools, B/O set):             -->
<!--   python rs_merge.py %B% %O% mesh --from %O%\S2_lidar_snap.rsproj --tag _snap --texture-from photos -->
<!--   then the eye on S4_mesh_snap_photostex.rsproj: mantel in Solid, then Color/Texture. -->
<!-- Rig state unchanged: L2 OFF; Shadow only.                                           -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  20.13.82 — THE CLOUD MEASURED AND SNAPPED; MERGE #2 (2026-10-09, evening)
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

## XIII-A. THE MEASUREMENT (`cloud_snap.py` v1.1 on `rsbundle_130955_v3\cloud_color.ply`, 5,274,770 points, `C:\rig\rs\snap_130955\report.txt`)

`planar_shell.py` first (fusion env; 9 planes, "11 mm thick", square to 3.0°, 35 % planar). That 11 mm is a std inside a ±20 mm inlier band and reads the same for anything ≥ ±2 cm (uniform ±20 mm → 11.5 mm): the band was saturated. `cloud_snap` measures with an 8 cm band, a robust core sigma, and the nearest-plane rule so adjacent walls' corners stay out:

| # | kind | in-band pts | core σ mm | p50 | p90 | p99 mm | ≤2 cm | 2–4 cm | >4 cm | one-sided |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | floor | 355,560 | **18.5** | 15.4 | 29.3 | 48.4 | 64 % | 34 % | 2 % | 25 % |
| 1 | ceiling (main) | 428,200 | 17.6 | 14.1 | 31.5 | 71.3 | 66 % | 28 % | 6 % | 20 % |
| 0,3,10,12,13,14 | ceiling (others) | 112k–672k | 20.9–25.8 | 19–31 | 52–68 | 75–79 | 35–52 % | 27–29 % | 19–39 % | 28–47 % |
| 4–9,11,15 | walls ×8 | 184k–373k | **20.7–25.4** | 18–30 | 39–64 | 72–78 | 35–56 % | 28–35 % | 9–36 % | 25–47 % |

Merged parallel planes (a smaller plane parallel to a bigger one within 6 cm = a second surface of the same wall): ceiling copies at **+33.8, +29.8, +34.4, +3.4, −6.3 mm**; wall copies at **−49.5, −31.4, +21.0 mm**. Wall azimuths 92.1 / 2.3 / 91.6 / 91.7 / 1.7 / 91.9 / 0.8 / 94.1° → max deviation from square **3.3°**.

**Reading.** Sensor noise would be σ ≤ 8 mm. Every surface is 2–3× that, with discrete parallel copies 2–5 cm apart, and the floor — seen continuously throughout the walk — is the cleanest. This is **translation drift between passes of the offline solve** (ADR-004's D1/D2 solve, ≤ 5° gyro-vs-odom, is rotationally clean but a few centimetres loose in position over the walk). The ripple the eye saw in the mesh (XII) is exactly these sheets, meshed faithfully by RealityScan. It is not sensor noise and not RealityScan.

## XIII-B. THE BRIDGE — snapped cloud, same poses, merge #2

- `cloud_snap.py --snap-band 0.05` (fusion env, 46 s): **3,922,720 of 5,274,770 points (74.4 %) projected onto 16 planes**, 1,352,050 left exactly as measured (furniture, frames, lamp, curtains). Output `C:\rig\rs\snap_130955\cloud_snapped.ply` — binary little-endian PLY, float xyz + uchar rgb, the rs_bundle format RealityScan accepts; point order kept.
- `rs_merge.py lidar --from S1_align_georef.rsproj --cloud cloud_snapped.ply --merge-georef --lidar-params lidar_import_georef.xml --tag _snap` (new `--cloud` option; the 900 photos, their XMPs and the 10-08 photo-only S1 are reused, no second 6 GB bundle — ADR-005): **MERGED. Component 0 (1) = 1800 cameras, 666,534 points, georef True / metric True, reproj 1.52 / 1.53 / 3.00 px; Laserscan component 900 LSP views, 651,672 points, LSP frame check 0.000 m (n = 900).** Files `S2_lidar_snap.rsproj`, `S2_lidar_snap.html`, `S2b_lidar_lsp_snap.html`, `S2_lidar_snap.log`.
- That is the three-command recipe reproducing on a second cloud, headless, first try. XI-B is a recipe, not a one-off.

## XIII-C. TOOLS (in place, same names; `C:\rig\rs\tools`; md5 of the delivered carriers)

| carrier | contents | md5 |
|---|---|---|
| `rs_tools_update_2026-10-09.zip` | rs_merge v8 (`--from`, `--mesh-from`, `--texture-from`), fake_rs, tests 65 | efc9c55d… |
| `rs_tools_update_2026-10-09b.zip` | rs_gate.py with MERGED detection (10-08 "c", re-issued; the Shadow suite caught that it was never extracted) | ffc40ad8… |
| `rs_tools_update_2026-10-09c.zip` | `g/…/` regex form in both selections; "mesh/texture unchanged" guard; emulator path-vs-regex semantics; tests 67 | 967a2a7a… |
| `rs_tools_update_2026-10-09d.zip` | `--cloud` on the lidar stage; tests 70 | 7c06153b… |
| `cloud_snap_update_2026-10-09.zip` | `cloud_snap.py` v1.1 (RANSAC on a 2 cm voxel copy, 0.4 % plane minimum, 3000 iterations, parallel-plane merge within 6 cm, nearest-plane band statistics, robust core σ, snap to nearest plane within `--snap-band`, optional SOR on the remainder; selftest = synthetic room + proud box + 3 cm ghost wall, 10 checks PASS) | a88bd9b9… |
| `planar_shell.py` | unchanged (dd91e403…); its thickness column is band-limited — read cloud_snap's core σ instead | — |

Shadow: `python test_rs_merge.py` → **70 checks PASS**. Environments: `rigstation` for rs_merge / tests; `fusion` for planar_shell / cloud_snap (open3d).

## XIII-D. FACTS AND CORRECTIONS ADDED THIS LAYER

1. `lidar_import_georef.xml` (RS 2.1.1 LiDAR Scan Import dialog) carries no resolution/downscale field for the generated views: keys are `lasPointcloudType`, `lasFeatureInputChannel`, `lasNoiseProfile=0`, `lasVcamsCameraPosesMethod`, `lasRegistration=2`, `lasGeoreferenced=true`, `lasVcamsCameraClusterGen`, `CoordinateSystemGcpType=local:1`, … The LSP view sizes (240×150 … 960×600) are RS's choice. The one RS-side lever left untried is `lasNoiseProfile` (help: "Noise free, ScanStationP20, or define your own in noiseprofiles.xml") — an L2 profile (σ ≈ 1–2 cm) might make RS weight LSP depth as noisy. Parked; the snap is deterministic and measured.
2. `planar_shell`'s "16 mm = sensor limit" line (its own docstring, from an earlier cloud) is band-limited and must not be read as a noise measurement; `cloud_snap` core σ supersedes it.
3. The third-party guides read today (Melbourne NExT Lab LiDAR×photogrammetry; forum 2595131) agree with the 79/80 procedure where they overlap (clean the LiDAR first; control what textures via input weights; ≥ 3 CPs on ≥ 3 images/LSPs) and differ only in using Generate Aerial Poses for terrestrial scanners — the route 10-05 X-E showed cannot work for an interior handheld walk. Trhan's "georeferenced in various coordinate systems?" in 2595131 is XI-C's asymmetry seen from the other side. The "Arducam alignment tips" (Force Component Rematch / Detector High / Downscale 3–4) address alignment, which is not a problem here (900/900, 1.52 px); declined. The lens distortion grain of truth is debt 4-B (`CalibrationPrior=initial`), unchanged.
4. Browser download names: a re-delivered file with the same name lands as `name (1).ext`; dated zips + `tar -xf … -C C:\rig\rs\tools` avoid the ambiguity (house rule, reaffirmed).

## XIII-E. THE DECISION TREE FROM HERE (ratified by the measurement)

| tomorrow's eye on `S4_mesh_snap_photostex` | meaning | next |
|---|---|---|
| flat walls in Solid, pale-blue readable texture (mirror frame, mantel edge) | the chain is proven end to end; only solve quality remains | UE 5.8 import; then the solve (D4/D5) for a cloud that needs no snap |
| flat walls, texture still smeared | geometry fixed; the photos' own 2–5 cm pose drift (same solve) misregisters them across passes | the solve is the fix for both (tighter Point-LIO / GLIM loop closure); meanwhile `inpImageColorsWeight` / fewer views per texel is cosmetic only |
| still rippled | the 26 % of the cloud left unsnapped (objects, sheets > 5 cm) dominates where the eye looks, or the LSP depth coarseness is a second cause | `--snap-band 0.08` for a second data point; the `lasNoiseProfile` experiment; then the solve |

In every branch the long-term fix is the same: **a solve with ≤ 1 cm translation consistency over a walk** (ADR-004 D4 GLIM / D5 stand-pan capture; `resolve_pointlio` parameter sweep with `cloud_snap`'s core σ as the metric — it is now a number, not an eye).

## NEXT (in order)
1. `python rs_merge.py %B% %O% mesh --from %O%\S2_lidar_snap.rsproj --tag _snap --texture-from photos` (~10 min) → `S4_mesh_snap_photostex.rsproj` / `S4_room_snap_photostex.fbx` → the eye: Model 1, Cameras off, Solid at the mantel (`4Mesh_snap_mantel_solid.png`), Color/Texture (`4Mesh_snap_mantel_tex.png`), arch, windows, top-down.
2. Branch per XIII-E. Bank the verdict in 20.13.83.
3. Standing: UE 5.8 import on a PASS; the solve (GLIM dry-run on 080826; D5 capture under the shutter lock); calibration debt 4-B; `frame_qc` gate.

## SESSION LOG LINE
- **2026-10-09 (evening):** planar_shell on 130955 (9 planes, square, band-saturated "11 mm"). cloud_snap.py written, selftested (v1 → v1.1 after the first real run found only 3 planes); measured: core σ 17–26 mm everywhere, parallel copies 2–5 cm apart = translation drift between passes; floor cleanest. Snap band 5 cm → 74.4 % of points on 16 planes. rs_merge `--cloud` added (70 checks). LiDAR stage on the snapped cloud from the 10-08 S1: **MERGED, 1800 cams, 0.000 m** — the recipe reproduces. Master 20.13.82 written; mesh + eye are tomorrow's first move.

<!-- ============================================================================ -->
<!-- ##  END 20.13.82 LAYER. 20.13.81 follows VERBATIM (Stone Clause).              ## -->
<!-- ============================================================================ -->


<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.81, 2026-10-09) *****            -->
<!-- Additive layer on 20.13.80 (Stone Clause: nothing lost; 80 is verbatim below).       -->
<!-- THE EYE SAID FAIL on the first merged mesh — and the fail was SPLIT the same day:     -->
<!--   GEOMETRY: every surface carries a uniform cm-scale ripple (Solid render). It is the -->
<!--     LiDAR block's: photos alone cannot mesh this capture at all (905 K tris of wisps). -->
<!--   TEXTURE: grey smear, wrong colour. NOT the LiDAR views' colour (their texturing      -->
<!--     weight is 0.01 by default; photos-only texture = same smear). It is sharp,        -->
<!--     colourful photos averaged across rippled geometry.                                -->
<!--   => one root: the cloud's surface noise. Fix it upstream of RealityScan.             -->
<!-- TWO RS FACTS THAT COST A RUN EACH: -selectImage regex must be written g/.../ (a bare   -->
<!--   pattern is a path and selects NOTHING, silently) — so the photo lock in every lidar -->
<!--   run so far applied to zero photos (the merge held on priors alone); and             -->
<!--   -enableMeshing / -enableTexturingAndColoring act on the selection (observed).       -->
<!-- WORK FROM: XII below, then RESUME_HERE.md. Rig state unchanged: L2 OFF; Shadow only.  -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  20.13.81 — THE EYE: FAIL, SPLIT AND ROOT-CAUSED (2026-10-09)
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

## XII-A. THE EYE ON THE FIRST MERGED MESH (S4_mesh_georef.rsproj, GUI, Project Files 2026-10-09 103210 → 112356, 1bMesh_georef_mantel_solid.png)

Mesh facts: Model 1 = 3,342,012 triangles / 1,667,892 vertices, one part, texture 16 384 → RS wrote one 8192×8192 diffuse (70,077,416 B). Built in 822 s on 1800 inputs (3.50 GB RAM, reconstruction 129 s).

| gate item (CANONICAL_ROOM_GEOGRAPHY) | seen | verdict |
|---|---|---|
| one rectangular room, one arch, one fireplace wall | yes — the reconstruction box is one volume, the arch is an arch, the chimney breast returns, the red lamp is where it belongs, no second copy of anything | **merge holds** |
| flat walls, straight frames | **no** — in Solid every surface (walls, ceiling, arch soffit) carries the same uniform centimetre ripple, "sandpaper", with horizontal corduroy rows on the ceiling | **GEOMETRY FAIL** |
| mantel, firebox, gilt mirror, lamp readable in texture | **no** — grey-brown smear with no edges; the panorama has pale-blue walls and white trim; only the lamp's red survives | **TEXTURE FAIL** |
| floaters, torn sheets near the floor | present | cosmetic; not the gate |

Operator: "Its so bad I can't find the mantle" (on the photos-only mesh, XII-B run 2).

## XII-B. THE SPLIT — three meshes from THE MERGE, same recipe, one switch each (all headless, GUI closed, gate PASS, FBX/PNG guard "different")

| run | switches | RAM / reconstruction | result | what it proves |
|---|---|---|---|---|
| 1 baseline `S4_mesh_georef` (10-08) | photos + LSP views mesh and texture | 3.50 GB / 129 s | 3.34 M tris, rippled, grey | — |
| 2 `S4_mesh_georef_photosmesh_photostex` | LSP views `-enableMeshing false` + `-enableTexturingAndColoring false` | **1.03 GB / 56 s**, FBX 28 MB | **905,210 tris of wisps and tilted sheets; no floor, no walls, no mantel** (Screenshot 160457/160634/160712) | the photos of 130955 cannot triangulate geometry on their own; **the LiDAR is the geometry** (ADR-001 fork confirmed the hard way) |
| 3 `S4_mesh_georef_photostex` | LSP views `-enableTexturingAndColoring false` only | 3.50 GB / 100 s | same 3.34 M-tri ripple; texture 8192², 69,597,581 B (0.7 % from baseline); **same grey smear** (Screenshot 165043/165116) while the selected photo's 2D thumbnail is a sharp, colourful, well-exposed room | the smear is not LiDAR colour; it is photos projected onto rippled geometry and averaged across ~900 misregistered views (misregistration → desaturation) |

A first attempt at run 2 produced a byte-near-identical FBX (109,667,232 vs 109,664,768 B, same 3,342,012 triangles) — the switches had selected nothing (XII-C #1). It is in `out_130955` as the overwritten `_photosmesh_photostex` of 15:30; the 16:5x files are the real run.

**Reading.** One root cause for both halves: the cloud's cm-scale surface noise (planar_shell measured our room clouds at ~16 mm plane thickness = L2 sensor limit; the LSP views are also rendered at 1/8–1/4 size, so their depth is coarse). RealityScan meshes the noise faithfully, then the photos — which are fine — cannot land on it. The merge is not the suspect; RealityScan is not the suspect; the mesh recipe is right as far as it goes. The fix is a smoother/snapped cloud before the LiDAR import, then the same three commands.

## XII-C. FACTS LEARNED (each cost a run; now in the emulator and the suite — 67 checks PASS)

1. **`-selectImage` takes a direct image path, or a regular expression written `g/…/`** (RS help "Examples of image selection": `-selectImage g/DSC.*[02468]\.jpg/`). A bare pattern such as `.*\.[lL][sS][pP]` is read as a path, matches nothing and says nothing. [DOC + OBS 2026-10-09: `enableMeshing false` after a bare regex changed no triangle.] Driver now uses `g/\.[jJ][pP][gG]/` and `g/\.[lL][sS][pP]/`.
2. **Lineage correction:** every `lidar` run to date (adopt excluded) issued `-selectImage ".*\.[jJ][pP][gG]" set -lockPoseForContinue true` → zero photos were locked. THE MERGE (XI) was obtained with free photos held by their exact XMP priors + `sfmMergeGeoreferencedComponents`; the lock contributed nothing. XI-B's "lock photos" step is retained in the recipe (now effective) but is **not** part of what made the merge; 20.13.79 §2 #3 / 20.13.80 XI-B are corrected here, not deleted.
3. `-enableMeshing true|false` and `-enableTexturingAndColoring true|false` act on the selected inputs, laser-scan views included; the flags persist in the saved project (Selected input panel showed "Enable meshing: Disable / Enable texturing and coloring: Disable" on the LSP). [DOC: RS help "Commands for Selected Images"; OBS 2026-10-09.] `-editInputSelection key=value` with `inpMeshing`, `inpTexturing`, `inpImageColorsWeight` (0–1) is the equivalent.
4. **LSP inputs carry "Weight in texturing 0.01" by default** (Selected input panel, OBS) — RS already nearly ignores them for colour; `--texture-from photos` is correct hygiene, not the fix.
5. `RealityScan.exe -stdConsole -headless -help` prints only the banner (181 B); the command list is online only.
6. The reconstruction region auto-box for the merged component is one rectangular volume (OBS, first screenshot).
7. RS chose an 8192² diffuse for this model despite `unwrapMaxTexResolution=16384` (OBS; AdaptiveTexelSize decides).
8. Timing on 8 cores: load 5–23 s; reconstruction 1800 inputs 100–129 s, 900 photos 56 s; texturing 178–465 s; FBX export 3–13 s.

## XII-D. TOOLS (in place, same names; `C:\rig\rs\tools`)

`rs_merge.py` **v8**: mesh stage takes `--from <proj>` (mesh THE MERGE directly), `--mesh-from both|photos|lidar`, `--texture-from both|photos|lidar` (the switched-off kind gets `-selectImage g/…/ set` + the enable flag false + `-deselectAllImages` before `-calculateNormalModel`); the output tag gains `_photosmesh` / `_photostex`; inputs keep the base tag; the input project is never written. New guard: a geometry experiment whose FBX is within 0.5 % of the base-tag FBX — or a texture experiment whose diffuse PNG is — **fails** with "the mesh/texture did not change: the switches selected nothing". `fake_rs.py`: `g/…/` vs path semantics, per-input flags, `flags_ignored` scenario, FBX size follows inputs. `test_rs_merge.py`: 67 checks. Deliveries: `rs_tools_update_2026-10-09.zip` efc9c55d… → `…09b.zip` ffc40ad8… (rs_gate MERGED detection, re-issued — update "c" of 10-08 had never been extracted; the suite caught it) → `…09c.zip` 967a2a7a… (the g/…/ fix + guard). Project docs this layer: `RESUME_HERE.md` (rewritten twice), this Master.

## XII-E. DECISION (ratified by the eye, 2026-10-09)

- The RealityScan ladder (align → lidar --merge-georef → mesh) stays the recipe. Add `--texture-from photos` to the mesh step as standard. The photo lock now works and stays.
- **The next move is on the cloud, not in RealityScan**: measure the ripple at its source (`planar_shell.py` on `cloud_color.ply` → per-plane thickness), then produce a snapped/denoised cloud (plane inliers projected onto their fitted planes; objects untouched; voxel + outlier removal elsewhere) → `rs_bundle` v4 with that cloud → the three commands on a fresh tag → the eye. Two outcomes only: flat walls + readable texture (PASS; UE next) or flat walls + still-smeared texture (then and only then the photos are the debt — sharpness/registration — and the stills pass of FORWARD_PLAN is the answer).
- Photos-only geometry is retired as an option for this rig's captures (XII-B run 2). planar_shell's planar shell is promoted from "post-RS" to a candidate source of the walls themselves.

## NEXT (in order)
1. Shadow: `python planar_shell.py --cloud C:\rig\rs\rsbundle_130955_v3\cloud_color.ply --out C:\rig\rs\shell_130955` → `report.txt` thickness per plane + `shell_render.png` → Project Files. (Env with open3d: `rigstation` or `fusion`.)
2. Snap/denoise tool (new, sandboxed, selftested) → `cloud_snapped.ply` → bundle v4 → `align --tag _snap` / `lidar --merge-georef --lidar-params lidar_import_georef.xml --tag _snap` / `mesh --tag _snap --texture-from photos` → the eye (mantel Solid + Color/Texture, arch, windows, top-down).
3. PASS → UE 5.8 import (Uniform Scale 100, Nanite ON, Lightmap UVs OFF, two-sided) → walk it.
4. Standing debts unchanged: calibration 1.52 px with the 3 px cap binding; next capture under the shutter lock; `frame_qc` as a gate; D5 stand-pan capture; GLIM dry-run.

## SESSION LOG LINE
- **2026-10-09:** Resumed from RESUME_HERE + Master 80. The eye on S4_mesh_georef: merge holds, geometry rippled, texture smeared — FAIL, recorded. `-help` prints nothing; online help gave the per-input flags; rs_merge v8 (`--from`, `--mesh-from`, `--texture-from`), emulator + 65 checks; Shadow suite caught the never-extracted gate update (re-issued). First photos-only run changed nothing → the `g/…/` selection fact found in the RS help; driver/emulator/tests fixed (67 checks) + "unchanged mesh" guard; the photo lock of every earlier lidar run found to have selected nothing (lineage correction). Real photos-only mesh: 905 K wisps — photos cannot carry geometry. Photo-texture-on-LiDAR-mesh: same smear — the smear is misregistration on ripple, not LiDAR colour. Decision: fix the cloud upstream (planar_shell measure → snap → re-run ladder). Master 20.13.81 written.

<!-- ============================================================================ -->
<!-- ##  END 20.13.81 LAYER. 20.13.80 follows VERBATIM (Stone Clause).              ## -->
<!-- ============================================================================ -->


<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.80, 2026-10-08) *****            -->
<!-- Additive layer on 20.13.79 (Stone Clause: nothing lost; 79 is verbatim below).       -->
<!-- THE MERGE HAPPENED. Photos + LiDAR are in ONE RealityScan component, headless,        -->
<!--   measured: Component 0 (1) = 1800 cameras (900 photos + 900 LSP views), 635,177     -->
<!--   points, georeferenced + metric, reproj 1.52 px, BOTH blocks 0.000 m from their      -->
<!--   priors. RealityScan 2.1.1.119166, no control points, no GUI. 8 minutes machine time. -->
<!-- HOW: both blocks made the SAME KIND (georeferenced): photos via XMP exact priors,      -->
<!--   LiDAR via import Georeferenced = YES (From component), then ONE align with           -->
<!--   sfmMergeGeoreferencedComponents = true. The 79 reference's section 4 ("not staff-    -->
<!--   recommended") is this rig's PRIMARY route; section 3 (control points) is the route   -->
<!--   for blocks that share no frame.                                                    -->
<!-- WORK FROM: XI below (recipe, mechanism, corrections), then RS_DECISION_TREE.md and    -->
<!--   ADR-005. Rig state unchanged: L2 OFF; Shadow only. S4 mesh running at close.         -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  ⭐ 20.13.80 — THE MERGE HAPPENED (2026-10-08) ⭐
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

## XI-A. THE RESULT (measured, not screenshotted)

Project `C:\rig\rs\out_130955\S2_lidar_georef.rsproj`, reports `S2_lidar_georef.html` / `S2b_lidar_lsp_georef.html`, console `S2_lidar_georef.log`:

| component | cameras | points | CPs | reproj mean / med / max (px) | georef | metric | photo frame check | LSP frame check |
|---|---|---|---|---|---|---|---|---|
| Component 0 (photo source block) | 900 | 39,286 | 0 | 1.52 / 1.54 / 3.00 | True | False | 0.000 m | — |
| Laserscan component (LSP source block) | 900 | 622,935 | 0 | 0 / 0 / 0 | True | True | — | 0.000 m |
| **Component 0 (1) — THE MERGE** | **1800** | **635,177** | 0 | **1.52 / 1.53 / 3.00** | **True** | **True** | **0.000 m (n=900)** | **0.000 m (n=900)** |

RealityScan creates the merged component as a NEW component and keeps the two sources beside it. Every "duplicate component" in the lineage since 09-18 was this behaviour; the duplicates were never the failure, the missing join was. Focal round-trips: f = 0.4421 × 36 = 15.91 mm (bundle 15.914).

## XI-B. THE RECIPE (three commands; `C:\rig\rs\tools`, RIGSTATION prompt, RealityScan GUI closed)

```
python rs_merge.py C:\rig\rs\rsbundle_130955_v3 C:\rig\rs\out_130955 align --tag _georef                                                   (106 s)
python rs_merge.py C:\rig\rs\rsbundle_130955_v3 C:\rig\rs\out_130955 lidar --merge-georef --lidar-params C:\rig\rs\tools\lidar_import_georef.xml --tag _georef   (336 s)
python rs_merge.py C:\rig\rs\rsbundle_130955_v3 C:\rig\rs\out_130955 mesh --tag _georef
```
- `align`: new scene, `images\*.jpg + .xmp` (PosePrior **exact**, FocalLength35mm 15.914, Fixed), `sfmMaxFeatureReprojectionError=3`, `sfmEnableCameraPrior=true`, `sfmMergeGeoreferencedComponents=false`, `sfmForceComponentRematch=false`, one align → ONE component 900/900 at 0.000 m. (First clean headless align of these photos; identical to the 10-06 GUI block.)
- `lidar`: load S1 → `importLaserScan cloud_color.ply lidar_import_georef.xml` → report → select Component 0 → select `.*\.[jJ][pP][gG]` → `lockPoseForContinue true` → `sfmMergeGeoreferencedComponents=true` → ONE align → **save before any selection** → reports with Component 0 and Laserscan selected.
- `lidar_import_georef.xml` = LiDAR Scan Import dialog, exported once: Mobile LiDAR · Exact · **Georeferenced = Yes** · Features Color · Noise free · With original files · Use camera poses = **From component → Component 0** · Single camera. (`lidar_import_fromcomponent.xml` = same with Georeferenced = No: the 10-06/adopt route — two blocks, never joins.)
- Tools: `rs_tools_v7.zip` + in-place updates 2026-10-08 (a, b, c). Emulator `fake_rs.py` + `test_rs_merge.py` = 57 checks PASS; every real run promoted its `[ASSUMED]` rules.

## XI-C. THE MECHANISM — proven in three measured steps the same day

1. **`adopt` on FIRST TRY AT REAL RENDER** (the 10-06 GUI project, carried forward, never written — ADR-005): photo block georef=True / metric=False at **0.000 m** from its XMP priors; LSP block georef=False / metric=True sitting **4.814 m** (p90 4.839, max 4.857 — a 4 cm spread = one rigid translation) from its own priors. Both copies of each block identical. → The LSP block was *free* in absolute space and RS had parked it 4.8 m away. Audit risk 4-A: photo side cleared; the offset was always on the LiDAR side. Saved as `S2_lidar_adopt.rsproj`.
2. **S3 control points on the adopted project**: six corners (CANONICAL_ROOM_GEOGRAPHY CP1–CP6) clicked in 3 sharp photos each (`cp_click.py`, 18 clicks), mirrored onto the matching `_1_color.lsp` views **scaled to each LSP view's size** (RS renders LSP views at 240×150 / 320×200 / 480×300 / 960×600 against 1920×1200, identical normalised f/px/py — unscaled rows fail "Coordinates of the control point are out of range [err:18008]"). RS: "Control points imported successfully", and the solves show **CPs 6 used in BOTH blocks** — and still two components (plus RS's new copies). → Control points constrain each block internally; they do not reconcile a georeferenced block with a non-georeferenced one.
3. **Experiment B** (fresh S1 because RS has no command to remove images from a project; the adopted project kept as baseline): import Georeferenced = Yes → LSP block georef=True / metric=True at **0.000 m** from priors *immediately after import* → one align with merge-georeferenced on → **1800 cameras in one component, 0.000 m both sides.**

Why: with LSP views rendered *From component* the two blocks already share one frame (Point-LIO's). RealityScan only needed to be told the LiDAR block is absolute. Control points are the bridge when two blocks have *no* common frame; this rig always had one.

## XI-D. LINEAGE CORRECTIONS (banked; nothing deleted)

- 20.13.79 reference §2 #5 *"Exact + Georeferenced = No is the correct import for a CP merge"* — true for a CP merge, **wrong for this rig**: Georeferenced = **Yes**. §4 *"documented but NOT staff-recommended… try only if §3 step 7 fails"* → the **primary** route. §3 (CPs) → the fallback for unshared frames.
- RS_IMPORT_AUDIT #7 *"merge-georeferenced F6 — invalid test — nothing was georeferenced"* was right about the *test*, and the setting it dismissed is the one that works once the cloud IS georeferenced. Forum 2564929's "shifted doubles" concerned blocks georeferenced *separately*; ours share one frame.
- "Documented outcome 2" (duplicate components after align) = RS keeping source components beside a new one. Not a failure signature; `rs_gate.py` now reports a ≥1.8N-camera component as MERGED whatever else is present.
- Risk 4-C (Locked prior "stacks") and 4-B (Fixed calibration) untouched: the merge ran at 1.52 px with the 3 px cap binding; calibration remains the debt it was.
- RealityScan is **2.1.1.119166** on Shadow (not 2.2, as 77–79 say). 2.2 is no longer needed for the merge.
- FUSION_SOLUTION A0 ("enable Merge georeferenced components… re-run F6") was half right: the setting matters, the import flag it omitted is what makes it apply.

## XI-E. FACTS LEARNED FROM THE REAL INSTALL (each cost one run; now in the emulator)

Headless cannot load a project the GUI holds (0x82000017) · `-stdConsole` is mandatory or failures are silent · report templates need `$Using(…FunctionSet)` lines and bare `componentGUID` arguments; `$ExportCameras` writes the *application-selected* component only; `imageExt` carries the dot · `importControlPointsMeasurements` validates pixel range per image · `deleteSelectedComponent` / `renameSelectedComponent` work headlessly; no command removes images · a GUI-saved project loads headlessly in 5–17 s; a 900-photo align takes 106 s, LiDAR import + lock + align 336 s on 8 cores.

## XI-F. ADR-005 (banked): the merge step never restarts from zero
The RealityScan project file is the unit of progress; a stage reads a saved project and writes a new one; a fresh align is a conclusion of evidence, never a default (20.13.17 §8Y). FIRST TRY AT REAL RENDER was carried forward by `adopt`, not discarded; experiment B ran from a fresh S1 only because RS cannot drop images from a project, and on its own tag. Tools update in place under the same names; the sandbox suite is the regression gate.

## NEXT (in order)
1. S4 mesh on `S2_lidar_georef.rsproj` (`mesh --tag _georef`; running at close) → `S4_room_georef.fbx` → **the eye** and the drift gate (one lamp, one arch, one front window, one side window, one mirror).
2. UE 5.8 import (×100, Nanite, two-sided) → walk it.
3. Then, and only then: the next capture's debts — calibration (1.52 px, cap binding), blur (130955 pre-shutter-lock), coverage.

## SESSION LOG LINE
- **2026-10-07:** Test 0 headless on FIRST TRY (template/engine facts learned: $Using, bare GUID, selected-component export, dotted imageExt); four components measured; georef/metric asymmetry found; rs_tools v5→v7 + emulator (57 checks); ADR-005 written after a full read of every Master and RS doc (45 files). Operator's reading test: FOX in Master 20.13.69 (the project copy served to the assistant did not carry the edit — noted).
- **2026-10-08:** `adopt` carried FIRST TRY forward (photo 0.000 m, LSP 4.81 m rigid offset); S3 CPs attached (CPs 6 both blocks) yet no join; experiment B (Georeferenced = Yes + merge-georeferenced) → **ONE component, 1800 cameras, 0.000 m both sides.** Banked `RS_MERGE_ACHIEVED_2026-10-08.md`. Mesh started.

<!-- ============================================================================ -->
<!-- ##  END 20.13.80 LAYER. 20.13.79 follows VERBATIM (Stone Clause).              ## -->
<!-- ============================================================================ -->


<!-- ============================================================================ -->
<!-- ***** READ THIS FIRST — ACTIVE STATE (Master 20.13.79, 2026-10-05 late) *****       -->
<!-- Additive layer on 20.13.78 (Stone Clause: nothing lost).                            -->
<!-- THIS 20.13.79 LAYER banks the RealityScan photo+LiDAR MERGE REFERENCE: the           -->
<!--   documented procedure (RealityScan help + Epic staff threads, every claim linked),  -->
<!--   the full timeline of every RS attempt (09-15 -> 10-05), the root cause per the     -->
<!--   docs, and the errata to 20.13.78's "THIS IS HOW WE IMPORT" (kept below, unedited).  -->
<!--   Operator order: "Attach this to the Master as a reference as we work in Reality    -->
<!--   Scan." Rig state unchanged: L2 OFF; Shadow only. Procedure NOT yet executed.       -->
<!-- WORK FROM: the REFERENCE section (first), then 20.13.78 Part X for tools/bundle.      -->
<!-- ============================================================================ -->


═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  **REALITYSCAN PHOTO + LiDAR MERGE — THE DOCUMENTED REFERENCE (work from this)**
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
*(Project doc `claude/RS_PHOTO_LIDAR_MERGE_DOCUMENTED_2026-10-05.md`, md5 902679c4…, reproduced in full.)*

# RealityScan photo + LiDAR merge — the DOCUMENTED procedure (incident write-up, 2026-10-05)

**Status:** Identified (procedure documented, not yet executed) · **Severity:** SEV2 (the deliverable is blocked at one stage)
**Scope:** getting our 900 photos (XMP priors) and our Point-LIO cloud (`cloud_color.ply`) into ONE RealityScan component so the mesh is built from LiDAR geometry and textured from photos.
**Sources:** every claim below carries a link. Read the links; they are short.

---

## 1. Timeline — every attempt, what was done, what RealityScan did

| Date | What went in | Settings | Result |
|---|---|---|---|
| 09-15 | 180551 cloud, intensity PLY | LiDAR Scan, Intensity | 33 `_intensity.lsp` views, unreadable; no CPs possible |
| 09-16 | 095447 cloud, 2.7 % coloured, cloud only | LiDAR Scan, **Color** | one component, 3/3 virtual cams, 29 tie-points, "0 models" |
| 09-17/18 | 163005: 422 PNG + locked XMP, photos only | defaults | **Component 0, 422/422, ~2 800 tie-pts/img** (STAGE 2 proven) |
| 09-18 | + 163005 cloud, Intensity, 33 LSPs | Intensity | Component 0 (422 photos, 1 model = the triangle-soup "blob", 9 750 pts) + Laserscan 33 + two duplicates of the 33 |
| 09-18 | CloudCompare Poisson on the colour cloud | — | blob (Poisson, not RealityScan) |
| 09-21 | 422 photos + 422 virtual cams (from priors) + 8 GCPs **measured in photos only** | Intensity | six components (0, Laserscan, 0(1), 1, 0(2), 1(1)); "co-registered 0.00 m, not merged"; two separate FBX to UE |
| 09-24 | 141733: 324 keyframes, no XMP, no cloud | from scratch | 281 + 40 (99 %), 3.8–8.3 K tie-pts/img |
| 10-05 | 130955 v3: 900 JPEG + XMP (exact) + 97 % coloured cloud | Mobile LiDAR, Exact, **Color**, Georef = No, from priors | Laserscan 900 + Component 0 (photos) + Component 1 (duplicate of the LSPs); LSPs 57–242 features |
| 10-05 | same project, *Merge georeferenced components* = Yes, F6 | cloud still Georef = No | four more duplicates; nothing merged |

The "blobs" were never a LiDAR mesh. 09-18's mesh was built from the **photo component alone** (RealityScan reconstructs one selected component at a time — FUSION_SOLUTION §0), and the CloudCompare blob was Poisson. The LiDAR has **never been inside the component that was meshed.**

## 2. Root cause — what the documentation actually says

1. **An LSP is treated as an ordinary image.** "After conversion you continue like if .lsp file was an ordinary image… You do not need to do anything special" — [Combining Photos & LiDAR Scans](https://rshelp.capturingreality.com/en-US/tutorials/laserandimages.htm); "registration, meshing, texturing… works exactly like for images" — [LiDAR Scans, part 2](https://rshelp.capturingreality.com/en-US/tutorials/importlaser_2.htm). So photos and LSPs join one component **only** by feature matches between them, or by control points. Our LSP views are pale renders of the cloud (57–242 features) and our 130955 photos are motion-blurred (var-Laplacian 68–145, WATERTIGHT A2) → no cross-matches → separate components. Every time.
2. **"Merge georeferenced components" never applied.** Its definition: "When multiple components are created and **each is georeferenced**, enabling this setting allows them to be merged even without visual overlap" — [Alignment Settings](https://rshelp.capturingreality.com/en-US/appbasics/alignsettings.htm). The cloud was imported Georeferenced = No in every attempt, so no attempt ever tested it. (And making the cloud Georeferenced = Yes has a cost — see §4.)
3. **The staff answer for exactly our situation is control points, with a specific step order.** Three threads, 2016 → 2026, same answer from Epic's Ondrej Trhan:
   - "When you have generated two components (first from images and second from scans) then use control points there… minimally three points, but more is better… on minimally three images and also three LSP" — [Need help combining laser scan and photogrammetry](https://forums.unrealengine.com/t/need-help-combining-laser-scan-and-photogrammetry/712196)
   - "at least 3 CPs placed over at least 3 images/LSPs" — [Aligning LiDAR and photogrammetry](https://forums.unrealengine.com/t/aligning-lidar-and-photogrammetry/2595131)
   - "Firstly align, then set Lock pose for continue for the component", then control points to merge — [Aligning DSLR photos to SLAM LiDAR component](https://forums.unrealengine.com/t/aligning-dslr-photos-to-slam-lidar-component-without-deforming-internal-camera-poses/2707328) (a SLAM cloud + separate camera, March 2026, RealityScan 2.1 — our case)
   - Control-point minimums in the help: "Create at least 4 control points, such that all of them are assigned to more than one image **in every component**"; to connect two components, "any 6 control points" — [Merging Components Using Control Points](https://rshelp.capturingreality.com/en-US/tutorials/mergecomponents_cp.htm)
4. **Why our two control-point attempts failed, per the same docs.** 09-15/09-18: intensity LSPs were unreadable, so no CP could be placed on an LSP. 09-21: the 8 GCPs were placed in photos only — zero placements in the Laserscan component — which the help page explicitly rules out ("in every component"). The colour LSPs rendered from photo poses (today's 2D pane) are the first LSP views we have ever had that a human can place a point on.
5. **Exact + Georeferenced = No is the correct import for a CP merge.** Staff: "Exact: imported poses will be preserved; in this case the imported model defines the scene coordinate system"; two exact **georeferenced** sets ignore control points and "stack"; the fix is "exact but Georeferenced = No", which "permits control-point-based merging while maintaining scan integrity" — [How to merge 2 laser-scan components imported with exact registration](https://forums.unrealengine.com/t/how-to-merge-align-2-laser-scan-components-imported-with-an-exact-registration/2418588). So the 20.13.54 "Exact/Local" note and the Master 78 "Georeferenced = No" are not in conflict for this path: **No** is right.
6. **Virtual cameras come from priors or from a component.** 2.1 release notes: "First import images and their trajectories, or open a Colmap Scene… Import the point cloud and generate virtual cameras based on camera pose priors or an imported component" — [RealityScan 2.1](https://dev.epicgames.com/documentation/en-us/realityscan/realityscan-2-1). Import dialog: "Use camera poses: taken from prior poses, existing registered component, or auto-generated; Extract from component" — [LiDAR Scans](https://rshelp.capturingreality.com/en-US/tutorials/importlaser.htm). Generating from an **aligned component** gives LSP views at the solved photo poses, which is the best possible chance of automatic matching and makes CP placement trivial (each LSP view is the same framing as a photo).
7. **XMP prior type.** "exact" = relative positions preserved, absolute free; "locked" = relative and absolute fixed — [XMP](https://rshelp.capturingreality.com/en-US/tools/xmpalign.htm). The SLAM thread shows locked absolute priors on both sides → "two separate coordinate systems"; the staff fix is the *relative* lock ("Lock pose for continue": "Lock the relative positions of the selected cameras in the selected component for further processing" — [Selected inputs](https://rshelp.capturingreality.com/en-US/appbasics/selectedinputs.htm)). Our rs_bundle writes **exact** — that is the right prior for this path. Do not switch to locked for the merge.

## 3. THE PROCEDURE (documented; every step cites its source). Fresh project. One step per turn.

0. **Inputs:** `C:\rig\rs\rsbundle_130955_v3\images\*.jpg + .xmp` (PosePrior exact), `cloud_color.ply`.
1. **New project.** ALIGNMENT → Settings: *Max feature reprojection error* = 3 px ("set it maximum to 3px" — [Alignment Settings](https://rshelp.capturingreality.com/en-US/appbasics/alignsettings.htm)). Leave *Merge georeferenced components* = No (nothing is georeferenced on this path). Leave camera-prior settings default (STAGE 2 proven with defaults, 20.13.60).
2. **Photos only:** WORKFLOW → Folder → `images\` → **Align Images (F6)**. GATE: ONE Component 0, ≥ 90 % of 900, cones inward (STAGE 2). Nothing else is in the project yet.
3. **Cloud, generated from the component:** WORKFLOW → **LiDAR Scan** → `cloud_color.ply`: LiDAR type **Mobile LiDAR**, Registration **Exact**, Georeferenced **No**, Features source **Color**, Use camera poses **From component → Component 0** ([LiDAR Scans](https://rshelp.capturingreality.com/en-US/tutorials/importlaser.htm); [2.1 notes](https://dev.epicgames.com/documentation/en-us/realityscan/realityscan-2-1)). Result: a Laserscan component of `_color.lsp` views at the solved photo poses.
4. **Relative-lock the photos:** 1Ds → Component 0 → Camera poses → select all 900 → Selected input(s) → **Lock pose for continue = Yes** ("Firstly align, then set Lock pose for continue" — [SLAM thread](https://forums.unrealengine.com/t/aligning-dslr-photos-to-slam-lidar-component-without-deforming-internal-camera-poses/2707328)).
5. **One F6, as the cheap test.** If Component 0 now reports 1800 cameras → merged by features; go to 8. If still Component 0 (900) + Laserscan (900) → step 6. (Do **not** F6 repeatedly — each pass breeds duplicate components; the recipe GOTCHA and the SLAM thread both record this.)
6. **Control points — the staff procedure.** ALIGNMENT → Add Control Points. Make **6** CPs ([merge-by-CP page](https://rshelp.capturingreality.com/en-US/tutorials/mergecomponents_cp.htm)), each placed on **≥ 3 photos AND ≥ 3 `_color.lsp` views** (staff minimum 3/3 — [712196](https://forums.unrealengine.com/t/need-help-combining-laser-scan-and-photogrammetry/712196)), spread around the room, on fixed hard corners (frame corners, mantel edge, outlet, door jamb), never on soft furnishings or the mirror. Open each `_color.lsp` from the Laserscan component in the 2D view; it has the same framing as its photo, so the same corner is found in seconds. "You don't need physical control points… it is also possible to do it with features" (Trhan, 712196). Spread matters: "if they would be concentrated to small area it can cause not very precise alignment" ([PTX + Photos](https://forums.unrealengine.com/t/ptx-photos/706878)).
7. **F6 once.** GATE: ONE component containing 1800 (900 photos + 900 LSPs). Check CP reprojection errors (1Ds → Control points) — all ≤ 3 px.
8. **Mesh:** MESH & COLOR → Settings → raise *Default grouping factor* (LiDAR-priority) → region → Normal Detail. Texture: Correct colors = Yes. **GATE: reads as the room — the eye.** Only then export.

## 4. The alternative that is documented but NOT staff-recommended for our case
*Merge georeferenced components* with both sides georeferenced (photos: *Use camera priors for georeferencing* = Yes; cloud: Georeferenced = Yes, local:1). The setting's own definition supports it, but the laser-scan thread above shows that an exact + georeferenced cloud then **ignores control points**, so this route forfeits the staff fallback. Try it only if §3 step 7 fails outright, in a separate fresh project.

## 5. What the docs say about the next capture (so this is not re-fought)
- Photos must be sharp and overlapping; blur "split[s] components and raise[s] reprojection error" (ADR-003 #4; `frame_qc.py` exists, not yet wired as a gate). 130955 is blurry (shot 09-23, before the 09-30 shutter lock).
- RealityScan keeps no timestamps; the ns stamp in the filename is the only join key (RS post-mortem doc).

## 6. Tech-debt register — contradictions this write-up retires (Impact+Risk)×(6−Effort)
| # | Item | Fix | Score |
|---|---|---|---|
| 1 | Master 78 step 4: "Lock pose for continue on the **LiDAR** component" | It is on the **photo** component, after aligning them (2707328) | (5+4)×5 = 45 |
| 2 | Master 78 step 1: Merge georeferenced components = Yes, while the cloud is Georeferenced = No | Remove; meaningless on this path (alignsettings definition) | (4+4)×5 = 40 |
| 3 | FUSION_SOLUTION A1: "Intensity is the root cause of the split" | Refuted 10-05 (Color split identically). Color is necessary (readable LSPs), not sufficient | (4+3)×5 = 35 |
| 4 | STAGE 3 recipe: CPs "≥ 4, each on ≥ 2 photos and ≥ 2 .lsp" vs staff/help | 6 CPs, each on ≥ 3 photos AND ≥ 3 LSPs, in every component | (4+3)×5 = 35 |
| 5 | 09-21 "8 GCPs" recorded as a merge attempt | They were photo-only; not a valid CP merge (help: "in every component") | (3+3)×5 = 30 |
| 6 | 20.13.54 "Exact/Local" vs Master 78 "Georeferenced = No" | No is correct for the CP path (2418588); Local only for the §4 alternative | (3+3)×5 = 30 |
| 7 | rs_bundle README v4 click-sequence | Rewrite to §3 (v5) | (3+2)×4 = 20 |
| 8 | `frame_qc` not a gate; blur reaches RS | Wire as B2 gate (FORWARD_PLAN #11) | (3+3)×3 = 18 |
| 9 | Master 78 "images first then cloud" implies that alone fuses | Keep the order (2.1 notes) but state that fusion needs matches or CPs | (2+2)×5 = 20 |

## 7. Sources (all read 2026-10-05)
- https://rshelp.capturingreality.com/en-US/tutorials/laserandimages.htm — Combining Photos & LiDAR Scans
- https://rshelp.capturingreality.com/en-US/tutorials/importlaser.htm — LiDAR Scans (import dialog, Mobile LiDAR, Use camera poses / Extract from component)
- https://rshelp.capturingreality.com/en-US/tutorials/importlaser_2.htm — LiDAR Scans, registration (Exact / Draft / Unregistered)
- https://rshelp.capturingreality.com/en-US/appbasics/alignsettings.htm — Alignment Settings (verbatim definitions)
- https://rshelp.capturingreality.com/en-US/appbasics/selectedinputs.htm — Selected input(s): Lock pose for continue, Enable in component, prior pose types
- https://rshelp.capturingreality.com/en-US/tutorials/mergecomponents.htm — Merging Components (the five ways)
- https://rshelp.capturingreality.com/en-US/tutorials/mergecomponents_cp.htm — Merging Components Using Control Points (4 min / 6 to connect two)
- https://rshelp.capturingreality.com/en-US/tools/controlpoints.htm — Control points
- https://rshelp.capturingreality.com/en-US/tools/xmpalign.htm — XMP (exact vs locked)
- https://rshelp.capturingreality.com/en-US/appbasics/components.htm — Component workflow
- https://dev.epicgames.com/documentation/en-us/realityscan/realityscan-2-1 — 2.1 release notes (SLAM workflow order)
- https://dev.epicgames.com/documentation/en-us/realityscan/realityscan-2-2 — 2.2 release notes (locked-camera alignment crash fixed)
- https://forums.unrealengine.com/t/aligning-dslr-photos-to-slam-lidar-component-without-deforming-internal-camera-poses/2707328 — staff, March 2026
- https://forums.unrealengine.com/t/aligning-lidar-and-photogrammetry/2595131 — staff, 2025
- https://forums.unrealengine.com/t/need-help-combining-laser-scan-and-photogrammetry/712196 — staff
- https://forums.unrealengine.com/t/how-to-merge-align-2-laser-scan-components-imported-with-an-exact-registration/2418588 — staff (exact + georeferenced ignores CPs)
- https://forums.unrealengine.com/t/ptx-photos/706878 — CP spread
- https://forums.unrealengine.com/t/tutorial-slam-support/2678560 — SLAM/COLMAP import tutorial thread


═══════════════════════════════════════════════════════════════════════════
## ERRATA TO THE 20.13.78 SECTION BELOW ("THIS IS HOW WE IMPORT INTO REALITY SCAN")
═══════════════════════════════════════════════════════════════════════════
The 20.13.78 text is kept verbatim (Stone Clause) but is SUPERSEDED where it conflicts with the
reference above. Specifically:
- **Its step 1** (*Merge georeferenced components* = Yes) is meaningless with Georeferenced = No
  (the setting only acts when "each [component] is georeferenced"). Leave it at No on the
  control-point path.
- **Its step 3** is right about the door (LiDAR Scan button, Mobile LiDAR, Exact, Color,
  Georeferenced = No) but *Use camera poses* should be **From component → Component 0**, after the
  photos are aligned alone — not From camera pose priors with the cloud imported before any alignment.
- **Its step 4** says "Lock pose for continue on the LiDAR component". Wrong: it goes on the **photo**
  component, after aligning the photos (staff, forum 2707328). And it implies a bare F6 fuses photos
  and LiDAR; it does not — fusion needs feature matches or control points (6 CPs, each on ≥3 photos
  AND ≥3 LSPs).
- **Its "why" paragraph** (RS needs the sensor path) explains the hollow-crate preview correctly but
  is not why photos and LiDAR split; the split is the observation graph (see reference §2).
- The lineage claim "Intensity is the root cause" (FUSION_SOLUTION A1) is refuted: the 97 %-coloured
  cloud split identically on 10-05. Color is necessary (readable LSP views), not sufficient.
Measured 10-05 after 20.13.78 was written: Laserscan component = 900 `img_…_1_color.lsp` (LiDAR
virtual cams named after their source photos), Component 0 = 900 photos, Component 1 = a duplicate
of the LSP set; a further F6 with the merge setting on produced four more duplicates. Project files:
`Screenshot 2026-10-05 151458.png`.

═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════
#  **THIS IS HOW WE IMPORT INTO REALITY SCAN**
═══════════════════════════════════════════════════════════════════════════
═══════════════════════════════════════════════════════════════════════════

**Why this section exists.** Every RealityScan attempt in the lineage failed at the same
place: the data was good, the render went south. 2026-10-05's rehearsal on the 130955 cloud
(X-E below) and RealityScan's own documentation explain it: **RealityScan was never given the
sensor path.** It builds surfaces from line-of-sight — for every point it must know where the
sensor stood when it saw that point, so it can carve the space between as empty. A terrestrial
scanner carries that inside its file (the "ordered" requirement). A SLAM / mobile-LiDAR cloud
like ours does not; RealityScan reconstructs it from **camera poses you give it first**. No
poses → no visibility → a closed crate with a blank interior. That is not a data defect and
not a RealityScan defect. It is the import order.

RealityScan 2.1 release notes, verbatim: *"First import images and their trajectories, or
open a Colmap Scene… Import the point cloud and generate virtual cameras based on camera pose
priors or an imported component."* Poses first. Cloud second. The cloud's cameras come FROM
the poses.

**THE SEQUENCE (RealityScan 2.2, Shadow). Do it in this order, every time.**

0. **Inputs** = one `rsbundle_<capture>/` from `rs_bundle` (v3+): `images/*.jpg` each with its
   `.xmp` pose prior (CV convention, FocalLength35mm 15.914228, zero distortion — frames are
   undistorted), `cloud_color.ply` (the SAME offline solve's cloud, photo-coloured), `manifest.csv`,
   `README_RS.txt`. Poses and cloud must come from the **same offline Point-LIO solve** (ADR-004
   D1/D2) — never a live solve, never a cloud from one run and poses from another.
1. **New project.** ALIGNMENT → Settings (Advanced): *Merge georeferenced components* = Yes;
   *Max feature reprojection error* = 3 px.
2. **Images FIRST.** WORKFLOW → **Images** (or **Folder**) → the whole `images/` folder. Each
   `.jpg` picks up its `.xmp` sidecar automatically (PosePrior = exact).
3. **Cloud SECOND, through the right door.** WORKFLOW → **"LiDAR Scan"** button → `cloud_color.ply`.
   In the import dialog: **LiDAR type = Mobile LiDAR** (set it by hand — PLY cannot be
   auto-detected), **Registration = Exact**, **Features source = Color**, **Georeferenced = No**,
   **Use camera poses = From camera pose priors**. The cloud defines the coordinate system (metres).
   - NOT the generic laser-scan import. NOT drag-and-drop onto the 3D view. Both accept only
     ORDERED terrestrial scans and **silently reject** our cloud — nothing happens, no error.
     (Measured today: both silent on a correct 5.27 M-point PLY.)
   - NOT "Generate aerial poses" for an interior. It puts the invented cameras outside the room
     → RealityScan carves the OUTSIDE as empty and the whole inside as solid → a hollow crate.
     (Measured today, X-E.) Aerial is for drones.
4. **Align Images (F6).** GATE: **one** component, **≥ 90 %** of cameras aligned, camera cones
   pointing **inward** (a cone pointing out of the room = an XMP rotation flip — stop).
   If photos and LiDAR land in separate components: *Lock pose for continue* on the LiDAR
   component, then 3+ control points on 3+ images/LSPs, re-align.
5. **Mesh.** MESH & COLOR → Settings: raise *Default grouping factor* (LiDAR-priority meshing).
   Set the reconstruction region (for a dollhouse view, drag its top face ~1 m below the
   ceiling). **Normal Detail.** (Preview is fine for a first look.)
6. **Texture.** Texture settings: *Correct colors* = Yes, adaptive texel size, max texture
   resolution 16384. **GATE: reads as the room — the eye.**
7. **Export.** Model → GLB or FBX, scale ×100 (m → cm), no spaces in filenames, UDIM if the
   atlas clips → UE 5.8 (Nanite).

**What the viewport shows you is not the data.** RealityScan draws laser scans as a thinned
preview at 1 px — a 5.27 M-point cloud looks like dust at a distance. Judge the mesh, not the
point draw. (`Max points to display`, WORKFLOW → Settings → Application, default 10 M, is the
only documented draw setting.)

**Fallback if alignment misbehaves with XMPs:** RealityScan's native SLAM path is an
images+trajectory import (WORKFLOW → Import Metadata → Trajectory; formats in `flightlogs.xml`)
or a COLMAP scene (`cameras.txt / images.txt / points3D.txt` — the forum thread shows
`points3D.txt` must be header-only or RS throws "track referencing image feature out of
bounds"). Same poses, different container — a fallback, not a redesign. `rig-files` has a
`poses_to_colmap.py` lineage for this.

**LiDAR-only route (parked, tech debt):** the Trajectory import + a cloud with per-point
timestamps (what resolver v2's `/cloud_registered` recording can supply) would let RealityScan
mesh a capture with no usable photos at all. Not needed for the 130955 gate; noted so it is not
rediscovered.

Sources: RealityScan 2.1 release notes (dev.epicgames.com/documentation/realityscan/realityscan-2-1);
RealityScan Help › LiDAR Scans (rshelp.capturingreality.com/en-US/tutorials/importlaser.htm);
Help › Trajectory Import (…/tools/flightlogimport.htm); Help › keys and values
(`appMaxPointsToDisplay`); Epic forum "Is it possible to import unregistered PLY" (dev: RS "takes
laser scan data as camera positions, not as point clouds"); Epic forum "Tutorial: SLAM Support".


╔═══════════════════════════════════════════════════════════════════════════╗
║  PART X — 2026-10-05, after the control image (re-solves, forward plan, bundle) ║
╚═══════════════════════════════════════════════════════════════════════════╝

═══════════════════════════════════════════════════════════════════════════
## X-A. FOUR OFFLINE RE-SOLVES ON THE JETSON (L2 OFF, nothing else running)
═══════════════════════════════════════════════════════════════════════════
`resolve_pointlio.sh <BAG> <stock|imuin|imuin_map1000> [0.5]` replays a raw bag into Point-LIO
at half speed, records the re-solved odom (+IMU, v2: +`/cloud_registered`), SIGINTs, and proves
the PCD saved fresh (mtime). Launch variants are generated by `sed` into the install share dir;
the deployed launch is never edited. Outputs: `/mnt/rigdata/resolve_<bag>_<mode>_scans.pcd` +
`resolve_<bag>_<mode>/` odom bag + `/tmp/resolve_<mode>.log`.

| Bag | Mode | Result (top_down on Shadow, Desktop) |
|---|---|---|
| `fusioncap_080826` | stock | **clean** — z −2.76..+2.66 m; walls single lines; `1Topdown_080826_stock` |
| `fusioncap_080826` | imuin (`use_imu_as_input: 1`) | **diverged** — z to −3400 m; accelerometer runaway in ~15 s on a moving start. NEGATIVE RESULT. ADR-004 D3's first-pass param is retracted as a drop-in. |
| `fusioncap_115614` | stock | **clean** — `2Topdown_115614` |
| `fusioncap_130955` | stock | **clean** — 5,274,770 pts; extent x −6.0..9.2, y −7.0..10.4, z −2.2..4.7 m; `3Topdown_130955` |

`bag_health` on the stock re-solves: gyro-vs-odom tracks to **≤ 5°** over the whole capture (vs
157° divergence on live 141733). **Offline stock Point-LIO at 0.5× on an idle Jetson is the
geometry of record** (ADR-004 D1/D2 confirmed on three bags). The defect of 141733 was the live,
loaded, rotating-in-place case; it is not in the raw data.

Inventory (`ros2 bag info` + `bag_motion.py`): archive bags recorded `/unilidar/cloud` at
1.4–8.6 Hz against the sensor's 12 Hz — the **live** path dropped cloud frames under load. The
offline solves are clean anyway; a raw-only capture (no live Point-LIO) removes the load.
`bag_motion` thresholds are miscalibrated (accSD 0.35 too high — 180551 walk = 0.25; still-start
floor ~1.7 °/s) — verdict column not to be trusted until recalibrated.

Desktop naming rule (ratified): `1Topdown_<capture>_<mode>.png`, `2Topdown_…`, in the order made.

═══════════════════════════════════════════════════════════════════════════
## X-B. THE FORWARD PLAN (banked: `FORWARD_PLAN_2026-10-05_geometry_to_relightable_UE.md`)
═══════════════════════════════════════════════════════════════════════════
Question asked: RS or straight to Unreal, and is the data a dead end? Answer: **not a dead end.**
Route: offline re-solve → `rs_bundle` → **RealityScan 2.2** (fuse LiDAR + photos, mesh, texture,
Correct colors) → planar_shell (walls/floors/ceilings as separate meshes ≥ 10 cm for HW-RT
Lumen) → Agisoft De-Lighter 2.3.2 (free; "Unreal/Quixel De-Lighter" does not exist) → **UE 5.8**
(Nanite, Lumen, MegaLights, physical light units/IES/barn doors, ACES 2.0, ARRI LUKA plugin
June 2026 w/ sACN/Art-Net → Blackout iPad console; DMX plugin) → Set.A.Light 3D imports FBX/OBJ/
GLB (4096 px maps, one-way). Texel density: Arducam ~4.2 px/cm at 2 m; a stills pass (24–45 MP)
= 13–40 px/cm — the hero-surface upgrade path. Practical capture-to-UE: Jetson records raw →
Jetson re-solves (or Shadow when it can) → Shadow: bundle, RealityScan, shell, de-light → UE on
the workstation. Six machine-steps, two eye gates (top-down; textured mesh).

═══════════════════════════════════════════════════════════════════════════
## X-C. `rs_bundle` — THE REALITYSCAN BUNDLER (v1 → v4 in one day)
═══════════════════════════════════════════════════════════════════════════
`python rs_bundle_vN.py --bag <orig> --odom <resolve odom bag> --cloud <resolve pcd> --out <dir>
[--tau 0.18] [--prior exact|locked|initial] [--min-move 0.08] [--min-rot 4] [--max-frames 900]`
- Embedded K / DIST / `R_L2C` / `T_L2C` verbatim from `fuse_pano.py`; `compose_world_to_cam`
  applied exactly once; matcher-v2 pose math; association on **header.stamp** with
  tau = lidar − camera (tau_solve_v2 sign), pose at t_img + tau. Frames undistorted with K
  unchanged → XMP intrinsics exact, brown3 zero coefficients. Motion-spaced selection
  (0.08 m / 4°), sharpest of 3 by Laplacian variance. Z-buffer colourization (best-centred
  camera) → `cloud_color.ply`.
- **v2:** frames written as kept (v1 held every raw frame in RAM — 6.9 MB each).
- **v3:** `--max-frames` thins **evenly over the whole walk**. v2 **stopped reading at frame
  3,381 of 6,125** when it hit the 600-frame cap — the second half of 130955 had cloud but no
  photos (the "100 %-coloured" first bundle was half a walk). Depth buffer gets a 3×3 min-filter
  so a sparse wall still occludes the room behind it (the 100 % was partly bleed-through).
  Synthetic room test: XMP rotation error 2e-9, centre 0.0000 m, colour round-trip 1.7/255,
  thinned set spans t = 0.2 → 29.3 s of a 30 s walk. ALL PASS.
- **v4:** `README_RS.txt` corrected to the sequence at the top of this file (images first, cloud
  second via the LiDAR Scan button, From camera pose priors). Bundle DATA identical to v3.
- First bundle (v2, Jetson): `/mnt/rigdata/rsbundle_130955/` — 600 frames, first half only.
  Second (v3, Jetson, in progress at close): `/mnt/rigdata/rsbundle_130955_v3/` — all 6,125
  frames read, 900 kept over the whole walk. **This is the first dataset in the lineage where
  both halves are good at once:** poses from a clean offline solve AND the cloud from the same
  solve.
- Ruling: one more pass on the Jetson, then the bundler runs on Shadow (compressed captures
  carry the frames; the Jetson is not to be overburdened).

═══════════════════════════════════════════════════════════════════════════
## X-D. TOOLS DELIVERED THIS LAYER (md5-locked; project `claude/` + chat download)
═══════════════════════════════════════════════════════════════════════════
| Tool | md5 | Machine |
|---|---|---|
| `resolve_pointlio.sh` v2 (records `/cloud_registered`) | `65b3a617d2d947038ec178c0cae144c4` | Jetson `~/` (v1 `d95c7645…` is what ran today — replace) |
| `bag_motion.py` | `da03021403beac000c15be90219ee43d` | Jetson / Shadow — thresholds miscalibrated |
| `rs_bundle_v3.py` | `4c65c4e9a8bd799a5195a0da1b5df447` | Jetson `~/` (the 130955_v3 build) |
| `rs_bundle_v4.py` | `6c19c35f5eddd10034a1bfb6e2c4bc54` | Shadow from here on (README fix only) |
| `pcd2ply.py` v1 | `aaa1cdba5d605d79b585a78a460747a8` | Shadow — Point-LIO pcd → binary PLY, intensity as gray |
| `FORWARD_PLAN_2026-10-05_…md` | `c8d7b7373139782d0898b02b8bf99c93` | project + Desktop |

═══════════════════════════════════════════════════════════════════════════
## X-E. THE REALITYSCAN REHEARSAL ON 130955 (LiDAR-only, Shadow) — what it measured
═══════════════════════════════════════════════════════════════════════════
Done while the Jetson built the v3 bundle, on the cloud alone (`130955_cloud_gray.ply` via
`pcd2ply`, 5,274,770 pts).
1. Generic laser-scan import: **silent** (no dialog, no error). Drag-and-drop onto 3D: **silent**.
   → unordered clouds are rejected without a message. (Top section, step 3.)
2. WORKFLOW → LiDAR Scan → Mobile LiDAR, Exact, Color, poses = *Generate aerial poses*, camera
   height 1.5 m: **imported.** Thinned 1-px preview; operator "vaguely recognises the room".
3. Align (F6): one component, reconstruction region around the cloud, two aerial cameras at the
   box corners (outside the room).
4. Preview mesh: **a closed crate — blank interior.** Exactly the no-visibility failure. The cloud
   was fine; the cameras were fiction.
Conclusion banked: the lineage's "data good, RS render bad" was the same cause every time —
RS never had the poses. Don't repeat the aerial-pose preview for interiors; it cannot work.

═══════════════════════════════════════════════════════════════════════════
## X-F. LINEAGE CORRECTIONS (banked)
═══════════════════════════════════════════════════════════════════════════
1. ADR-004 D3 (`use_imu_as_input: 1` as the first-pass fix) is **retracted as a drop-in**: it
   diverges in ~15 s on a moving start (X-A). Stock offline is the geometry of record.
2. `README_RS.txt` v1–v3 had the cloud before the images. Wrong order; corrected (v4 + top section).
3. "Import Laser Scans" ≠ "LiDAR Scan" in RealityScan 2.2. Only the latter takes a mobile cloud.
4. The v2 bundle's "frames 3381 / 100 % coloured" was a half-walk with bleed-through, not a
   result. Superseded by v3.
5. The RealityScan 3D viewport's point draw is a thinned preview — it is not evidence of cloud
   density. Judge top-downs (density raster) and meshes.

═══════════════════════════════════════════════════════════════════════════
## X-G. HOUSE RULES ADDED THIS LAYER
═══════════════════════════════════════════════════════════════════════════
- **Changed scripts get a new version label** (`_v2`, `_v3`…) — never the same filename.
- Chat downloads land in `C:\Users\Shadow\Downloads\` even though the Desktop is home; give
  commands with full paths, never `cd`-relative.
- Desktop images: `1Topdown_…`, `2Topdown_…` in the order made.
- Prefer not to overburden the Jetson: bundling moves to Shadow after the 130955_v3 pass.
- "My eye is the ultimate arbiter" — a gate is passed when the operator recognises the room.

═══════════════════════════════════════════════════════════════════════════
## NEXT (in order)
═══════════════════════════════════════════════════════════════════════════
1. ~~Jetson: confirm `rsbundle_130955_v3` DONE → Taildrop → Shadow~~ DONE (bundle on Shadow at
   `C:\rig\rs\rsbundle_130955_v3\`). NOW: **the REFERENCE procedure §3 at the top of this file**,
   one step per turn: fresh project → photos-only F6 (gate: one Component 0, ≥ 810/900) → LiDAR Scan
   From component → Lock pose for continue on the photos → one F6 → if split, 6 CPs on ≥3 photos AND
   ≥3 `_color.lsp` → F6 → ONE component of 1800 → mesh (grouping factor up) → texture → the eye.
2. Replace Jetson `~/resolve_pointlio.sh` with v2; `rs_bundle_v4.py` to Shadow (`rigstation`).
3. Then: planar_shell → De-Lighter → UE 5.8 (FORWARD_PLAN §3).
4. Tech debt (FORWARD_PLAN §4): `capture_raw.sh` in the kiosk CAPTURE slot; `rig_camera_compressed`
   PTS stamp; push the toolset to `rig-files`; recalibrate `bag_motion`; kiosk render off the
   Jetson; D5 stand-pan capture (ADR-004 Accepted); GLIM dry-run; stills pass; 180728 static
   top-down; RS Trajectory/COLMAP fallback scripted; `ros2 param dump /laserMapping`.

═══════════════════════════════════════════════════════════════════════════
## SESSION LOG LINE
═══════════════════════════════════════════════════════════════════════════
- **2026-10-05 (cont.):** Jetson up, L2 OFF. `resolve_pointlio.sh` built; 080826 re-solved stock
  (clean) and imuin (diverged, −3400 m — negative result); 115614 and 130955 re-solved stock
  (clean). `bag_health` on the re-solves: ≤ 5° gyro-vs-odom. Inventory: live cloud path dropped
  to 1.4–8.6 Hz in the archive. FORWARD_PLAN written (RS 2.2 → UE 5.8, not a dead end).
  `rs_bundle` v1→v2→v3 (RAM fix; even thinning after v2 truncated at frame 3,381/6,125;
  occlusion fix); first bundle built on the Jetson, v3 rebuild started. On Shadow meanwhile:
  `pcd2ply` + the LiDAR-only RealityScan rehearsal → import path found (LiDAR Scan button,
  Mobile LiDAR), hollow-crate mesh with aerial poses → the root of every RS failure in the
  lineage: no poses. Operator: "I think there is something we aren't doing." There was: the
  order. README corrected (v4). Master 20.13.78 written with **THIS IS HOW WE IMPORT INTO
  REALITY SCAN** at the top.
- **2026-10-05 (late):** v3 bundle on Shadow; images + XMP read (f 15.9 mm); cloud imported (LiDAR
  Scan, Mobile LiDAR, Exact, Color, Georef No, from priors) → F6 → THREE components (Laserscan 900
  LSPs / Component 0 900 photos / Component 1 duplicate LSPs); merge-georeferenced F6 → four more
  duplicates. Operator: "we've been here before… sloppy guessing… find the docs." Full read of every
  Master and RS screenshot (09-15 → 10-05), then the RealityScan help set + five Epic staff threads.
  Result: the DOCUMENTED procedure (reference above) — align photos alone, cloud From component,
  Lock pose for continue on the photos, 6 control points on ≥3 photos AND ≥3 LSPs, one F6. Our two
  earlier CP attempts failed for documented reasons (unreadable intensity LSPs; photo-only GCPs).
  20.13.78's import section corrected by errata, kept verbatim. Master 20.13.79 written.

<!-- ============================================================================ -->
<!-- ##  END 20.13.79 LAYER (= 20.13.78 + the RS merge REFERENCE + errata). Additive.     ## -->
<!-- ##  RS merge reference: claude/RS_PHOTO_LIDAR_MERGE_DOCUMENTED_2026-10-05.md 902679c4…  ## -->
<!-- ##  Tools: resolve_pointlio v2 65b3a617… · rs_bundle_v3 4c65c4e9… · v4 6c19c35f… ## -->
<!-- ##  pcd2ply aaa1cdba… · bag_motion da030214… · FORWARD_PLAN c8d7b737…            ## -->
<!-- ##  Deep lineage (ADRs + STAGE 1-7 UE) in 20.13.68. Stone Clause: nothing lost.  ## -->
<!-- ============================================================================ -->
