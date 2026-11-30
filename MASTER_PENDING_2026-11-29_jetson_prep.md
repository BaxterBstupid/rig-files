# MASTER PENDING — Jetson preparation for the next sample (2026-11-29, evening)

Additive note on Master 20.13.85. Fold into Master 20.13.86. Operator on the Jetson (chat in the Jetson's browser), L2 OFF throughout, camera not connected. One command per turn. Shadow was unreachable this session ("having trouble connecting to Shadow"), so the transfer set-up is half done.

## 1. What was checked (all read-only unless listed in section 2)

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
| 11 | `~/rig_check.sh` | First run RED: six kiosk display files missing from `~/Desktop` (swept). GREEN: `rig_start_compressed.sh`, `cam_preflight_gate.sh`, `rig_camera_compressed.py` (CRITICAL), `point_lio_capture.sh`, `rig_start_lean.sh`, `rig_stop.sh`, `restore_kiosk.sh`. After the fix in section 2: **ALL GREEN** |

## 2. What was changed on the Jetson (three changes, each reversible)

1. **`~/capture_raw.sh` v1 installed** (md5 `515ea5703325bcdd1f361b87afb94f64`, 7938 B), by a gzip+base64 line that checks its own md5 (PASS). New file; nothing overwritten. Not in the vault; not wired to the kiosk.
2. **Camera pad repaired.** `~/Desktop/Sept 30th/camctl_server.py` copied to `~/camctl_server.py` (md5 `76ba64d1…`, the location Master 73 V-C names). `~/camctl_launch.sh` line 26 now runs `$HOME/camctl_server.py`; the launcher as it was is kept at `~/camctl_launch.sh.bak_20261129`. NOT yet launched: needs the camera connected.
3. **Six kiosk files restored to `~/Desktop` from the vault** with `cp -n` (`map_accumulator.py rig_kiosk_server.py cloud.html launch.html rig_kiosk.html three.min.js`), exactly the FIX lines Rig Check printed.

## 3. `capture_raw.sh` v1

Built from the `point_lio_capture.sh` the operator pasted. Records `/unilidar/cloud /unilidar/imu /camera/image_raw/compressed` and nothing else (ADR-004 D1).

- Kept unchanged in construction: the single-instance lock (the same lock path, so the two capture scripts cannot run together), the SSD mountpoint guard, the LiDAR pre-flight with patient retries, the camera rate gate, `setsid ros2 bag record` with no `set -m`, one Ctrl-C, the pause before the window closes.
- Removed: the Point-LIO launch, the 10 s init wait, the PCD copy, `/aft_mapped_to_init`, `/cloud_registered`.
- Added: IMU pre-flight; refusal of an existing bag folder; a check that the recorder is alive after 4 s; a 15 s dead-still countdown then "MOVE NOW"; after the stop: `metadata.yaml` present, the three message counts read from `ros2 bag info`, rates printed against 12 / 251 / 27 Hz with a LOW flag, FAIL on an empty stream, "NOT verified" if the counts cannot be read.

**Proven:** sandbox suite 14 of 14 against a stand-in `ros2` (normal run; Ctrl-C during pre-flight, recorder start, countdown and capture; LiDAR, IMU, camera missing; recorder not starting; bag not finalized; empty stream; low rate; unreadable info; second instance; existing name). On the Jetson with the L2 off: refuses at pre-flight 1/3, "nothing captured", lock released.
**Not proven:** anything against live sensors — the real `ros2 bag record` stop, the real `ros2 bag info` text (the count check prints "NOT verified" and keeps the bag if the format differs), a full-length walk.
**Known flaw in v1:** the closing hint says `resolve_pointlio.sh`; on this Jetson that name in `~` is the old script. The line to run is `~/resolve_pointlio_v2.sh <bag> stock 0.5`. Correct the hint in v1.1.

Test files: `jetson/test/fake_ros2`, `jetson/test/run_tests.py` (sandbox). A stand-in recorder written in bash cannot be used: a background job in a non-interactive shell starts with SIGINT ignored and bash cannot trap it; the real recorder installs its own handler.

## 4. Incident

The operator pasted the script's text into the terminal instead of saving the file. The interactive shell ran it line by line: it took the lock, sourced ROS, and stopped at pre-flight 1/3 (L2 off). Nothing captured, nothing killed. `!!!` in the messages was rewritten by history expansion. Pressing Enter exited that shell and released the lock (checked: no lock, no recorder). Cause on my side: I asked for a browser download on a machine where the Master already records that downloads and pastes fail (20.13.17 "FILE-TRANSFER LESSON"). The gzip+base64 self-checking line is the method for the Jetson.

## 5. Decisions and corrections

- **This capture starts from a terminal** (`~/capture_raw.sh`), not the kiosk button. It is what the button does. Bless and wire to the kiosk slot only after it proves a good capture (vault rule).
- No browser on the Jetson during the capture (ADR-004 D1). The chat is in that browser, so the operator works from the capture plan or a phone during the capture.
- Correction to my own statement in chat: I said the missing profile meant the save "didn't happen or didn't stick". Master 74 says a profile is per-location and saved on the day. The actual defect was the pad not being able to start.
- Correction to the capture plan (11-29), item 2: the script in the slot does record the three streams, but with live Point-LIO; the raw script now exists as `capture_raw.sh`. Item 4: v2 is `~/resolve_pointlio_v2.sh`, not `~/resolve_pointlio.sh`.

## 6. Open, in order

1. Camera connected, L2 off: launch the pad (desktop button or `~/camctl_launch.sh`), confirm it opens with a live preview. On capture day: dial by eye, "Lock for capture", "Save profile"; confirm `~/arducam_profile.json` exists.
2. How `rig_start_compressed.sh` is launched (button or terminal) and what it starts; read the project copy against the blessed one.
3. Shadow: back online; `tailscale status` shows a direct connection; pull one small file with `scp`; checksum. Extract zip 11-29b; check `rosbags` is installed in `rigstation`.
4. `capture_raw.sh` v1.1: the solve hint.
5. The capture (CAPTURE_PLAN_same_room_2026-11-29.md) → `~/resolve_pointlio_v2.sh <bag> stock 0.5` → transfer → measure the time offset first.
