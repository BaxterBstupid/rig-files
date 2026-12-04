#!/bin/bash
# capture_raw.sh  v1.1  (2026-12-03, Master 20.13.89 XX-1.2 line 2.3; HUD review 12-02 section 5 item 1)
#   v1.1, so that a capture can be taken and ended WITHOUT A KEYBOARD:
#     * the lock now holds this script's process number and the bag's path ($LOCK/pid, $LOCK/bag):
#       another script ends the capture with   kill -TERM "$(cat /tmp/point_lio_capture.lock/pid)"
#       (Ctrl-C in this window still works, exactly as before. Other scripts send TERM, not INT, because a
#       script that was started in the background has INT switched off and bash cannot switch it back on.)
#     * the lock is FREED AS SOON AS THE BAG IS CLOSED, before the report: a second capture can start at once
#     * every "Press Enter" gives up by itself (60 s after a good capture, 120 s after a failure)
#     * the report now also says: storage_identifier present; the camera's rate over ITS OWN span; and whether
#       the photos ARRIVED STEADILY. On fusioncap_125927 the camera node fell a second behind and about 7 photos
#       were lost with no sign anywhere (Master 89 pending note 12-03b); this is the sign.
#     * the solve hint names ~/resolve_pointlio_v2.sh (the current solve script)
#     * the verdict is also written to /tmp/capture_last_result.txt, so the script that ended the capture can show it
#     * a stop signal is obeyed at ANY moment (before recording: nothing is started; in the recorder's first
#       seconds: the signal is repeated until it is heard), and the wait for the bag to close has a limit (120 s).
#       v1 would wait for ever if Ctrl-C came in the recorder's first moments (found here by test, never met on the rig).
#   v1 was PROVEN ON LIVE SENSORS on 2026-12-02 (fusioncap_125927). v1.1 is NOT yet; not blessed.
# capture_raw.sh  v1  (2026-11-29, Master 20.13.85 / ADR-004 D1 and action item 5)
# RAW capture for the offline solve: records the three sensor streams and NOTHING else.
#   /unilidar/cloud   /unilidar/imu   /camera/image_raw/compressed
# NO live Point-LIO (live Point-LIO + raw recording froze the Jetson, 2026-09-26, Master 20.13.70 II-B).
# The geometry of record is the OFFLINE solve of this bag:  resolve_pointlio.sh <bag> stock 0.5
#
# Built from point_lio_capture.sh (md5 4578c8c5..., 2026-09-28). Kept from it, unchanged in construction:
#   single-instance lock (the SAME lock, so the two capture scripts can never run together),
#   SSD mountpoint guard, sensor pre-flight, camera gate, setsid recorder (NO `set -m`),
#   ONE Ctrl-C -> ordered stop, honest loud failure, pause before the window closes.
# Removed: the Point-LIO launch, the 10 s init wait, the PCD copy, /aft_mapped_to_init, /cloud_registered.
# Added:   IMU pre-flight; refuses an existing bag folder; recorder-alive check; 15 s dead-still countdown;
#          after the stop, the bag is CHECKED: finalized, all three streams present, rates printed.
#
# PREREQ: Start Rig is up (LiDAR + camera publishing). This does NOT start the driver.
# Not blessed. Bless only after a capture from it proves out.
# Test knobs (never set on the rig): CAPTURE_STILL_S, CAPTURE_PAUSE_S, CAPTURE_STOP_WAIT_S.

set -u

LOCK="/tmp/point_lio_capture.lock"
RESULT="/tmp/capture_last_result.txt"      # two lines: the verdict, the bag. The CAPTURE button and STOP RIG show it.
result() { printf '%s\n%s\n' "$1" "${BAG:-}" > "$RESULT" 2>/dev/null; }
PAUSE_OK="${CAPTURE_PAUSE_S:-60}"; PAUSE_BAD="${CAPTURE_PAUSE_S:-120}"
pause() {   # wait for Enter, but never for ever: on the rig there is no keyboard
    printf '%s (it closes by itself in %s s)... ' "${2:-Press Enter to close this window}" "$1"   # printed even with no keyboard
    read -r -t "$1" _ || true
    echo ""
}
if ! mkdir "$LOCK" 2>/dev/null; then
    OTHER="$(cat "$LOCK/pid" 2>/dev/null)"
    if [ -n "$OTHER" ] && ! kill -0 "$OTHER" 2>/dev/null; then
        echo "=== A lock was left by a capture that is no longer running (process $OTHER). Clearing it. ==="
        rm -f "$LOCK/pid" "$LOCK/bag" 2>/dev/null; rmdir "$LOCK" 2>/dev/null
        mkdir "$LOCK" 2>/dev/null || { echo "!!! Could not take the lock $LOCK."; pause "$PAUSE_BAD"; exit 1; }
    else
        echo "!!! A capture is ALREADY RUNNING (lock: $LOCK${OTHER:+, process $OTHER}). !!!"
        echo "!!! End it from its own window (Ctrl-C there), or with the CAPTURE button."
        echo "!!! If NO capture is really running (stale lock after a crash):  rm -rf $LOCK"
        pause "$PAUSE_BAD"
        exit 1
    fi
fi
echo "$$" > "$LOCK/pid"
LOCK_HELD=1
free_lock() {   # only ever removes OUR lock
    if [ "$LOCK_HELD" = 1 ] && [ "$(cat "$LOCK/pid" 2>/dev/null)" = "$$" ]; then
        rm -f "$LOCK/pid" "$LOCK/bag" 2>/dev/null; rmdir "$LOCK" 2>/dev/null
    fi
    LOCK_HELD=0
}
trap free_lock EXIT
# Until the recorder is running, a stop signal means "do not start". (Without this, a signal sent to this script
# alone - as another script sends it - is swallowed by bash while a pre-flight check is in progress.)
early_stop() { echo ""; echo "=== Stopped before recording began. Nothing captured. ==="; BAG=""; result "NOTHING CAPTURED: stopped before recording began"; free_lock; exit 130; }
trap early_stop INT TERM

STAMP="$(date +%H%M%S)"
if mountpoint -q /mnt/rigdata; then
    RECORD_BASE="/mnt/rigdata"
else
    echo "!!! WARNING: /mnt/rigdata NOT mounted - recording to Desktop (SD card) instead !!!"
    RECORD_BASE="$HOME/Desktop"
fi
BAG="$RECORD_BASE/fusioncap_${STAMP}"
LIDAR_TOPIC="/unilidar/cloud"
IMU_TOPIC="/unilidar/imu"
CAM_TOPIC="/camera/image_raw/compressed"
TOPICS=("$LIDAR_TOPIC" "$IMU_TOPIC" "$CAM_TOPIC")
STILL_SECONDS="${CAPTURE_STILL_S:-15}"
STOP_WAIT="${CAPTURE_STOP_WAIT_S:-120}"

fail() {   # loud, nothing captured
    echo "!!! $1"
    [ -n "${2:-}" ] && echo "!!! $2"
    BAG=""; result "NOTHING CAPTURED: $1"
    free_lock
    pause "$PAUSE_BAD"
    exit 1
}

if [ -e "$BAG" ]; then
    fail "$BAG already exists. Refusing to reuse a capture name (nothing captured)." "Wait one second and run again."
fi

set +u  # ROS2 setup files reference unbound vars
# shellcheck source=/dev/null
source ~/ros2_ws/install/setup.bash
set -u

cam_hz() {
    timeout "${1:-6}" ros2 topic hz "$CAM_TOPIC" 2>/dev/null \
        | grep -oE 'average rate: [0-9.]+' | head -1 | grep -oE '[0-9.]+'
}
seen_once() {   # topic publishes within 3 patient tries (NO daemon stop/start: it deafens the kiosk server)
    local t="$1" n
    for n in 1 2 3; do
        if timeout 8 ros2 topic echo --once "$t" >/dev/null 2>&1; then return 0; fi
        echo "    attempt $n: $t not seen yet (DDS discovery can be slow) - waiting, retrying..."
        sleep 2
    done
    return 1
}

echo "=== Pre-flight 1/3: $LIDAR_TOPIC publishing? (Start Rig must be up) ==="
seen_once "$LIDAR_TOPIC" || fail "$LIDAR_TOPIC is NOT publishing after 3 tries. Is Start Rig up? Is the L2 powered?" "Aborting (nothing captured)."
echo "    LiDAR OK."
echo "=== Pre-flight 2/3: $IMU_TOPIC publishing? ==="
seen_once "$IMU_TOPIC" || fail "$IMU_TOPIC is NOT publishing after 3 tries." "Aborting (nothing captured)."
echo "    IMU OK."
echo "=== Pre-flight 3/3: $CAM_TOPIC publishing? (Arducam) ==="
CAM_RATE="$(cam_hz 6)"
[ -n "$CAM_RATE" ] || fail "CAMERA GATE FAILED: no frames on $CAM_TOPIC (Arducam Mode-2 stall)." "Aborting (nothing captured). FIX: cam_preflight_gate.sh / check /dev/arducam, then run again."
echo "    camera OK: ${CAM_RATE} Hz."

echo "=== Clean slate: nothing else may run during a raw capture ==="
pkill -f "pointlio_mapping" 2>/dev/null && echo "    killed a lingering pointlio_mapping" || true
pkill -x "rviz2" 2>/dev/null && echo "    killed a lingering rviz2" || true
sleep 1

count_of() {   # message count of one topic from `ros2 bag info` text ($1), topic $2; empty if not found
    printf '%s\n' "$1" | grep -F "Topic: $2 |" | grep -oE 'Count: [0-9]+' | grep -oE '[0-9]+' | head -1
}
rate_line() {  # name, count, duration, expected text, minimum Hz
    awk -v n="$1" -v c="$2" -v d="$3" -v e="$4" -v m="$5" 'BEGIN{
        if (d+0 <= 0) { printf "   %-7s %7d msgs\n", n, c; exit }
        hz = c/d; flag = (hz < m) ? "   <-- LOW (expected " e ")" : "   (expected " e ")";
        printf "   %-7s %7d msgs  %6.1f Hz%s\n", n, c, hz, flag }'
}

camera_report() {   # the camera's own span and rate, and whether its photos ARRIVED steadily (reads times only)
    python3 - "$BAG" "$CAM_TOPIC" <<'PYEOF' 2>/dev/null
import sys, glob, os, sqlite3
bag, topic = sys.argv[1], sys.argv[2]
t = []
for db in sorted(glob.glob(os.path.join(bag, "*.db3"))):
    c = sqlite3.connect("file:%s?mode=ro" % db, uri=True)
    ids = dict(c.execute("SELECT name,id FROM topics"))
    if topic in ids:
        t += [r[0] * 1e-9 for r in c.execute("SELECT timestamp FROM messages WHERE topic_id=? ORDER BY timestamp", (ids[topic],))]
    c.close()
if len(t) < 60:
    print("CAMSPAN none"); sys.exit(0)
span = t[-1] - t[0]; rate = (len(t) - 1) / span
print("CAMSPAN %d %.1f %.2f" % (len(t), span, rate))
# photos arriving in each whole second; steady = within 3 of the usual number
n = int(span); per = [0] * n
for x in t:
    k = int(x - t[0])
    if k < n: per[k] += 1
per = per[1:-1] if n > 4 else per                      # the first and last second are part seconds
if per:
    usual = sorted(per)[len(per) // 2]
    off = [i + 1 for i, v in enumerate(per) if abs(v - usual) > 3]
    if off:
        print("CAMSTEADY no %d %d %d %d %d %d" % (usual, min(per), max(per), off[0], off[-1] + 1, len(off)))
    else:
        print("CAMSTEADY yes %d %d %d" % (usual, min(per), max(per)))
PYEOF
}

cleanup() {
    trap '' INT TERM   # ignore further signals during shutdown
    echo ""
    BAG_PID="${BAG_PID:-$!}"
    if [ -z "$BAG_PID" ]; then early_stop; fi          # the signal came before the recorder was even launched
    if [ -z "${BAG_PGID:-}" ] || [ "$BAG_PGID" != "$BAG_PID" ]; then   # ... or before it had its own group: look again
        sleep 0.3; BAG_PGID="$(ps -o pgid= -p "$BAG_PID" 2>/dev/null | tr -d ' ')"
    fi
    [ "${BAG_PGID:-}" = "$BAG_PID" ] && TARGET="-${BAG_PGID}" || TARGET="$BAG_PID"   # never signal a group that is not the recorder's own
    echo "=== STOP 1/4: stopping the bag (flush to disk) ==="
    kill -INT -- "$TARGET" 2>/dev/null
    # Wait for the recorder to close the bag - but not for ever. A recorder that is still starting up can miss the
    # signal, so while the bag is under 8 s old the signal is repeated; after that it is sent ONCE only (a second
    # Ctrl-C can spoil a bag that is being closed). If it has not stopped after STOP_WAIT s it is ended.
    W=0
    while kill -0 "$BAG_PID" 2>/dev/null; do
        sleep 0.5; W=$((W + 1))
        if [ $(( $(date +%s) - T_START )) -lt 8 ] && [ $((W % 4)) -eq 0 ]; then kill -INT -- "$TARGET" 2>/dev/null; fi
        if [ $((W % 20)) -eq 0 ]; then echo "    still closing the bag... ($((W / 2)) s)"; fi
        if [ "$W" -ge $((STOP_WAIT * 2)) ]; then
            echo "!!! The recorder has NOT stopped after ${STOP_WAIT} s. Ending it. The bag may need a reindex."
            kill -TERM -- "$TARGET" 2>/dev/null; sleep 2; kill -KILL -- "$TARGET" 2>/dev/null
            break
        fi
    done
    wait "$BAG_PID" 2>/dev/null
    sleep 1
    echo "    recorded for about $(( $(date +%s) - T_START )) s"
    free_lock      # the bag is closed: another capture may start now, while this window still shows its report

    echo "=== STOP 2/4: is the bag finalized? ==="
    if [ ! -f "$BAG/metadata.yaml" ]; then
        echo "=== STOP 4/4: !!! BAG NOT FINALIZED (no metadata.yaml) !!! ==="
        echo "   The data file may still be good. Recover with:  ros2 bag reindex $BAG"
        echo "   Recorder log: /tmp/bag_capture.log"
        echo "   BAG  [FAIL - reindex, then check]  $BAG"
        result "FAILED: BAG NOT FINALIZED (ros2 bag reindex may recover it)"
        pause "$PAUSE_BAD"
        exit 1
    fi
    echo "    metadata.yaml present."

    echo "=== STOP 3/4: are all three streams in the bag? ==="
    INFO="$(ros2 bag info "$BAG" 2>/dev/null)"
    DUR="$(printf '%s\n' "$INFO" | grep -oE 'Duration:[[:space:]]*[0-9.]+' | grep -oE '[0-9.]+' | head -1)"
    N_L="$(count_of "$INFO" "$LIDAR_TOPIC")"; N_I="$(count_of "$INFO" "$IMU_TOPIC")"; N_C="$(count_of "$INFO" "$CAM_TOPIC")"
    SIZE="$(du -sh "$BAG" 2>/dev/null | awk '{print $1}')"
    if [ -z "$N_L" ] || [ -z "$N_I" ] || [ -z "$N_C" ]; then
        echo "=== STOP 4/4: !!! BAG WRITTEN BUT NOT VERIFIED !!! ==="
        echo "   Could not read the message counts. Check by hand:  ros2 bag info $BAG"
        echo "   BAG  [written, NOT verified]  $BAG  ($SIZE)"
        result "FAILED: BAG WRITTEN BUT NOT VERIFIED (counts could not be read)"
        pause "$PAUSE_BAD"
        exit 1
    fi
    echo "   duration ${DUR:-?} s"
    rate_line LiDAR  "$N_L" "${DUR:-0}" "about 12 Hz"  10
    rate_line IMU    "$N_I" "${DUR:-0}" "about 251 Hz" 230
    rate_line camera "$N_C" "${DUR:-0}" "about 31 Hz"  15
    if [ "$N_L" -eq 0 ] || [ "$N_I" -eq 0 ] || [ "$N_C" -eq 0 ]; then
        echo "=== STOP 4/4: !!! FAILED - a stream is EMPTY !!! ==="
        echo "   BAG  [FAIL - do not use]  $BAG  ($SIZE)"
        result "FAILED: a stream is EMPTY (LiDAR $N_L, IMU $N_I, camera $N_C)"
        pause "$PAUSE_BAD"
        exit 1
    fi
    WARN=0; WHY=""
    if grep -qE "storage_identifier:[[:space:]]*['\"]?[A-Za-z0-9_]+" "$BAG/metadata.yaml" 2>/dev/null; then
        echo "   storage_identifier: present"
    else
        WARN=1; WHY="storage_identifier empty"
        echo "   !!! storage_identifier is EMPTY in metadata.yaml: the offline tools cannot open the bag as it is (Master 71 III-C)."
        echo "       FIX (one line):  sed -i 's/storage_identifier:.*/storage_identifier: sqlite3/' $BAG/metadata.yaml"
    fi
    CAMREP="$(camera_report)"
    CS="$(printf '%s\n' "$CAMREP" | grep '^CAMSPAN ' | head -1)"; CT="$(printf '%s\n' "$CAMREP" | grep '^CAMSTEADY ' | head -1)"
    if [ -n "$CS" ] && [ "$CS" != "CAMSPAN none" ]; then
        set -- $CS; echo "   camera over its own span: $2 photos in $3 s = $4 a second"
    else
        echo "   (the camera's own span could not be read from the bag; the line above divides by the whole recording)"
    fi
    if [ -n "$CT" ]; then
        set -- $CT
        if [ "$2" = "yes" ]; then
            echo "   photos arrived steadily: $3 a second throughout (least $4, most $5)"
        else
            WARN=1; WHY="${WHY:+$WHY; }photos did not arrive steadily (+$6 s to +$7 s)"
            echo "   !!! PHOTOS DID NOT ARRIVE STEADILY: usually $3 a second, but from $4 to $5 a second between +$6 s and +$7 s ($8 seconds off)."
            echo "       The camera node fell behind there: a few photos may have been lost at that point. The other photos are good."
            echo "       Nothing to do now: clap.py on the station finds any break and times both sides (Master 89 pending note 12-03b)."
        fi
    fi
    if [ "$WARN" = 1 ]; then
        echo "=== STOP 4/4: SUCCESS, WITH A WARNING (see !!! above) ==="
        result "SUCCESS, WITH A WARNING: $WHY   ($N_C photos, ${DUR:-?} s, $SIZE)"
    else
        echo "=== STOP 4/4: SUCCESS ==="
        result "SUCCESS   ($N_C photos, ${DUR:-?} s, $SIZE)"
    fi
    echo "   BAG  [ok]  $BAG  ($SIZE)"
    echo "   Next (L2 OFF, nothing else running):  ~/resolve_pointlio_v2.sh $BAG stock 0.5"
    pause "$PAUSE_OK" "Done. Press Enter to close this window"
    exit 0
}
echo "=== Recording 3 raw topics -> $BAG ==="
T_START="$(date +%s)"
trap cleanup INT TERM      # from here on a stop signal closes the bag properly, whenever it comes
# setsid -> own process group so one SIGINT to the group finalizes the bag (NO `set -m`)
setsid ros2 bag record -o "$BAG" "${TOPICS[@]}" >/tmp/bag_capture.log 2>&1 &
BAG_PID=$!
BAG_PGID="$(ps -o pgid= -p "$BAG_PID" | tr -d ' ')"
echo "$BAG" > "$LOCK/bag"


# the recorder must be alive and writing before anyone moves
sleep 4
if ! kill -0 "$BAG_PID" 2>/dev/null || [ ! -d "$BAG" ]; then
    trap - INT TERM
    echo "!!! The recorder did not start. Last lines of /tmp/bag_capture.log:"
    tail -n 8 /tmp/bag_capture.log 2>/dev/null
    fail "Nothing captured."
fi

echo "=== RECORDING. HOLD THE RIG DEAD STILL for ${STILL_SECONDS} s. ==="
for (( s=STILL_SECONDS; s>0; s-- )); do
    printf '    still... %2d\n' "$s"
    sleep 1
done
echo "=== MOVE NOW. To end: the CAPTURE button again, or Ctrl-C ONCE here (after the closing 15 s still). ==="

wait "$BAG_PID"
# if the recorder ends on its own (error), still run the checks
cleanup
