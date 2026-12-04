#!/bin/bash
# rig_stop.sh  v2  (2026-12-03, Master 20.13.89 XX-1.2 line 2.3; HUD review 12-02 section 5 item 2)
# ============================================================================
# STOP RIG. What v1 (a275bb48) did, it still does: stop the LiDAR driver and the old nodes, restart the
# ROS 2 daemon. What v1 did NOT do, read from the Jetson's own copy on 12-03:
#   * it did not end a capture: the recorder was left running with its bag open;
#   * it did not stop the compressed camera node (rig_camera_compressed.py) or overlay_check_node.py;
#   * its "confirmed clean" did not look for any of those, so it said clean with them still running.
# v2, in this order:
#   1. if a capture is running, END IT PROPERLY (the same signal the CAPTURE button sends) and wait until
#      its bag is closed; then say what the capture reported. A recorder with no capture script around it
#      gets ONE Ctrl-C and is waited for.
#   2. stop the LiDAR driver, BOTH camera nodes, and the old nodes (v1's list, plus the three it missed).
#   3. restart the ROS 2 daemon (as v1).
#   4. LOOK for anything left and say so truthfully.
#   5. close the kiosk's own browser so the desktop comes back (it is the only way out without a keyboard).
# Nothing waits for a key. No wait is without a limit.
# NOT YET PROVEN ON THE RIG. Advisory in Rig Check (amber until blessed). Bless only after it has proven out.
# Test knobs (never set on the rig): RIGSTOP_CAP_WAIT_S, RIGSTOP_REC_WAIT_S, RIGSTOP_CLOSE_S.
# ============================================================================
source /opt/ros/humble/setup.bash 2>/dev/null

LOCKDIR=/tmp/rig_stop.lock
CAPLOCK=/tmp/point_lio_capture.lock
RESULT=/tmp/capture_last_result.txt
CAP_WAIT="${RIGSTOP_CAP_WAIT_S:-150}"     # capture_raw.sh itself gives a recorder 120 s to close its bag
REC_WAIT="${RIGSTOP_REC_WAIT_S:-30}"
CLOSE_S="${RIGSTOP_CLOSE_S:-8}"

if ! mkdir "$LOCKDIR" 2>/dev/null; then
    AGE=$(( $(date +%s) - $(stat -c %Y "$LOCKDIR" 2>/dev/null || date +%s) ))
    if [ "$AGE" -gt 300 ]; then            # a stop never takes this long: the lock is left over from a stop that died
        echo "(clearing a stop lock left over from $AGE s ago)"
        rmdir "$LOCKDIR" 2>/dev/null; mkdir "$LOCKDIR" 2>/dev/null || { echo "Could not take $LOCKDIR."; sleep 3; exit 1; }
    else
        echo "Stop already in progress. Please wait."
        sleep 3
        exit 1
    fi
fi
trap 'rmdir "$LOCKDIR" 2>/dev/null' EXIT

cmdline_of() { tr '\0' ' ' < "/proc/$1/cmdline" 2>/dev/null; }
PROBLEM=0

echo "=== 1/5: is a capture running? ==="
CPID="$(cat "$CAPLOCK/pid" 2>/dev/null)"
if [ -n "$CPID" ] && kill -0 "$CPID" 2>/dev/null && cmdline_of "$CPID" | grep -q "capture_raw"; then
    T_ASK="$(date +%s)"
    echo "    YES: $(cat "$CAPLOCK/bag" 2>/dev/null || echo 'it has not begun recording yet')"
    echo "    Ending it properly first (its bag must be closed before the sensors stop)."
    kill -TERM "$CPID" 2>/dev/null
    W=0
    while [ -d "$CAPLOCK" ] && [ "$W" -lt "$CAP_WAIT" ]; do
        sleep 1; W=$((W + 1))
        [ $((W % 10)) -eq 0 ] && echo "    waiting for the bag to close... ($W s)"
    done
    if [ -d "$CAPLOCK" ]; then
        PROBLEM=1
        echo "!!! The capture has NOT ended after $CAP_WAIT s. Going on to stop the rig; its bag may need a reindex."
    else
        echo "    bag closed after $W s. Waiting for the capture's own report..."
        W=0
        while [ "$W" -lt 40 ]; do
            if [ -f "$RESULT" ] && [ "$(stat -c %Y "$RESULT" 2>/dev/null || echo 0)" -ge "$T_ASK" ]; then break; fi
            sleep 1; W=$((W + 1))
        done
        if [ -f "$RESULT" ] && [ "$(stat -c %Y "$RESULT" 2>/dev/null || echo 0)" -ge "$T_ASK" ]; then
            echo "    THE CAPTURE REPORTED:  $(sed -n 1p "$RESULT")"
            echo "                           $(sed -n 2p "$RESULT")"
            # a bad capture is a problem to show; a capture stopped before it began recording is not
            sed -n 1p "$RESULT" | grep -qE "^(SUCCESS|NOTHING CAPTURED: stopped)" || PROBLEM=1
        else
            PROBLEM=1
            echo "!!! The capture gave no report within 40 s. Read its own window."
        fi
    fi
elif [ -d "$CAPLOCK" ]; then
    echo "    A capture lock is present but no capture script answers to it (an older capture_raw.sh, or a dead one)."
else
    echo "    no."
fi
# a recorder with no capture script around it (older script, or its script died): ONE Ctrl-C, then wait
STRAY="$(pgrep -f "ros2 bag record" 2>/dev/null | tr '\n' ' ')"
if [ -n "${STRAY// /}" ]; then
    echo "    A recorder is still running (process $STRAY). Sending it ONE Ctrl-C and waiting up to $REC_WAIT s..."
    for P in $STRAY; do kill -INT "$P" 2>/dev/null; done
    W=0
    while pgrep -f "ros2 bag record" >/dev/null 2>&1 && [ "$W" -lt "$REC_WAIT" ]; do sleep 1; W=$((W + 1)); done
    pgrep -f "ros2 bag record" >/dev/null 2>&1 || echo "    recorder closed after $W s."
fi

echo "=== 2/5: stopping the LiDAR driver, the camera and the old nodes ==="
PATTERNS=(
    "pointlio_mapping"
    "rviz2"
    "unitree_lidar_ros2"
    "rig_camera_compressed"
    "gscam_node"
    "gscam"
    "static_transform_publisher"
    "topic_tools"
    "rtabmap_image_resize_node.py"
    "rgb_sync"
    "icp_odometry"
    "rtabmap_viz"
    "rtabmap "
    "foxglove_bridge"
    "lidar_camera_fusion_node.py"
    "colorized_fusion_node.py"
    "overlay_check_node.py"
)
for pattern in "${PATTERNS[@]}"; do
    pkill -9 -f "$pattern" 2>/dev/null
done

echo "=== 3/5: restarting the ROS 2 daemon ==="
ros2 daemon stop
ros2 daemon start
sleep 2

echo "=== 4/5: is anything left? ==="
REMAINING=""
for pattern in "${PATTERNS[@]}" "ros2 bag record"; do
    R="$(pgrep -af -- "$pattern" 2>/dev/null)"
    [ -n "$R" ] && REMAINING="${REMAINING}${R}"$'\n'
done
REMAINING="$(printf '%s' "$REMAINING" | sort -u | sed '/^$/d')"
echo ""
echo "############################################"
if [ -z "$REMAINING" ] && [ "$PROBLEM" = 0 ]; then
    echo "# STOPPED. Looked for the LiDAR driver, both camera nodes, the old nodes and any recorder: none is running."
elif [ -z "$REMAINING" ]; then
    echo "# STOPPED, nothing is left running - BUT read the !!! lines above about the capture."
else
    PROBLEM=1
    echo "# WARNING: NOT CLEAN. These are STILL RUNNING:"
    printf '%s\n' "$REMAINING" | sed 's/^/#   /'
    printf '%s\n' "$REMAINING" | grep -q "ros2 bag record" && echo "#   (a recorder is never killed by force here: that would spoil its bag)"
fi
echo "############################################"
echo ""

echo "=== 5/5: closing the kiosk, so the desktop comes back ==="
KPID="$(cat "$HOME/.kiosk_firefox.pid" 2>/dev/null)"
if [ -n "$KPID" ] && kill -0 "$KPID" 2>/dev/null && { cmdline_of "$KPID" | grep -q "rigkiosk_profile" || grep -qi "firefox" "/proc/$KPID/comm" 2>/dev/null; }; then
    kill -TERM "$KPID" 2>/dev/null && echo "    kiosk browser closed (process $KPID)."
elif pgrep -f "rigkiosk_profile" >/dev/null 2>&1; then
    pkill -TERM -f "rigkiosk_profile" 2>/dev/null && echo "    kiosk browser closed (found by its profile)."
else
    echo "    the kiosk browser is not open."
fi

[ "$PROBLEM" = 1 ] && CLOSE_S=$((CLOSE_S * 5))
echo ""
echo "This window will close in $CLOSE_S seconds..."
sleep "$CLOSE_S"
[ "$PROBLEM" = 1 ] && exit 1
exit 0
