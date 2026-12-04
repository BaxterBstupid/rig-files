#!/bin/bash
# rig_start.sh  SLOT v2: START RIG now brings up the COMPRESSED pipeline  (2026-12-03, Master 20.13.89 XX-1.2
# line 2.3; HUD review 12-02 section 5 item 4)
# ============================================================================
# The kiosk's START RIG button runs this file (rig_kiosk_server.py line 33; the server takes no setting).
# Until today this slot held the RAW gscam start-up plus the overlay and colorized fusion nodes: the pipeline
# ADR-002 retired (40 GiB in 3.6 minutes) and the two nodes that ended the camera at 14 s on 09-05 and 09-06.
# That original (2dfe25a3) is kept beside this file as ~/rig_start_raw_gscam_ORIGINAL.sh and in the repo.
# Now:  hands over to ~/rig_start_compressed.sh (86e500f5, blessed, with its LiDAR and camera gates).
#       REFUSES while a capture is running: both start-ups begin by stopping the LiDAR driver, which would
#       cut a hole in the bag.
# NOT YET PROVEN ON THE RIG.
# ============================================================================
LOCK=/tmp/point_lio_capture.lock
NEXT="$HOME/rig_start_compressed.sh"

CPID="$(cat "$LOCK/pid" 2>/dev/null)"
if { [ -n "$CPID" ] && kill -0 "$CPID" 2>/dev/null; } || pgrep -f "ros2 bag record" >/dev/null 2>&1; then
    echo "############################################"
    echo "# START RIG REFUSED: A CAPTURE IS RUNNING."
    echo "#   $(cat "$LOCK/bag" 2>/dev/null)"
    echo "# Starting the rig now would stop the LiDAR in the middle of the recording."
    echo "# End the capture first (CAPTURE button), then tap START RIG."
    echo "############################################"
    sleep 10
    exit 1
fi
if [ ! -f "$NEXT" ]; then
    echo "!!! $NEXT is not there. Nothing started."
    sleep 20
    exit 1
fi
exec bash "$NEXT"
