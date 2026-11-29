# Capture plan — the same room, walked differently (written 2026-11-29)

**Purpose.** One new sample of the room of capture 130955, so the result can be compared with it. It tests whether this week's findings hold on a second capture and gives the pipeline better data. It does not replace the Golden Capture Method or the 9-step SOP: the steps and gates there are unchanged. This page only says how to walk and what to check.

## What changes against 130955, and why

| 130955 (09-23) | this capture | reason (measured this week) |
|---|---|---|
| Rig stayed in a 3 × 2 m patch | **Walk into every room**: main room, the room through the arch, through the doorway | Rooms seen only through openings came out as holes |
| Far surfaces seen at glancing angles (27 % of LiDAR points over 60°) | **Face each surface square-on from 1–2 m** | A surface hit at a glancing angle reads 2.5–8 cm too close |
| Turned at about 35° per second | **Slow turns, stop-and-go** (SOP motion rule: turn about 20°, stop about 2 s) | Blur and timing error both grow with turn rate; photos still needed 1.5° of correction each |
| Auto exposure, raw camera pipeline; 245 of 900 photos usable | **Shutter lock** (the saved profile), compressed camera node | Sharp photos are the ones that get used |
| 209 s | As long as coverage takes; expect 6–8 min | Coverage is the target, not minutes |

## Before powering the L2 (Jetson on, L2 off) — to confirm, one command at a time

1. Disk space on the capture disk.
2. Which script is in the capture slot, by name and md5. It must record `/unilidar/cloud`, `/unilidar/imu` and `/camera/image_raw/compressed`. Raw recording without live Point-LIO is the ratified way (ADR-004 D1); whether `capture_raw.sh` was ever built is not on record.
3. `~/arducam_profile.json` exists and holds a locked, short exposure and locked white balance. Your eye on the camera pad (:8081) sets the exposure for the room's light; I do not prescribe the number.
4. `resolve_pointlio.sh` is v2 (md5 `65b3a617…`): it also records the registered scans.
5. Claude and the browser are closed before the capture starts (8 GB machine).

## Bring-up (unchanged)

Preflight → Rig Check (all green) → power the L2, wait for spin-up → Start Rig → Rig Kiosk. All sensors live at the wire: LiDAR about 12 Hz, IMU about 251 Hz, camera about 27 Hz. The camera log shows `anchored capture clock`, not `pts invalid`.

## The walk

1. **Dead still 15 s** at the start position, rig held in hand, facing into the room.
2. **Tip down slowly, tip up slowly**, as in the Golden method.
3. **Main room, one lap along the walls.** At each wall stand 1–2 m back and face it square-on. Move sideways along it in steps; at each step stop about 2 s. Turn in steps of about 20° with a stop after each.
4. **Floor and ceiling in each part of the room:** tip the rig down at the floor near your feet, then up at the ceiling above you, slowly, with a stop at each.
5. **Go around the furniture**, not just past it: each large piece seen from at least two sides.
6. **Through the arch.** Stand inside that room in at least three places and repeat steps 3 and 4 there in short form.
7. **Through the doorway**, the same.
8. **Return to the start position and heading. Dead still 15 s.** Then one Ctrl-C (or the slot's stop), hands off until the stop sequence finishes.

Walking pace slow and deliberate. Mirrors and windows: nothing to do; the LiDAR cannot measure them and the model will show that.

## After the capture

1. The slot's stop sequence reports success; the bag has all three topics for the full duration; no 0-byte files.
2. **Power the L2 off.**
3. Offline solve on the Jetson, nothing else running: `resolve_pointlio.sh <bag> stock 0.5`.
4. Shadow pulls the capture bag, the solve's pose bag and its `scans.pcd` (the transfer set-up).
5. On Shadow: `rs_bundle_v6.py`, then the usual stages.

## One thing this capture must settle first

**The time offset.** −0.308 s was measured on 130955, which used the old raw-camera pipeline. This capture uses the compressed camera node with its own time stamps, so its offset is not known. The first processing step is therefore the measurement (`align --priors draft`, then `poses`), and the bundle is rebuilt with that value if it differs. The lens, the mounting rotation and the camera offset belong to the rig and should hold, provided the camera and LiDAR have not been remounted or refocused since September.

## What a good result looks like

- Photos: most frames sharp, not 245 of 900.
- LiDAR: far fewer points at glancing angles; every room has its own close-up looks.
- The time offset measures consistently; the photo-to-LiDAR match reaches about 2 px again.
- The eye: the rooms beyond the arch and doorway are rooms, not holes.

Not expected to improve: mirror and glass; texture finer than the camera gives (2.3 MP, about 2.4 mm per pixel at 2 m).
