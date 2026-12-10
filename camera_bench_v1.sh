#!/bin/bash
# camera_bench_v1.sh · 2026-12-09 · the Master Clock, part B, sheet 1: the bench test of the camera's 30 and 60 modes.
# Runs ON THE JETSON. Eight runs of SECS seconds: modes 30 and 60, shutter automatic (the control), 1/48, 1/60, 1/100.
# For every photo it prints what the driver says: number (seq), size (bytesused), time stamp (ts), and photos lost.
# The photos are NOT kept, except 45 at the end at 1920 x 1200 for the colour sheet.
# It writes to the camera: frame rate, the exposure switch, the shutter time. It puts the exposure back as found and
# the frame rate back to 30. It NEVER writes white balance (those two dials are only read, before and after).
# It installs nothing and changes no program. It refuses if any rig program is running (the camera must be free).
DEV="${ARDUCAM_DEV:-/dev/arducam}"
OUT=/tmp/camera_bench_photos.mjpg
SECS=6
FMT="--set-fmt-video=width=1920,height=1200,pixelformat=MJPG"
refuse(){ echo "REFUSED: $*"; echo "VERDICT: REFUSED. Nothing was run and nothing was written to the camera."; exit 1; }
echo "=== camera bench test v1: modes 30 and 60, four shutters, $SECS s each ==="
date; date +%s.%N
if ps -eo args | grep -q -e 'rig_camera_compresse[d]' -e 'rig_face_serve[r]' -e 'camctl_serve[r]' -e 'ros2 bag recor[d]'; then
  refuse "the Rig Face, the Camera Pad, the camera program or a recording is running. STOP RIG, close the face and the pad, then run the line again."
fi
[ -e "$DEV" ] || refuse "there is no camera at $DEV."
echo "---DEVICE"; ls -la "$DEV"
echo "---DIALS BEFORE"
v4l2-ctl -d "$DEV" --get-ctrl=white_balance_automatic,white_balance_temperature,auto_exposure,exposure_time_absolute,gain,gamma 2>&1
AE0=$(v4l2-ctl -d "$DEV" --get-ctrl=auto_exposure 2>/dev/null | grep -o '[0-9]\+' | head -1)
EX0=$(v4l2-ctl -d "$DEV" --get-ctrl=exposure_time_absolute 2>/dev/null | grep -o '[0-9]\+' | head -1)
[ -n "$AE0" ] && [ -n "$EX0" ] || refuse "the camera does not answer for its exposure dials."
echo "exposure as found: auto_exposure=$AE0 exposure_time_absolute=$EX0"
rm -f "$OUT"

run(){   # mode  label  exposure(auto or a number in 0.1 ms)
  local mode=$1 label=$2 exp=$3 n=$(( $1 * SECS ))
  echo; echo "===RUN mode=$mode shutter=$label exposure=$exp photos_asked=$n"
  if [ "$exp" = auto ]; then
    v4l2-ctl -d "$DEV" --set-ctrl=auto_exposure=3 2>&1
  else
    v4l2-ctl -d "$DEV" --set-ctrl=auto_exposure=1 2>&1; v4l2-ctl -d "$DEV" --set-ctrl=exposure_time_absolute=$exp 2>&1
  fi
  v4l2-ctl -d "$DEV" $FMT --set-parm=$mode >/dev/null 2>&1
  echo "---AS SET"
  v4l2-ctl -d "$DEV" --get-fmt-video --get-parm 2>&1 | grep -e 'Width/Height' -e 'Pixel Format' -e 'Frames per second'
  v4l2-ctl -d "$DEV" --get-ctrl=auto_exposure,exposure_time_absolute 2>&1
  echo "---START $(date +%s.%N)"
  v4l2-ctl -d "$DEV" $FMT --set-parm=$mode --stream-mmap --stream-count=$n --verbose 2>&1 | grep -e 'seq' -e 'Frame rate set'
  echo "---END $(date +%s.%N)"
}
for mode in 30 60; do
  run $mode auto auto
  run $mode 1/48 208
  run $mode 1/60 167
  run $mode 1/100 100
done

echo; echo "===PUTTING THE EXPOSURE BACK AS FOUND, AND THE FRAME RATE TO 30"
v4l2-ctl -d "$DEV" --set-ctrl=auto_exposure=$AE0 2>&1
[ "$AE0" = 1 ] && v4l2-ctl -d "$DEV" --set-ctrl=exposure_time_absolute=$EX0 2>&1
v4l2-ctl -d "$DEV" $FMT --set-parm=30 >/dev/null 2>&1
echo; echo "===45 PHOTOS KEPT at 1920 x 1200, mode 30, exposure as found -> $OUT"
v4l2-ctl -d "$DEV" $FMT --set-parm=30 --stream-mmap --stream-count=45 --stream-to="$OUT" >/dev/null 2>&1
ls -la "$OUT" 2>&1
echo "---DIALS AFTER"
v4l2-ctl -d "$DEV" --get-ctrl=white_balance_automatic,white_balance_temperature,auto_exposure,exposure_time_absolute,gain,gamma 2>&1
v4l2-ctl -d "$DEV" --get-fmt-video --get-parm 2>&1 | grep -e 'Width/Height' -e 'Pixel Format' -e 'Frames per second'
date +%s.%N
echo "VERDICT: RAN. Eight runs done; the exposure is back as found; white balance was never written."
