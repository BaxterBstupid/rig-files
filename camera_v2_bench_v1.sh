#!/bin/bash
# camera_v2_bench_v1.sh · 2026-12-10 · THE PROOF of the camera program v2.0, BEFORE it is installed.
# Runs ON THE JETSON. Two runs on one view, one after the other, each through a real recording:
#   A = the camera program as installed (v1.2), 30 s: the control. Its photos' stamps are a count at 30 a second.
#   B = v2.0, run from /tmp (NOT installed), 120 s. Its photos' stamps should be the driver's own time.
# Each recording is then read by the Master Clock check v0.2 (from /tmp), and the photos' stamps are set against the
# Jetson's clock at arrival. It installs nothing and changes no program. Its recordings go to a folder of its own
# (on the SSD if it is mounted) and are removed at the end. The camera program sets the exposure from the saved profile
# when it starts; at the end the exposure is put back as found. White balance is never written (only read).
NEW=/tmp/rig_camera_compressed_v2_0.py
NEW_MD5=49dac8a12e67a3462751a4855626d37a
V12_MD5=5c59b5d6d5e54bd5c3b305e209368ccd
CHECK=/tmp/master_clock_v0_2.py
CHECK_MD5=96e642fde2b56c891b253876e1f02a22
LIVE="$HOME/rig_camera_compressed.py"
DEV="${ARDUCAM_DEV:-/dev/arducam}"; TOPIC=/camera/image_raw/compressed
REC_A="${BENCH_REC_A:-30}"; REC_B="${BENCH_REC_B:-120}"
ROS_SETUP="${BENCH_ROS_SETUP:-/opt/ros/humble/setup.bash}"
refuse(){ echo "REFUSED: $*"; echo "VERDICT: REFUSED. Nothing was run."; exit 1; }
echo "=== camera v2.0 bench v1: v1.2 (installed, $REC_A s) against v2.0 (from /tmp, $REC_B s) ==="; date
if ps -eo args | grep -q -e 'rig_camera_compresse[d]' -e 'rig_face_serve[r]' -e 'camctl_serve[r]' -e 'ros2 bag recor[d]'; then
  refuse "the Rig Face, the Camera Pad, the camera program or a recording is running. STOP RIG, close the face and the pad, then run the line again."
fi
[ -e "$DEV" ] || refuse "there is no camera at $DEV."
[ -f "$NEW" ] || refuse "v2.0 did not arrive at $NEW."
got=$(md5sum "$NEW" | cut -d' ' -f1); [ "$got" = "$NEW_MD5" ] || refuse "v2.0 arrived damaged (md5 $got)."
[ -f "$CHECK" ] || refuse "the Master Clock check did not arrive at $CHECK."
got=$(md5sum "$CHECK" | cut -d' ' -f1); [ "$got" = "$CHECK_MD5" ] || refuse "the Master Clock check arrived damaged (md5 $got)."
cur=$(md5sum "$LIVE" | cut -d' ' -f1); echo "installed camera program: $cur $([ "$cur" = "$V12_MD5" ] && echo '(v1.2, as expected)' || echo '(NOT v1.2)')"
[ -f "$ROS_SETUP" ] || refuse "ROS was not found at $ROS_SETUP."
source "$ROS_SETUP" 2>/dev/null; [ -f "$HOME/ros2_ws/install/setup.bash" ] && source "$HOME/ros2_ws/install/setup.bash" 2>/dev/null
if [ -z "${BENCH_WORK:-}" ] && mountpoint -q /mnt/rigdata 2>/dev/null; then WORK=/mnt/rigdata/cambench_$$; else WORK="${BENCH_WORK:-/tmp}/cambench_$$"; fi
mkdir -p "$WORK" || refuse "could not make $WORK."
echo "the bench's own folder: $WORK   free there: $(df -h "$WORK" | tail -1 | awk '{print $4}')"
echo "---DIALS BEFORE"; v4l2-ctl -d "$DEV" --get-ctrl=white_balance_automatic,white_balance_temperature,auto_exposure,exposure_time_absolute,gain 2>&1
AE0=$(v4l2-ctl -d "$DEV" --get-ctrl=auto_exposure 2>/dev/null | grep -o '[0-9]\+' | head -1)
EX0=$(v4l2-ctl -d "$DEV" --get-ctrl=exposure_time_absolute 2>/dev/null | grep -o '[0-9]\+' | head -1)

stop_group(){   # pid: SIGINT to its group until it is gone (the capture script's proven way), then harder
  local pid=$1 pg; pg=$(ps -o pgid= -p "$pid" 2>/dev/null | tr -d ' '); [ -n "$pg" ] || return 0
  for i in $(seq 1 20); do kill -0 "$pid" 2>/dev/null || return 0; kill -INT -- "-$pg" 2>/dev/null; sleep 0.5; done
  kill -TERM -- "-$pg" 2>/dev/null; sleep 2; kill -KILL -- "-$pg" 2>/dev/null
}
run(){   # tag  program  seconds
  local tag=$1 prog=$2 rec=$3
  echo; echo "===RUN $tag  program=$prog  md5=$(md5sum "$prog" | cut -d' ' -f1)  recording $rec s"
  setsid python3 "$prog" > "$WORK/camera_$tag.log" 2>&1 &
  local cp=$!; sleep 5
  if ! kill -0 "$cp" 2>/dev/null; then echo "!!! the camera program did not stay up. Its last words:"; tail -n 8 "$WORK/camera_$tag.log"; return; fi
  setsid ros2 bag record -o "$WORK/bag_$tag" "$TOPIC" > "$WORK/rec_$tag.log" 2>&1 &
  local rp=$!; sleep "$rec"
  stop_group "$rp"; stop_group "$cp"; sleep 1
  echo "---THE PROGRAM'S OWN LINES"
  grep -h -e 'applied camera profile' -e 'anchored capture clock' -e 'could not' -e 'the driver let' -e 'tally at the end' "$WORK/camera_$tag.log" | cut -c1-260 | head -n 12
  grep -h -e 'frames published' "$WORK/camera_$tag.log" | tail -n 1 | cut -c1-260
  python3 - "$WORK/bag_$tag" "$tag" <<'PY'
import sys, glob, sqlite3, struct
bag, tag = sys.argv[1], sys.argv[2]
dbs = sorted(glob.glob(bag + "/*.db3"))
if not dbs: print("RESULT %s: no recording was written" % tag); sys.exit(0)
rows = []
for db in dbs:
    c = sqlite3.connect("file:%s?mode=ro" % db, uri=True)
    rows += c.execute("SELECT timestamp, length(data), substr(data,1,16) FROM messages ORDER BY timestamp").fetchall(); c.close()
rows.sort()
if len(rows) < 60: print("RESULT %s: only %d photos recorded" % (tag, len(rows))); sys.exit(0)
arr = [r[0] for r in rows]; st = []
for r in rows:
    sec, nsec = struct.unpack_from("<iI", bytes(r[2]), 4); st.append(sec * 10**9 + nsec)
keep = [i for i in range(len(rows)) if arr[i] - arr[0] >= 10**9]            # the first second is not judged
a = [arr[i] for i in keep]; s = [st[i] for i in keep]; n = len(a)
steps = [(s[i + 1] - s[i]) / 1e6 for i in range(n - 1)]
kinds = {}
for x in steps: kinds[round(x)] = kinds.get(round(x), 0) + 1
exact = sum(1 for x in steps if abs(x - 1000.0 / 30) < 0.001) / len(steps)
late = sorted((a[i] - s[i]) / 1e6 for i in range(n))                         # arrival at the recorder minus the photo's own stamp
span_a = (a[-1] - a[0]) / 1e9; span_s = (s[-1] - s[0]) / 1e9
kb = sum(r[1] for r in rows) / len(rows) / 1e3
print("RESULT %s: %d photos in %.1f s | by the Jetson's clock at arrival %.3f a second | by their own stamps %.3f a second | photo weight %.0f kB | data %.2f MB a second" % (
    tag, len(rows), (arr[-1] - arr[0]) / 1e9, (n - 1) / span_a, (n - 1) / span_s, kb, sum(r[1] for r in rows) / ((arr[-1] - arr[0]) / 1e9) / 1e6))
print("   steps between stamps in whole ms (how many of each): " + " ".join("%d:%d" % (k, kinds[k]) for k in sorted(kinds)))
print("   share of steps exactly 33.333 ms (a count): %.0f %%   | steps over 48 ms (a photo missing between two): %d" % (100 * exact, sum(1 for x in steps if x > 48)))
print("   arrival at the recorder minus the photo's stamp: at the start %.1f ms, at the end %.1f ms | smallest %.1f, middle %.1f, largest %.1f" % (
    (a[0] - s[0]) / 1e6, (a[-1] - s[-1]) / 1e6, late[0], late[len(late) // 2], late[-1]))
PY
  echo "---THE MASTER CLOCK CHECK v0.2 ON THIS RECORDING"
  python3 "$CHECK" "$WORK/bag_$tag" 2>&1 | grep -v -e '^$' | cut -c1-230
}
run A_v1_2_installed "$LIVE" "$REC_A"
run B_v2_0_from_tmp "$NEW" "$REC_B"

echo; echo "===PUTTING THE EXPOSURE BACK AS FOUND (auto_exposure=$AE0 exposure_time_absolute=$EX0)"
[ -n "$AE0" ] && v4l2-ctl -d "$DEV" --set-ctrl=auto_exposure=$AE0 2>&1
[ "$AE0" = 1 ] && [ -n "$EX0" ] && v4l2-ctl -d "$DEV" --set-ctrl=exposure_time_absolute=$EX0 2>&1
echo "---DIALS AFTER"; v4l2-ctl -d "$DEV" --get-ctrl=white_balance_automatic,white_balance_temperature,auto_exposure,exposure_time_absolute,gain 2>&1
echo "---STILL RUNNING (nothing should be)"; ps -eo args | grep -e 'rig_camera_compresse[d]' -e 'ros2 bag recor[d]'
rm -rf "$WORK"; echo "the bench's own folder $WORK is removed"
date; echo "VERDICT: RAN. Read RESULT A against RESULT B, and the check's answer for each."
