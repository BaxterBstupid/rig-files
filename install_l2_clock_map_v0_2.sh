#!/bin/bash
# install_l2_clock_map_v0_2.sh   (rig project, 2026-12-12)   RUNS ON: the Jetson.
# Builds the L2 driver WITH the clock map as a SECOND COPY in ~/ros2_ws_clockmap.
# It never writes in ~/ros2_ws, never touches a rig script, never deletes anything.
# The rig as it is today keeps starting the driver it has always started.
set -u
SRC="$HOME/ros2_ws/src/unilidar_sdk2"
NEW="$HOME/ros2_ws_clockmap"
HERE="$(cd "$(dirname "$0")" && pwd)"
PKG="unitree_lidar_ros2/src/unitree_lidar_ros2"
ROS_SETUP="${ROS_SETUP:-/opt/ros/humble/setup.bash}"
THEIRS=26d1c92e82331597bbafc08b8a632514      # the Jetson's driver file as read 2026-12-12
MINE=47e9565f3fb6f34a3a9d2d7f8c65944e        # that file with the clock map laid in (v0.2)
MAP=ae96540dfb571700bd5b6f5dd5fb7dad         # lidar_clock_map.hpp
m() { md5sum < "$1" | cut -d' ' -f1; }
stop() { echo "REFUSED: $1"; echo "NOTHING WAS CHANGED BY THIS STEP."; echo "=== END (refused) ==="; exit 3; }
echo "=== L2 CLOCK MAP v0.2: SECOND COPY   $(date '+%Y-%m-%d %H:%M:%S') ==="
# 1. the rig must be down, and what we build on must be what was read
# (a running thing counts only if it is not this step itself or the shell that started it)
busy() { local p a; for p in $(pgrep -f "$1"); do a=$$; while [ -n "$a" ] && [ "$a" -gt 1 ]; do [ "$a" = "$p" ] && continue 2; a=$(ps -o ppid= -p "$a" 2>/dev/null | tr -d ' '); done; return 0; done; return 1; }
busy "unitree_lidar_ros2_node|ros2 bag record" && stop "the L2 driver or a recording is running; this is built with the rig down"
[ -f "$SRC/$PKG/include/unitree_lidar_ros2.h" ] || stop "the Jetson's driver file is not where it was read"
[ "$(m "$SRC/$PKG/include/unitree_lidar_ros2.h")" = "$THEIRS" ] || stop "the Jetson's driver file is not the file read on 2026-12-12 (fingerprint differs)"
[ "$(m "$HERE/unitree_lidar_ros2_clockmap_v0_2_jetson.h")" = "$MINE" ] || stop "the v0.2 driver file did not arrive whole"
[ "$(m "$HERE/lidar_clock_map.hpp")" = "$MAP" ] || stop "lidar_clock_map.hpp did not arrive whole"
[ "$(grep -c "{'use_system_timestamp': True}," "$SRC/$PKG/launch/launch.py")" = 1 ] || stop "the launch file does not hold the one time-label line it held when read"
[ -f "$ROS_SETUP" ] || stop "ROS 2 is not at $ROS_SETUP"
echo "1. checks passed: rig down; the Jetson's driver file is the file read ($THEIRS); both new files arrived whole"
# 2. the second copy (made once; never over an older one)
if [ -e "$NEW" ]; then
  [ "$(m "$NEW/src/unilidar_sdk2/$PKG/include/unitree_lidar_ros2.h" 2>/dev/null)" = "$MINE" ] || stop "$NEW is already there and is not this v0.2 copy; it is left as it is"
  echo "2. the second copy is already there from an earlier run of this step; building it again"
else
  mkdir -p "$NEW/src" && cp -r "$SRC" "$NEW/src/" || stop "could not make the second copy"
  D="$NEW/src/unilidar_sdk2/$PKG"
  cp "$HERE/unitree_lidar_ros2_clockmap_v0_2_jetson.h" "$D/include/unitree_lidar_ros2.h"
  cp "$HERE/lidar_clock_map.hpp" "$D/include/lidar_clock_map.hpp"
  sed -i "s|{'use_system_timestamp': True},|{'use_system_timestamp': True},\n                {'hardware_clock_map': True},   # CLOCK MAP v0.2: second copy only|" "$D/launch/launch.py"
  [ "$(grep -c "{'hardware_clock_map': True}," "$D/launch/launch.py")" = 1 ] || stop "the switch line did not go into the copy's launch file"
  echo "2. second copy made: $NEW/src/unilidar_sdk2 (the driver file with the clock map; the launch file with the switch ON)"
fi
# 3. build only the driver, in the second copy
cd "$NEW" || stop "cannot enter $NEW"
set +u; source "$ROS_SETUP"; set -u
T0=$(date +%s); LOG="$NEW/build_v0_2_$(date +%Y%m%d_%H%M%S).log"
colcon build --packages-select unitree_lidar_ros2 > "$LOG" 2>&1
RC=$?
echo "3. build ended with code $RC after $(( $(date +%s) - T0 )) s; warnings: $(grep -ci warning "$LOG"); errors: $(grep -c 'error:' "$LOG")"
tail -n 6 "$LOG"
NODE="$NEW/install/unitree_lidar_ros2/lib/unitree_lidar_ros2/unitree_lidar_ros2_node"
if [ $RC -ne 0 ] || [ ! -x "$NODE" ]; then grep -n 'error' "$LOG" | head -n 20; echo "NOT BUILT. The rig as it is today is untouched."; echo "=== END (not built) ==="; exit 4; fi
ls -la "$NODE"
grep -c "CLOCK MAP v0.2 ON" "$NODE" | sed 's/^/   the words CLOCK MAP v0.2 ON are in the built driver: /'
# 4. the rig as it is: proven untouched
echo "4. the rig as it is today:"
echo "   driver file in ~/ros2_ws: $(m "$SRC/$PKG/include/unitree_lidar_ros2.h") (must read $THEIRS)"
echo "   switch lines in ~/ros2_ws launch file: $(grep -c hardware_clock_map "$SRC/$PKG/launch/launch.py") (must read 0)"
echo "   git state of ~/ros2_ws/src/unilidar_sdk2 (must be the same three lines as before):"; git -C "$SRC" status --short | sed 's/^/     /'
echo "   the driver the rig starts: $(ls -la --time-style=long-iso "$HOME/ros2_ws/install/unitree_lidar_ros2/lib/unitree_lidar_ros2/unitree_lidar_ros2_node" | cut -d' ' -f5-)"
echo "BUILT. Nothing starts it yet: no rig script knows of $NEW."
echo "=== END ==="
