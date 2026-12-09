#!/usr/bin/env python3
# =============================================================================
# RIG FACE  -  rig_face_server.py  v0.1.7  (2026-12-06)     single self-contained file, page embedded
# -----------------------------------------------------------------------------
# ONE page for the rig's own screen (drawn for the Waveshare, 1024x600; nothing scrolls; single taps).
# It joins what the operator named as useful from the two older displays (operator, 12-04):
#   from the RIG KIOSK  : the L2's view, the rates the three streams arrive at, the Jetson's and the L2's heat
#   from the CAMERA PAD : the camera picture, the shutter chips, the exposure slide, the other dials, SAVE
# and the buttons START RIG / CAPTURE / STOP / STOP RIG, which run the SAME scripts the kiosk's buttons run:
#   ~/rig_start.sh   ~/point_lio_capture.sh (starts ~/capture_raw.sh)   ~/rig_stop.sh
# The kiosk (port 8080) and the pad (port 8081) are NOT changed by this file and still work.
#
# RULINGS BUILT IN (operator, 12-05):
#   * camera dials stay LIVE while recording; every change is written with its time to ~/rig_logs/face_controls.log
#   * if the camera stops there is a warning with a RESET button. RESET STOPS THE RECORDING (the bag is closed
#     properly, by the capture script itself) and then runs a camera diagnostic on the screen. Never by itself.
#     v0.1.1 (operator, 12-05: "Look into the repo for reasons for camera stoppage and diagnostics"): the diagnostic
#     now asks every question the record has needed before (CAMERA_STOPPAGE_RECORD_2026-12-05.md): is it on the USB bus
#     (ladder of 09-04); the kernel's own reason for a failed grab (12-01: protocol error = the cable run); who holds
#     the device (12-01, and the stale-gscam case); who else listens to the camera and how (09-06); memory (09-22);
#     the camera program's last words.  And two warnings from the record: CAMERA WEAK under 10 a second (camera_gate.sh),
#     MEMORY LOW.
#   * v0.1.2 (operator, 12-05: "I think we should lose the white balance and do a Kelvin scale from 3200 to 8000 kelvin"):
#     the WHITE BAL. Auto/Manual toggle is gone from the main page; a KELVIN scale of 3200 to 8000 stands in its place,
#     a row like the exposure slide. The camera's own dial ends at 6500 K (v4l2: min=2800 max=6500; Master 19): the scale
#     shows where the camera ends and stops there; nothing above it can be set in the camera. Touching the scale switches
#     the camera's automatic white balance off. "WB auto" is still reachable, on the second page of MORE.
#   * v0.1.3 (12-05 night) had an AUTO BALANCE push button. v0.1.4 (operator, 12-06: "We need to get rid of the white balance
#     entirely and rely on the Kelvin slider, end of story."): THERE IS NO WHITE BALANCE CONTROL OF ANY KIND. The push button
#     and the "WB auto" switch are gone. The camera's automatic white balance is kept OFF by this program: whenever it is
#     found on (the camera program starts from the saved profile, and the camera's own default is on) it is switched off and
#     the Kelvin dial is written back as it stood. The KELVIN scale is the only colour control. What the camera's dial does
#     with a Kelvin number was measured on 12-05 (2800 to 6500 only; weak; not repeatable): that is the camera, not this page.
#   * v0.1.8 (operator, 12-09: "The problem is a conflict between Kelvin and White Balance: eliminate all the white balance
#     settings on the Jetson and we'll see if that fixes it."): THIS PROGRAM NEVER WRITES THE CAMERA'S WHITE BALANCE SWITCH OR
#     ITS KELVIN DIAL. Gone: the guard that switched the camera's automatic off once a second and wrote the Kelvin dial back,
#     its amber warning, the KELVIN row of the page. PROFILE SAVE stores neither dial; the diagnosis puts neither back; a
#     request to set either is refused. Measured 12-09: written to, the camera showed magenta or green; as it ships, with
#     nothing written, the operator's eye passed its colour. Nothing else is changed against v0.1.7.
#   * v0.1.5 (operator, 12-06, at the first run on live sensors: "Lidar screen needs to be fixed"): the L2 view was a flat
#     all-round strip, which the real L2 filled with a band of stripes. It is now the room seen from high above and a little
#     behind the rig, as the kiosk's SCAN view showed it: the last two seconds of scans, dimmer with age, coloured by height above
#     the floor, on a floor grid, the rig as a post with the camera's line of sight and field of view. Levelled with the L2's own
#     accelerometer (no solve). Drawn against a real sample of fusioncap_125927: the L2 sits with its x axis up and its dome
#     forward. Points more than 0.9 m above the sensor are left out, or the ceiling would hide the room. In a big space the view
#     pulls back by itself and the grid goes to 2 m or 5 m.
#     Also 12-05, read by the operator on the rig: 32 photos a second at a short shutter, about 24 at 106 ms and at 134 ms.
#     The camera caps a long shutter and slows to a floor near 24 a second. The smear figure now uses the shorter of the set
#     shutter and the frame time, and the read-out says when the camera is capping.
#   * v0.1.6 (operator, 12-06: "I need a clear, Lidar scan of the room on the tile telling me what needs to be measured, that is the
#     point of the second tile"; then, judged by his eye in Foxglove on the real 12-02 take: "1.5 seems to the magic number", 5 "is
#     obviously incorrect"; "we need a tighter grouping of the points with more contrast in the red and green"; "Can you make that
#     a tile Rig Face?"): THE L2 TILE IS THE LIDAR ALONE, AS POINTS, FROM THE CAMERA'S POINT OF VIEW. Round points 1.5 px. The view
#     from above of v0.1.5 is gone (he could not read it). While a solve runs (Point-LIO: /cloud_registered, /aft_mapped_to_init)
#     the tile shows THE ROOM SO FAR, red where little has been measured and green where much has. With no solve it shows the
#     LIVE SCAN (the last half second), plain. This file does not start Point-LIO and today's capture script ends any Point-LIO
#     at its start: whether a solve can run beside a recording without costing it scans is NOT MEASURED (Master 79 X-A).
#   * v0.1.7 (operator, 12-06, after the first live look: the scan drawn from the sensor's own position was a star, "the outcome
#     was very bad"; then, the record read: "Okay, we will go with from outside."; and of the sheet: "The top right looks to be
#     the most useful, the green being area scanned, the red meaning it needs more time spent on the area to get a full image."):
#     THE TILE IS THE ROOM SEEN FROM OUTSIDE, low from one side, fixed to the room, every surface, red to green by how much each
#     place has been measured, the rig a white post with an amber arrow where the camera looks. With no solve the tile says
#     NO ROOM YET in words. The scan from the sensor's own position is gone. The face writes the tile's numbers (points, draw
#     time, thinning) into face_events.log every 10 s. Still true: this file does not start Point-LIO, and a solve beside a
#     recording is NOT MEASURED.
#
# HOW IT IS BUILT, AND WHY
#   * Two processes. The SERVER (this file) has no ROS in it. The FEED (this file with --feed) listens to the
#     sensors and writes small files into /dev/shm/rig_face: cam.jpg, l2.jpg, feed.json. The server reads them.
#     Reason: START RIG and STOP RIG both restart the ROS 2 daemon, and a listener that lived through that has gone
#     deaf before (capture_raw.sh line 113). A feed can be ended and started again in two seconds; the server,
#     the page and the buttons carry on.
#   * The feed listens BEST EFFORT, DEPTH 1, with no synchronizer: the HUD design rule of 2026-09-06 (CAMERA_FIXED_9_6.md).
#     A listener that queues is what stopped the camera 14 s into every capture until then. With depth 1 a busy moment in
#     the feed can cost it a photo, so the rate SHOWN can read a little low; the bag's own report is the true count.
#   * Only ONE process may stream /dev/arducam: the camera program. This file never opens the device for video,
#     except in the RESET diagnostic, and there only after the camera program has been stopped.
#   * A silence is checked before it is believed: the server starts a fresh feed and only if the fresh one hears
#     nothing either is the RESET button armed. A deaf display must not talk the operator into ending a good take.
#   * The capture's state is read from the capture script's own lock (/tmp/point_lio_capture.lock) and its own
#     result file, so it is true whoever started the capture (this page, the kiosk, a terminal).
#   * STOP sends the capture script the same signal the CAPTURE switch sends (TERM). Nothing else ends a recording.
#
# NOT YET PROVEN ON THE RIG. Built and tested in the sandbox against stand-ins (2026-12-05).
# Test knobs (never set on the rig): RIGFACE_PORT RIGFACE_DIR RIGFACE_FEED_CMD RIGFACE_DATA RIGFACE_DATA_ANY ARDUCAM_DEV
#                                    RIGFACE_USB_SYS RIGFACE_MEMINFO
#                                    RIGFACE_GRACE_S RIGFACE_TAP_GUARD_S CAPTURE_STILL_S
# =============================================================================
import os, sys, json, time, threading, subprocess, re, math
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

VERSION  = "0.1.8"
HOME     = os.path.expanduser("~")
PORT     = int(os.environ.get("RIGFACE_PORT", "8082"))
DEV      = os.environ.get("ARDUCAM_DEV", "/dev/arducam")
FDIR     = os.environ.get("RIGFACE_DIR", "/dev/shm/rig_face")
DATA     = os.environ.get("RIGFACE_DATA", "/mnt/rigdata")
LOGDIR   = os.path.join(HOME, "rig_logs")
PROFILE  = os.path.join(HOME, "arducam_profile.json")
CAPLOCK  = "/tmp/point_lio_capture.lock"
RESULT   = "/tmp/capture_last_result.txt"
STOPLOCK = "/tmp/rig_stop.lock"
SCRIPT   = {"start_rig": os.path.join(HOME, "rig_start.sh"), "capture": os.path.join(HOME, "point_lio_capture.sh"),
            "stop_rig": os.path.join(HOME, "rig_stop.sh"), "gate": os.path.join(HOME, "cam_preflight_gate.sh"),
            "camera": os.path.join(HOME, "rig_camera_compressed.py")}
FACE_PIDFILE = os.path.join(HOME, ".rigface_firefox.pid")
FACE_PROFILE = "rigface_profile"
STILL_S   = int(os.environ.get("CAPTURE_STILL_S", "15"))      # the capture script's own dead-still count
REC_LEAD  = 4                                                 # the script waits 4 s for the recorder before the count
GRACE_S   = float(os.environ.get("RIGFACE_GRACE_S", "10"))    # a stream is not called stopped this soon after its program began
TAP_GUARD = float(os.environ.get("RIGFACE_TAP_GUARD_S", "3")) # STOP does nothing this soon after a capture began (double tap)
SILENT_S  = 2.0                                               # a stream with nothing for this long is silent
PX_PER_DEG = 15.0                                             # this lens (Master 91)
BAND = {"jetson": (68.0, 80.0), "l2": (70.0, 78.0)}           # amber from, red from (kiosk's bands; L2 prevention line 78)
SSD_AMBER_GB, SSD_RED_GB = 20.0, 5.0                          # a default of this file, not a ruling
MEM_AMBER_MB, MEM_RED_MB = 1000.0, 500.0                      # a default. 09-22: the camera died with 198 MB free (a browser held 3 GB)
WEAK_HZ   = 10.0                                              # camera_gate.sh's line: under 10 a second is "weak, do not capture"
USB_SYS   = os.environ.get("RIGFACE_USB_SYS", "/sys/bus/usb/devices")
MEMINFO   = os.environ.get("RIGFACE_MEMINFO", "/proc/meminfo")
CAM_FPS, L2_FPS = 5.0, 2.0                                    # pictures the feed draws for the page, per second
TOPIC = {"cam": "/camera/image_raw/compressed", "lidar": "/unilidar/cloud", "imu": "/unilidar/imu",
         "temp": "/unilidar/apd_temperature"}

GATED = {"exposure_time_absolute": ("auto_exposure", 1)}
# v0.1.8 (operator, 12-09: "eliminate all the white balance settings on the Jetson"): these two dials of the camera are
# NEVER written by this program, from any path (a slide, a request, PROFILE SAVE, the dials put back after a diagnosis).
NEVER_WRITTEN = ("white_balance_automatic", "white_balance_temperature")
NO_WB = "white balance is not set from the Jetson: the camera keeps its own (operator, 12-09)"
MENU_ONLY_VALID = {"auto_exposure": [1, 3]}

def ev(msg):
    """one line in the face's own log, with the time"""
    try:
        os.makedirs(LOGDIR, exist_ok=True)
        with open(os.path.join(LOGDIR, "face_events.log"), "a") as f:
            f.write("%s  %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception:
        pass
    print("[face] " + msg, flush=True)

# =============================================================================
# THE FEED  (python3 rig_face_server.py --feed)   the only part with ROS in it
# =============================================================================
def _write_atomic(path, data):
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)

_DT = {1: "i1", 2: "u1", 3: "<i2", 4: "<u2", 5: "<i4", 6: "<u4", 7: "<f4", 8: "<f8"}

def cloud_xyz(data, point_step, n_points, fields, cap=6000):
    """PointCloud2 bytes -> float32 (M,3), by the message's own field offsets (the kiosk's parser, 09-08)."""
    import numpy as np
    names, fmts, offs = [], [], []
    for name, off, dtype in fields:
        if name in ("x", "y", "z") and dtype in _DT:
            names.append(name); fmts.append(_DT[dtype]); offs.append(off)
    if sorted(names) != ["x", "y", "z"] or n_points <= 0:
        return None
    dt = np.dtype({"names": names, "formats": fmts, "offsets": offs, "itemsize": point_step})
    arr = np.frombuffer(data, dtype=dt, count=n_points)
    if n_points > cap:
        arr = arr[::-(-n_points // cap)]
    out = np.empty((len(arr), 3), dtype="<f4")
    out[:, 0] = arr["x"]; out[:, 1] = arr["y"]; out[:, 2] = arr["z"]
    return out[np.isfinite(out).all(axis=1)]

# ---- THE L2 TILE (v0.1.7): the LiDAR alone, as POINTS, THE ROOM SEEN FROM OUTSIDE ----
# Operator, 12-06: "I need a clear, Lidar scan of the room on the tile telling me what needs to be measured"; points at size 1.5,
# judged by his eye in Foxglove; "we will go with from outside"; and of the six pictures on the sheet: "The top right looks to be
# the most useful, the green being area scanned, the red meaning it needs more time spent on the area to get a full image."
# That picture: the whole room so far, every surface, seen low from one side, fixed to the room, coloured by how much each place has
# been measured. It needs a solve (Point-LIO's own /cloud_registered and /aft_mapped_to_init): every scan is kept in the room's
# frame, one point per 2 cm, and counted in the kiosk's 5 cm cells. The colour is RELATIVE (the record's rule of 09-05): the
# least-measured 30 % of the room is red and the most-measured 30 % green, so some red always shows; it points the eye, it does
# not pass a room. WITH NO SOLVE THE TILE SAYS SO IN WORDS. It never draws a scan from the sensor's own position (v0.1.6 did:
# a star, the same for any room).
ROOM_TOPIC = {"cloud": "/cloud_registered", "pose": "/aft_mapped_to_init"}
ROOM_CELL  = 0.02                                             # one point is kept per cell this size (a default of mine, 12-06)
COV_CELL   = 0.05                                             # coverage is counted in the kiosk's cells (map_accumulator.py)
ROOM_CAP   = int(os.environ.get("RIGFACE_ROOM_CAP", "2500000"))    # points kept at most; past this the room stops growing (and says so)
ROOM_GAP_S = float(os.environ.get("RIGFACE_ROOM_GAP_S", "10"))     # a silence this long and then a new cloud = a new solve: the room starts again
POINT_PX   = 1.5                                              # the operator's point size
# the camera in the L2's own frame: p_cam = CAM_R @ p_l2 + CAM_T (rs_bundle_v7.py: R_L2C, T_L2C with the measured mount and offset), and its lens at 1920x1200
CAM_R = ((0.108852873, 0.993169634, -0.042013455), (-0.983405746, 0.113760947, 0.141320858), (0.145135075, 0.025933092, 0.989071931))
CAM_T = (-0.008973084, -0.004631073, -0.055630266)
CAM_FX, CAM_FY, CAM_CX, CAM_CY, CAM_W, CAM_H = 869.239, 877.928, 919.286, 575.103, 1920.0, 1200.0
_OFF = 1 << 20                                                # 21 bits a side, as the kiosk's map packs its cells

def _cell_keys(xyz, cell):
    import numpy as np
    x = np.asarray(xyz, np.float64); fin = np.isfinite(x).all(axis=1) & (np.abs(x) < 1e6).all(axis=1)
    q = np.floor(np.where(fin[:, None], x, 0.0) / cell).astype(np.int64)
    ok = fin & np.all(np.abs(q) < _OFF - 2, axis=1)
    return ((q[:, 0] + _OFF) << 42) | ((q[:, 1] + _OFF) << 21) | (q[:, 2] + _OFF), ok

class Room:
    """The room gathered so far, in the solve's own frame. pts: the kept points (one per 2 cm cell, the first that fell in it), in
    the order of their cells; cov_k / cov_n: the 5 cm cells and how many points fell in each; cidx: each kept point's colour step."""
    def __init__(self):
        self.clear()
    def clear(self):
        import numpy as np
        self.fk = np.empty(0, np.int64); self.pts = np.empty((0, 3), np.float32); self.ck = np.empty(0, np.int64); self.cidx = np.empty(0, np.uint8)
        self.cov_k = np.empty(0, np.int64); self.cov_n = np.empty(0, np.int64); self.capped = False; self.n_in = 0; self.dirty = False
    def add(self, xyz):
        import numpy as np
        if xyz is None or not len(xyz): return
        k5, ok = _cell_keys(xyz, COV_CELL)
        if not ok.all(): xyz = xyz[ok]; k5 = k5[ok]
        if not len(xyz): return
        self.n_in += len(xyz); self.dirty = True
        uk, uc = np.unique(k5, return_counts=True)                              # coverage: every point counts, kept or not
        pos = np.searchsorted(self.cov_k, uk); inb = pos < len(self.cov_k); ex = np.zeros(len(uk), bool); ex[inb] = self.cov_k[pos[inb]] == uk[inb]
        if ex.any(): np.add.at(self.cov_n, pos[ex], uc[ex])
        if (~ex).any():
            self.cov_k = np.insert(self.cov_k, pos[~ex], uk[~ex]); self.cov_n = np.insert(self.cov_n, pos[~ex], uc[~ex])
        k2, _ = _cell_keys(xyz, ROOM_CELL); uk, ui = np.unique(k2, return_index=True)   # the picture: the first point of each fine cell
        pos = np.searchsorted(self.fk, uk); inb = pos < len(self.fk); ex = np.zeros(len(uk), bool); ex[inb] = self.fk[pos[inb]] == uk[inb]
        new = ~ex; room = ROOM_CAP - len(self.fk)
        if new.any() and room <= 0: self.capped = True; return
        if new.sum() > room:
            keep = np.flatnonzero(new)[:room]; new = np.zeros(len(uk), bool); new[keep] = True; self.capped = True
        if new.any():
            p = pos[new]; src = ui[new]
            self.fk = np.insert(self.fk, p, uk[new]); self.pts = np.insert(self.pts, p, np.asarray(xyz, np.float32)[src], axis=0)
            self.ck = np.insert(self.ck, p, k5[src]); self.cidx = np.insert(self.cidx, p, 0)      # a place seen for the first time starts red
    def colour(self):
        """each 5 cm cell's count with its six neighbours' (along the surfaces, in the room), ranked over the room: the least-measured
        30 % red, the most-measured 30 % green, yellow between (the operator, 12-06: 'more contrast in the red and green')"""
        import numpy as np
        k = self.cov_k; n = len(k)
        if not n: return
        tot = self.cov_n.astype(np.float64)
        for d in (1 << 42, 1 << 21, 1):
            for s in (d, -d):
                j = np.searchsorted(k, k + s); j[j >= n] = 0; hit = k[j] == k + s; tot[hit] += self.cov_n[j[hit]]
        rank = np.empty(n); rank[np.argsort(tot, kind="stable")] = (np.arange(n) + 0.5) / n
        step = (np.clip((rank - 0.30) / 0.40, 0.0, 1.0) * 254).astype(np.uint8)
        self.cidx = step[np.minimum(np.searchsorted(k, self.ck), n - 1)]; self.dirty = False

def quat_matrix(x, y, z, w):
    import numpy as np
    n = math.sqrt(x * x + y * y + z * z + w * w) or 1.0; x, y, z, w = x / n, y / n, z / n, w / n
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]], np.float32)

_PAL = []
def point_palette():
    """256 colours, BGR: steps 0..254 red -> yellow -> green; 255 = the plain colour of an uncounted scan"""
    import numpy as np
    if not _PAL:
        t = (np.arange(255) / 254.0)[:, None]; R = np.array([1, .10, .08]); Y = np.array([1, .85, .15]); G = np.array([.08, .85, .25])
        rgb = np.where(t < 0.5, R + (Y - R) * (t / 0.5), Y + (G - Y) * ((t - 0.5) / 0.5)); rgb = np.vstack([rgb, [[0.78, 0.86, 0.90]]])
        _PAL.append((rgb[:, ::-1] * 255).astype(np.uint8))
    return _PAL[0]

L2_BG = (19, 16, 13)                                          # the kiosk's dark ground (0x0d1013), BGR
OUT_ELEV = 0.20                                               # the eye's height above level, radians: low from the side (the view he chose, 12-06)
OUT_PULL = 1.7                                                # the eye stands this many times the room's reach away
OUT_FOV  = 50.0                                               # degrees, top to bottom
CUT_NEAR = 0.2

def outside_view(P, h0, prev=None):
    """Where the eye stands to see the whole room from outside. It stays on one side of the room (behind the way the camera first
    looked, h0, so that left on the screen was his left when he began) and only draws back, slowly, as the room grows."""
    import numpy as np
    S = np.asarray(P[::max(1, len(P) // 20000)], np.float64)
    ctr = np.median(S, axis=0); reach = float(np.percentile(np.abs(S[:, :2] - ctr[:2]), 97)); floor = float(np.percentile(S[:, 2], 2))
    tgt = np.array([ctr[0], ctr[1], floor + 1.0]); D = max(3.0, reach * OUT_PULL)
    if prev is not None:                                                         # a quarter of the way each picture: no jumps
        tgt = prev["tgt"] + 0.25 * (tgt - prev["tgt"]); D = prev["D"] + 0.25 * (D - prev["D"]); floor = prev["floor"] + 0.25 * (floor - prev["floor"])
    return {"h0": np.asarray(h0, np.float64), "tgt": tgt, "D": float(D), "floor": float(floor)}

def heading_of(R_wl):
    """the way the camera looks, flat on the floor, as a unit vector in the room's frame"""
    import numpy as np
    f = np.asarray(R_wl, np.float64) @ np.asarray(CAM_R[2], np.float64); n = math.hypot(f[0], f[1])
    return np.array([f[0] / n, f[1] / n, 0.0]) if n > 1e-3 else np.array([1.0, 0.0, 0.0])

def render_words(lines, w=640, h=330):
    import numpy as np, cv2
    out = np.zeros((h, w, 3), np.uint8); out[:] = L2_BG
    for i, (txt, scale, col) in enumerate(lines):
        (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, scale, 2)
        cv2.putText(out, txt, ((w - tw) // 2, h // 2 - 14 + i * 40), cv2.FONT_HERSHEY_SIMPLEX, scale, col, 2, cv2.LINE_AA)
    return out

def render_outside(P, cidx, view, rig=None, heading=None, w=640, h=330, stride=1):
    """THE ROOM FROM OUTSIDE (operator, 12-06: "we will go with from outside"; of the sheet's six pictures: "The top right looks to
    be the most useful, the green being area scanned, the red meaning it needs more time spent on the area to get a full image").
    P: the room's points (N,3) in the solve's frame, z up. cidx: each point's colour step, red to green. view: from outside_view().
    rig, heading: where the L2 is and the way the camera looks, drawn as a white post and an amber arrow over everything.
    Every point a round dot 1.5 px across; a nearer point lies over a farther one; nothing is drawn where nothing was measured."""
    import numpy as np, cv2
    out = np.zeros((h, w, 3), np.uint8); out[:] = L2_BG
    if P is None or not len(P) or view is None: return out
    up = np.array([0.0, 0.0, 1.0]); tgt = view["tgt"]; D = view["D"]
    eye = tgt - view["h0"] * D * math.cos(OUT_ELEV) + up * D * math.sin(OUT_ELEV)
    zc = tgt - eye; zc /= np.linalg.norm(zc); xc = np.cross(zc, up); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)      # yc points down the picture
    V = np.stack([xc, yc, zc], 1).astype(np.float32); W2, H2 = 2 * w, 2 * h; foc = (H2 / 2) / math.tan(math.radians(OUT_FOV / 2))
    def proj(Q):
        C = (np.asarray(Q, np.float32) - eye.astype(np.float32)) @ V; z = C[:, 2]
        with np.errstate(divide="ignore", invalid="ignore"):
            return W2 / 2 + foc * C[:, 0] / z, H2 / 2 + foc * C[:, 1] / z, z
    u, v, z = proj(P[::stride]); c = np.asarray(cidx[::stride])
    ok = (z > CUT_NEAR) & (u >= 0) & (u < W2) & (v >= 0) & (v < H2)
    if ok.any():
        u = u[ok].astype(np.int64); v = v[ok].astype(np.int64); z = z[ok]
        key = (np.maximum(np.floor(np.minimum(CUT_NEAR / z, 1.0) * 65535.0), 1.0) * 256.0 + c[ok].astype(np.float64)).astype(np.float32)   # nearness, then the colour step: exact in a float32
        order = np.argsort(key, kind="stable"); buf = np.zeros(H2 * W2, np.float32); buf[(v * W2 + u)[order]] = key[order]                  # written far to near: the nearest stays
        buf = cv2.dilate(buf.reshape(H2, W2), _dot_kernel())                     # a round dot 3 px across at twice the size: 1.5 px after halving
        img = point_palette()[np.mod(buf, 256.0).astype(np.uint8)]; img[buf == 0] = L2_BG
        out = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    if rig is not None:                                                          # the rig, over everything: he must always find himself
        r = np.asarray(rig, np.float64); foot = np.array([r[0], r[1], view["floor"]])
        tip = r + (np.asarray(heading, np.float64) if heading is not None else np.zeros(3)) * 1.1
        uu, vv, zz = proj(np.stack([foot, r, tip]))
        if (zz > CUT_NEAR).all() and np.isfinite(uu).all() and np.isfinite(vv).all():
            pt = [(int(round(uu[i] / 2)), int(round(vv[i] / 2))) for i in range(3)]
            cv2.line(out, pt[0], pt[1], (255, 255, 255), 2, cv2.LINE_AA); cv2.circle(out, pt[1], 4, (255, 255, 255), -1, cv2.LINE_AA)
            if heading is not None: cv2.arrowedLine(out, pt[1], pt[2], (60, 190, 255), 2, cv2.LINE_AA, tipLength=0.35)
    return out
_DOT = None
def _dot_kernel():
    global _DOT
    import numpy as np
    if _DOT is None: _DOT = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)
    return _DOT

def feed_main():
    import numpy as np, cv2
    import rclpy
    from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
    from sensor_msgs.msg import CompressedImage, PointCloud2, Imu
    from std_msgs.msg import Float32
    os.makedirs(FDIR, exist_ok=True)
    for name in ("cam.jpg", "l2.jpg", "feed.json"):
        try: os.remove(os.path.join(FDIR, name))
        except OSError: pass
    T0 = time.time(); parent = os.getppid()
    lk = threading.Lock()
    arr = {"cam": deque(maxlen=600), "lidar": deque(maxlen=200), "imu": deque(maxlen=2000)}    # arrival times
    n = {"cam": 0, "lidar": 0, "imu": 0}; first = {}
    box = {"cam": None, "cam_n": 0, "gyro": deque(maxlen=400), "temp": None, "err": "", "l2_ms": None, "l2_stride": 1,
           "reg": deque(maxlen=40), "reg_t": None, "reg_n": 0, "pose": None, "room_ms": None, "mode": "none", "view": None}
    room = Room(); _dot_kernel()

    def on_cam(msg):
        t = time.time()
        with lk:
            arr["cam"].append(t); n["cam"] += 1; box["cam"] = msg.data; first.setdefault("cam", t)
    def on_cloud(msg):
        t = time.time()
        with lk:
            arr["lidar"].append(t); n["lidar"] += 1; first.setdefault("lidar", t)      # the L2's own scans are counted, not drawn (v0.1.7)
    def on_imu(msg):
        t = time.time(); w = msg.angular_velocity
        g = math.degrees(math.sqrt(w.x * w.x + w.y * w.y + w.z * w.z))        # sensor_msgs/Imu: radians a second
        with lk:
            arr["imu"].append(t); n["imu"] += 1; box["gyro"].append((t, g)); first.setdefault("imu", t)
    def on_temp(msg):
        box["temp"] = float(msg.data)
    def on_reg(msg):                                                          # the solve's cloud, already in the room's frame
        t = time.time()
        with lk:
            box["reg"].append((msg.data, msg.point_step, msg.width * msg.height, [(fl.name, fl.offset, fl.datatype) for fl in msg.fields], t))
    def on_pose(msg):                                                         # where the solve says the L2 is
        p = msg.pose.pose.position; q = msg.pose.pose.orientation
        box["pose"] = ((p.x, p.y, p.z), (q.x, q.y, q.z, q.w), time.time())

    rclpy.init()
    node = rclpy.create_node("rig_face_feed")
    def qos(depth):
        return QoSProfile(depth=depth, reliability=ReliabilityPolicy.BEST_EFFORT, history=HistoryPolicy.KEEP_LAST)
    # HUD DESIGN RULE of 2026-09-06 (CAMERA_FIXED_9_6.md, "proven, must not violate"): best effort, depth 1, the newest only,
    # no synchronizer, the latest cloud taken unpaired.  A queue that fills is what stopped the camera 14 s into every capture.
    node.create_subscription(CompressedImage, TOPIC["cam"], on_cam, qos(1))
    node.create_subscription(PointCloud2, TOPIC["lidar"], on_cloud, qos(1))
    node.create_subscription(Imu, TOPIC["imu"], on_imu, qos(200))
    node.create_subscription(Float32, TOPIC["temp"], on_temp, qos(5))
    try:                                                                      # the solve's two outputs: there only while Point-LIO runs
        from nav_msgs.msg import Odometry
        node.create_subscription(PointCloud2, ROOM_TOPIC["cloud"], on_reg, qos(1))
        node.create_subscription(Odometry, ROOM_TOPIC["pose"], on_pose, qos(5))
    except Exception as e:
        box["err"] = "the room view is off: %r" % (e,)

    def worker():
        t_cam = t_l2 = t_js = t_col = 0.0; done_cam = 0
        while True:
            time.sleep(0.04)
            if os.getppid() != parent:                                         # the server that started this feed is gone:
                os._exit(0)                                                    # two feeds must never write the same files
            now = time.time()
            if now - t_cam >= 1.0 / CAM_FPS:
                with lk:
                    raw, k = box["cam"], n["cam"]
                if raw is not None and k != done_cam:
                    t_cam = now; done_cam = k
                    try:
                        a = np.frombuffer(bytes(raw), np.uint8)
                        img = cv2.imdecode(a, cv2.IMREAD_REDUCED_COLOR_2)     # half size, decoded cheaply
                        if img is None: raise ValueError("photo did not decode")
                        ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 72])
                        if ok: _write_atomic(os.path.join(FDIR, "cam.jpg"), buf.tobytes())
                    except Exception as e:
                        box["err"] = "camera picture: %r" % (e,)
            if now - t_l2 >= 1.0 / L2_FPS:
                t_l2 = now
                with lk:
                    regs = list(box["reg"]); box["reg"].clear(); pose = box["pose"]
                try:
                    t_room = time.time()
                    if regs:                                                     # the solve is speaking: put its scans into the room
                        if box["reg_t"] is not None and regs[0][4] - box["reg_t"] > ROOM_GAP_S and len(room.pts):
                            room.clear(); t_col = 0.0; box["view"] = None         # a new solve has its own frame: the old room does not belong in it
                        parts = [cloud_xyz(bytes(d), ps, cnt, fl, cap=60000) for (d, ps, cnt, fl, ts) in regs]
                        parts = [p for p in parts if p is not None and len(p)]
                        if parts: room.add(np.concatenate(parts))
                        box["reg_t"] = regs[-1][4]; box["reg_n"] += len(regs)
                    if room.dirty and now - t_col >= 4.0:
                        room.colour(); t_col = now
                    box["room_ms"] = int((time.time() - t_room) * 1000)
                    t_draw = time.time()
                    if len(room.pts) and pose is not None:
                        R = quat_matrix(*pose[1]); hd = heading_of(R)
                        box["view"] = outside_view(room.pts, hd if box["view"] is None else box["view"]["h0"], box["view"])
                        box["mode"] = "room"; img = render_outside(room.pts, room.cidx, box["view"], pose[0], hd, stride=box["l2_stride"])
                    else:
                        box["mode"] = "none"; img = render_words([("NO ROOM YET", 0.9, (200, 205, 210)), ("the solve is not running", 0.55, (140, 150, 160))])
                    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 88])
                    if ok: _write_atomic(os.path.join(FDIR, "l2.jpg"), buf.tobytes())
                    box["l2_ms"] = int((time.time() - t_draw) * 1000)
                    if box["l2_ms"] > 350 and box["l2_stride"] < 16: box["l2_stride"] *= 2          # a slow draw must not hold the listener up: draw every second point
                    elif box["l2_ms"] < 110 and box["l2_stride"] > 1: box["l2_stride"] //= 2
                except Exception as e:
                    box["err"] = "L2 picture: %r" % (e,)
            if now - t_js >= 0.2:
                t_js = now
                with lk:
                    out = {"t": now, "up": round(now - T0, 2), "pid": os.getpid(), "err": box["err"], "l2_temp": box["temp"], "l2_ms": box["l2_ms"], "l2_stride": box["l2_stride"]}
                    out["l2view"] = {"mode": box["mode"], "points": int(len(room.pts)), "cells": int(len(room.cov_k)), "taken": int(room.n_in), "capped": bool(room.capped),
                                     "solve_age": (round(now - box["reg_t"], 1) if box["reg_t"] else None), "room_ms": box["room_ms"]}
                    for k in ("cam", "lidar", "imu"):
                        d = arr[k]
                        span = min(2.0, max(0.25, now - first[k])) if k in first else 2.0     # a young feed does not under-read
                        out[k] = {"hz": round(sum(1 for x in d if now - x <= span) / span, 1), "n": n[k],
                                  "age": (round(now - d[-1], 2) if d else None)}
                    sec = int(now)                                             # photos in each of the last 8 whole seconds
                    per = [0] * 8
                    for x in arr["cam"]:
                        j = sec - 1 - int(x)
                        if 0 <= j < 8: per[7 - j] += 1
                    out["cam"]["per_s"] = per
                    g = sorted(v for (t, v) in box["gyro"] if now - t <= 0.5)
                    out["gyro_dps"] = round(g[len(g) // 2], 1) if g else None
                try: _write_atomic(os.path.join(FDIR, "feed.json"), json.dumps(out).encode())
                except Exception: pass
    threading.Thread(target=worker, daemon=True).start()
    print("[face-feed] listening (best effort) to %s" % ", ".join(list(TOPIC.values()) + list(ROOM_TOPIC.values())), flush=True)
    rclpy.spin(node)

# =============================================================================
# v4l2 layer  (the pad's, unchanged in what it does: camctl_server.py v2, 47ce52c3)
# =============================================================================
_LINE = re.compile(r'^\s*(\w+)\s+0x[0-9a-fA-F]+\s+\((\w+)\)\s*:\s*(.*)$')
_OPT  = re.compile(r'^\s+(\d+):\s*(.+?)\s*$')

def v4l2_list():
    try:
        out = subprocess.run(["v4l2-ctl", "-d", DEV, "--list-ctrls-menus"], capture_output=True, text=True, timeout=3).stdout
    except Exception as e:
        return {"_error": "%s: %s" % (DEV, e)}
    ctrls, last_menu = {}, None
    for line in out.splitlines():
        m = _LINE.match(line)
        if m:
            name, typ, rest = m.group(1), m.group(2), m.group(3)
            d = {"type": typ, "menu": {}}
            for k in ("min", "max", "step", "default", "value"):
                mm = re.search(r'\b%s=(-?\d+)' % k, rest)
                if mm: d[k] = int(mm.group(1))
            d["inactive"] = ("flags=inactive" in rest)
            ctrls[name] = d
            last_menu = name if typ == "menu" else None
            continue
        mo = _OPT.match(line)
        if mo and last_menu:
            ctrls[last_menu]["menu"][int(mo.group(1))] = mo.group(2)
    if not ctrls:
        return {"_error": "no controls read from %s (is the camera there?)" % DEV}
    return ctrls

def _raw_set(name, val):
    if name in NEVER_WRITTEN: return                 # v0.1.8: the last gate; nothing below this line can write white balance
    subprocess.run(["v4l2-ctl", "-d", DEV, "--set-ctrl=%s=%s" % (name, val)], capture_output=True, text=True, timeout=5)

def _clamp(d, val):
    lo, hi, st = d.get("min", val), d.get("max", val), (d.get("step", 1) or 1)
    val = max(lo, min(hi, int(val)))
    val = lo + round((val - lo) / st) * st
    return int(max(lo, min(hi, val)))

def apply_set(name, val):
    if name in NEVER_WRITTEN:
        return {"ok": False, "err": NO_WB}
    ctrls = v4l2_list()
    if "_error" in ctrls or name not in ctrls:
        return {"ok": False, "err": "unknown control %s" % name}
    d = ctrls[name]; val = int(val); before = d.get("value")
    if name in MENU_ONLY_VALID:
        if val not in MENU_ONLY_VALID[name]:
            return {"ok": False, "err": "%s accepts %s" % (name, MENU_ONLY_VALID[name])}
    elif d["type"] == "bool":
        val = 1 if val else 0
    else:
        val = _clamp(d, val)
    if name in GATED:
        owner, unlock = GATED[name]
        if ctrls.get(owner, {}).get("value") != unlock:
            _raw_set(owner, unlock); log_control(owner, ctrls.get(owner, {}).get("value"), unlock)
    _raw_set(name, val)
    after = v4l2_list()
    got = after.get(name, {}).get("value") if "_error" not in after else None
    log_control(name, before, got)
    return {"ok": got == val, "ctrls": after, "err": (None if got == val else "the camera did not take %s=%s" % (name, val))}

def save_profile():
    ctrls = v4l2_list()
    if "_error" in ctrls:
        return {"ok": False, "err": ctrls["_error"]}
    prof = {n: c["value"] for n, c in ctrls.items() if "value" in c and n not in NEVER_WRITTEN}   # v0.1.8: no white balance is stored
    try:
        with open(PROFILE, "w") as f:
            json.dump(prof, f, indent=2)
    except Exception as e:
        return {"ok": False, "err": str(e)}
    ev("profile saved: %s" % json.dumps(prof, sort_keys=True))
    return {"ok": True, "path": PROFILE, "saved": prof}

def profile_state(ctrls):
    """saved | changed | none | ?   and which live dials differ from the saved profile (inactive dials not counted)"""
    if not ctrls or "_error" in ctrls:
        return "?", []
    if not os.path.isfile(PROFILE):
        return "none", []
    try:
        prof = json.load(open(PROFILE))
    except Exception:
        return "none", []
    live = {n: c["value"] for n, c in ctrls.items() if "value" in c and not c.get("inactive") and n not in NEVER_WRITTEN}
    diff = sorted(n for n, v in live.items() if prof.get(n) != v)
    return ("changed" if diff else "saved"), diff

def log_control(name, before, after):
    """operator, 12-05: the dials stay live while recording, so every change is written down with its time"""
    if before == after:
        return
    try:
        os.makedirs(LOGDIR, exist_ok=True)
        c = S.cap
        bag = os.path.basename(c["bag"]) if c and c.get("bag") else "-"
        into = ("%.2f" % (time.time() - c["t_bag"])) if c and c.get("t_bag") else "-"
        with open(os.path.join(LOGDIR, "face_controls.log"), "a") as f:
            f.write("%s\t%d\t%s\t%s\t%s\t%s\t%s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), time.time_ns(), bag, into, name, before, after))
        if c and c.get("bag"):
            c["dial_changes"] = c.get("dial_changes", 0) + 1
    except Exception:
        pass

# =============================================================================
# What is running
# =============================================================================
_SKIP = {"bash", "sh", "dash", "zsh", "grep", "pgrep", "pkill", "sed", "awk", "timeout", "tee", "cat", "less", "vi", "vim",
         "nano", "ssh", "sudo", "watch", "tail", "head", "setsid"}

def scan_procs():
    me = os.getpid(); out = []
    for d in os.listdir("/proc"):
        if not d.isdigit() or int(d) == me:
            continue
        try:
            raw = open("/proc/%s/cmdline" % d, "rb").read()
        except Exception:
            continue
        if raw:
            out.append((int(d), [x.decode("utf-8", "replace") for x in raw.rstrip(b"\0").split(b"\0")]))
    return out

def find(kind, procs=None):
    """process numbers of: camera (the camera program), lidar (the L2 driver), recorder (ros2 bag record).
    A shell or a search tool that merely carries the name on its command line is never counted."""
    pids = []
    for pid, a in (procs if procs is not None else scan_procs()):
        base = os.path.basename(a[0]); line = " ".join(a)
        if base in _SKIP:
            continue
        if kind == "camera":     hit = base.startswith("python") and "rig_camera_compressed" in line
        elif kind == "lidar":    hit = "unitree_lidar_ros2" in line
        elif kind == "recorder": hit = "ros2 bag record" in line
        else:                    hit = False
        if hit:
            pids.append(pid)
    return pids

def cap_pid():
    """the capture script's process number, from its own lock; None if no capture script is running"""
    try:
        pid = int(open(os.path.join(CAPLOCK, "pid")).read().strip())
        cmd = open("/proc/%d/cmdline" % pid, "rb").read()
    except Exception:
        return None
    return pid if b"capture_raw" in cmd else None

def jetson_temp():
    best = None
    try:
        zones = [z for z in os.listdir("/sys/class/thermal") if z.startswith("thermal_zone")]
    except Exception:
        return None
    for z in zones:
        try:
            c = int(open("/sys/class/thermal/%s/temp" % z).read().strip()) / 1000.0
            best = c if best is None else max(best, c)
        except Exception:
            pass
    return best

def band(kind, c):
    if c is None: return "na"
    a, r = BAND[kind]
    return "r" if c >= r else ("a" if c >= a else "g")

def dir_size(path):
    n = 0
    try:
        for f in os.listdir(path):
            try: n += os.path.getsize(os.path.join(path, f))
            except OSError: pass
    except OSError:
        pass
    return n

def tail_lines(path, n=40):
    try:
        with open(path, "rb") as f:
            f.seek(0, 2); size = f.tell(); f.seek(max(0, size - 8000))
            return f.read().decode("utf-8", "replace").splitlines()[-n:]
    except Exception:
        return []

def last_marked(path):
    """the last line of a script's log that is a heading (===) or a warning (!!!), trimmed for the bar"""
    for line in reversed(tail_lines(path, 60)):
        s = line.strip()
        if s.startswith("===") or s.startswith("!!!") or s.startswith("#"):
            s = s.strip("=#! ").strip()
            if s: return s[:90]
    return ""

def commas(n):
    try: return "{:,}".format(int(n))
    except Exception: return str(n)

# =============================================================================
# State
# =============================================================================
class S:
    t0 = time.time()
    snap = {"t": 0, "phase": "setup"}
    ctrls = {}; ctrls_good = {}; ctrls_t = 0.0
    procs = []; procs_t = 0.0; since = {}; prev_cam = False; cam_lost = None
    cap = None; closing = None; done = None; diag = None; busy = None; note = None; launch = None
    feed = None; feed_t = 0.0; kids = []
    sil = {}                                      # silence episodes by stream
    last_seen = {}                                # when each stream last delivered, whichever feed heard it
    clock = {"synced": None, "t": 0.0, "jump": None}; off_prev = None
    ssd = {"gb": None, "mounted": None, "t": 0.0}  # None = not looked yet: never a warning
    mem = {"mb": None, "t": 0.0}
    room_log_t = 0.0                              # the room tile's own numbers go into the log every 10 s while it draws
    heat = {"jetson": None, "t": 0.0}
    dev_real = None
    lock = threading.RLock()
    exiting = False
    cam_expected = False
    cam_hz = None
    quiet_until = 0.0                             # START RIG / STOP RIG have just ended: what they stopped is not an alarm

def launch(what, log_name):
    """run one of the rig's own scripts, detached, its words into a log of its own"""
    path = SCRIPT[what]
    os.makedirs(LOGDIR, exist_ok=True)
    logp = os.path.join(LOGDIR, log_name)
    logf = open(logp, "wb")
    p = subprocess.Popen(["bash", path], stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
    S.kids.append(p)
    ev("%s: started %s (process %d), log %s" % (what, path, p.pid, logp))
    return {"what": what, "proc": p, "log": logp, "t": time.time()}

# ---- the feed ---------------------------------------------------------------
def feed_stop():
    p = S.feed; S.feed = None
    if p and p.poll() is None:
        try:
            p.terminate(); p.wait(2)
        except Exception:
            try: p.kill(); p.wait(2)
            except Exception: pass

def feed_start(why):
    feed_stop()
    os.makedirs(LOGDIR, exist_ok=True); os.makedirs(FDIR, exist_ok=True)
    c = os.environ.get("RIGFACE_FEED_CMD")
    cmd = c.split() if c else [sys.executable, os.path.abspath(__file__), "--feed"]
    logf = open(os.path.join(LOGDIR, "face_feed.log"), "ab")
    S.feed = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
    S.feed_t = time.time()
    ev("feed started (%s), process %d" % (why, S.feed.pid))

def feed_read():
    """the feed's latest word, or None if there is none from the feed that is running now"""
    try:
        j = json.load(open(os.path.join(FDIR, "feed.json")))
    except Exception:
        return None
    if not S.feed or j.get("pid") != S.feed.pid:
        return None
    j["stale"] = time.time() - j.get("t", 0)
    return j if j["stale"] < 2.0 else None

# ---- the camera program -----------------------------------------------------
def camera_start(why):
    if find("camera"):
        return False
    os.makedirs(LOGDIR, exist_ok=True)
    logf = open(os.path.join(LOGDIR, "camera.log"), "ab")
    logf.write(("[rig_face %s] starting the camera program (%s)\n" % (time.strftime("%H:%M:%S"), why)).encode()); logf.flush()
    p = subprocess.Popen(["python3", SCRIPT["camera"]], stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
    S.kids.append(p); S.cam_lost = None
    ev("camera program started (%s), process %d" % (why, p.pid))
    return True

def camera_stop(why):
    pids = find("camera")
    for pid in pids:
        try: os.kill(pid, 15)
        except OSError: pass
    for _ in range(15):
        if not find("camera"): break
        time.sleep(0.2)
    for pid in find("camera"):
        try: os.kill(pid, 9)
        except OSError: pass
    if pids: ev("camera program stopped (%s)" % why)
    S.prev_cam = False
    return bool(pids)

# =============================================================================
# The capture: followed from the script's own lock and result file
# =============================================================================
def parse_capture_log(path):
    """what the capture script printed at the end, as rows for the DONE report"""
    out = {"rows": [], "bangs": [], "dur": None, "cam_span": None, "cam_n": None}
    for line in tail_lines(path, 80):
        s = line.strip()
        m = re.match(r"duration ([0-9.]+) s", s)
        if m: out["dur"] = float(m.group(1))
        m = re.match(r"(LiDAR|IMU|camera)\s+(\d+) msgs(?:\s+([0-9.]+) Hz)?(.*)", s)
        if m:
            low = "LOW" in m.group(4)
            unit = {"LiDAR": "scans", "IMU": "readings", "camera": "photos"}[m.group(1)]
            out["rows"].append([{"camera": "Camera"}.get(m.group(1), m.group(1)),
                                "%s %s%s" % (commas(m.group(2)), unit, (" · %s Hz" % m.group(3)) if m.group(3) else "") + (" · LOW" if low else ""),
                                "bad" if low or int(m.group(2)) == 0 else "ok"])
        m = re.match(r"camera over its own span: (\d+) photos in ([0-9.]+) s = ([0-9.]+) a second", s)
        if m:
            out["cam_n"] = int(m.group(1)); out["cam_span"] = float(m.group(2))
            for r in out["rows"]:
                if r[0] == "Camera": r[1] = "%s photos · %s a second" % (commas(m.group(1)), m.group(3))
        m = re.match(r"photos arrived steadily: (\d+) a second throughout \(least (\d+), most (\d+)\)", s)
        if m: out["rows"].append(["Photos steady", "yes · %s a second (%s to %s)" % m.groups(), "ok"])
        m = re.match(r"!!! PHOTOS DID NOT ARRIVE STEADILY: usually (\d+) a second, but from (\d+) to (\d+) a second between \+(\d+) s and \+(\d+) s", s)
        if m: out["rows"].append(["Photos steady", "NO · %s to %s a second, +%s s to +%s s" % (m.group(2), m.group(3), m.group(4), m.group(5)), "warn"])
        elif s.startswith("!!!"): out["bangs"].append(s.strip("! ").strip())
        if "storage_identifier is EMPTY" in s: out["rows"].append(["Bag header", "storage name EMPTY · one-line fix on the station", "warn"])
    return out

def shutter_now(ctrls):
    """(seconds, text) of the set shutter, or (None, 'auto') when exposure is on auto"""
    try:
        if ctrls["auto_exposure"]["value"] != 1: return None, "auto"
        v = ctrls["exposure_time_absolute"]["value"]
        return v / 10000.0, "1/%d" % round(10000.0 / v)
    except Exception:
        return None, "?"

def build_done(c, verdict, bagline):
    v = (verdict or "").strip()
    if v.startswith("SUCCESS, WITH A WARNING"): kind, title = "warn", "SUCCESS, WITH A WARNING"
    elif v.startswith("SUCCESS"):               kind, title = "ok", "SUCCESS"
    elif v.startswith("NOTHING CAPTURED"):      kind, title = "none", "NOTHING CAPTURED"
    elif v.startswith("FAILED"):                kind, title = "bad", "FAILED"
    else:                                       kind, title = "bad", "NO REPORT FROM THE CAPTURE"
    d = {"kind": kind, "title": title, "verdict": v, "bag": (bagline or "").strip() or (c.get("bag") or ""), "rows": [], "t": time.time()}
    why = v.split(":", 1)[1].strip() if ":" in v and kind != "ok" else ""
    m = re.search(r"\((\d+) photos, ([0-9.?]+) s, ([^)]+)\)", v)
    sub = []
    if d["bag"]: sub.append(d["bag"])
    if m: sub += [m.group(3), "%s s" % m.group(2)]
    d["sub"] = " · ".join(sub)
    log = parse_capture_log(c["log"]) if c.get("log") else None
    d["dur"] = (log or {}).get("dur") or (float(m.group(2)) if m and m.group(2) != "?" else None)
    d["cam_span"] = (log or {}).get("cam_span")
    if kind in ("ok", "warn"):
        if log and log["rows"]: d["rows"] += log["rows"]
        else: d["rows"].append(["Streams", "started from another window: its report is there", "warn"])
        j = c.get("clock_jump")
        if j: d["rows"].append(["Clock", "JUMPED %+.0f s at +%.0f s" % (j["by"], j["at"]), "bad"])
        elif c.get("clock_unset"): d["rows"].append(["Clock", "steady, but NOT SET when it began", "warn"])
        else: d["rows"].append(["Clock", "steady", "ok"])
        g = sorted(c.get("gyro") or [])
        if g:
            med = g[len(g) // 2]; sec, txt = shutter_now(S.ctrls_good)
            if sec and S.cam_hz and S.cam_hz > 1 and sec > 1.15 / S.cam_hz: sec, txt = 1.0 / S.cam_hz, "1/%d (the camera's cap)" % round(S.cam_hz)
            d["rows"].append(["Turning", "median %.0f°/s" % med + (" · smear %.0f px at %s" % (med * PX_PER_DEG * sec, txt) if sec else " · shutter on %s" % txt), ""])
        n = c.get("dial_changes", 0)
        d["rows"].append(["Camera dials", "not touched" if not n else "%d change%s · written to face_controls.log" % (n, "" if n == 1 else "s"), "" if not n else "warn"])
        seen = sorted(c.get("warn_seen") or [])
        if seen: d["rows"].append(["Warnings seen", ", ".join(seen), "warn"])
        d["rows"].append(["Coverage", "needs the solve after the stop · not built yet", ""])
        if kind == "warn" and why: d["rows"].insert(0, ["Warning", why.split("   (")[0], "warn"])
    else:
        if why: d["rows"].append(["Why", why, "bad"])
        for b in ((log or {}).get("bangs") or [])[:4]:
            if b and b not in why: d["rows"].append(["", b[:110], ""])
    if not c.get("stop_asked") and kind in ("ok", "warn"):
        d["rows"].append(["Ended", "not from this screen (another window, or by itself)", "warn"])
    d["rows"] = d["rows"][:9]
    return d

def track_capture(now, procs, feed):
    pid = cap_pid()
    if pid and not S.cap:
        byface = bool(S.launch and S.launch["what"] == "capture" and now - S.launch["t"] < 30 and not S.launch.get("seen"))
        if byface: S.launch["seen"] = True
        try: t_lock = os.path.getmtime(os.path.join(CAPLOCK, "pid"))          # when the capture truly began (the switch reads the same)
        except Exception: t_lock = now
        S.cap = {"pid": pid, "t_seen": now, "t_lock": min(now, t_lock), "by_face": byface, "log": S.launch["log"] if byface else None, "bag": None, "t_bag": None,
                 "stop_asked": None, "gyro": [], "warn_seen": set(), "size": 0, "size_t": 0.0, "grow_t": now, "clock_jump": None,
                 "clock_unset": S.clock["synced"] is False, "dial_changes": 0}
        S.done = None; S.note = None; S.closing = None
        if S.diag and not S.diag["running"]: S.diag = None
        ev("capture seen (process %d, %s)" % (pid, "started here" if byface else "started elsewhere"))
    c = S.cap
    if c and pid:
        if not c["bag"]:
            try:
                bf = os.path.join(CAPLOCK, "bag")
                c["bag"] = open(bf).read().strip() or None
                if c["bag"]:
                    c["t_bag"] = os.path.getmtime(bf); c["grow_t"] = now; ev("recording began: %s" % c["bag"])
                    own = os.path.join(LOGDIR, "face_capture_last.log")           # a face that was restarted finds its own log again
                    if not c["log"] and any(c["bag"] in l for l in tail_lines(own, 80)): c["log"] = own
            except Exception:
                pass
        if c["bag"]:
            c["recorder"] = bool(find("recorder", procs))
            if now - c["size_t"] >= 1.0:
                c["size_t"] = now; sz = dir_size(c["bag"])
                if sz > c["size"]: c["size"] = sz; c["grow_t"] = now
            if feed and feed.get("gyro_dps") is not None and now - c["t_bag"] > REC_LEAD + STILL_S and not c["stop_asked"]:
                c["gyro"].append(feed["gyro_dps"])
                if len(c["gyro"]) > 20000: c["gyro"] = c["gyro"][::2]
            if os.path.isdir(STOPLOCK) and not c["stop_asked"]: c["stop_asked"] = now      # STOP RIG is ending it
    if c and not pid:
        S.closing = {"cap": c, "t": now}; S.cap = None
        ev("capture script has let go of its lock")
    cl = S.closing
    if cl:
        res = None
        try:
            if os.path.getmtime(RESULT) >= cl["cap"]["t_seen"] - 2:
                res = open(RESULT).read().splitlines()
        except Exception:
            pass
        if res:
            S.done = build_done(cl["cap"], res[0] if res else "", res[1] if len(res) > 1 else ""); S.closing = None
            ev("capture reported: %s" % (res[0] if res else "?"))
        elif now - cl["t"] > 45:
            S.done = build_done(cl["cap"], "", ""); S.closing = None
            ev("capture gave no report within 45 s")
    L = S.launch
    if L and L["what"] == "capture" and not L.get("seen") and L["proc"].poll() is not None and now - L["t"] > 1.5:
        L["seen"] = True                                                       # it ended without ever holding the lock
        res = None
        try:
            if os.path.getmtime(RESULT) >= L["t"] - 1: res = open(RESULT).read().splitlines()
        except Exception:
            pass
        fake = {"log": L["log"], "bag": "", "stop_asked": True}
        if res: S.done = build_done(fake, res[0], res[1] if len(res) > 1 else "")
        else:
            S.done = {"kind": "bad", "title": "THE CAPTURE DID NOT START", "sub": "", "bag": "", "t": now,
                      "rows": [["", x.strip("=! ").strip()[:110], ""] for x in tail_lines(L["log"], 6) if x.strip()][:6]}
        ev("capture did not start: %s" % S.done["title"])

def phase_now(now):
    d = S.diag
    if d: return "diag"
    c = S.cap
    if c:
        if not c["bag"]: return "closing" if c["stop_asked"] else "pre"
        t = now - c["t_bag"]
        if c["stop_asked"] or (not c.get("recorder", True) and t > 6): return "closing"
        return "still" if t < REC_LEAD + STILL_S else "rec"
    if S.closing: return "closing"
    L = S.launch
    if L and L["what"] == "capture" and not L.get("seen"): return "pre"
    if S.busy: return S.busy["what"]
    if S.done: return "done"
    return "setup"

# =============================================================================
# Warnings.  Seen only, never acted on by this file: the operator decides.
# =============================================================================
NAMES = {"cam": "CAMERA", "lidar": "LIDAR", "imu": "IMU"}

def assess_streams(now, procs, feed, phase):
    """per stream: ok | silent (not yet checked) | stopped (a fresh feed heard nothing either) | off | wait"""
    cam_p, lid_p = find("camera", procs), find("lidar", procs)
    for k, running in (("camera", bool(cam_p)), ("lidar", bool(lid_p))):
        if running and k not in S.since: S.since[k] = now
        if not running: S.since.pop(k, None)
    recording = phase in ("still", "rec")
    quiet = bool(S.busy) or os.path.isdir(STOPLOCK) or bool(S.diag and S.diag["running"]) or S.exiting or now < S.quiet_until
    # the camera program going away by itself (not by STOP RIG, START RIG, RESET or the exit)
    if S.prev_cam and not cam_p and not quiet and not S.cam_lost:
        S.cam_lost = now; ev("the camera program is no longer running, and nothing here stopped it")
    if cam_p: S.cam_lost = None
    S.prev_cam = bool(cam_p)
    exp = {"cam": (bool(cam_p) and now - S.since.get("camera", now) > GRACE_S) or recording or bool(S.cam_lost),
           "lidar": (bool(lid_p) and now - S.since.get("lidar", now) > GRACE_S * 1.5) or recording}
    exp["imu"] = exp["lidar"]
    S.cam_expected = exp["cam"] and not quiet
    out = {}
    feed_ok = feed is not None
    young = (not feed_ok) or feed["up"] < 3.0
    for k in ("cam", "lidar", "imu"):
        f = (feed or {}).get(k) or {}
        if feed_ok and f.get("age") is not None: S.last_seen[k] = now - f["age"]   # kept across a change of feed
        st = {"hz": f.get("hz") if feed_ok else None, "age": f.get("age") if feed_ok else None,
              "ago": (round(now - S.last_seen[k], 1) if k in S.last_seen else None)}
        program = cam_p if k == "cam" else lid_p
        if quiet or not exp[k]:
            st["state"] = "ok" if (feed_ok and f.get("age") is not None and f["age"] <= SILENT_S) else ("off" if not program else "wait")
            S.sil.pop(k, None)
        elif not feed_ok or (young and (f.get("age") is None or f["age"] > SILENT_S)):
            st["state"] = "wait"                                               # the listener itself is not ready: say nothing new yet
            if k in S.sil: st["state"] = "stopped" if S.sil[k]["confirmed"] else "silent"
        elif f.get("age") is not None and f["age"] <= SILENT_S:
            st["state"] = "ok"; S.sil.pop(k, None)
        else:
            e = S.sil.get(k)
            if not e:
                e = S.sil[k] = {"since": now, "feed": feed["pid"], "confirmed": False}
                ev("%s: nothing for %.0f s. Checking with a fresh listener before believing it." % (NAMES[k], SILENT_S))
            if not e["confirmed"]:
                if k == "cam" and not cam_p: e["confirmed"] = True             # its program is not running: nothing to check
                elif feed["pid"] != e["feed"] and feed["up"] >= 3.0: e["confirmed"] = True
                if e["confirmed"]: ev("%s STOPPED: confirmed (a fresh listener hears nothing either)" % NAMES[k])
            st["state"] = "stopped" if e["confirmed"] else "silent"
        out[k] = st
    # one fresh feed serves every stream that is waiting for its check
    if any((not e["confirmed"]) and S.feed and e["feed"] == S.feed.pid for e in S.sil.values()) and now - S.feed_t > 3.0:
        feed_start("checking a silence")
    return out, bool(cam_p), bool(lid_p)

def warnings_now(now, phase, streams, feed, cam_on):
    w = []
    recording = phase in ("still", "rec")
    for k in ("cam", "lidar", "imu"):
        st = streams[k]
        if st["state"] in ("silent", "stopped"):
            sure = st["state"] == "stopped"
            age = st["ago"]
            if k == "cam":
                detail = ("the camera program is not running" if not cam_on else
                          ("no photo for %.0f s" % age if age is not None else "no photo yet")) if sure else "checking the display's own listener first"
                w.append({"id": "cam", "level": "red", "title": "CAMERA STOPPED", "detail": detail, "reset": True, "ready": sure})
            else:
                w.append({"id": k, "level": "red", "title": "%s STOPPED" % NAMES[k],
                          "detail": ("nothing for %.0f s" % age if age is not None else "nothing yet") if sure else "checking the display's own listener first",
                          "reset": False, "ready": sure})
    c = S.cap
    if c and c.get("bag") and recording:
        if now - c["t_bag"] > 8 and now - c["grow_t"] > 5:
            w.append({"id": "grow", "level": "red", "title": "THE RECORDING IS NOT GROWING", "detail": "nothing written for %.0f s" % (now - c["grow_t"])})
        j = c.get("clock_jump")
        if j: w.append({"id": "clockjump", "level": "red", "title": "THE CLOCK JUMPED", "detail": "%+.0f s at +%.0f s into the recording" % (j["by"], j["at"])})
    if feed and streams["cam"]["state"] == "ok" and phase in ("still", "rec", "setup", "done"):
        per = [x for x in (feed["cam"].get("per_s") or []) if x is not None]
        if len(per) >= 6 and min(per[:-1]) > 0:
            usual = sorted(per[:-1])[len(per[:-1]) // 2]
            if usual >= 10 and abs(per[-1] - usual) > 6:
                w.append({"id": "unsteady", "level": "amber", "title": "CAMERA UNSTEADY", "detail": "%d photos in the last second, usually %d" % (per[-1], usual)})
    if feed and streams["cam"]["state"] == "ok" and S.cam_expected and feed["up"] >= 4.0:
        sec, _ = shutter_now(S.ctrls if "_error" not in S.ctrls else {})
        line = min(WEAK_HZ, 0.8 / sec) if sec else WEAK_HZ                   # a long shutter slows the camera rightly
        hz = feed["cam"].get("hz") or 0
        if hz < line:
            w.append({"id": "weak", "level": "red", "title": "CAMERA WEAK", "detail": "%.0f photos a second · under %.0f the camera gate says do not capture" % (hz, line)})
    mb = S.mem["mb"]
    if mb is not None and mb < MEM_AMBER_MB:
        w.append({"id": "mem", "level": "red" if mb < MEM_RED_MB else "amber", "title": "MEMORY LOW", "detail": "%.0f MB free · on 09-22 the camera died at 198 MB" % mb})
    if S.feed is None or (feed is None and now - S.feed_t > 6):
        w.append({"id": "feed", "level": "amber", "title": "READINGS LOST", "detail": "the display's listener is being restarted · a recording is not affected"})
    for kind, c_ in (("jetson", S.heat["jetson"]), ("l2", (feed or {}).get("l2_temp"))):
        b = band(kind, c_)
        if b in ("a", "r"):
            w.append({"id": "heat_" + kind, "level": "red" if b == "r" else "amber", "title": "%s HOT" % ("JETSON" if kind == "jetson" else "L2"), "detail": "%.0f °C" % c_})
    if S.ssd["mounted"] is False:
        w.append({"id": "ssd", "level": "red", "title": "THE SSD IS NOT MOUNTED", "detail": "%s · a capture would go to the small card" % DATA})
    elif S.ssd["gb"] is not None and S.ssd["gb"] < SSD_AMBER_GB:
        w.append({"id": "ssd", "level": "red" if S.ssd["gb"] < SSD_RED_GB else "amber", "title": "SSD NEARLY FULL", "detail": "%.0f GB free" % S.ssd["gb"]})
    if S.clock["synced"] is False and phase in ("setup", "pre"):
        w.append({"id": "clock", "level": "amber", "title": "THE CLOCK IS NOT SET", "detail": "no network time yet · times in a capture now would be wrong"})
    w.sort(key=lambda x: 0 if x["level"] == "red" else 1)
    if c and recording:
        for x in w:
            if x["level"] == "red" and x.get("ready", True): c["warn_seen"].add(x["title"].lower())
    return w

# =============================================================================
# The monitor: one loop, four times a second, builds what the page shows
# =============================================================================
V4L = threading.Lock()                           # one talk with the camera's dials at a time


def slow_readings(now):
    """in a thread of its own, never under the state lock: a camera that makes v4l2-ctl hang must not freeze the page"""
    if now - S.ctrls_t >= 1.0:
        with V4L:
            c = v4l2_list()
        S.ctrls_t = time.time(); S.ctrls = c
        if "_error" not in c:
            S.ctrls_good = c
    if now - S.heat["t"] >= 1.0:
        S.heat = {"jetson": jetson_temp(), "t": now}
    if now - S.mem["t"] >= 2.0:
        S.mem = {"mb": mem_avail_mb(), "t": now}
    if now - S.ssd["t"] >= 5.0:
        m = os.path.ismount(DATA) or os.environ.get("RIGFACE_DATA_ANY") == "1" and os.path.isdir(DATA)
        gb = None
        if m:
            try:
                st = os.statvfs(DATA); gb = st.f_bavail * st.f_frsize / 1e9
            except Exception:
                pass
        S.ssd = {"gb": gb, "mounted": bool(m), "t": now}
    if now - S.clock["t"] >= 5.0:
        S.clock["t"] = now
        try:
            o = subprocess.run(["timedatectl", "show", "-p", "NTPSynchronized", "--value"], capture_output=True, text=True, timeout=4).stdout.strip()
            S.clock["synced"] = True if o == "yes" else (False if o == "no" else None)
        except Exception:
            S.clock["synced"] = None
    try:
        if os.path.exists(DEV) and S.dev_real is None: S.dev_real = os.path.realpath(DEV)
    except Exception:
        pass

def clock_watch(now):
    off = time.time() - time.monotonic()
    c = S.cap
    if c and c.get("t_bag") and "mono_bag" not in c:
        c["mono_bag"] = time.monotonic() - max(0.0, time.time() - c["t_bag"])
    if S.off_prev is not None and abs(off - S.off_prev) > 1.0:
        by = off - S.off_prev
        S.clock["jump"] = {"by": by, "t": now}
        if c and c.get("t_bag") and not c.get("clock_jump"):
            c["clock_jump"] = {"by": by, "at": time.monotonic() - c["mono_bag"]}
        ev("THE CLOCK JUMPED by %+.1f s" % by)
    S.off_prev = off

def watch_busy(now):
    b = S.busy
    if not b: return
    rc = b["proc"].poll(); txt = "\n".join(tail_lines(b["log"], 80)); S.quiet_until = now + 3.0
    if b["what"] == "start_rig":
        if "COMPRESSED BRINGUP DONE" in txt:
            S.busy = None; S.note = {"level": "ok", "text": "rig started: both sensors answered", "t": now}; ev("START RIG: done"); feed_start("after START RIG")
        elif rc is not None or now - b["t"] > 180:
            why = next((l.strip("!# ").strip() for l in txt.splitlines() if l.strip().startswith("!!!") or "REFUSED" in l or "already in progress" in l), "") or last_marked(b["log"]) or "it ended without saying why"
            S.busy = None; S.note = {"level": "bad", "text": "START RIG DID NOT COMPLETE: " + why[:80], "t": now}; ev("START RIG failed: " + why); feed_start("after START RIG")
    elif b["what"] == "stop_rig":
        if rc is not None or now - b["t"] > 300:
            clean = "# STOPPED" in txt and "NOT CLEAN" not in txt
            S.busy = None; S.cam_lost = None
            S.note = {"level": "ok" if clean else "bad", "text": "rig stopped: nothing is left running" if clean else "STOP RIG: NOT CLEAN · " + (last_marked(b["log"]) or "read face_stop_last.log")[:60], "t": now}
            ev("STOP RIG: " + ("clean" if clean else "NOT CLEAN")); feed_start("after STOP RIG")

def build_snapshot(now):
    with S.lock:
        S.kids = [p for p in S.kids if p.poll() is None]                       # reap
        if (S.feed is None or S.feed.poll() is not None) and now - S.feed_t > 4 and not S.exiting:
            feed_start("it was not running")
        feed = feed_read()
        if feed is None and S.feed and now - S.feed_t > 8 and not S.exiting:
            feed_start("it had gone quiet")
        if now - S.procs_t >= 0.5:                                             # twice a second is enough, and half the work
            S.procs = scan_procs(); S.procs_t = now
        procs = S.procs
        clock_watch(now); watch_busy(now)
        lv = (feed or {}).get("l2view") or {}
        if lv.get("mode") == "room" and now - S.room_log_t >= 10:
            S.room_log_t = now
            ev("room tile: %s points kept of %s taken, %s cells%s, gather %s ms, draw %s ms, every %s point drawn, solve heard %s s ago"
               % (commas(lv.get("points", 0)), commas(lv.get("taken", 0)), commas(lv.get("cells", 0)), " (FULL)" if lv.get("capped") else "",
                  lv.get("room_ms"), feed.get("l2_ms"), feed.get("l2_stride"), lv.get("solve_age")))
        track_capture(now, procs, feed)
        if S.note and S.note["level"] == "ok" and now - S.note["t"] > 8: S.note = None
        phase = phase_now(now)
        streams, cam_on, rig_up = assess_streams(now, procs, feed, phase)
        warn = [] if phase == "diag" else warnings_now(now, phase, streams, feed, cam_on)
        c = S.cap
        sec, sh_txt = shutter_now(S.ctrls if "_error" not in S.ctrls else {})
        g = (feed or {}).get("gyro_dps")
        # 12-05, seen on the rig: past about 1/24 s the camera caps its shutter and slows to about 24 a second. A frame cannot be
        # exposed for longer than it lasts, so the smear is worked out on the shorter of the set shutter and the frame time.
        chz = streams["cam"].get("hz") if streams["cam"]["state"] == "ok" else None
        S.cam_hz = chz
        # (15 % of room: at 1/30 s set the camera gives 31.4 to 32 a second, a frame a shade shorter than the shutter; that is not a cap)
        cap = int(round(chz)) if (sec and chz and chz > 1 and sec > 1.15 / chz) else None
        if cap: sec, sh_txt = 1.0 / chz, "1/%d" % cap
        pst, pdiff = profile_state(S.ctrls)
        snap = {"v": VERSION, "t": now, "phase": phase, "rig_up": rig_up, "cam_on": cam_on, "busy": S.busy["what"] if S.busy else None,
                "streams": streams, "feed_ok": feed is not None, "gyro_dps": g, "l2view": (feed or {}).get("l2view"), "shutter": sh_txt, "shutter_cap": cap,
                "smear_px": (round(g * PX_PER_DEG * sec, 1) if (g is not None and sec) else None),
                "heat": {"jetson": {"c": S.heat["jetson"], "band": band("jetson", S.heat["jetson"])},
                         "l2": {"c": (feed or {}).get("l2_temp"), "band": band("l2", (feed or {}).get("l2_temp"))}},
                "ssd": {"gb": S.ssd["gb"], "mounted": S.ssd["mounted"]},
                "mem": {"mb": S.mem["mb"], "band": ("na" if S.mem["mb"] is None else ("r" if S.mem["mb"] < MEM_RED_MB else ("a" if S.mem["mb"] < MEM_AMBER_MB else "")))},
                "others": also_running(procs),
                "clock": {"synced": S.clock["synced"], "jumped": bool(S.clock["jump"] and now - S.clock["jump"]["t"] < 120)},
                "profile": {"state": pst, "differs": pdiff}, "ctrls": S.ctrls, "ctrls_age": round(now - S.ctrls_t, 1), "warn": warn, "note": S.note,
                "done": S.done, "diag": S.diag, "cap": None, "what": ""}
        if c:
            t = (now - c["t_bag"]) if c.get("t_bag") else None
            snap["cap"] = {"bag": c["bag"], "name": os.path.basename(c["bag"]) if c["bag"] else None, "elapsed": t,
                           "still_left": (max(0, min(STILL_S, int(math.ceil(REC_LEAD + STILL_S - t)))) if t is not None else None),
                           "can_stop": now - c["t_lock"] >= TAP_GUARD and not c["stop_asked"], "by_face": c["by_face"]}
        # the line beside the pill
        if phase == "setup":   snap["what"] = ("rig up · not recording" if rig_up else "rig not up") + ("" if cam_on else " · camera off") + ((" · ALSO RUNNING: " + ", ".join(snap["others"])) if snap["others"] else "")
        elif phase == "pre":   snap["what"] = (last_marked(c["log"]) if c and c.get("log") else "") or "checking that the sensors answer"
        elif phase in ("still", "rec"): snap["what"] = "%s · %s" % (snap["cap"]["name"], os.path.dirname(c["bag"]))
        elif phase == "closing":
            cc = c or (S.closing or {}).get("cap") or {}
            snap["what"] = (last_marked(cc["log"]) if cc.get("log") else "") or "closing the bag · do not power off"
        elif phase in ("start_rig", "stop_rig"): snap["what"] = last_marked(S.busy["log"]) or "working"
        elif phase == "done":  snap["what"] = (S.done or {}).get("sub", "")
        elif phase == "diag":  snap["what"] = "camera diagnostic · run by RESET"
        S.snap = snap

def slow_loop():
    while True:
        try:
            slow_readings(time.time())
        except Exception as e:
            ev("SLOW READINGS ERROR: %r" % (e,))
            time.sleep(5)
        time.sleep(0.25)

def monitor():
    last_err = 0.0
    while True:
        t = time.time()
        try:
            build_snapshot(t)
        except Exception as e:
            if t - last_err > 10:
                last_err = t; ev("MONITOR ERROR: %r" % (e,))
                import traceback; traceback.print_exc()
        time.sleep(max(0.05, 0.25 - (time.time() - t)))

# =============================================================================
# The buttons
# =============================================================================
def refuse(why):
    return {"ok": False, "err": why}

def do_start_rig():
    with S.lock:
        if S.busy: return refuse("busy: " + S.busy["what"])
        if S.cap or S.closing or cap_pid(): return refuse("a capture is running")
        if S.diag and S.diag["running"]: return refuse("the diagnostic is running")
        if find("lidar"): return refuse("the rig is already up")
        if not os.path.isfile(SCRIPT["start_rig"]): return refuse("%s is not there" % SCRIPT["start_rig"])
        S.note = None; S.done = None; S.diag = None; S.cam_lost = None
        S.busy = launch("start_rig", "face_start_last.log")
        return {"ok": True}

def do_stop_rig():
    with S.lock:
        if S.busy: return refuse("busy: " + S.busy["what"])
        if S.diag and S.diag["running"]: return refuse("the diagnostic is running")
        if not os.path.isfile(SCRIPT["stop_rig"]): return refuse("%s is not there" % SCRIPT["stop_rig"])
        S.note = None; S.diag = None
        S.busy = launch("stop_rig", "face_stop_last.log")
        return {"ok": True}

def do_capture():
    with S.lock:
        if S.busy: return refuse("busy: " + S.busy["what"])
        if S.cap or S.closing or cap_pid(): return refuse("a capture is already running")
        if S.diag and S.diag["running"]: return refuse("the diagnostic is running")
        if S.launch and S.launch["what"] == "capture" and not S.launch.get("seen"): return refuse("a capture is starting")
        if not find("lidar"): return refuse("the rig is not up: START RIG first")
        if not os.path.isfile(SCRIPT["capture"]): return refuse("%s is not there" % SCRIPT["capture"])
        S.note = None; S.done = None; S.diag = None
        S.launch = launch("capture", "face_capture_last.log")
        return {"ok": True}

def do_stop(force=False):
    """end the capture the way the CAPTURE switch does: TERM to the capture script, which closes the bag itself"""
    with S.lock:
        pid = cap_pid(); c = S.cap
        if not pid or not c: return refuse("no capture is running")
        if c["stop_asked"]: return {"ok": True, "already": True}
        if not force and time.time() - c["t_lock"] < TAP_GUARD:
            return refuse("ignored: the capture began less than %.0f s ago" % TAP_GUARD)
        try:
            os.kill(pid, 15)
        except OSError as e:
            return refuse("could not signal the capture: %s" % e)
        c["stop_asked"] = time.time()
        ev("STOP: asked the capture script (process %d) to end; it closes the bag" % pid)
        return {"ok": True}

def do_setup():
    with S.lock:
        if S.diag and S.diag["running"]: return refuse("the diagnostic is running")
        S.done = None; S.diag = None; S.note = None
        return {"ok": True}

def do_camera_on():
    with S.lock:
        if S.busy or (S.diag and S.diag["running"]): return refuse("busy")
        if not os.path.isfile(SCRIPT["camera"]): return refuse("%s is not there" % SCRIPT["camera"])
        return {"ok": camera_start("tapped on the face")}

# ---- what the record says can stop the camera, as things this file can look at --------------
def usb_on_bus(vid="0c45", pid="0578"):
    """is the Arducam (0c45:0578) on the USB bus at all? True / False / None (could not look).  Ladder of 09-04."""
    try:
        names = os.listdir(USB_SYS)
    except Exception:
        return None
    for d in names:
        try:
            if open(os.path.join(USB_SYS, d, "idVendor")).read().strip() == vid and \
               open(os.path.join(USB_SYS, d, "idProduct")).read().strip() == pid:
                return True
        except Exception:
            pass
    return False

def mem_avail_mb():
    try:
        for line in open(MEMINFO):
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) / 1024.0
    except Exception:
        pass
    return None

def holders(path):
    """which processes have the device open (what `fuser` showed on 12-01).  Only one process may stream it."""
    out = []
    try:
        real = os.path.realpath(path)
    except Exception:
        return out
    for pid, a in scan_procs():
        try:
            for fd in os.listdir("/proc/%d/fd" % pid):
                try:
                    if os.readlink("/proc/%d/fd/%s" % (pid, fd)) == real:
                        out.append(os.path.basename(a[1]) if len(a) > 1 and os.path.basename(a[0]).startswith("python") else os.path.basename(a[0])); break
                except OSError:
                    pass
        except OSError:
            pass
    return sorted(set(out))

OTHERS = (("rig_kiosk_server.py", "kiosk server"), ("camctl_server.py", "camera pad"), ("overlay_check_node.py", "overlay node"),
          ("colorized_fusion_node.py", "colorized node"), ("rviz2", "rviz"), ("rqt", "rqt"), ("pointlio_mapping", "live solve"))

def also_running(procs=None):
    """other programs known to listen to the camera or to load the Jetson (the 09-05/06 and 09-22 causes)"""
    found = []
    for pid, a in (procs if procs is not None else scan_procs()):
        if os.path.basename(a[0]) in _SKIP: continue
        line = " ".join(a)
        for word, name in OTHERS:
            if word in line and name not in found: found.append(name)
    return found

def camera_listeners():
    """who is subscribed to the camera stream, and how (ros2 topic info -v).  A RELIABLE listener that cannot keep up
    holds the camera back: that is what stopped it 14 s into every capture until 09-06."""
    try:
        o = subprocess.run(["ros2", "topic", "info", "-v", TOPIC["cam"]], capture_output=True, text=True, timeout=15).stdout
    except Exception:
        return None
    subs = []
    for block in o.split("Node name:")[1:]:
        if "Endpoint type: SUBSCRIPTION" not in block: continue
        name = block.strip().splitlines()[0].strip()
        m = re.search(r"Reliability:\s*(\w+)", block)
        subs.append((name, (m.group(1) if m else "?").upper()))
    return subs if ("Subscription count" in o or subs) else None

def camera_last_words():
    """the camera program never reads its own pipeline's errors, so its log is all there is: the last count, or an error"""
    lines = tail_lines(os.path.join(LOGDIR, "camera.log"), 60)
    for l in reversed(lines):
        s = re.sub(r"^\[\w+\]\s*\[[\d.]+\]\s*\[[^\]]*\]:\s*", "", l.strip())
        if not s or s.startswith("[rig_face") or s.startswith("[rig_face_launch"): continue
        m = re.match(r"\[\w+\]\s*\[([\d.]+)\]", l.strip())
        when = time.strftime(" at %H:%M:%S", time.localtime(float(m.group(1)))) if m else ""
        bad = bool(re.search(r"error|traceback|failed|could not|cannot|exception|invalid", s, re.I))
        return (s.strip(". ")[:44] + when), bad
    return "nothing in its log", False

def raw_grab_reason():
    """when the gate's grab fails: the kernel's own word for why (the gate throws that away).  12-01: 'Protocol error'."""
    try:
        g = subprocess.run(["v4l2-ctl", "-d", DEV, "--stream-mmap", "--stream-count=5", "--stream-to=/dev/null"],
                           capture_output=True, text=True, timeout=8)
        txt = g.stdout + g.stderr
    except subprocess.TimeoutExpired:
        return "timeout", ""
    except Exception as e:
        return "unknown", repr(e)
    if g.returncode == 0: return "ok", txt
    if re.search(r"protocol error", txt, re.I): return "eproto", txt
    if re.search(r"busy", txt, re.I): return "busy", txt
    if re.search(r"no such|cannot open|failed to open", txt, re.I): return "absent", txt
    return "refused", txt

# ---- RESET: stop the recording, then find out about the camera --------------------------------
DIAG_ROWS = ["Recording", "Camera program", "Its last words", "Other listeners on the camera", "Camera on USB", "Test grab from the device",
             "Kernel log, last 5 minutes", "Memory free", "Camera restarted", "Dials put back"]
R = {name: i + 1 for i, name in enumerate(DIAG_ROWS)}

def do_reset(again=False):
    with S.lock:
        if S.diag and S.diag["running"]: return refuse("the diagnostic is already running")
        if S.busy: return refuse("busy: " + S.busy["what"])
        keep = S.diag["rows"][0] if (again and S.diag) else None
        S.diag = {"running": True, "t": time.time(), "rows": [[i + 1, t, "", ""] for i, t in enumerate(DIAG_ROWS)], "verdict": None}
        if keep: S.diag["rows"][0] = keep
        S.sil.clear()
        threading.Thread(target=diag_run, args=(not again,), daemon=True).start()
        ev("RESET tapped" if not again else "CHECK AGAIN tapped")
        return {"ok": True}

def _wait(cond, limit, step=0.25):
    t = time.time()
    while time.time() - t < limit:
        if cond(): return True
        time.sleep(step)
    return cond()

def diag_run(first):
    d = S.diag
    def row(name, res, cls, text=None):
        i = R[name]
        d["rows"][i - 1][2] = res; d["rows"][i - 1][3] = cls
        if text: d["rows"][i - 1][1] = text
    facts = {}
    try:
        # 1. the recording: closed by the capture script itself, as STOP does
        if first:
            if cap_pid():
                row("Recording", "closing the bag…", "wait", "Recording being closed")
                do_stop(force=True)
                _wait(lambda: not cap_pid(), 150)
                _wait(lambda: S.closing is None and S.cap is None, 50)
            elif S.closing:
                row("Recording", "closing the bag…", "wait", "Recording being closed")
                _wait(lambda: S.closing is None, 50)
            dn = S.done
            if cap_pid():
                row("Recording", "NOT closed after 150 s", "bad", "Recording"); facts["rec"] = "stuck"
            elif dn and time.time() - dn["t"] < 300:
                bits = []
                if dn.get("dur"): bits.append("%.0f s" % dn["dur"])
                if dn.get("cam_span") is not None: bits.append("photos for %.0f s" % dn["cam_span"])
                bits.append(dn["title"].lower())
                row("Recording", " · ".join(bits), {"ok": "ok", "warn": "warn"}.get(dn["kind"], "bad"), "Recording closed"); facts["rec"] = dn["kind"]
            else:
                row("Recording", "none was running", "ok", "Recording"); facts["rec"] = "none"
        # 2. the camera program: how it stood.  3. its last words.  4. who else listens.  Then stop it (the grab needs the device free)
        feed = feed_read(); age = ((feed or {}).get("cam") or {}).get("age")
        running = bool(find("camera"))
        delivering = running and age is not None and age <= SILENT_S
        snap_dials = {n: c["value"] for n, c in (S.ctrls_good or {}).items() if "value" in c and not c.get("inactive") and n not in NEVER_WRITTEN}
        owners = {n: c["value"] for n, c in (S.ctrls_good or {}).items() if n in ("auto_exposure",) and "value" in c}   # v0.1.8: white balance is not put back
        words, words_bad = camera_last_words()
        row("Its last words", words, "bad" if words_bad else "")
        row("Other listeners on the camera", "asking…", "wait")
        subs = camera_listeners(); procs_other = also_running()
        mine = "rig_face_feed"
        if subs is None:
            facts["reliable"] = []
            row("Other listeners on the camera", ("could not ask · running: " + ", ".join(procs_other)) if procs_other else "could not ask · none seen running", "warn" if procs_other else "")
        else:
            other = [(n, r) for (n, r) in subs if n != mine and "rosbag" not in n and "recorder" not in n]
            facts["reliable"] = [n for (n, r) in other if r == "RELIABLE"]
            txt = ", ".join("%s (%s)" % (n, "reliable" if r == "RELIABLE" else "best effort") for n, r in other) or "none but this display"
            row("Other listeners on the camera", txt[:48], "warn" if facts["reliable"] else "ok")
            ev("camera listeners: %s; also running: %s" % (subs, procs_other))
        camera_stop("RESET diagnostic")
        facts["was"] = "delivering" if delivering else ("silent" if running else "gone")
        row("Camera program", {"delivering": "was running and delivering · stopped", "silent": "was running, SILENT · stopped", "gone": "was NOT running"}[facts["was"]],
            "ok" if delivering else "bad")
        # 5. the camera on USB: on the bus at all (0c45:0578)?  its name /dev/arducam?  did it move (09-27)?
        before = S.dev_real; bus = usb_on_bus()
        if os.path.exists(DEV):
            real = os.path.realpath(DEV); S.dev_real = real
            moved = before and real != before
            facts["usb"] = "moved" if moved else "found"
            row("Camera on USB", "on the bus · moved %s → %s" % (os.path.basename(before), os.path.basename(real)) if moved else "on the bus · %s" % os.path.basename(real), "warn" if moved else "ok")
        elif bus is False:
            facts["usb"] = "offbus"; row("Camera on USB", "NOT ON THE USB BUS", "bad")
        else:
            facts["usb"] = "noname"; row("Camera on USB", "on the bus, but no %s" % os.path.basename(DEV) if bus else "no %s" % os.path.basename(DEV), "bad")
        # 6. a test grab straight from the device: the Pre-Flight gate (09-27), then the kernel's own reason if it fails
        row("Test grab from the device", "grabbing…", "wait")
        if facts["usb"] == "offbus":
            facts["grab"] = "none"; row("Test grab from the device", "nothing to grab from", "bad")
        else:
            try:
                env = dict(os.environ, CAM_EXPECT=DEV)
                g = subprocess.run(["bash", SCRIPT["gate"]], capture_output=True, text=True, timeout=90, env=env)
                ev("camera gate said (exit %d): %s" % (g.returncode, " | ".join(g.stdout.strip().splitlines()[-3:])))
                m = re.search(r"\((\d+) frames\)", g.stdout)
                if g.returncode == 0:
                    facts["grab"] = "ok"; row("Test grab from the device", "%s of %s frames" % (m.group(1), m.group(1)) if m else "frames delivered", "ok")
                elif "CAM_DEV=" in g.stdout:
                    facts["grab"] = "elsewhere"; row("Test grab from the device", "delivers on %s, not through %s" % (os.path.basename(re.search(r"CAM_DEV=(\S+)", g.stdout).group(1)), os.path.basename(DEV)), "bad")
                elif g.returncode == 1:
                    why, txt = raw_grab_reason(); ev("raw grab: %s %s" % (why, " | ".join(txt.strip().splitlines()[-3:])))
                    if why == "eproto":
                        facts["grab"] = "eproto"; row("Test grab from the device", "NO FRAMES · USB protocol error", "bad")
                    elif why == "busy":
                        who = holders(DEV); facts["grab"] = "busy"; facts["holder"] = ", ".join(who) or "not found"
                        row("Test grab from the device", ("BUSY · held by %s" % facts["holder"])[:48], "bad")
                    elif why == "ok":
                        facts["grab"] = "ok"; row("Test grab from the device", "frames on the second try", "warn")
                    else:
                        facts["grab"] = "none"; row("Test grab from the device", "NO FRAMES" + (" · no answer in 8 s" if why == "timeout" else ""), "bad")
                else:
                    facts["grab"] = "unknown"; row("Test grab from the device", "the test could not be run", "warn")
            except Exception as e:
                facts["grab"] = "unknown"; row("Test grab from the device", "the test could not be run", "warn"); ev("camera gate could not be run: %r" % (e,))
        # 7. the kernel's own log
        try:
            j = subprocess.run(["journalctl", "-k", "-b", "--no-pager", "--since", "-5min"], capture_output=True, text=True, timeout=15)
            lines = [l for l in j.stdout.splitlines() if re.search(r"usb|uvc|xhci", l, re.I)]
            if j.returncode != 0 or re.search(r"not seeing messages|insufficient permission", j.stderr, re.I):
                facts["kern"] = "unread"; row("Kernel log, last 5 minutes", "could not be read", "warn")
            else:
                gone = sum(1 for l in lines if re.search(r"disconnect", l, re.I))
                back = sum(1 for l in lines if re.search(r"new .*usb device|uvcvideo.*found", l, re.I))
                errs = sum(1 for l in lines if re.search(r"error|reset|fail", l, re.I))
                if gone and back:   facts["kern"] = "bounce"; row("Kernel log, last 5 minutes", "USB dropped, came back", "warn")
                elif gone:          facts["kern"] = "dropped"; row("Kernel log, last 5 minutes", "USB dropped, NOT back", "bad")
                elif errs:          facts["kern"] = "errors"; row("Kernel log, last 5 minutes", "%d USB error line%s" % (errs, "" if errs == 1 else "s"), "warn")
                else:               facts["kern"] = "clean"; row("Kernel log, last 5 minutes", "nothing about USB", "ok")
                for l in lines[-12:]: ev("kernel: " + l[-160:])
        except Exception as e:
            facts["kern"] = "unread"; row("Kernel log, last 5 minutes", "could not be read", "warn"); ev("kernel log could not be read: %r" % (e,))
        # 8. memory (09-22: the camera died with 198 MB free while a browser held 3 GB)
        mb = mem_avail_mb(); facts["mem_low"] = mb is not None and mb < MEM_RED_MB
        row("Memory free", "could not be read" if mb is None else ("%.1f GB" % (mb / 1024.0) if mb >= 1000 else "%.0f MB" % mb),
            "" if mb is None else ("bad" if mb < MEM_RED_MB else ("warn" if mb < MEM_AMBER_MB else "ok")))
        # 9. start the camera program again, if the device answered
        if facts["grab"] in ("ok", "unknown") and facts["usb"] in ("found", "moved"):
            row("Camera restarted", "starting…", "wait")
            camera_start("RESET diagnostic")
            def photos():
                f = feed_read(); c = (f or {}).get("cam") or {}
                return c.get("age") is not None and c["age"] < 1.0 and (c.get("hz") or 0) > 5
            if _wait(photos, 20):
                time.sleep(1.5); f = feed_read()
                facts["restart"] = "ok"; row("Camera restarted", "%.1f photos a second" % ((f or {}).get("cam", {}).get("hz") or 0), "ok")
            else:
                w2, bad2 = camera_last_words()
                facts["restart"] = "silent"; row("Camera restarted", "started, but NO PHOTOS after 20 s", "bad"); row("Its last words", w2, "bad" if bad2 else "")
        else:
            facts["restart"] = "skipped"; row("Camera restarted", "not tried: the device does not deliver", "")
        # 10. the dials as they stood (the camera program starts from the SAVED profile)
        if facts["restart"] == "ok" and snap_dials:
            now_c = v4l2_list(); put = 0
            if "_error" not in now_c:
                for n in list(owners) + [k for k in snap_dials if k not in owners]:
                    want = snap_dials.get(n, owners.get(n))
                    if n in now_c and want is not None and now_c[n].get("value") != want:
                        _raw_set(n, want); put += 1
                S.ctrls = v4l2_list(); S.ctrls_t = time.time()
                if "_error" not in S.ctrls: S.ctrls_good = S.ctrls
                row("Dials put back", "as they stood before" + (" (%d put back)" % put if put else ""), "ok")
            else:
                row("Dials put back", "the camera does not answer for its dials", "bad")
        else:
            row("Dials put back", "nothing to do" if facts["restart"] != "ok" else "none known from before: saved profile in use", "")
        # the verdict: each one is a cause the record already holds, with the remedy that was proven for it
        ok = facts["restart"] == "ok"
        if facts["usb"] == "offbus":
            v = ("bad", "THE CAMERA IS NOT ON THE USB BUS", "The Jetson does not see it at all: plug, cable or power. Seat the camera's USB plug again, then tap CHECK AGAIN.")
        elif facts["grab"] == "eproto":
            v = ("bad", "THE CAMERA IS SEEN BUT CANNOT STREAM", "USB protocol error: on 09-30 and 12-01 this was the cable run. No extension, the camera's cable straight into the Jetson, then CHECK AGAIN. A replug alone did not cure it.")
        elif facts["grab"] == "busy":
            v = ("bad", "ANOTHER PROGRAM HOLDS THE CAMERA", "Held by: %s. Only one program may stream it. Tap SET UP, then STOP RIG (it clears the old camera programs), then START RIG." % facts.get("holder", "?"))
        elif facts["grab"] == "elsewhere" or facts["usb"] == "noname":
            v = ("bad", "THE CAMERA MOVED AND ITS NAME DID NOT FOLLOW", "It is on the bus, but not where the rig looks for it. UNPLUG and REPLUG its USB, then CHECK AGAIN. (With a keyboard: sudo udevadm trigger.)")
        elif facts["grab"] == "none":
            v = ("bad", "THE CAMERA IS ON THE BUS BUT DELIVERS NOTHING", "The stall of 09-05: a restart of the program does not clear it. UNPLUG THE CAMERA'S USB, wait 3 seconds, PLUG IT IN again. Then tap CHECK AGAIN.")
        elif not ok:
            v = ("bad", "THE DEVICE DELIVERS, THE CAMERA PROGRAM DOES NOT", "Its last words are in line 3. Tap SET UP, then STOP RIG, then START RIG.")
        elif facts["usb"] == "moved" or facts["kern"] == "bounce":
            v = ("warn", "THE CAMERA RE-CONNECTED ITSELF ON USB", "The 09-27 fault: the running program does not follow the move. Restarted, and delivering again. If it happens again, look at the cable.")
        elif facts["was"] == "silent":
            v = ("warn", "THE CAMERA PROGRAM HAD STOPPED DELIVERING", "Restarted, and delivering again. The kernel log does not say why.")
        elif facts["was"] == "gone":
            v = ("warn", "THE CAMERA PROGRAM HAD ENDED", "Started again, and delivering. What it last said is in line 3.")
        else:
            v = ("ok", "NOTHING WRONG FOUND WITH THE CAMERA", "It was delivering, and it is delivering again after the restart.")
        extra = ""
        if facts.get("reliable"): extra += " A RELIABLE listener was on the camera (%s): the 09-06 cause. Close it before the next take." % ", ".join(facts["reliable"])[:60]
        if facts.get("mem_low"): extra += " MEMORY IS LOW: on 09-22 that alone stopped the camera."
        if facts.get("rec") in ("ok", "warn") and v[0] != "bad": extra += " The take is kept: the clap times it on the station."
        if extra and v[0] == "ok": v = ("warn", v[1], v[2])
        d["verdict"] = {"cls": v[0], "title": v[1], "text": v[2] + extra}
        ev("diagnostic verdict: %s (%s)" % (v[1], json.dumps(facts, sort_keys=True)))
    except Exception as e:
        d["verdict"] = {"cls": "bad", "title": "THE DIAGNOSTIC ITSELF FAILED", "text": "%r · tap CHECK AGAIN" % (e,)}
        ev("DIAGNOSTIC ERROR: %r" % (e,))
        import traceback; traceback.print_exc()
    finally:
        d["running"] = False

# ---- the way out ------------------------------------------------------------
def _is_face_browser(pid):
    try:
        cmd = open("/proc/%d/cmdline" % pid, "rb").read().replace(b"\0", b" ").decode("utf-8", "replace")
    except Exception:
        return False
    return FACE_PROFILE in cmd

def _finish(stop_camera):
    time.sleep(0.8)
    if stop_camera: camera_stop("the face was closed and the rig is not up")
    feed_stop()
    closed = False
    try:
        pid = int(open(FACE_PIDFILE).read().strip())
        if _is_face_browser(pid):
            os.kill(pid, 15); closed = True
    except Exception:
        pass
    if not closed:
        closed = subprocess.run(["pkill", "-TERM", "-f", "profile [^ ]*%s" % FACE_PROFILE], capture_output=True).returncode == 0
    ev("face closed: browser %s; camera %s; server ending" % ("closed" if closed else "NOT FOUND", "stopped" if stop_camera else "left as it is"))
    os._exit(0)

def do_exit(save):
    with S.lock:
        if S.cap or S.closing or cap_pid(): return refuse("a capture is running: STOP it first")
        if S.busy: return refuse("busy: " + S.busy["what"])
        if S.diag and S.diag["running"]: return refuse("the diagnostic is running")
        res = {"ok": True}
        if save:
            r = save_profile()
            if not r.get("ok"): return refuse("profile NOT saved (%s): the face stays open" % r.get("err", "?"))
        rig = bool(find("lidar")); cam = bool(find("camera"))
        res["rig_up"] = rig; res["camera_stopped"] = cam and not rig
        S.exiting = True
        threading.Thread(target=_finish, args=(res["camera_stopped"],)).start()
        return res

# =============================================================================
# HTTP
# =============================================================================
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, str): body = body.encode()
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        except Exception:
            pass

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._send(200, HTML, "text/html; charset=utf-8")
        elif path == "/state":
            s = dict(S.snap); s["age"] = time.time() - s.get("t", 0)            # the page calls a stale answer what it is
            s["exiting"] = S.exiting                                           # the launcher must not open a page on a server that is ending
            self._send(200, json.dumps(s, default=str))
        elif path in ("/cam.jpg", "/l2.jpg"):
            try:
                p = os.path.join(FDIR, path[1:])
                if time.time() - os.path.getmtime(p) > 3.0: raise OSError("old")
                self._send(200, open(p, "rb").read(), "image/jpeg")
            except Exception:
                self._send(503, b"", "image/jpeg")
        else:
            self._send(404, json.dumps({"err": "not found"}))

    def do_POST(self):
        u = urlparse(self.path); q = parse_qs(u.query); p = u.path
        try:
            if p == "/set" and q.get("ctrl", [""])[0] in NEVER_WRITTEN:
                res = {"ok": False, "err": NO_WB}
            elif p == "/set":
                with V4L:
                    res = apply_set(q.get("ctrl", [""])[0], int(q.get("val", [""])[0]))
                    if res.get("ctrls") and "_error" not in res["ctrls"]:
                        S.ctrls = S.ctrls_good = res["ctrls"]; S.ctrls_t = time.time()
            elif p == "/save":       res = save_profile()
            elif p == "/do/start_rig": res = do_start_rig()
            elif p == "/do/stop_rig":  res = do_stop_rig()
            elif p == "/do/capture":   res = do_capture()
            elif p == "/do/stop":      res = do_stop()
            elif p == "/do/reset":     res = do_reset(False)
            elif p == "/do/again":     res = do_reset(True)
            elif p == "/do/setup":     res = do_setup()
            elif p == "/do/camera_on": res = do_camera_on()
            elif p == "/do/exit":      res = do_exit(q.get("save", ["0"])[0] == "1")
            else:
                self._send(404, json.dumps({"err": "not found"})); return
        except Exception as e:
            res = {"ok": False, "err": "%r" % (e,)}
        if p.startswith("/do/"): ev("button %s -> %s" % (p[4:], "ok" if res.get("ok") else "REFUSED: %s" % res.get("err")))
        self._send(200, json.dumps(res))

HTML = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<title>Rig face</title>
<style>
  :root{ --bg:#0d1013; --panel:#161b21; --edge:#232b34; --ink:#eef2f4; --dim:#8a97a3;
    --green:#3ad17a; --amber:#f5c542; --red:#ff5a52; --blue:#4aa8ff;
    --font:"DejaVu Sans","Liberation Sans",system-ui,sans-serif; --mono:"DejaVu Sans Mono","Liberation Mono",monospace; }
  *{margin:0;padding:0;box-sizing:border-box;-webkit-user-select:none;user-select:none;touch-action:none;-webkit-tap-highlight-color:transparent;}
  html,body{width:1024px;height:600px;overflow:hidden;background:var(--bg);color:var(--ink);font-family:var(--font);cursor:default;}
  [hidden]{display:none !important;}
  .bar{position:absolute;left:8px;top:6px;width:1008px;height:46px;display:flex;align-items:center;gap:10px;}
  .pill{height:46px;border-radius:12px;padding:0 18px;display:flex;align-items:center;gap:12px;font-weight:800;font-size:24px;letter-spacing:.5px;border:2px solid var(--edge);background:var(--panel);white-space:nowrap;}
  .pill .dot{width:18px;height:18px;border-radius:50%;background:var(--dim);}
  .pill.setup{color:var(--blue);border-color:#264a6b;} .pill.setup .dot{background:var(--blue);}
  .pill.still{color:var(--amber);border-color:#6b5a1f;} .pill.still .dot{background:var(--amber);}
  .pill.rec{color:var(--red);border-color:#5c2a2a;background:#241416;} .pill.rec .dot{background:var(--red);box-shadow:0 0 14px var(--red);}
  .pill.done{color:var(--green);border-color:#1f5c3a;} .pill.done .dot{background:var(--green);}
  .what{flex:1;font-family:var(--mono);font-size:14px;color:var(--dim);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
  .what.bad{color:var(--amber);font-weight:700;} .what.ok{color:var(--green);}
  .mini{height:46px;border-radius:12px;border:2px solid var(--edge);background:var(--panel);padding:0 12px;display:flex;flex-direction:column;justify-content:center;font-family:var(--mono);}
  .mini b{font-size:16px;color:var(--ink);white-space:nowrap;} .mini span{font-size:10px;color:var(--dim);letter-spacing:.5px;}
  .mini.g b{color:var(--green);} .mini.a{border-color:#6b5a1f;} .mini.a b{color:var(--amber);} .mini.r{border-color:var(--red);} .mini.r b{color:var(--red);}
  .exit{width:58px;height:46px;border-radius:12px;border:2px solid var(--edge);background:var(--panel);color:var(--dim);font-size:24px;font-weight:800;display:flex;align-items:center;justify-content:center;}
  .alarm{flex:1;height:46px;border-radius:12px;background:var(--red);color:#1a0706;font-weight:800;font-size:23px;letter-spacing:.5px;display:flex;align-items:center;gap:12px;padding:0 14px;white-space:nowrap;overflow:hidden;}
  .alarm.amber{background:var(--amber);}
  .alarm small{font-size:12px;font-weight:700;letter-spacing:.3px;overflow:hidden;text-overflow:ellipsis;}

  .left{position:absolute;left:8px;top:60px;width:560px;height:532px;}
  .pic{position:relative;width:518px;height:324px;margin:0 auto;border-radius:12px;border:2px solid var(--edge);overflow:hidden;background:#05070a;}
  .pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;}
  .tag{position:absolute;left:10px;top:8px;font-family:var(--mono);font-size:12px;color:var(--ink);background:rgba(0,0,0,.6);padding:4px 9px;border-radius:6px;}
  .pic.dead{border-color:var(--red);} .pic.dead img{filter:grayscale(1) brightness(.45);} .pic.dead .tag{background:var(--red);color:#1a0706;font-weight:700;}
  .count{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;background:rgba(5,7,10,.55);}
  .count .n{font-size:140px;font-weight:800;color:var(--amber);line-height:1;} .count .t{font-size:34px;font-weight:800;color:var(--amber);letter-spacing:2px;}
  .picmsg{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;background:#05070a;color:var(--dim);font-size:26px;font-weight:800;letter-spacing:1px;text-align:center;}
  .picmsg small{font-size:15px;font-weight:700;color:var(--blue);letter-spacing:.5px;}
  .row{display:flex;gap:6px;margin-top:6px;}
  .chip{flex:1;height:46px;border-radius:10px;border:2px solid var(--edge);background:var(--panel);color:var(--ink);font-family:var(--mono);font-size:15px;font-weight:700;display:flex;align-items:center;justify-content:center;}
  .chip.on{border-color:#1f5c3a;background:#12301f;color:var(--green);}
  .ctl{flex:1;height:46px;border-radius:10px;border:2px solid var(--edge);background:var(--panel);display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:700;font-size:16px;white-space:nowrap;}
  .ctl small{font-size:10px;color:var(--dim);letter-spacing:1px;font-weight:700;margin-bottom:2px;}
  .ctl.save.g{border-color:#1f5c3a;color:var(--green);} .ctl.save.a{border-color:var(--amber);background:#2b2410;color:var(--amber);}
  .ctl .pm{display:flex;align-items:stretch;gap:0;width:100%;height:100%;} .ctl .pm{margin:-2px 0;height:calc(100% + 4px) !important;} .ctl .pm i{font-style:normal;font-size:26px;color:var(--dim);flex:none;width:54px;display:flex;align-items:center;justify-content:center;}
  .ctl .pm .mid{flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:center;}
  .exp{display:flex;gap:6px;margin-top:6px;height:46px;align-items:stretch;}
  .exp .lab{width:74px;display:flex;align-items:center;font-size:10px;color:var(--dim);letter-spacing:1px;font-weight:700;line-height:1.4;padding-left:4px;}
  .pmb{width:53px;border:2px solid var(--edge);border-radius:10px;background:var(--panel);display:flex;align-items:center;justify-content:center;font-size:28px;color:var(--dim);}
  .trk{flex:1;position:relative;border:2px solid var(--edge);border-radius:10px;background:var(--panel);}
  .trk .ln{position:absolute;left:16px;right:16px;top:20px;height:6px;border-radius:3px;background:#0b0e11;}
  .trk .fill{position:absolute;left:16px;top:20px;height:6px;border-radius:3px;background:var(--green);}
  .trk .th{position:absolute;top:5px;width:22px;height:34px;border-radius:7px;background:var(--green);box-shadow:0 0 10px rgba(58,209,122,.5);}
  .trk .tk{position:absolute;top:33px;width:2px;height:7px;background:var(--edge);}
  .trk .lim{position:absolute;top:14px;height:18px;right:16px;border-radius:3px;background:repeating-linear-gradient(135deg,#2a1c1c 0 5px,#161b21 5px 10px);border-left:2px solid var(--red);}
  .trk.auto .fill,.trk.auto .th{background:var(--dim);box-shadow:none;}
  .exp .rd{width:104px;border:2px solid var(--edge);border-radius:10px;background:#0b0e11;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:var(--mono);font-weight:700;font-size:17px;}
  .exp .rd small{font-size:11px;color:var(--dim);font-weight:500;white-space:nowrap;}
  .nocam .chip,.nocam .ctl:not(.keep),.nocam .exp{opacity:.32;}

  .right{position:absolute;left:576px;top:60px;width:440px;height:532px;display:flex;flex-direction:column;gap:8px;}
  .tile{border-radius:12px;border:2px solid var(--edge);background:var(--panel);padding:9px 16px;}
  .tile h3{font-size:11px;color:var(--dim);letter-spacing:1.5px;font-weight:700;margin-bottom:6px;}
  .rate{display:flex;align-items:center;gap:10px;height:27px;} .rate .nm{width:64px;font-size:15px;font-weight:700;}
  .rate .bg{flex:1;height:12px;border-radius:6px;background:#0b0e11;overflow:hidden;} .rate .bg i{display:block;height:100%;background:var(--green);border-radius:6px;}
  .rate .v{width:96px;text-align:right;font-family:var(--mono);font-size:16px;font-weight:700;white-space:nowrap;} .rate .v span{font-size:11px;color:var(--dim);}
  .rate.bad .nm,.rate.bad .v,.rate.bad .v span{color:var(--red);} .rate.off .v,.rate.off .nm{color:var(--dim);}
  .line{display:flex;gap:6px;} .line .cell{flex:1;min-width:0;} .big{font-family:var(--mono);font-size:20px;font-weight:700;white-space:nowrap;}
  .big.g{color:var(--green);} .big.a{color:var(--amber);} .big.r{color:var(--red);} .big.na{color:var(--dim);}
  .cell small{display:block;font-size:10px;color:var(--dim);letter-spacing:1px;font-weight:700;}
  .motion{display:flex;align-items:center;gap:14px;} .motion .st{font-size:22px;font-weight:800;width:120px;} .motion .n{font-family:var(--mono);font-size:44px;font-weight:700;line-height:1;min-width:86px;text-align:right;}
  .motion .u{font-size:13px;color:var(--dim);} .smear{margin-top:6px;font-family:var(--mono);font-size:17px;white-space:nowrap;} .smear b{font-size:24px;}
  .l2{position:relative;border-radius:12px;border:2px solid var(--edge);overflow:hidden;background:#05070a;flex:1;min-height:0;}
  .l2 img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;} .l2 span{position:absolute;left:10px;top:7px;font-family:var(--mono);font-size:11px;color:var(--dim);background:rgba(0,0,0,.6);padding:3px 8px;border-radius:6px;}
  .btns{display:flex;gap:8px;} .btn{flex:1;min-width:0;overflow:hidden;border-radius:14px;border:2px solid var(--edge);background:var(--panel);font-weight:800;font-size:21px;letter-spacing:.5px;text-align:center;white-space:nowrap;display:flex;flex-direction:column;align-items:center;justify-content:center;height:92px;}
  .btn small{font-size:11px;font-weight:700;letter-spacing:1px;color:var(--dim);margin-top:3px;}
  .btn.go{border-color:#1f5c3a;background:#12301f;color:var(--green);} .btn.stop{border-color:#5c2a2a;background:#301414;color:var(--red);} .btn.cap{border-color:#5c2a2a;color:var(--red);}
  .btn.dim{opacity:.32;} .btn.huge{height:112px;font-size:40px;} .btn.wait{height:112px;font-size:24px;color:var(--amber);border-color:#6b5a1f;}
  .btn.reset{flex:1;min-height:0;height:auto;border-color:var(--amber);background:#2b2410;color:var(--amber);font-size:30px;}
  .btn:active:not(.dim),.chip:active,.ctl:active,.pmb:active,.exit:active{filter:brightness(1.5);}

  .report{width:560px;height:324px;border-radius:12px;border:2px solid #1f5c3a;background:var(--panel);padding:10px 20px;overflow:hidden;}
  .report .v{font-size:25px;font-weight:800;color:var(--green);white-space:nowrap;} .report .b{font-family:var(--mono);font-size:12px;color:var(--dim);margin:1px 0 5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
  .report table{width:100%;border-collapse:collapse;font-size:15px;} .report td{padding:3px 0;border-bottom:1px solid var(--edge);} .report td:first-child{white-space:nowrap;padding-right:12px;color:var(--dim);} .report td:last-child{text-align:right;font-family:var(--mono);font-weight:700;font-size:14px;}
  .report table.dg{font-size:14px;} .report table.dg td{padding:3px 0;} .report table.dg td:last-child{font-size:13px;}
  .report td.ok{color:var(--green);} .report td.bad{color:var(--red);} .report td.warn{color:var(--amber);} .report td.wait{color:var(--blue);}
  .report.warn{border-color:#6b5a1f;} .report.warn .v{color:var(--amber);} .report.bad{border-color:#5c2a2a;} .report.bad .v{color:var(--red);}
  .report.none{border-color:#6b5a1f;} .report.none .v{color:var(--amber);}
  .verdict{border-radius:12px;border:2px solid #1f5c3a;background:#12301f;padding:12px 16px;flex:1;min-height:0;overflow:hidden;} .verdict b{display:block;font-size:17px;color:var(--green);margin-bottom:6px;} .verdict p{font-size:13px;line-height:1.42;color:var(--ink);}
  .verdict.warn{border-color:#6b5a1f;background:#2b2410;} .verdict.warn b{color:var(--amber);} .verdict.bad{border-color:#5c2a2a;background:#301414;} .verdict.bad b{color:var(--red);}
  .verdict.run{border-color:var(--edge);background:var(--panel);} .verdict.run b{color:var(--blue);}
  .edge{position:absolute;inset:0;border:5px solid var(--red);pointer-events:none;}

  .more{position:absolute;left:0;top:0;width:560px;height:532px;border-radius:12px;border:2px solid var(--edge);background:var(--panel);padding:8px 16px;display:flex;flex-direction:column;}
  .more .sl{display:flex;align-items:center;gap:10px;height:70px;border-bottom:1px solid var(--edge);} .more .sl .nm{width:112px;font-size:17px;font-weight:700;}
  .more .sl .m{width:62px;height:54px;border-radius:10px;border:2px solid var(--edge);display:flex;align-items:center;justify-content:center;font-size:30px;color:var(--dim);}
  .more .sl .tr{flex:1;height:54px;position:relative;} .more .sl .tr u{position:absolute;left:0;right:0;top:20px;height:14px;border-radius:7px;background:#0b0e11;} .more .sl .tr i{position:absolute;left:0;top:20px;height:14px;border-radius:7px;background:var(--green);}
  .more .sl .val{width:84px;text-align:right;font-family:var(--mono);font-size:19px;font-weight:700;white-space:nowrap;}
  .more .sl.off{opacity:.4;} .more .fill{flex:1;} .more .btns .btn{height:70px;}
  .ask{position:absolute;inset:0;background:rgba(5,7,10,.86);display:flex;align-items:center;justify-content:center;}
  .ask .box{width:760px;border-radius:16px;border:2px solid var(--edge);background:var(--panel);padding:26px 28px;}
  .ask .box h2{font-size:28px;margin-bottom:10px;} .ask .box p{font-size:17px;line-height:1.5;color:var(--dim);margin-bottom:20px;min-height:52px;}
  .lost{position:absolute;inset:0;background:rgba(5,7,10,.9);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;text-align:center;}
  .lost b{font-size:40px;color:var(--red);} .lost span{font-size:20px;color:var(--ink);max-width:800px;line-height:1.5;}
</style></head><body>
<div class="bar">
  <div id="pill" class="pill setup"><div class="dot"></div><span id="pillT">…</span></div>
  <div id="what" class="what"></div>
  <div id="alarm" class="alarm" hidden><span id="alarmT"></span><small id="alarmD"></small></div>
  <div id="clk" class="mini"><span>CLOCK</span><b id="clkT">…</b></div>
  <div id="prf" class="mini"><span>PROFILE</span><b id="prfT">…</b></div>
  <div id="exit" class="exit" data-act="exit">✕</div>
</div>
<div class="left" id="left">
  <div id="pic" class="pic"><img id="mainImg" alt=""><div id="tag" class="tag"></div>
    <div id="count" class="count" hidden><div class="n" id="countN"></div><div class="t" id="countT"></div></div>
    <div id="picMsg" class="picmsg" hidden></div></div>
  <div id="report" class="report" hidden></div>
  <div id="camrows">
    <div class="row" id="chips"></div>
    <div class="exp" id="exprow"><div class="lab">EXPOSURE<br>TIME</div><div class="pmb" data-exp="-1">−</div>
      <div class="trk" id="trk"><div class="ln"></div><div class="fill" id="trkFill"></div><span id="trkTicks"></span><div class="th" id="trkTh"></div></div>
      <div class="pmb" data-exp="1">+</div><div class="rd"><span id="expMs">…</span><small id="expFr"></small></div></div>
    <div class="row">
      <div class="ctl" id="cExp" data-act="tog_exp"><small>EXPOSURE</small><span id="cExpT">…</span></div>
      <div class="ctl" style="flex:1.9"><div class="pm"><i data-gain="-5">−</i><div class="mid"><small>GAIN</small><span id="cGain">…</span></div><i data-gain="5">+</i></div></div>
      <div class="ctl keep" data-act="more"><small>CAMERA</small>MORE</div>
      <div class="ctl save keep" id="cSave" data-act="save"><small>PROFILE</small><span id="cSaveT">SAVE</span></div>
    </div>
  </div>
  <div id="more" class="more" hidden></div>
</div>
<div class="right">
  <div class="tile" id="motion" hidden><h3>MOTION · from the L2's own gyro, no solve</h3>
    <div class="motion"><div class="st" id="moSt"></div><div class="n" id="moN"></div><div class="u">degrees<br>a second</div></div>
    <div class="smear" id="moSm"></div></div>
  <div class="tile"><h3>ARRIVING NOW</h3><div id="rates"></div></div>
  <div class="tile"><div class="line">
    <div class="cell"><small>JETSON</small><div class="big" id="hJ">…</div></div>
    <div class="cell"><small>L2</small><div class="big" id="hL">…</div></div>
    <div class="cell"><small>SSD FREE</small><div class="big" id="hS">…</div></div>
    <div class="cell" style="flex:.85"><small>MEMORY</small><div class="big" id="hM">…</div></div></div></div>
  <div class="l2" id="side" data-act="swap"><img id="sideImg" alt=""><span id="sideTag"></span></div>
  <div class="verdict" id="verdict" hidden></div>
  <div class="btn reset" id="resetBtn" data-act="reset" hidden>RESET<small id="resetS">STOPS THE RECORDING · CHECKS THE CAMERA</small></div>
  <div class="btns" id="btns"></div>
</div>
<div id="edge" class="edge" hidden></div>
<div id="ask" class="ask" hidden><div class="box"><h2 id="askH"></h2><p id="askP"></p><div class="btns" id="askB"></div></div></div>
<div id="lost" class="lost" hidden><b>DISPLAY LOST CONTACT</b><span>The page is not hearing from the rig's display program.<br>A recording that is running is NOT affected by this.<br>It comes back by itself if the program is still there.</span></div>
<script>
const $=id=>document.getElementById(id);
const SH=[30,48,50,60,100,125,250,500,1000], den2exp=D=>Math.max(1,Math.min(5000,Math.round(10000/D)));
const MOREA=['gain','gamma','brightness','contrast','saturation'];
const KNOWN=['auto_exposure','exposure_time_absolute','white_balance_temperature','white_balance_automatic'].concat(MOREA);   // v0.1.8: the two white balance dials stay in this list only so that MORE never offers them
const LABEL={gain:'Gain',gamma:'Gamma',brightness:'Brightness',contrast:'Contrast',saturation:'Saturation',white_balance_automatic:'WB auto',hue:'Hue',sharpness:'Sharpness',backlight_compensation:'Backlight',power_line_frequency:'Powerline'};
let S=null, lastOk=Date.now(), swap=false, page='main', hold={}, askOpen=false, lastTap=0, btnKey='', moreKey='';
const LO=Math.log(1), HI=Math.log(5000), pos=v=>(Math.log(Math.max(1,v))-LO)/(HI-LO), unpos=p=>Math.round(Math.exp(LO+Math.max(0,Math.min(1,p))*(HI-LO)));
const esc=s=>String(s==null?'':s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));

async function post(u){ try{ const r=await fetch(u,{method:'POST'}); return await r.json(); }catch(e){ return {ok:false,err:'no answer'}; } }
async function poll(){
  try{ const r=await fetch('/state',{cache:'no-store'}); const j=await r.json(); if(j.age<2){ S=j; lastOk=Date.now(); render(); } }catch(e){}
  $('lost').hidden = (Date.now()-lastOk) < 2500;
}
setInterval(poll, 400); poll();

// ---- pictures: fetched as a whole, shown only when complete (no flicker, no half pictures)
const SRC={cam:{url:null,t:0,ms:200,busy:false}, l2:{url:null,t:0,ms:500,busy:false}};
function l2Tag(s,big){ const v=s.l2view||{}, n=(v.points||0).toLocaleString('en-US'), live=(v.solve_age!=null && v.solve_age<3);
  if(v.mode==='room') return big ? ('L2 · ROOM SO FAR · from outside · green = scanned, red = needs more time · '+n+' points'+(v.capped?' · FULL':'')+(live?'':' · solve stopped')) : ('L2 · ROOM'+(live?'':' · solve stopped')+' · tap to swap');
  return big ? 'L2 · NO ROOM YET · the solve is not running' : 'L2 · NO ROOM YET · tap to swap'; }
function shown(){ const main=(page!=='main')?null:(swap?'l2':'cam'); const side=(page!=='main')?'cam':(swap?'cam':'l2'); return {main,side}; }
async function pump(k){
  const s=SRC[k]; const sh=shown();
  if(s.busy || Date.now()-s.t<s.ms || (sh.main!==k && sh.side!==k)) return;
  s.busy=true; s.t=Date.now();
  try{ const r=await fetch('/'+k+'.jpg',{cache:'no-store'});
    if(r.ok){ const u=URL.createObjectURL(await r.blob()); const old=s.url; s.url=u; s.ok=Date.now(); paint(); if(old) setTimeout(()=>URL.revokeObjectURL(old),1500); }
  }catch(e){}
  s.busy=false;
}
function paint(){ const sh=shown();
  for(const [el,k] of [[$('mainImg'),sh.main],[$('sideImg'),sh.side]]){ if(k && SRC[k].url && el.dataset.u!==SRC[k].url){ el.src=SRC[k].url; el.dataset.u=SRC[k].url; } }
}
setInterval(()=>{pump('cam');pump('l2');}, 100);

// ---- camera dials
function cval(n){ const h=hold[n]; if(h && h.until>Date.now()) return h.v; const c=S&&S.ctrls&&S.ctrls[n]; return c?c.value:null; }
function setc(n,v){ const c=S&&S.ctrls&&S.ctrls[n]; if(!c) return; if(c.min!=null) v=Math.max(c.min,Math.min(c.max,v)); hold[n]={v:v,until:Date.now()+1500};
  if(n==='exposure_time_absolute') hold['auto_exposure']={v:1,until:Date.now()+1500};
  drawDials(); post('/set?ctrl='+n+'&val='+v); }
let sendT=0, pend=null;
function setcDrag(n,v){ hold[n]={v:v,until:Date.now()+1500}; if(n==='exposure_time_absolute') hold['auto_exposure']={v:1,until:Date.now()+1500}; drawDials(); pend=[n,v];
  if(Date.now()-sendT>160){ sendT=Date.now(); const p=pend; pend=null; post('/set?ctrl='+p[0]+'&val='+p[1]); } }
function flushDrag(){ if(pend){ const p=pend; pend=null; sendT=Date.now(); post('/set?ctrl='+p[0]+'&val='+p[1]); } }

function drawDials(){
  if(!S) return; const C=S.ctrls||{}; const no=!!C._error || S.ctrls_age>5;
  $('camrows').classList.toggle('nocam', no);
  const ex=cval('exposure_time_absolute'), manual=cval('auto_exposure')===1;
  let best=null,bd=1e9; for(const D of SH){ const d=Math.abs(den2exp(D)-ex); if(d<bd){bd=d;best=D;} }
  for(const D of SH){ $('chip_'+D).classList.toggle('on', manual && best===D && bd<=Math.max(1,den2exp(D)*0.04)); }
  $('trk').classList.toggle('auto', !manual);
  if(ex!=null){ const p=pos(ex).toFixed(4);
    $('trkFill').style.width='calc('+p+' * (100% - 32px))'; $('trkTh').style.left='calc(16px + '+p+' * (100% - 32px) - 11px)';
    $('expMs').textContent=(ex/10).toFixed(1)+' ms'; const cp=manual&&S.shutter_cap; $('expFr').textContent=manual?(cp?('cam ≤ 1/'+S.shutter_cap+' s'):('≈ 1/'+Math.round(10000/ex)+' s')):'AUTO is on'; $('expFr').style.color=cp?'var(--amber)':''; }
  else { $('expMs').textContent='—'; $('expFr').textContent=no?'no camera':''; }
  $('cExpT').textContent = no?'—':(manual?'Manual':'Auto');
  const g=cval('gain'); $('cGain').textContent = g==null?'—':g;
  const ps=S.profile||{}; const sv=$('cSave');
  sv.classList.toggle('g', ps.state==='saved'); sv.classList.toggle('a', ps.state==='changed'||ps.state==='none');
  $('cSaveT').textContent = ps.state==='saved'?'SAVED':'SAVE';
  if(page!=='main') drawMore();
}
function moreList(){ const C=(S&&S.ctrls)||{}; if(page==='moreA') return MOREA.filter(n=>C[n]); return Object.keys(C).filter(n=>n[0]!=='_' && !KNOWN.includes(n)); }
function drawMore(){
  const C=S.ctrls||{}, list=moreList(), key=page+'|'+list.join(',');
  if(key!==moreKey){ moreKey=key;
    let h=list.map(n=>'<div class="sl" id="sl_'+n+'"><div class="nm">'+esc(LABEL[n]||n)+'</div><div class="m" data-step="'+n+'" data-d="-1">−</div><div class="tr" data-track="'+n+'"><u></u><i></i></div><div class="m" data-step="'+n+'" data-d="1">+</div><div class="val"></div></div>').join('');
    if(!list.length) h='<div class="sl"><div class="nm" style="width:auto;color:var(--dim)">the camera does not answer for its dials</div></div>';
    h+='<div class="fill"></div><div class="btns"><div class="btn" data-act="'+(page==='moreA'?'moreB':'moreA')+'">'+(page==='moreA'?'NEXT PAGE':'FIRST PAGE')+'<small>'+(page==='moreA'?'HUE · SHARPNESS · BACKLIGHT · POWERLINE':'GAIN · GAMMA · BRIGHTNESS · CONTRAST · …')+'</small></div><div class="btn go" style="flex:.45" data-act="back">BACK</div></div>';
    $('more').innerHTML=h; }
  for(const n of list){ const c=C[n], el=$('sl_'+n); if(!c||!el) continue; const v=cval(n);
    const lo=c.min!=null?c.min:0, hi=c.max!=null?c.max:1; el.classList.toggle('off', !!c.inactive);
    el.querySelector('i').style.width=(hi>lo?100*(v-lo)/(hi-lo):0)+'%';
    let t=v; if(c.type==='menu'&&c.menu&&c.menu[v]!=null) t=c.menu[v]; else if(c.type==='bool') t=v?'On':'Off'; else if(n==='white_balance_temperature') t=v+' K';
    el.querySelector('.val').textContent=t; }
}
function stepOf(n){ const c=S.ctrls[n]; if(!c) return 1; if(c.type==='menu'||c.type==='bool') return 1; const span=(c.max-c.min)||1; return Math.max(c.step||1, Math.round(span/50)); }

// ---- the whole face from the state
const PILL={setup:['setup','SET UP'],pre:['still','CHECKING'],still:['still','HOLD STILL'],closing:['still','CLOSING'],start_rig:['still','STARTING'],stop_rig:['still','STOPPING'],diag:['still','RESET']};
function mmss(t){ t=Math.max(0,Math.floor(t)); return String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0'); }
function render(){
  const s=S, ph=s.phase, rec=(ph==='still'||ph==='rec'), W=s.warn||[], top=W[0], red=W.some(w=>w.level==='red');
  // pill
  let p=PILL[ph]; if(ph==='rec') p=['rec','REC '+mmss(s.cap&&s.cap.elapsed||0)];
  if(ph==='done'){ const k=(s.done||{}).kind; p= k==='ok'?['done','DONE']:(k==='warn'?['still','DONE · WARNING']:(k==='none'?['still','NOT CAPTURED']:['rec','FAILED'])); }
  $('pill').className='pill '+p[0]; $('pillT').textContent=p[1];
  // bar: warning, or the plain line
  if(top){ $('alarm').hidden=false; $('what').hidden=true; $('alarm').className='alarm'+(top.level==='amber'?' amber':''); $('alarmT').textContent=top.title; $('alarmD').textContent=top.detail+(W.length>1?'  ·  +'+(W.length-1)+' more: '+W.slice(1).map(w=>w.title.toLowerCase()).join(', '):''); }
  else { $('alarm').hidden=true; $('what').hidden=false; const n=s.note; $('what').className='what'+(n?' '+n.level:''); $('what').textContent=n?n.text:(s.what||''); }
  $('edge').hidden=!red;
  const ck=s.clock||{}; $('clk').className='mini '+(ck.jumped?'r':(ck.synced===true?'g':'a')); $('clkT').textContent=ck.jumped?'JUMPED':(ck.synced===true?'set':(ck.synced===false?'NOT SET':'?'));
  const pr=s.profile||{}; $('prf').className='mini '+(pr.state==='saved'?'':'a'); $('prfT').textContent={saved:'saved',changed:'changed',none:'none yet','?':'—'}[pr.state]||'—';
  $('exit').hidden = rec||ph==='pre'||ph==='closing'||!!s.busy||(s.diag&&s.diag.running);
  // left: picture, report, or MORE
  const showRep=(ph==='done'||ph==='diag'), inMore=(page!=='main');
  $('more').hidden=!inMore; $('pic').hidden=inMore||showRep; $('report').hidden=inMore||!showRep; $('camrows').hidden=inMore;
  const st=s.streams||{}, cam=st.cam||{}, camBad=(cam.state==='stopped'||cam.state==='silent');
  if(!inMore && !showRep){
    const main=shown().main, dead=(main==='cam'&&camBad);
    $('pic').classList.toggle('dead', dead);
    const off=(main==='cam' && !s.cam_on && !camBad);
    $('picMsg').hidden=!off; if(off) $('picMsg').innerHTML=(s.busy?'CAMERA IS OFF':'CAMERA IS OFF<small>TAP HERE TO TURN THE CAMERA ON</small>');
    $('tag').textContent = main==='l2' ? l2Tag(s,true) : (dead?('CAMERA · LAST PHOTO '+(cam.ago!=null?Math.round(cam.ago)+' s AGO':'NOT SEEN')):(cam.state==='ok'?'CAMERA · live':'CAMERA · waiting'));
    const cnt=(ph==='still'); $('count').hidden=!cnt; if(cnt){ $('countN').textContent=s.cap.still_left; $('countT').textContent='HOLD STILL'; }
  }
  if(showRep && !inMore) $('report').innerHTML = ph==='diag'?repDiag(s.diag):repDone(s.done), $('report').className='report '+(ph==='diag'?'warn':((s.done||{}).kind||''));
  drawDials();
  // right
  const mo=rec; $('motion').hidden=!mo;
  if(mo){ const g=s.gyro_dps; const still=(g!=null&&g<2); $('moSt').textContent=g==null?'—':(still?'STILL':'MOVING'); $('moSt').style.color=(still&&ph==='still')?'var(--green)':'var(--ink)';
    $('moN').textContent=g==null?'—':Math.round(g); $('moSm').innerHTML = s.smear_px!=null?('smear at '+esc(s.shutter)+' s ≈ <b>'+Math.round(s.smear_px)+' px</b>'):('shutter on '+esc(s.shutter)+': smear not worked out'); }
  $('rates').innerHTML=[['LiDAR','lidar',13],['IMU','imu',265],['Camera','cam',33.5]].map(([nm,k,full])=>{ const x=st[k]||{}; const bad=(x.state==='stopped'||x.state==='silent'), off=(x.state==='off'||x.hz==null);
    return '<div class="rate'+(bad?' bad':(off?' off':''))+'"><div class="nm">'+nm+'</div><div class="bg"><i style="width:'+(off?0:Math.min(100,100*(x.hz||0)/full))+'%"></i></div><div class="v">'+(x.state==='off'?'off':(x.hz==null?'…':((x.hz>=100?Math.round(x.hz):x.hz.toFixed(1))+' <span>Hz</span>')))+'</div></div>'; }).join('');
  const hj=s.heat.jetson, hl=s.heat.l2; $('hJ').className='big '+hj.band; $('hJ').textContent=hj.c==null?'—':Math.round(hj.c)+' °C'; $('hL').className='big '+hl.band; $('hL').textContent=hl.c==null?'—':Math.round(hl.c)+' °C';
  const sd=s.ssd; $('hS').className='big '+(sd.mounted===false?'r':(sd.gb==null?'na':(sd.gb<5?'r':(sd.gb<20?'a':'')))); $('hS').textContent=sd.mounted===false?'NONE':(sd.gb==null?'—':Math.round(sd.gb)+' GB');
  const mm=s.mem||{}; $('hM').className='big '+(mm.band||''); $('hM').textContent=mm.mb==null?'—':(mm.mb>=1000?(mm.mb/1024).toFixed(1)+' GB':Math.round(mm.mb)+' MB');
  const rs=W.find(w=>w.reset), diag=(ph==='diag');
  $('resetBtn').hidden=!rs||diag; if(rs){ $('resetBtn').classList.toggle('dim',!rs.ready); $('resetS').textContent=!rs.ready?'CHECKING FIRST · A FEW SECONDS':((rec||ph==='pre')?'STOPS THE RECORDING · CHECKS THE CAMERA':'CHECKS THE CAMERA · RESTARTS IT'); }
  $('verdict').hidden=!diag; if(diag){ const v=s.diag.verdict; $('verdict').className='verdict '+(v?v.cls:'run'); $('verdict').innerHTML=v?('<b>'+esc(v.title)+'</b><p>'+esc(v.text)+'</p>'):'<b>CHECKING THE CAMERA…</b><p>Each line fills in as it is done. Nothing here needs a keyboard.</p>'; }
  $('side').hidden=diag||(!!rs&&!diag); $('sideTag').textContent = shown().side==='cam' ? (inMore?'CAMERA · live':'CAMERA · tap to swap back') : l2Tag(s,false);
  // buttons
  let b=[]; const busy=!!s.busy;
  if(ph==='setup'||ph==='start_rig'||ph==='stop_rig') b=[['start_rig','START RIG',s.rig_up?'RIG IS UP':'L2 ON FIRST','go',busy||s.rig_up],['capture','CAPTURE',s.rig_up?'RECORD':'START RIG FIRST','cap',busy||!s.rig_up],['stop_rig','STOP RIG','ALL OFF','stop',busy]];
  else if(ph==='pre'||rec) b=[['stop','STOP',ph==='pre'?'ENDS THE CHECK · NOTHING IS RECORDED YET':'ENDS THE CAPTURE · CLOSES THE BAG','stop huge',!(s.cap&&s.cap.can_stop)]];
  else if(ph==='closing') b=[['','CLOSING THE BAG','DO NOT POWER OFF · THE REPORT FOLLOWS','wait',false]];
  else if(ph==='done') b=[['capture','CAPTURE',s.rig_up?'ANOTHER PASS':'START RIG FIRST','cap',!s.rig_up],['setup','SET UP','TO THE CAMERA','',false],['stop_rig','STOP RIG','ALL OFF','stop',false]];
  else if(ph==='diag') b=[['again','CHECK AGAIN','RUNS IT ONCE MORE','',s.diag.running],['setup','SET UP','TO THE CAMERA','go',s.diag.running]];
  const key=JSON.stringify(b); if(key!==btnKey){ btnKey=key; $('btns').innerHTML=b.map(x=>'<div class="btn '+x[3]+(x[4]?' dim':'')+'" data-act="'+x[0]+'"'+(x[4]?' data-dim="1"':'')+'>'+x[1]+'<small>'+x[2]+'</small></div>').join(''); }
}
function repDone(d){ if(!d) return ''; return '<div class="v">'+esc(d.title)+'</div><div class="b">'+esc(d.sub||d.verdict||'')+'</div><table>'+(d.rows||[]).map(r=>'<tr><td>'+esc(r[0])+'</td><td class="'+esc(r[2])+'">'+esc(r[1])+'</td></tr>').join('')+'</table>'; }
function repDiag(d){ if(!d) return ''; return '<div class="v" style="font-size:24px">CAMERA DIAGNOSTIC</div><div class="b">run by RESET · '+(d.running?'working…':'finished')+'</div><table class="dg">'+d.rows.map(r=>'<tr><td>'+r[0]+' &nbsp;'+esc(r[1])+'</td><td class="'+esc(r[3])+'">'+esc(r[2]||(d.running?'':'—'))+'</td></tr>').join('')+'</table>'; }

// ---- taps. One finger, one tap each. A second tap inside 0.6 s on a button is not taken.
function ask(h,p,btns){ askOpen=true; $('askH').textContent=h; $('askP').textContent=p; $('askB').innerHTML=btns.map(x=>'<div class="btn '+x[2]+'" data-ask="'+x[0]+'">'+x[1]+(x[3]?'<small>'+x[3]+'</small>':'')+'</div>').join(''); $('ask').hidden=false; }
function unask(){ askOpen=false; $('ask').hidden=true; }
async function act(a){
  if(!S||!a) return;
  if(a==='swap'){ if(page==='main'){ swap=!swap; paint(); render(); } return; }
  if(a==='more'||a==='moreA'){ page='moreA'; moreKey=''; paint(); render(); return; }
  if(a==='moreB'){ page='moreB'; moreKey=''; render(); return; }
  if(a==='back'){ page='main'; paint(); render(); return; }
  if(a==='tog_exp'){ setc('auto_exposure', cval('auto_exposure')===1?3:1); return; }
  if(a==='save'){ const r=await post('/save'); if(!r.ok) ask('THE PROFILE WAS NOT SAVED', r.err||'', [['x','BACK','go']]); return; }
  if(a==='exit'){ const ps=S.profile||{}; const ch=(ps.state==='changed'||ps.state==='none');
    ask('CLOSE THIS DISPLAY?', (S.rig_up?'The rig is UP and stays up: closing the display does not stop it. ':'The rig is not up: the camera is switched off as well. ')+(ch?'The camera dials are NOT in the saved profile; the camera starts from the saved profile next time.':'The camera dials are saved.'),
      (ch?[['exit1','SAVE AND CLOSE','go','DIALS INTO THE PROFILE']]:[]).concat([['exit0','CLOSE','stop',ch?'WITHOUT SAVING':'THE DISPLAY'],['x','BACK','','NOTHING CHANGES']])); return; }
  if(a==='reset'){ const rs=(S.warn||[]).find(w=>w.reset); if(!rs||!rs.ready) return; await post('/do/reset'); poll(); return; }
  if(['start_rig','stop_rig','capture','stop','again','setup','camera_on'].includes(a)){ const r=await post('/do/'+a); poll(); return; }
}
document.addEventListener('click', async e=>{
  const now=Date.now();
  const q=e.target.closest('[data-ask]'); if(q){ if(now-lastTap<600) return; lastTap=now; const k=q.dataset.ask; if(k==='x'){ unask(); return; }
    const r=await post('/do/exit?save='+(k==='exit1'?1:0)); if(r.ok){ $('askH').textContent='CLOSING…'; $('askP').textContent=''; $('askB').innerHTML=''; } else { $('askH').textContent='NOT CLOSED'; $('askP').textContent=r.err||''; $('askB').innerHTML='<div class="btn go" data-ask="x">BACK</div>'; } return; }
  if(askOpen) return;
  const ch=e.target.closest('[data-chip]'); if(ch){ setc('exposure_time_absolute', den2exp(+ch.dataset.chip)); return; }
  const ex=e.target.closest('[data-exp]'); if(ex){ const v=cval('exposure_time_absolute'); if(v!=null) setc('exposure_time_absolute', Math.max(1, v+(+ex.dataset.exp)*Math.max(1,Math.round(v*0.05)))); return; }
  const gn=e.target.closest('[data-gain]'); if(gn){ const v=cval('gain'); if(v!=null) setc('gain', v+(+gn.dataset.gain)); return; }
  const sp=e.target.closest('[data-step]'); if(sp){ const n=sp.dataset.step, c=S.ctrls[n]; if(!c) return; let v=cval(n)+(+sp.dataset.d)*stepOf(n);
    if(c.type==='menu'){ const ks=Object.keys(c.menu).map(Number).sort((a,b)=>a-b); let i=ks.indexOf(cval(n))+(+sp.dataset.d); v=ks[Math.max(0,Math.min(ks.length-1,i))]; }
    if(c.type==='bool') v=(+sp.dataset.d)>0?1:0; setc(n,v); return; }
  if(e.target.closest('#picMsg')){ if(now-lastTap<600) return; lastTap=now; act('camera_on'); return; }
  const a=e.target.closest('[data-act]'); if(a){ if(a.dataset.dim) return; const heavy=!['swap','more','moreA','moreB','back','tog_exp'].includes(a.dataset.act); if(heavy){ if(now-lastTap<600) return; lastTap=now; } act(a.dataset.act); }
});
// the exposure slide and the MORE slides: touch or drag along the track
let drag=null;
function trackVal(el,x){ const r=el.getBoundingClientRect();
  if(el.id==='trk'){ return ['exposure_time_absolute', unpos((x-r.left-16)/(r.width-32))]; }
  const n=el.dataset.track, c=S.ctrls[n]; if(!c||c.min==null) return null; const p=Math.max(0,Math.min(1,(x-r.left)/r.width)); const st=c.step||1; return [n, c.min+Math.round(p*(c.max-c.min)/st)*st]; }
document.addEventListener('pointerdown', e=>{ if(askOpen||!S) return; const el=e.target.closest('#trk,[data-track]'); if(!el) return; drag=el; const v=trackVal(el,e.clientX); if(v) setcDrag(v[0],v[1]); e.preventDefault(); });
document.addEventListener('pointermove', e=>{ if(!drag) return; const v=trackVal(drag,e.clientX); if(v) setcDrag(v[0],v[1]); });
function endDrag(){ if(drag){ drag=null; flushDrag(); } }
document.addEventListener('pointerup', endDrag); document.addEventListener('pointercancel', endDrag);
document.addEventListener('contextmenu', e=>e.preventDefault());
// once: the chips and the slide's marks
$('chips').innerHTML=SH.map(D=>'<div class="chip" id="chip_'+D+'" data-chip="'+D+'">1/'+D+'</div>').join('');
$('trkTicks').innerHTML=SH.map(D=>'<div class="tk" style="left:calc(16px + '+pos(den2exp(D)).toFixed(4)+' * (100% - 32px))"></div>').join('');
</script>
</body></html>
'''

def main():
    if "--feed" in sys.argv:
        feed_main(); return
    os.makedirs(LOGDIR, exist_ok=True)
    ev("rig face v%s starting on port %d" % (VERSION, PORT))
    try:
        srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    except OSError as e:
        ev("could not open port %d: %s (is a face already running?)" % (PORT, e)); sys.exit(1)
    srv.daemon_threads = True
    feed_start("the face is starting")
    threading.Thread(target=slow_loop, daemon=True).start()
    threading.Thread(target=monitor, daemon=True).start()
    try:
        srv.serve_forever()
    finally:
        feed_stop()

if __name__ == "__main__":
    main()
