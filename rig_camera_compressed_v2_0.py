#!/usr/bin/env python3
# VERSION v2.0 "the driver's own time on every photo" (2026-12-10). Against v1.2 (md5 5c59b5d6d5e54bd5c3b305e209368ccd):
#   1. THE STAMP. Each photo's header stamp is now the time the Jetson's driver gave THAT photo (GStreamer buffer stamp plus
#      the pipeline's base time = the Jetson's monotonic clock), carried over to the Jetson's realtime clock, which is the
#      clock the LiDAR and its motion sensor are stamped with. Before, the stamps were a COUNT: the first photo's time plus
#      1/30 s a photo, while the camera really makes 31.46 a second (measured 12-09), because the "jpegparse" element rewrote
#      the times. Probe of 12-09, 8:29 PM, on the Jetson: with jpegparse every step is 33.333 ms; without it the steps are
#      the driver's own (28 and 32 ms, 31.488 a second) and the stamp lies a steady 12 ms before the photo is pulled.
#   2. THE PIPELINE. "jpegparse" is taken out and v4l2src is asked for the driver's stamp by name (do-timestamp=false).
#   3. THE TALLY. The driver numbers every photo. A gap in the numbers is a photo the driver let go; gaps are counted and
#      written to the log, apart from the two the camera always loses as it starts.
#   4. THE TRIM. Without jpegparse the camera's buffers carry a few filler bytes after the JPEG's end mark (FF D9); they are
#      cut off, as jpegparse cut them, so a recorded photo is the JPEG and nothing more.
#   The photo itself is not decoded, changed or re-compressed. Every photo is passed on: nothing is chosen here.
#   Nothing else is changed: the topic, the quick hand-over of v1.2, the profile loading without white balance of v1.1.
# v1.2 "the photo handed over in one piece" (2026-12-09). ONE change against v1.1 (md5 5d15d0693a3d960abf39c043563de242):
#   in _drain() the photo is given to the ROS message as an array.array('B') and no longer as plain bytes.
#   Why: ROS's own message class (sensor_msgs/CompressedImage) accepts an array.array at once, but checks a plain bytes
#   object ONE BYTE AT A TIME in Python before taking it. Measured on the Jetson 12-09: 162 ns a byte, 41 ms for a 255 kB
#   photo, so this program could pass at most 6.15 MB a second: the figure the takes of 12-08 were held to (about 5.9), with
#   fewer photos arriving the heavier they were. Handed over as an array the same photo takes 0.03 ms.
#   The photo's bytes are not changed in any way: in the message that goes out the stamp, the names and the photo are
#   byte for byte the same as before (tested on ten real photos with ROS's own message class).
#   Nothing else is changed: the pipeline, the stamps, the topic, the profile loading (no white balance) are v1.1's.
# v1.1 "no white balance" (2026-12-09). The operator's ruling of 12-09: "eliminate all the white balance
#   settings on the Jetson". ONE change against the version before it (md5 894328fd6bae0fa5d7e165705952ac46):
#   _apply_profile() NEVER writes white_balance_automatic or white_balance_temperature to the camera, even when a
#   saved profile still holds them. Everything else in the profile is written as before. Nothing else is changed:
#   the stream, the stamps and the topic are byte for byte the old code.
"""
rig_camera_compressed.py — publish the camera's NATIVE MJPEG as sensor_msgs/CompressedImage
============================================================================================
WHY THIS EXISTS (ADR-002, 2026-09-23)
  gscam publishes RAW sensor_msgs/Image only — it cannot emit a CompressedImage topic. The
  raw path is what choked the recorder (40 GiB / 3.6 min, ~190 MB/s) and dropped 127 s of
  odometry on fusioncap_130955. This node replaces gscam FOR CAPTURE and does the one thing
  we actually want: it takes the camera's already-JPEG frames and republishes them, wrapped
  as CompressedImage, with NO decode and NO re-encode.

  IMAGE-QUALITY NOTE (measured 2026-09-24, ADR-003): keeping the native JPEG adds ZERO loss
  vs the old raw path — the sensor already emits MJPEG, so both paths carry exactly one JPEG
  generation. Measured on real frames: the Arducam MJPEG is ~Q88, 4:2:0 chroma. That 4:2:0 is
  the texture ceiling; if the camera can be set to higher quality / 4:2:2 / 4:4:4, do it (the
  bag is small now, we have headroom). This node does not change that ceiling either way.

WHAT IT BUYS (vs the two alternatives)
  - vs recording raw /image_raw : bag ~1-5 GB not ~42 GB; recorder keeps up; odom stays dense.
  - vs image_transport re-encode : ZERO CPU spent on encode -> does NOT compete with Point-LIO.
  - BONUS: never touches nvv4l2decoder/NVJPG, so it sidesteps the NVMM ring-buffer starvation
    that killed the camera on 2026-09-22 (the Firefox/ENOMEM scar).

============================================================================================
*** TIMESTAMP FIX (ADR-003 conflict #1, 2026-09-24) — READ THIS ***
  THE BUG (old version): the header stamp was set to `self.get_clock().now()` at DRAIN time,
  i.e. when the ROS timer happened to pull the frame out of the appsink queue. That injects
  the queue wait + timer phase (tens of ms, JITTERY) into every camera timestamp. Our own
  post-mortem + FUSION_SOLUTION say the camera->LiDAR time offset tau (~150-200 ms) is
  mandatory to correct, and that at walking speed 150-200 ms = 18-25 cm of camera-position
  error -> ghosted/doubled texture. Stamping at drain made tau LARGER and, worse, UNSTABLE
  frame-to-frame (a moving target you cannot calibrate out).

  THE FIX: stamp from the BUFFER PTS. `v4l2src do-timestamp=true` stamps each buffer with the
  pipeline (monotonic) clock at capture on the src pad — the earliest in-band time we have.
  We anchor ONCE (first valid buffer: remember its pts and the ROS time at that instant) and
  then every frame's stamp = anchor_ros + (pts - anchor_pts). Result:
    - INTER-FRAME spacing is now driven by the capture clock (PTS), JITTER-FREE — the thing
      the matcher and any de-skew care about.
    - the one constant anchor offset (first-frame latency) is a CONSTANT bias, which is
      exactly what tau calibration measures and removes. So we lose nothing and gain stability.
  PTS still is NOT true photon time (it is set after USB transfer) -> tau still exists and must
  still be measured (motion cross-correlation, per the post-mortem). This fix makes tau a
  stable constant instead of per-frame noise; it does not replace tau.

  UP/DOWN-PIPELINE EFFECTS (traced, per the project's discipline):
    - matcher (pointlio_pose_matcher): matches image_t against odom_t. Jitter-free image_t ->
      correct nearest-odom association; a constant bias is absorbed once tau is applied
      (t_cam_corrected = t_cam - tau) BEFORE matching. NO code change needed there.
    - coverage GATE (max-hole/max-gap): operates on ODOM timestamps -> unaffected.
    - capture_autopsy: reads odom POSITIONS -> unaffected.
    - Point-LIO: consumes LiDAR per-point time + IMU, not this topic -> unaffected.
  Fallback: if a buffer's pts is invalid (GST_CLOCK_TIME_NONE) or --stamp-source now, we stamp
  with ROS now() (old behavior) so the node never crashes on a weird driver.
============================================================================================
SANDBOX-VALIDATED (2026-09-23/24, in the cloud, NOT on the rig):
  [x] a 1920x1200 JPEG decodes byte-exact through the matcher's CompressedImage branch.
  [x] the JPEG framing (SOI FFD8 .. EOI FFD9) is intact (CompressedImage requires it).
  [x] pts_anchor_map() unit-tested: PTS-driven spacing is preserved under drain jitter
      (test_rig_camera_timestamp.py, all cases pass).

MUST BE VERIFIED LIVE ON THE JETSON (cannot be tested off-rig — different elements/HW):
  [ ] camera delivers image/jpeg @1920x1200@30 on /dev/video0 (current gscam line already does).
  [ ] this node's rclpy + gi(Gst) integration runs on the Jetson's ROS2 Humble.
  [ ] `ros2 topic hz /camera/image_raw/compressed` ~15-30 Hz, steady.
  [ ] buffers carry a valid PTS (log line "anchored capture clock" appears once, no
      "pts invalid -> now()" spam). If PTS is missing, the fallback keeps it running but tau
      goes back to being jittery -> tell Claude.
  [ ] capture_pointlio_texture.sh selects the compressed topic; liveness gate passes.
  [ ] a ~20 s stationary test bag << raw AND /aft_mapped_to_init dense (no hole).
  [ ] tau: record the jerky "sync clapper" bag; cross-correlate; confirm the peak is SHARP and
      tau STABLE across bags (spread < ~1 frame). This is the payoff of the stamp fix.
============================================================================================
RUN (once the LiDAR driver is up; this REPLACES the gscam camera start):
  python3 rig_camera_compressed.py
  ros2 run <pkg> rig_camera_compressed --ros-args -p device:=/dev/video0 -p width:=1920 \
      -p height:=1200 -p framerate:=30 -p topic:=/camera/image_raw/compressed \
      -p stamp_source:=capture
"""
import sys
import os
import json
import subprocess
import array
import time

GST_CLOCK_TIME_NONE = 0xFFFFFFFFFFFFFFFF  # 2**64-1, GStreamer's "no timestamp" sentinel


def pts_anchor_map(pts_ns, anchor_pts_ns, anchor_ros_ns):
    """PURE, UNIT-TESTABLE core of the timestamp fix.

    Map a GStreamer buffer PTS (monotonic capture clock, nanoseconds) to a ROS
    epoch nanosecond stamp, using a single anchor pair captured on the first
    valid frame. Inter-frame spacing comes entirely from the PTS deltas (so it
    is jitter-free w.r.t. when we happened to drain the appsink); the absolute
    offset comes from the one anchor (its constant first-frame bias is absorbed
    by tau downstream).

    Returns an int ns stamp, or None if pts is invalid (caller falls back to now()).
    """
    if pts_ns is None or pts_ns == GST_CLOCK_TIME_NONE or pts_ns < 0:
        return None
    return int(anchor_ros_ns) + (int(pts_ns) - int(anchor_pts_ns))


# ---- v2.0: the driver's own time, the tally and the trim. PURE and unit-testable (no ROS, no GStreamer) ----
def driver_time_stamp(pts_ns, base_time_ns, real_minus_mono_ns, mono_now_ns):
    """The photo's time on the Jetson's REALTIME clock, from the driver's own stamp.
    pts_ns + base_time_ns is the driver's stamp on the Jetson's MONOTONIC clock (probe of 12-09); real_minus_mono_ns is what
    the realtime clock reads minus the monotonic clock, read at the moment the photo is handled; mono_now_ns is the
    monotonic clock at that moment. Returns (stamp_ns, age_ns) or None when the stamp cannot be a real photo time:
    no stamp, or a photo "from the future" by more than 5 ms (the driver stamps in 4 ms steps), or older than 2 s."""
    if pts_ns is None or pts_ns == GST_CLOCK_TIME_NONE or pts_ns < 0:
        return None
    if base_time_ns is None or base_time_ns == GST_CLOCK_TIME_NONE or base_time_ns < 0:
        return None
    mono_photo = int(pts_ns) + int(base_time_ns)
    age = int(mono_now_ns) - mono_photo
    if age < -5_000_000 or age > 2_000_000_000:
        return None
    return mono_photo + int(real_minus_mono_ns), age


class PhotoTally(object):
    """Counts photos by the driver's own numbering. A gap in the numbers is a photo the driver let go."""
    START_NS = 1_000_000_000        # gaps in the first second after the first photo are the camera starting (2 seen, 12-09)

    def __init__(self):
        self.first = None; self.last = None; self.t_first = None
        self.passed = 0; self.lost = 0; self.lost_at_start = 0; self.unnumbered = 0; self.restarts = 0

    def add(self, number, mono_now_ns):
        """number: the driver's number of this photo. Returns how many photos went missing just before it (0 as a rule)."""
        self.passed += 1
        if number is None or number == GST_CLOCK_TIME_NONE or number < 0:
            self.unnumbered += 1
            return 0
        if self.last is None:
            self.first = number; self.last = number; self.t_first = mono_now_ns
            return 0
        gap = int(number) - int(self.last) - 1
        self.last = number
        if gap < 0 or gap > 100000:          # the numbering started again (the camera was restarted): not a loss to count
            self.restarts += 1
            return 0
        if gap == 0:
            return 0
        if mono_now_ns - self.t_first < self.START_NS:
            self.lost_at_start += gap
            return 0
        self.lost += gap
        return gap

    def line(self):
        return ("driver's numbers %s to %s; lost %d (and %d as the camera started)"
                % (self.first, self.last, self.lost, self.lost_at_start))


def trim_jpeg(data):
    """The JPEG and nothing more: from its start mark (FF D8 FF) to its LAST end mark (FF D9). Without jpegparse the
    camera's buffers carry a few filler bytes after the end mark. Data with no marks is returned as it is."""
    a = 0 if data[:3] == b"\xff\xd8\xff" else data.find(b"\xff\xd8\xff")
    z = data.rfind(b"\xff\xd9")
    if a < 0 or z < a:
        return data
    return data[a:z + 2]


# ---- the ROS node (only imported/constructed on the rig) ------------------
def _build_node_class():
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
    from sensor_msgs.msg import CompressedImage
    import gi
    gi.require_version('Gst', '1.0')
    from gi.repository import Gst

    class CompressedCam(Node):
        def __init__(self):
            super().__init__('rig_camera_compressed')
            self.declare_parameter('device', '/dev/arducam')
            self.declare_parameter('width', 1920)
            self.declare_parameter('height', 1200)
            self.declare_parameter('framerate', 30)
            self.declare_parameter('topic', '/camera/image_raw/compressed')
            self.declare_parameter('frame_id', 'camera')
            self.declare_parameter('stamp_source', 'capture')  # 'capture' (PTS) | 'now'
            self.declare_parameter('profile', os.path.expanduser('~/arducam_profile.json'))

            dev = self.get_parameter('device').value
            w   = int(self.get_parameter('width').value)
            h   = int(self.get_parameter('height').value)
            fr  = int(self.get_parameter('framerate').value)
            topic = self.get_parameter('topic').value
            self.frame_id = self.get_parameter('frame_id').value
            self.stamp_source = self.get_parameter('stamp_source').value
            self.profile_path = self.get_parameter('profile').value

            # anchor state for the PTS->ROS mapping (set on first valid buffer)
            self._anchor_pts = None
            self._anchor_ros = None
            self._pts_warned = False

            qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE,
                             history=HistoryPolicy.KEEP_LAST)
            self.pub = self.create_publisher(CompressedImage, topic, qos)

            # PROFILE-LOAD (2026-09-30): lock the camera to the saved profile BEFORE the
            # stream opens, so every bring-up (pad / rig / reboot) comes up locked, not auto.
            # v1.1 (2026-12-09): white balance is NOT part of that any more (see _apply_profile).
            self._apply_profile(dev)

            Gst.init(None)
            # v2.0: do-timestamp=false -> each buffer keeps the DRIVER'S stamp. No jpegparse: it rewrote the stamps
            # into a count at the nominal rate (probe of 12-09). Each buffer from the camera is one whole JPEG. NO decoder.
            pipe = (
                "v4l2src device=%s do-timestamp=false ! "
                "image/jpeg,width=%d,height=%d,framerate=%d/1 ! "
                "appsink name=sink emit-signals=false max-buffers=30 drop=false sync=false"
                % (dev, w, h, fr)
            )
            self.pipeline = Gst.parse_launch(pipe)
            self.sink = self.pipeline.get_by_name('sink')
            rc = self.pipeline.set_state(Gst.State.PLAYING)
            if rc == Gst.StateChangeReturn.FAILURE:
                raise RuntimeError("gstreamer pipeline failed to start — check camera / caps")

            self.count = 0
            self.tally = PhotoTally()            # v2.0: the driver's own numbering
            self.stamped_now = 0                 # v2.0: photos stamped with the time now because the driver's time was not usable
            self._loss_said = 0.0
            self.timer = self.create_timer(1.0 / max(1, fr) * 0.5, self._drain)
            self.get_logger().info(
                "publishing NATIVE JPEG -> %s  (%dx%d@%d, %s, stamp=%s)"
                % (topic, w, h, fr, dev, self.stamp_source))

        def _apply_profile(self, dev):
            """Apply ~/arducam_profile.json to the camera BEFORE the stream opens, so the
            node always comes up in the operator's saved locked state (not the auto default).
            The owner (auto_exposure) is set FIRST so its gated child (exposure_time_absolute)
            is ACTIVE when set.
            v1.1 (operator, 2026-12-09): the camera's white balance switch and its Kelvin dial are
            NEVER written from here, whatever the profile holds; the camera keeps them as it ships.
            Never raises: a missing or bad profile just leaves the camera on its default."""
            path = getattr(self, 'profile_path', None) or os.path.expanduser('~/arducam_profile.json')
            if not os.path.exists(path):
                self.get_logger().info("no camera profile at %s -> device default" % path)
                return
            try:
                prof = json.load(open(path))
            except Exception as e:
                self.get_logger().warn("camera profile unreadable (%s) -> device default: %s" % (path, e))
                return
            if not isinstance(prof, dict) or not prof:
                self.get_logger().warn("camera profile empty/invalid -> device default")
                return
            never_written = ("white_balance_automatic", "white_balance_temperature")   # v1.1, operator 12-09
            left_out = [k for k in prof if k in never_written]
            if left_out:
                self.get_logger().info("white balance is not written to the camera (operator, 2026-12-09); "
                                       "left out of the profile: %s" % ", ".join(left_out))
            owners = ["auto_exposure"]
            order = [k for k in owners if k in prof and k not in never_written] + \
                    [k for k in prof if k not in owners and k not in never_written]
            applied = 0
            failed = 0
            for name in order:
                try:
                    r = subprocess.run(
                        ["v4l2-ctl", "-d", dev, "--set-ctrl=%s=%s" % (name, prof[name])],
                        capture_output=True, text=True, timeout=5)
                    if r.returncode == 0:
                        applied += 1
                    else:
                        failed += 1
                        self.get_logger().warn("profile %s=%s failed: %s"
                                               % (name, prof[name], (r.stderr or '').strip()))
                except Exception as e:
                    failed += 1
                    self.get_logger().warn("profile %s=%s error: %s" % (name, prof[name], e))
            self.get_logger().info("applied camera profile %s: %d ok, %d failed (owner first; no white balance)"
                                   % (path, applied, failed))

        def _stamp_ns(self, buf):
            """v2.0: the driver's own time for this photo, on the Jetson's realtime clock (or the time now, counted, if the
            driver's time is not usable)."""
            now_ns = self.get_clock().now().nanoseconds
            if self.stamp_source != 'capture':
                return now_ns
            mono_now = time.monotonic_ns()
            real_minus_mono = time.time_ns() - mono_now
            got = driver_time_stamp(buf.pts, self.pipeline.get_base_time(), real_minus_mono, mono_now)
            if got is None:
                self.stamped_now += 1
                if not self._pts_warned:
                    self.get_logger().warn("could not use a photo's driver time -> stamped with the time now (counted)")
                    self._pts_warned = True
                return now_ns
            stamp, age = got
            if self._anchor_pts is None:
                self._anchor_pts = buf.pts
                self._anchor_ros = stamp
                self.get_logger().info("anchored capture clock (pts0=%d, ros0=%d) v2.0: each photo carries the driver's "
                                       "own time; the first one was %.1f ms old when pulled"
                                       % (self._anchor_pts, self._anchor_ros, age / 1e6))
            return stamp

        def _drain(self):
            while True:
                sample = self.sink.emit('try-pull-sample', 0)
                if sample is None:
                    return
                buf = sample.get_buffer()
                ok, m = buf.map(Gst.MapFlags.READ)
                if not ok:
                    continue
                try:
                    stamp_ns = self._stamp_ns(buf)
                    missing = self.tally.add(buf.offset, time.monotonic_ns())        # v2.0: the driver's number of this photo
                    if missing and time.monotonic() - self._loss_said > 1.0:
                        self._loss_said = time.monotonic()
                        self.get_logger().warn("the driver let %d photo(s) go before its number %d; %s"
                                               % (missing, buf.offset, self.tally.line()))
                    msg = CompressedImage()
                    msg.header.stamp.sec = int(stamp_ns // 1_000_000_000)
                    msg.header.stamp.nanosec = int(stamp_ns % 1_000_000_000)
                    msg.header.frame_id = self.frame_id
                    msg.format = 'jpeg'
                    # v1.2: as an array.array('B'), which the message takes at once; bytes(...) first, so that the array is
                    # filled in one piece (given a memoryview it would walk the bytes one at a time again)
                    # v2.0: trim_jpeg cuts the filler bytes after the JPEG's end mark, as jpegparse did
                    msg.data = array.array('B', trim_jpeg(bytes(m.data)))          # one complete JPEG frame, unchanged
                    self.pub.publish(msg)
                    self.count += 1
                    if self.count % 60 == 0:
                        self.get_logger().info("...%d frames published; %s" % (self.count, self.tally.line()))
                finally:
                    buf.unmap(m)

        def destroy_node(self):
            try:
                self.get_logger().info("tally at the end: %d photos passed on; %s; stamped with the time now %d; "
                                       "numbering restarts %d; without a number %d"
                                       % (self.count, self.tally.line(), self.stamped_now, self.tally.restarts,
                                          self.tally.unnumbered))
            except Exception:
                pass
            try:
                self.pipeline.set_state(Gst.State.NULL)
            except Exception:
                pass
            super().destroy_node()

    return rclpy, CompressedCam


def main():
    rclpy, CompressedCam = _build_node_class()
    rclpy.init()
    node = CompressedCam()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
