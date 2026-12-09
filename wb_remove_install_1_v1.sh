#!/bin/bash
# wb_remove_install_1_v1.sh · 2026-12-09 · step 1 of the white balance removal (operator: "eliminate all the
# white balance settings on the Jetson"). Runs ON THE JETSON. It does two things and nothing else:
#   1. takes the two white balance entries out of ~/arducam_profile.json (everything else stays),
#   2. puts the camera program v1.1 (never writes white balance) in place of ~/rig_camera_compressed.py.
# It keeps a copy of both old files, overwrites no copy, deletes nothing, writes NOTHING to the camera,
# and refuses if any rig program is running or if a file is not the one this build was made from.
NEW=/tmp/rig_camera_compressed_v1_1_no_white_balance.py
NEW_MD5=5d15d0693a3d960abf39c043563de242
OLD_MD5=894328fd6bae0fa5d7e165705952ac46
CAM="$HOME/rig_camera_compressed.py"
PROF="$HOME/arducam_profile.json"
TAG=before_wb_removal_2026-12-09
refuse(){ echo "REFUSED: $*"; echo "VERDICT: REFUSED. $CHANGED"; exit 1; }
CHANGED="Nothing was changed."
echo "=== white balance removal, step 1 of 4: the saved profile and the camera program ==="
date
if ps -eo args | grep -q -e 'rig_camera_compresse[d]' -e 'rig_face_serve[r]' -e 'camctl_serve[r]' -e 'ros2 bag recor[d]'; then
  refuse "the Rig Face, the Camera Pad, the camera program or a recording is running. STOP RIG, close the face and the pad with X, then run the line again."
fi
[ -f "$NEW" ] || refuse "the new camera program did not arrive at $NEW."
got=$(md5sum "$NEW" | cut -d' ' -f1)
[ "$got" = "$NEW_MD5" ] || refuse "the new camera program arrived damaged (md5 $got, wanted $NEW_MD5)."
python3 -c "import ast,sys; ast.parse(open(sys.argv[1],encoding='utf-8').read())" "$NEW" || refuse "the new camera program does not read as Python."
[ -f "$CAM" ] || refuse "there is no $CAM on this Jetson."
cur=$(md5sum "$CAM" | cut -d' ' -f1)
if [ "$cur" != "$OLD_MD5" ] && [ "$cur" != "$NEW_MD5" ]; then
  refuse "the camera program on the Jetson (md5 $cur) is neither the one this build was made from nor v1.1."
fi
if [ -f "$PROF" ]; then
  python3 -c "import json,sys; d=json.load(open(sys.argv[1])); assert isinstance(d,dict)" "$PROF" 2>/dev/null || refuse "the saved profile $PROF does not read as a profile."
fi

echo "--- 1. copies of the old files (no copy is ever overwritten)"
for f in "$CAM" "$PROF"; do
  [ -f "$f" ] || { echo "  (no $f: no copy needed)"; continue; }
  b="$f.$TAG"
  if [ -e "$b" ]; then echo "  copy already there, kept: $b"
  elif [ "$f" = "$CAM" ] && [ "$cur" = "$NEW_MD5" ]; then echo "  the camera program is already v1.1: no copy made"
  else cp -p "$f" "$b" || refuse "could not copy $f to $b."; echo "  copied: $b  ($(md5sum "$b" | cut -d' ' -f1))"; fi
done

echo "--- 2. the saved profile"
if [ -f "$PROF" ]; then
  python3 - "$PROF" <<'PY' || refuse "the saved profile could not be rewritten."
import json, os, sys
p = sys.argv[1]
d = json.load(open(p))
out = [k for k in ("white_balance_automatic", "white_balance_temperature") if k in d]
if not out:
    print("  holds no white balance entry: left as it is")
else:
    for k in out:
        print("  taken out: %s = %s" % (k, d.pop(k)))
    t = p + ".tmp_wb"
    with open(t, "w") as f:
        json.dump(d, f, indent=2); f.write("\n")
    os.replace(t, p)
    print("  written: %s (%d entries stay)" % (p, len(d)))
PY
  CHANGED="The saved profile may have been changed; its old copy is $PROF.$TAG."
else
  echo "  there is no saved profile: nothing to take out"
fi

echo "--- 3. the camera program"
if [ "$cur" = "$NEW_MD5" ]; then
  echo "  already v1.1: left as it is"
else
  cp "$NEW" "$CAM.tmp_wb" && chmod --reference="$CAM" "$CAM.tmp_wb" && mv "$CAM.tmp_wb" "$CAM" || refuse "the camera program could not be put in place."
  echo "  installed: $CAM"
fi

echo "--- 4. what is there now"
md5sum "$CAM" | sed 's/^/  /'
[ -f "$PROF" ] && { echo "  the saved profile:"; sed 's/^/    /' "$PROF"; }
n=0; [ -f "$PROF" ] && n=$(grep -c white_balance "$PROF")
echo "  white balance entries in the saved profile: $n"
echo "--- 5. the camera's dials (READ ONLY; this script wrote nothing to the camera)"
v4l2-ctl -d /dev/arducam --get-ctrl=white_balance_automatic,white_balance_temperature 2>&1 | sed 's/^/  /'
now=$(md5sum "$CAM" | cut -d' ' -f1)
if [ "$now" = "$NEW_MD5" ] && [ "$n" = "0" ]; then
  echo "VERDICT: INSTALLED. Step 1 of 4 is in place: the saved profile holds no white balance and the camera program v1.1 never writes it."
  echo "NOTE: Rig Check will show rig_camera_compressed.py RED until v1.1 is blessed. Do NOT run the FIX line it prints: that puts the old program back."
else
  echo "VERDICT: NOT RIGHT. camera program md5 $now (wanted $NEW_MD5); white balance entries in the profile: $n."; exit 1
fi
