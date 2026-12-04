#!/bin/bash
# point_lio_capture.sh  SLOT v2: the CAPTURE button is now a SWITCH  (2026-12-03, Master 20.13.89 XX-1.2 line 2.3;
# HUD review 12-02 section 5 item 3)
# ============================================================================
# The kiosk's CAPTURE button runs this file (rig_kiosk_server.py line 35; the server takes no setting).
#   no capture running  -> start a RAW capture: ~/capture_raw.sh (ADR-004 D1: record raw, solve afterwards)
#   a capture running   -> END it properly (its bag is closed, its report is shown)
#   a second tap within 20 s of the first is IGNORED (a double tap must not end a capture that has just begun)
# The live-solve original of this slot (4578c8c5) stays in the vault ~/rig_originals and in the repo.
# NOT YET PROVEN ON THE RIG. Advisory in Rig Check (amber until blessed).
# Test knob (never set on the rig): CAPTURE_TAP_GUARD_S.
# ============================================================================
LOCK=/tmp/point_lio_capture.lock
RESULT=/tmp/capture_last_result.txt
CAP="$HOME/capture_raw.sh"
GUARD="${CAPTURE_TAP_GUARD_S:-20}"

CPID="$(cat "$LOCK/pid" 2>/dev/null)"
if [ -n "$CPID" ] && kill -0 "$CPID" 2>/dev/null && tr '\0' ' ' < "/proc/$CPID/cmdline" 2>/dev/null | grep -q "capture_raw"; then
    AGE=$(( $(date +%s) - $(stat -c %Y "$LOCK/pid" 2>/dev/null || date +%s) ))
    if [ "$AGE" -lt "$GUARD" ]; then
        echo "=== A capture began $AGE s ago. This tap is IGNORED (taps within $GUARD s of the start do nothing). ==="
        echo "    The capture goes on. Tap CAPTURE again later to end it."
        sleep 4
        exit 0
    fi
    T_ASK="$(date +%s)"
    echo "=== ENDING THE CAPTURE (it has run $AGE s):  $(cat "$LOCK/bag" 2>/dev/null) ==="
    kill -TERM "$CPID" 2>/dev/null
    W=0
    while [ -d "$LOCK" ] && [ "$W" -lt 150 ]; do
        sleep 1; W=$((W + 1))
        [ $((W % 10)) -eq 0 ] && echo "    waiting for the bag to close... ($W s)"
    done
    if [ -d "$LOCK" ]; then
        echo "!!! The capture has NOT ended after 150 s. Read its own window."
        sleep 30
        exit 1
    fi
    echo "    bag closed after $W s. Waiting for the capture's own report..."
    W=0
    while [ "$W" -lt 40 ]; do
        if [ -f "$RESULT" ] && [ "$(stat -c %Y "$RESULT" 2>/dev/null || echo 0)" -ge "$T_ASK" ]; then break; fi
        sleep 1; W=$((W + 1))
    done
    if [ -f "$RESULT" ] && [ "$(stat -c %Y "$RESULT" 2>/dev/null || echo 0)" -ge "$T_ASK" ]; then
        echo ""
        echo "    THE CAPTURE REPORTED:  $(sed -n 1p "$RESULT")"
        echo "                           $(sed -n 2p "$RESULT")"
        echo "    (the whole report is in the capture's own window)"
        if sed -n 1p "$RESULT" | grep -q "^SUCCESS" && ! sed -n 1p "$RESULT" | grep -q "WARNING"; then sleep 8; else sleep 30; fi
    else
        echo "!!! The capture gave no report within 40 s. Read its own window."
        sleep 30
    fi
    exit 0
fi

if [ ! -f "$CAP" ]; then
    echo "!!! $CAP is not there. Nothing started."
    sleep 20
    exit 1
fi
exec bash "$CAP"
