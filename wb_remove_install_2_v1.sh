#!/bin/bash
# wb_remove_install_2_v1.sh · 2026-12-09 · step 2 of the white balance removal (operator: "eliminate all the
# white balance settings on the Jetson"). Runs ON THE JETSON. It does one thing: puts the Rig Face v0.1.8 (no
# white balance guard, no KELVIN row, never writes or stores white balance) in place of ~/rig_face_server.py.
# It keeps a copy of the old file, overwrites no copy, deletes nothing, writes NOTHING to the camera, and
# refuses if any rig program is running or if the file there is not the one this build was made from.
NEW=/tmp/rig_face_server_v0_1_8.py
NEW_MD5=5d97e8e6fbca8d4331f19cddbc2e7903
OLD_MD5=7a2e5e46114f77fda05f0f60fe8850e9
LIVE="$HOME/rig_face_server.py"
TAG=before_wb_removal_2026-12-09
refuse(){ echo "REFUSED: $*"; echo "VERDICT: REFUSED. Nothing was changed."; exit 1; }
echo "=== white balance removal, step 2 of 4: the Rig Face v0.1.8 ==="
date
if ps -eo args | grep -q -e 'rig_camera_compresse[d]' -e 'rig_face_serve[r]' -e 'camctl_serve[r]' -e 'ros2 bag recor[d]'; then
  refuse "the Rig Face, the Camera Pad, the camera program or a recording is running. STOP RIG, close the face and the pad with X, then run the line again."
fi
[ -f "$NEW" ] || refuse "the new Rig Face did not arrive at $NEW."
got=$(md5sum "$NEW" | cut -d' ' -f1)
[ "$got" = "$NEW_MD5" ] || refuse "the new Rig Face arrived damaged (md5 $got, wanted $NEW_MD5)."
python3 -c "import ast,sys; ast.parse(open(sys.argv[1],encoding='utf-8').read())" "$NEW" || refuse "the new Rig Face does not read as Python."
[ -f "$LIVE" ] || refuse "there is no $LIVE on this Jetson."
cur=$(md5sum "$LIVE" | cut -d' ' -f1)
if [ "$cur" = "$NEW_MD5" ]; then
  echo "  the Rig Face on the Jetson is already v0.1.8: left as it is"
elif [ "$cur" != "$OLD_MD5" ]; then
  refuse "the Rig Face on the Jetson (md5 $cur) is neither v0.1.7, which this build was made from, nor v0.1.8."
else
  b="$LIVE.$TAG"
  if [ -e "$b" ]; then echo "  copy already there, kept: $b"
  else cp -p "$LIVE" "$b" || refuse "could not copy $LIVE to $b."; echo "  copied: $b  ($(md5sum "$b" | cut -d' ' -f1))"; fi
  cp "$NEW" "$LIVE.tmp_wb" && chmod --reference="$LIVE" "$LIVE.tmp_wb" && mv "$LIVE.tmp_wb" "$LIVE" || refuse "the Rig Face could not be put in place."
  echo "  installed: $LIVE"
fi
echo "--- what is there now"
md5sum "$LIVE" | sed 's/^/  /'
grep -m1 '^VERSION' "$LIVE" | sed 's/^/  /'
echo "  lines of the Rig Face that can write the white balance switch or the Kelvin dial: $(grep -c 'keep_auto_white_balance_off' "$LIVE") (the old guard; 0 is right)"
echo "--- the camera's dials (READ ONLY; this script wrote nothing to the camera)"
v4l2-ctl -d /dev/arducam --get-ctrl=white_balance_automatic,white_balance_temperature 2>&1 | sed 's/^/  /'
now=$(md5sum "$LIVE" | cut -d' ' -f1)
if [ "$now" = "$NEW_MD5" ]; then
  echo "VERDICT: INSTALLED. Step 2 of 4 is in place: the Rig Face v0.1.8. It takes effect the next time the Rig Face is opened."
else
  echo "VERDICT: NOT RIGHT. Rig Face md5 $now (wanted $NEW_MD5)."; exit 1
fi
