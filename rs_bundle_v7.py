#!/usr/bin/env python3
"""
rs_bundle.py  v7  (2026-12-03, Master 20.13.89 + pending note 12-03b)
  v7 takes each photo's TIME FROM THE CLAP instead of from the camera's header stamp.
    WHY: the compressed camera node's stamps count 1/30 s per photo while the camera delivers about 31.46 a second, so they
    drift (125927: +7.3 s at the first photo, +12.6 s at the last), and photos lost before the node do not show in the count.
    v6 matched photos to poses on that stamp: every pose came from 7 to 12 s after its photo, and it still printed "82.6 %
    coloured". No single tau can repair a rate error and a break.
    * --clap clap_<name>.json (from clap.py v1.1, verdict CONSISTENT): photo time = stretch.t0_s + count * period_s, on the
      gyro's clock. Photos in no stretch (around a break) are left out. The clap file must belong to this recording.
    * the pose is read at  photo time + (odometry clock - gyro clock). That small shift is MEASURED here, per recording, by
      matching the solve's turning to the gyro's (-0.004 s on 125927, match 0.84); it is refused if the two do not match.
    * the first seconds of the solve are left out (--skip-start, default 3 s): Point-LIO's start-up transient (Master 89 XX-2).
    * photos are chosen where the rig TURNED LEAST (gyro, at the photo's own time), not by image sharpness; the turn rate and
      the smear it gives are written to manifest.csv for every kept photo.
    * image names carry the photo's TRUE time in ns (rs_merge's 'poses' stage reads the time from the name); the node's stamp
      and frame count are kept in manifest.csv.
    * WITHOUT --clap this tool first checks the camera's stamps against the recorder's clock and REFUSES a recording whose
      stamps drift (--trust-stamps overrides, for a camera path whose stamps are known to be time).
  v6  (2026-11-29, Master 20.13.85)
  v6 puts the RIG CONSTANTS measured on fusioncap_130955 into the bundle, so a new capture starts where 130955 ended:
    * tau default -0.308 s (was +0.180: the photos were given SLAM poses 0.488 s too late -> 16 deg of pointing error)
      CAUTION: measured on 130955, which used the old RAW-camera pipeline. The compressed camera node stamps frames
      differently, so on a capture made with it the offset is NOT known: measure it first (rs_merge 'align --priors draft',
      then 'poses') and re-run this tool with --tau <measured>.
    * the camera<->LiDAR mounting rotation (x -0.54, y +1.69, z +1.48 deg in the camera frame) on top of R_L2C
    * the lens as solved against the LiDAR surface (16.30 mm, k1 +0.0148, k2 -0.0031): frames are rectified ONCE,
      raw -> final pinhole, and the sidecars carry that pinhole
    * the camera-centre offset (+0.024, -0.050, -0.104 m in the camera frame)
    * xcr:PrincipalPointV in units of the image WIDTH. RealityScan reads it that way [OBS 2026-11-29]; v1-v5 wrote it in
      units of the height and RealityScan placed every photo's centre 20 px too high.
    * new outputs: lidar_poses.csv (every re-solved pose, for the cloud cleaner) and bundle.json (what was applied)
  The constants are one capture's measurement. --constants FILE.json replaces any of them; rs_merge's 'poses' stage on the
  new capture should then measure a time shift near 0 -- if it does not, the constants do not hold for that capture.
  Sidecar text is otherwise unchanged from v5 (exact priors; calibration and distortion group -1; zero distortion).
  v5: README_RS.txt = the documented control-point merge, Master 20.13.79; v4: README corrected; v3: --max-frames thins
  EVENLY over the whole walk; depth z-buffer 3x3 min-filter; v2: frames written as kept, not held in RAM.
build the RealityScan 2.2 input bundle from (a) the ORIGINAL capture bag
(compressed camera frames) + (b) the OFFLINE RE-SOLVED odometry bag + (c) the re-solved scans.pcd.
Station side (Shadow, rigstation env). FORWARD_PLAN step 5 / stage B2.

OUTPUT  <out>/
   images/img_<headerstamp_ns>.jpg   undistorted frames (K unchanged, DIST removed), ns stamp in the name
   images/img_<headerstamp_ns>.xmp   RealityScan XMP sidecar: locked/exact CAMERA pose prior, CV convention
   cloud_color.ply                   the re-solved cloud, photo-coloured (binary PLY, uint8 RGB) -> Mobile LiDAR, Color
   manifest.csv                      frame, stamp, pose, sharpness, heading
   README_RS.txt                     the RealityScan click sequence for this bundle

CONVENTIONS (the handoff that bit us before -- ADR-003 #3, pose_xmp_roundtrip):
  * poses from the odom bag are T_lidar_in_map (body->map). The camera<->LiDAR extrinsic is applied
    EXACTLY ONCE here, via the same compose_world_to_cam as fuse_pano.py (values embedded, verbatim).
  * xcr:Rotation = world->camera rotation, ROW-MAJOR, camera axes x right / y down / z into the scene
    (RealityScan coordinate-systems reference, 2026-06-08). xcr:Position = camera centre C = -R^T t.
  * xcr:FocalLength35mm = 36 * fx / W   (= 15.914228 for our K -- matches the ratified recipe prior)
    xcr:AspectRatio = fy / fx ; PrincipalPointU = (cx - W/2)/W ; PrincipalPointV = (cy - H/2)/H
  * frames are UNDISTORTED, so DistortionModel=brown3 with all-zero coefficients (sidesteps RS's
    brown3t2 t1/t2 swap). cv2.undistort keeps K, so the XMP intrinsics are exact for the written image.
  * association is on header.stamp (NOT bag-record time -- the II-C degradation fault), with
    tau = lidar_clock - camera_clock (tau_solve_v2 sign): pose looked up at t_img + tau.
    Stop-and-shoot frames are immune to tau; moving frames inherit its error (~18 cm/s of walking).

Run (Anaconda Prompt, rigstation):
    python rs_bundle.py --bag <ORIG_BAG_DIR> --odom <RESOLVE_ODOM_BAG_DIR> --cloud <resolve_scans.pcd> --out <OUT_DIR>
        [--tau 0.18] [--prior exact|locked|initial] [--min-move 0.08] [--min-rot 4] [--max-frames 900]
"""
import os, sys, csv, json, argparse, shutil, struct
import numpy as np, cv2
from rosbags.rosbag2 import Reader
from rosbags.typesys import Stores, get_typestore

# ---- EMBEDDED CALIBRATION (verbatim from fuse_pano.py / per_shot_texture.py) ----
K = np.array([[848.759, 0, 921.002], [0, 849.231, 565.962], [0, 0, 1]], dtype=np.float64)
DIST = np.array([-0.014979, -0.013547, -0.001997, 0.000698, 0.003842])
R_L2C = np.array([
    [0.079231956747140869, 0.99456000522703925, -0.067621690549788172],
    [-0.98716139340257103, 0.087718305377614436, 0.13348364048516903],
    [0.13868915028045117, 0.056177352237994721, 0.9887413335600036]])
T_L2C = np.array([0.018336757321533628, -0.053568141733719279, -0.15964461058920226])
IMG_W, IMG_H = 1920, 1200

# ---- RIG CONSTANTS, measured on fusioncap_130955 (Masters 20.13.83 XIV-D/E, 84 XV-C, 85) ----
RIG = dict(
    tau=-0.308,                                   # lidar_clock - camera_clock [s]; rotations of 758 photos, four subsets within 0.002 s
    mount_deg=[-0.536, 1.689, 1.479],             # R_cam = E(mount) @ R_L2C @ R_wl^T ; camera frame x right / y down / z forward
    cam_offset_m=[0.024, -0.050, -0.104],         # the camera centre sits here, in the camera frame, from where T_L2C puts it
    lens=dict(fx=869.239, fy=877.928, cx=919.286, cy=575.103, k1=0.014764, k2=-0.003088),   # of the frames AFTER undistort(K, DIST)
)

def small_R(deg_xyz):
    v = np.radians(np.asarray(deg_xyz, float)); a = np.linalg.norm(v)
    if a < 1e-12: return np.eye(3)
    k = v / a; Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * Kx + (1 - np.cos(a)) * Kx @ Kx

def rectify_maps(lens):
    """ONE remap raw -> final pinhole (fx, fy, cx, cy; no distortion).
    final pixel -> where it sits in the undistort(K, DIST) frame (the solved k1, k2 about the solved centre) -> where that sits
    in the raw frame (OpenCV model K, DIST).  Same result as cv2.undistort followed by rs_photolidar's rectify, one interpolation."""
    u, v = np.meshgrid(np.arange(IMG_W, dtype=np.float64), np.arange(IMG_H, dtype=np.float64))
    x = (u - lens["cx"]) / lens["fx"]; y = (v - lens["cy"]) / lens["fy"]; r2 = x * x + y * y; f = 1 + lens["k1"] * r2 + lens["k2"] * r2 * r2
    uu = lens["fx"] * x * f + lens["cx"]; vu = lens["fy"] * y * f + lens["cy"]                       # in the undistort(K, DIST) frame
    xn = (uu - K[0, 2]) / K[0, 0]; yn = (vu - K[1, 2]) / K[1, 1]; r2 = xn * xn + yn * yn
    k1, k2, p1, p2, k3 = DIST; rad = 1 + k1 * r2 + k2 * r2 * r2 + k3 * r2 * r2 * r2
    xd = xn * rad + 2 * p1 * xn * yn + p2 * (r2 + 2 * xn * xn); yd = yn * rad + p1 * (r2 + 2 * yn * yn) + 2 * p2 * xn * yn
    return (K[0, 0] * xd + K[0, 2]).astype(np.float32), (K[1, 1] * yd + K[1, 2]).astype(np.float32)

def final_K(lens):
    return np.array([[lens["fx"], 0, lens["cx"]], [0, lens["fy"], lens["cy"]], [0, 0, 1.0]])

ODOM_TOPIC = "/aft_mapped_to_init"
IMU_TOPIC = "/unilidar/imu"
PX_PER_DEG = 15.0            # this lens, near the centre (Master 88)


# ---- v7: clocks ----
def camera_clock(bag, topic):
    """one quick pass over the camera topic: recorder time and header stamp of every photo (no decoding)."""
    bt, st = [], []
    with Reader(bag) as r:
        conns = [c for c in r.connections if c.topic == topic]
        for conn, t, raw in r.messages(connections=conns):
            sec, nsec = struct.unpack_from("<iI", raw, 4)
            bt.append(t * 1e-9); st.append(sec * 1_000_000_000 + nsec)
    return np.array(bt), np.array(st, dtype=np.int64)

def read_gyro(bag, ts):
    """the L2's gyro from the raw recording -> times, 'turn so far' [rad], or (None, None) if the bag has none."""
    t, w = [], []
    with Reader(bag) as r:
        conns = [c for c in r.connections if c.topic == IMU_TOPIC]
        if not conns: return None, None
        for conn, bt, raw in r.messages(connections=conns):
            m = ts.deserialize_cdr(raw, conn.msgtype)
            t.append(m.header.stamp.sec + m.header.stamp.nanosec * 1e-9); w.append([m.angular_velocity.x, m.angular_velocity.y, m.angular_velocity.z])
    t = np.array(t); w = np.array(w)
    if len(t) < 500: return None, None
    o = np.argsort(t, kind="stable"); t, w = t[o], w[o]; keep = np.r_[True, np.diff(t) > 0]; t, w = t[keep], w[keep]
    hz = (len(t) - 1) / (t[-1] - t[0]); win = max(10, int(2 * hz))
    mag = np.linalg.norm(w - np.median(w, axis=0), axis=1); cs = np.r_[0, np.cumsum(mag)]
    q = int(np.argmin(cs[win:] - cs[:-win])); w = w - w[q:q + win].mean(0)           # zero from its quietest 2 s
    return t, np.vstack([np.zeros(3), np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(t)[:, None], axis=0)])

def gyro_turn(tg, Cum, t0, t1):
    return np.stack([np.interp(t1, tg, Cum[:, k]) - np.interp(t0, tg, Cum[:, k]) for k in range(3)], axis=1)

def _kabsch(a, b):
    A = b.T @ a; U, _, Vt = np.linalg.svd(A); D = np.diag([1.0, 1.0, np.sign(np.linalg.det(U @ Vt)) or 1.0]); return U @ D @ Vt

def _highpass(x, win):
    k = np.ones(win); cnt = np.convolve(np.ones(len(x)), k, "same")
    return x - np.stack([np.convolve(x[:, a], k, "same") / cnt for a in range(x.shape[1])], axis=1)

def odom_minus_gyro(ot, oq, tg, Cum, skip=3.0):
    """d [s] such that the solve's pose stamped t + d is the rig's attitude at gyro time t.  The solve's turning (from its
    quaternions) is matched to the gyro's over 40 ms steps, quick motion only.  -> d, match (1 = identical)"""
    lo = max(ot[0] + skip, tg[0] + 0.2); hi = min(ot[-1], tg[-1]) - 0.2
    if hi - lo < 5.0: return None, 0.0
    step, span = 0.010, 0.040
    tj = np.arange(lo, hi - span, step)
    i0 = np.clip(np.searchsorted(ot, tj), 0, len(ot) - 1); i1 = np.clip(np.searchsorted(ot, tj + span), 0, len(ot) - 1)
    if np.median(ot[i1] - ot[i0]) < 0.5 * span: return None, 0.0                       # the solve is too sparse here
    dv = np.empty((len(tj), 3))
    for n_, (a_, b_) in enumerate(zip(i0, i1)):
        Rd = quat_to_R(oq[a_]).T @ quat_to_R(oq[b_]); dv[n_] = cv2.Rodrigues(Rd)[0].ravel()
    ta, tb = ot[i0], ot[i1]                                                            # the solve's own times for each step
    hp = 101; c = _highpass(dv, hp); best = (-2.0, 0.0); curve = []
    grid = np.arange(-0.080, 0.080001, 0.001)
    M = None
    for d in grid:
        g = _highpass(gyro_turn(tg, Cum, ta - d, tb - d), hp)
        if M is None or True:
            Mx = _kabsch(g, c)
        gm = g @ Mx.T; r = float((c * gm).sum() / np.sqrt((c * c).sum() * (gm * gm).sum() + 1e-30)); curve.append(r)
        if r > best[0]: best = (r, d)
    curve = np.array(curve); j = int(np.argmax(curve)); d = grid[j]
    if 0 < j < len(grid) - 1:
        y0, y1, y2 = curve[j - 1], curve[j], curve[j + 1]; den = y0 - 2 * y1 + y2
        if den < 0: d += 0.5 * (y0 - y2) / den * 0.001
    return float(d), float(curve[j])

class Clap:
    """photo time from clap.json (clap.py v1.1): stretches of frame counts, each a straight line."""
    def __init__(self, path):
        j = json.load(open(path)); self.path = path; self.j = j
        if "stretches" not in j: raise SystemExit("[FAIL] %s has no stretches: it is not from clap.py v1.1 or later." % path)
        if j.get("verdict") != "CONSISTENT": raise SystemExit("[FAIL] %s says %s. Its times are not to be used." % (path, j.get("verdict")))
        if not j.get("stamps_are_frame_count", False): raise SystemExit("[FAIL] %s: the stamps of that recording are not a frame count." % path)
        self.stamp0 = int(j["stamp0_ns"]); self.period = float(j["period_s"]); self.frames = int(j["frames"])
        self.st = [(int(s["count_from"]), int(s["count_to"]), float(s["t0_s"])) for s in j["stretches"]]
    def count(self, ns): return int(round((ns - self.stamp0) * 1e-9 * 30))
    def time(self, ns):
        """-> (true time [s], frame count, stretch number from 1) or (None, count, 0)"""
        k = self.count(ns)
        for n_, (a_, b_, t0) in enumerate(self.st):
            if a_ <= k <= b_: return t0 + k * self.period, k, n_ + 1
        return None, k, 0


def compose_world_to_cam(R_wl, t_wl, E=None, off=None):
    """T_lidar_in_map (body->map) -> world-to-camera. Extrinsic applied ONCE, here (fuse_pano verbatim), then the measured
    mounting rotation E (R = E @ R_L2C @ R_wl^T; the centre does not move) and the camera-centre offset (C += R^T @ off)."""
    R = R_L2C @ R_wl.T
    t = T_L2C - R @ t_wl
    if E is None and off is None: return R, t
    C = -R.T @ t
    if E is not None: R = E @ R
    if off is not None: C = C + R.T @ np.asarray(off, float)
    return R, -R @ C


# ---- pose math (verbatim: pointlio_pose_matcher v2 / make_full_pan_anchor) ----
def quat_normalize(q):
    q = np.asarray(q, dtype=np.float64); n = np.linalg.norm(q)
    if n < 1e-12: raise ValueError("zero-norm quaternion")
    return q / n

def quat_slerp(q0, q1, u):
    q0 = quat_normalize(q0); q1 = quat_normalize(q1); dot = float(np.dot(q0, q1))
    if dot < 0.0: q1 = -q1; dot = -dot
    dot = min(1.0, max(-1.0, dot)); perp = q1 - dot * q0; sin0 = float(np.linalg.norm(perp))
    if sin0 < 1e-12: return quat_normalize(q0 + u * (q1 - q0))
    theta0 = np.arctan2(sin0, dot)
    return quat_normalize(np.sin((1-u)*theta0)/sin0 * q0 + np.sin(u*theta0)/sin0 * q1)

def quat_to_R(q):
    x, y, z, w = quat_normalize(q)
    return np.array([
        [1-2*(y*y+z*z),   2*(x*y-z*w),   2*(x*z+y*w)],
        [  2*(x*y+z*w), 1-2*(x*x+z*z),   2*(y*z-x*w)],
        [  2*(x*z-y*w),   2*(y*z+x*w), 1-2*(x*x+y*y)]], dtype=np.float64)

def interpolate_pose(odom_t, odom_pos, odom_quat, tq, max_gap=0.5):
    M = len(odom_t)
    if M == 0 or tq < odom_t[0] or tq > odom_t[-1]: return None, None, False
    j = int(np.searchsorted(odom_t, tq))
    if j < M and odom_t[j] == tq: return odom_pos[j].copy(), quat_normalize(odom_quat[j]), True
    i = j - 1; t0, t1 = odom_t[i], odom_t[i+1]; gap = t1 - t0
    if gap > max_gap: return None, None, False
    u = (tq - t0) / gap
    return odom_pos[i] + u*(odom_pos[i+1]-odom_pos[i]), quat_slerp(odom_quat[i], odom_quat[i+1], u), True


# ---- bag readers (header.stamp everywhere) ----
def read_odom(bag, ts):
    t, p, q = [], [], []
    with Reader(bag) as r:
        conns = [c for c in r.connections if c.topic == ODOM_TOPIC]
        if not conns: raise SystemExit("no %s in %s" % (ODOM_TOPIC, bag))
        for conn, bt, raw in r.messages(connections=conns):
            m = ts.deserialize_cdr(raw, conn.msgtype)
            t.append(m.header.stamp.sec + m.header.stamp.nanosec * 1e-9)
            pp = m.pose.pose.position; qq = m.pose.pose.orientation
            p.append([pp.x, pp.y, pp.z]); q.append([qq.x, qq.y, qq.z, qq.w])
    t = np.array(t); p = np.array(p); q = np.array(q)
    o = np.argsort(t); t, p, q = t[o], p[o], q[o]
    keep = np.concatenate([[True], np.diff(t) > 0])
    return t[keep], p[keep], q[keep]

def image_topic(bag):
    with Reader(bag) as r:
        cand = {c.topic: c.msgcount for c in r.connections if 'Image' in c.msgtype}
    if not cand: raise SystemExit("no image topic in %s" % bag)
    comp = [t for t in cand if 'compress' in t.lower()]
    return comp[0] if comp else max(cand, key=cand.get)

def iter_images(bag, topic, ts):
    """yields (header_stamp_s, header_stamp_ns_int, msgtype, loader) in bag order; loader() gives the message (decoded only when wanted)"""
    with Reader(bag) as r:
        conns = [c for c in r.connections if c.topic == topic]
        for conn, bt, raw in r.messages(connections=conns):
            sec, nsec = struct.unpack_from("<iI", raw, 4)
            ns = int(sec) * 1_000_000_000 + int(nsec)
            yield ns * 1e-9, ns, conn.msgtype, (lambda raw=raw, mt=conn.msgtype: ts.deserialize_cdr(raw, mt))

def decode(msgtype, m):
    if 'CompressedImage' in msgtype:
        return cv2.imdecode(np.frombuffer(bytes(m.data), np.uint8), cv2.IMREAD_COLOR)
    buf = np.frombuffer(bytes(m.data), np.uint8); enc = m.encoding.lower()
    if enc in ('bgr8', 'rgb8'):
        img = buf.reshape(m.height, m.width, 3)
        return img[:, :, ::-1].copy() if enc == 'rgb8' else img.copy()
    raise RuntimeError("unhandled encoding %s" % enc)


# ---- PCD / PLY ----
def read_pcd_xyzi(path):
    with open(path, 'rb') as f:
        while True:
            line = f.readline()
            if not line or line.startswith(b'DATA'): break
        raw = np.fromfile(f, dtype=np.float32)
    n = raw.size // 8
    raw = raw[:n * 8].reshape(n, 8)
    return raw[:, :3].astype(np.float64), raw[:, 3].copy()

def write_ply_rgb(path, P, rgb):
    """binary little-endian PLY, float xyz + uint8 rgb (the format RealityScan/CloudCompare read as colour)"""
    n = len(P)
    hdr = ("ply\nformat binary_little_endian 1.0\nelement vertex %d\n"
           "property float x\nproperty float y\nproperty float z\n"
           "property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n" % n).encode()
    dt = np.dtype([('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('r', 'u1'), ('g', 'u1'), ('b', 'u1')])
    arr = np.empty(n, dt)
    arr['x'], arr['y'], arr['z'] = P[:, 0], P[:, 1], P[:, 2]
    arr['r'], arr['g'], arr['b'] = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    with open(path, 'wb') as f:
        f.write(hdr); arr.tofile(f)


# ---- XMP ----
XMP_TMPL = """<x:xmpmeta xmlns:x="adobe:ns:meta/">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description xcr:Version="3" xcr:PosePrior="{prior}" xcr:Coordinates="absolute"
       xcr:DistortionModel="brown3" xcr:FocalLength35mm="{f35:.6f}" xcr:Skew="0"
       xcr:AspectRatio="{aspect:.6f}" xcr:PrincipalPointU="{ppu:.6f}" xcr:PrincipalPointV="{ppv:.6f}"
       xcr:CalibrationPrior="exact" xcr:CalibrationGroup="-1" xcr:DistortionGroup="-1"
       xmlns:xcr="http://www.capturingreality.com/ns/xcr/1.1#">
      <xcr:Rotation>{rot}</xcr:Rotation>
      <xcr:Position>{pos}</xcr:Position>
      <xcr:DistortionCoeficients>0 0 0 0 0 0</xcr:DistortionCoeficients>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>
"""

def write_xmp(path, R_cw, C, prior, Kf=None):
    Kf = K if Kf is None else Kf
    f35 = 36.0 * Kf[0, 0] / IMG_W
    aspect = Kf[1, 1] / Kf[0, 0]
    ppu = (Kf[0, 2] - IMG_W / 2.0) / IMG_W
    ppv = (Kf[1, 2] - IMG_H / 2.0) / IMG_W          # WIDTH: RealityScan reads both principal-point values in units of the image width [OBS 2026-11-29]
    rot = " ".join("%.9f" % v for v in R_cw.reshape(-1))
    pos = " ".join("%.6f" % v for v in C)
    with open(path, "w") as f:
        f.write(XMP_TMPL.format(prior=prior, f35=f35, aspect=aspect, ppu=ppu, ppv=ppv, rot=rot, pos=pos))


def rot_angle(Ra, Rb):
    return float(np.degrees(np.arccos(np.clip((np.trace(Ra.T @ Rb) - 1) / 2, -1, 1))))


# ---- main ----
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bag", required=True, help="ORIGINAL capture bag dir (camera frames)")
    ap.add_argument("--odom", required=True, help="re-solved odom bag dir (resolve_<bag>_<mode>/)")
    ap.add_argument("--cloud", required=True, help="re-solved scans.pcd")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tau", type=float, default=None, help="lidar_clock - camera_clock [s] (tau_solve_v2 sign); default = the rig constant (-0.308)")
    ap.add_argument("--constants", default="", help="JSON file replacing any of the rig constants: tau, mount_deg, cam_offset_m, lens{fx,fy,cx,cy,k1,k2}")
    ap.add_argument("--overwrite", action="store_true", help="allow an existing, non-empty --out (it is deleted first)")
    ap.add_argument("--prior", default="exact", choices=["exact", "locked", "initial"])
    ap.add_argument("--min-move", type=float, default=0.08, help="m between kept frames")
    ap.add_argument("--min-rot", type=float, default=4.0, help="deg between kept frames")
    ap.add_argument("--max-frames", type=int, default=900, help="cap; thinned evenly over the whole capture")
    ap.add_argument("--jpeg-q", type=int, default=95)
    ap.add_argument("--clap", default="", help="clap_<name>.json from clap.py v1.1: photo times from the motion (needed for the compressed camera node)")
    ap.add_argument("--skip-start", type=float, default=3.0, help="seconds of the solve left out at its start (Point-LIO's start-up transient)")
    ap.add_argument("--pick", type=int, default=6, help="with a gyro: of this many consecutive candidate photos, keep the one taken while the rig turned least")
    ap.add_argument("--shutter", type=float, default=0.0, help="exposure time [s] used only to REPORT smear in px (default: the frame period, the longest it can be)")
    ap.add_argument("--trust-stamps", action="store_true", help="without --clap: skip the check of the camera's stamps against the recorder's clock")
    a = ap.parse_args()

    rig = json.loads(json.dumps(RIG))
    if a.constants:
        new = json.load(open(a.constants)); bad = [k for k in new if k not in RIG]
        if bad: raise SystemExit("--constants: unknown key(s) %s (allowed: %s)" % (bad, sorted(RIG)))
        for k, v in new.items():
            if k == "lens": rig["lens"].update(v)
            else: rig[k] = v
    if a.tau is not None: rig["tau"] = a.tau
    tau_default = a.tau is None and not (a.constants and "tau" in json.load(open(a.constants)))
    a.tau = float(rig["tau"]); E = small_R(rig["mount_deg"]); OFF = np.asarray(rig["cam_offset_m"], float); LENS = {k: float(v) for k, v in rig["lens"].items()}
    Kf = final_K(LENS); map_x, map_y = rectify_maps(LENS)
    print("rs_bundle v7 -- rig constants: tau %+.3f s | mount %s deg | camera offset %s m | lens fx %.1f fy %.1f cx %.1f cy %.1f k1 %+.4f k2 %+.4f (%.3f mm)"
          % (a.tau, list(rig["mount_deg"]), list(rig["cam_offset_m"]), LENS["fx"], LENS["fy"], LENS["cx"], LENS["cy"], LENS["k1"], LENS["k2"], 36.0 * LENS["fx"] / IMG_W))

    ts = get_typestore(Stores.ROS2_HUMBLE)
    topic = image_topic(a.bag)

    # ---- v7: whose clock do the photos' stamps run on? ----
    print("[0/5] clocks: camera stamps against the recorder, %s" % a.bag)
    cbt, cst = camera_clock(a.bag, topic)
    if len(cbt) < 2: raise SystemExit("[FAIL] fewer than two photos on %s" % topic)
    drift = (cst[-1] - cst[0]) * 1e-9 - (cbt[-1] - cbt[0]); lead = cst[0] * 1e-9 - cbt[0]
    steps = np.diff(cst) * 1e-9 * 30; ladder = bool(np.all(np.abs(steps - np.round(steps)) < 0.01))
    print("      %d photos; stamp minus recorder %+.3f s at the first, %+.3f s at the last (drift %+.3f s)%s"
          % (len(cst), lead, cst[-1] * 1e-9 - cbt[-1], drift, "; every step a whole number of 1/30 s: the stamps are a frame count" if ladder else ""))
    clap = Clap(a.clap) if a.clap else None
    if clap is None:
        if abs(drift) > 0.050 and not a.trust_stamps:
            raise SystemExit("[FAIL] the camera's stamps drift by %+.3f s against the recorder's clock over this recording. They are not time.\n"
                             "       Run clap.py on this recording and pass its result:  --clap clap_<name>.json   (no single --tau can fix a drift)" % drift)
        if tau_default: print("NOTE: tau is the 130955 value (raw-camera pipeline). On another camera path, measure it (align --priors draft, poses) and re-run with --tau.")
    else:
        if clap.stamp0 != int(cst[0]) or clap.frames != len(cst):
            raise SystemExit("[FAIL] %s does not belong to this recording (its first stamp / photo count: %d / %d; this recording: %d / %d)."
                             % (a.clap, clap.stamp0, clap.frames, int(cst[0]), len(cst)))
        print("      photo times from %s: %d stretch(es), %.4f photos per second, %d of %d photos timed"
              % (a.clap, len(clap.st), 1.0 / clap.period, int(clap.j.get("photos_timed", 0)), clap.frames))
    if os.path.exists(a.out) and os.listdir(a.out):
        if not a.overwrite: raise SystemExit("[FAIL] --out %s exists and is not empty. Give a new folder (saved RealityScan projects point at their bundle), or --overwrite." % a.out)
        shutil.rmtree(a.out)
    os.makedirs(os.path.join(a.out, "images"), exist_ok=True)

    print("[1/5] odom (re-solved):", a.odom)
    ot, op, oq = read_odom(a.odom, ts)
    print("      %d poses, %.1f s, extent x %.2f y %.2f z %.2f m" % (len(ot), ot[-1]-ot[0], *(op.max(0)-op.min(0))))

    tg, Cum = read_gyro(a.bag, ts)
    d_odom = 0.0
    if clap is not None:
        if tg is None: raise SystemExit("[FAIL] --clap needs the gyro (%s) in the raw recording; none found." % IMU_TOPIC)
        d_odom, r_odom = odom_minus_gyro(ot, oq, tg, Cum, a.skip_start)
        if d_odom is None or r_odom < 0.5 or abs(d_odom) > 0.060:
            raise SystemExit("[FAIL] the solve's turning does not match the gyro's (shift %s, match %.2f). The solve and the recording may not belong together."
                             % ("none" if d_odom is None else "%+.3f s" % d_odom, r_odom))
        print("      the solve's clock against the gyro's: %+.4f s (match %.3f); poses are read at photo time %+.4f s" % (d_odom, r_odom, d_odom))
        a.tau = float(d_odom)            # in the sense rs_merge's 'poses' stage means it: pose time minus the time in the image name
        rig["tau"] = a.tau
    shutter = a.shutter if a.shutter > 0 else (clap.period if clap is not None else 1.0 / 30)
    def turn_rate(t_photo):
        """deg/s of the rig while this photo was exposed (gyro, mean over the shutter), or nan"""
        if tg is None or t_photo - shutter / 2 < tg[0] or t_photo + shutter / 2 > tg[-1]: return float("nan")
        v = gyro_turn(tg, Cum, np.array([t_photo - shutter / 2]), np.array([t_photo + shutter / 2]))[0]
        return float(np.degrees(np.linalg.norm(v)) / shutter)
    by_gyro = tg is not None and clap is not None
    print("[2/5] frames from %s on %s  (%s, prior %s; photos chosen by %s)" % (topic, a.bag, ("times from the clap" if clap is not None else "tau %+.3f s" % a.tau), a.prior,
          ("least turning of %d" % a.pick) if by_gyro else "sharpest of 3"))
    kept = []            # dicts
    lastR, lastC = None, None
    n_all = n_pose = n_untimed = n_start = 0
    pending = []         # candidate group (consecutive frames past the motion threshold)
    def flush():
        """keep one photo of the pending group; write its rectified JPEG NOW (raw-era bags hold
        6.9 MB frames -- never keep hundreds in RAM on the Jetson).  With a gyro: the one taken while the rig turned
        least (only that one is decoded).  Without: the sharpest."""
        nonlocal lastR, lastC
        if not pending: return
        if by_gyro:
            best = min(pending, key=lambda d: (d["rate"] if d["rate"] == d["rate"] else 1e9))
            best["img"] = decode(best["mt"], best["load"]())
            if best["img"] is None:
                pending.clear(); return
            best["sharp"] = float(cv2.Laplacian(cv2.cvtColor(best["img"], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
        else:
            best = max(pending, key=lambda d: d["sharp"])
        und = cv2.remap(best["img"], map_x, map_y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)   # raw -> final pinhole in one pass; the XMP carries that pinhole
        cv2.imwrite(os.path.join(a.out, "images", "img_%d.jpg" % best["ns"]), und, [cv2.IMWRITE_JPEG_QUALITY, a.jpeg_q])
        best["img"] = None
        for d in pending: d["img"] = None; d["load"] = None
        kept.append(best); lastR, lastC = best["R_cw"], best["C"]
        pending.clear()
    for t_hdr, ns_hdr, mt, load in iter_images(a.bag, topic, ts):
        n_all += 1
        if clap is not None:
            t_img, kcount, stretch = clap.time(ns_hdr)
            if t_img is None:
                n_untimed += 1
                if pending: flush()
                continue
            ns = int(round(t_img * 1e9))                 # the name carries the TRUE time
        else:
            t_img, kcount, stretch, ns = t_hdr, -1, 0, ns_hdr
        t_pose = t_img + a.tau
        if t_pose < ot[0] + a.skip_start:
            n_start += 1; continue
        p, q, ok = interpolate_pose(ot, op, oq, t_pose)
        if not ok: continue
        n_pose += 1
        R_wl = quat_to_R(q)
        R_cw, t_cw = compose_world_to_cam(R_wl, p, E, OFF)
        C = -R_cw.T @ t_cw
        moved = lastC is None or np.linalg.norm(C - lastC) >= a.min_move or rot_angle(lastR, R_cw) >= a.min_rot
        if moved:
            rate = turn_rate(t_img)
            if by_gyro:
                pending.append(dict(ns=ns, t=t_img, R_cw=R_cw, t_cw=t_cw, C=C, img=None, sharp=0.0, mt=mt, load=load, rate=rate, k=kcount, stretch=stretch, ns_hdr=ns_hdr))
                if len(pending) >= max(1, a.pick): flush()
            else:
                img = decode(mt, load())
                if img is None: continue
                g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                sharp = float(cv2.Laplacian(g, cv2.CV_64F).var())
                pending.append(dict(ns=ns, t=t_img, R_cw=R_cw, t_cw=t_cw, C=C, img=img, sharp=sharp, mt=mt, load=None, rate=rate, k=kcount, stretch=stretch, ns_hdr=ns_hdr))
                if len(pending) >= 3: flush()
        elif pending:
            flush()
    flush()
    n_kept_all = len(kept)
    if len(kept) > a.max_frames:
        # thin EVENLY over the whole walk (never truncate the end of the capture)
        sel = set(np.round(np.linspace(0, len(kept) - 1, a.max_frames)).astype(int).tolist())
        for i, d in enumerate(kept):
            if i not in sel:
                os.remove(os.path.join(a.out, "images", "img_%d.jpg" % d["ns"]))
        kept = [d for i, d in enumerate(kept) if i in sel]
    print("      frames %d | no time (around a break) %d | in the solve's first %.1f s %d | poseable %d | kept %d of %d motion-spaced (%.2f m / %.0f deg, %s; cap %d, thinned evenly)"
          % (n_all, n_untimed, a.skip_start, n_start, n_pose, len(kept), n_kept_all, a.min_move, a.min_rot, ("least turning of %d" % a.pick) if by_gyro else "sharpest of 3", a.max_frames))
    if not kept: raise SystemExit("no frames kept -- check tau / odom overlap")
    n_expect = n_all - n_untimed - n_start
    if clap is not None and n_pose < 0.98 * n_expect:
        raise SystemExit("[FAIL] only %d of %d timed photos found a pose in the solve. The photo times and the solve do not cover the same span." % (n_pose, n_expect))
    rates = np.array([d["rate"] for d in kept], float); rates = rates[rates == rates]
    if len(rates):
        sm = rates * shutter * PX_PER_DEG
        print("      kept photos, turning while exposed: median %.1f deg/s (p90 %.1f); smear at a %.1f ms shutter: median %.1f px, p90 %.1f, worst %.1f; under 2 px: %d %%, under 5 px: %d %%"
              % (np.median(rates), np.percentile(rates, 90), shutter * 1e3, np.median(sm), np.percentile(sm, 90), sm.max(), round(100 * (sm < 2).mean()), round(100 * (sm < 5).mean())))
    tk = np.array([d["t"] for d in kept]); gaps = np.diff(tk)
    if len(gaps): print("      kept photos span %.1f s of the recording; longest stretch with none kept: %.1f s" % (tk[-1] - tk[0], gaps.max()))

    print("[3/5] writing XMP sidecars (frames were written as they were kept)")
    rows = []
    for d in kept:
        name = "img_%d" % d["ns"]
        write_xmp(os.path.join(a.out, "images", name + ".xmp"), d["R_cw"], d["C"], a.prior, Kf)
        fwd = d["R_cw"].T @ np.array([0, 0, 1.0])
        rows.append([name, "%.6f" % d["t"], *["%.4f" % v for v in d["C"]], "%.1f" % np.degrees(np.arctan2(fwd[1], fwd[0])), "%.0f" % d["sharp"],
                     "%.2f" % d["rate"], "%.2f" % (d["rate"] * shutter * PX_PER_DEG), d["k"], d["stretch"], d["ns_hdr"]])
    with open(os.path.join(a.out, "manifest.csv"), "w", newline="") as f:      # stamp_s = the photo's time as used for its pose (true time with --clap)
        w = csv.writer(f); w.writerow(["image", "stamp_s", "cx", "cy", "cz", "heading_deg", "sharpness", "turn_dps", "smear_px", "frame_count", "stretch", "node_stamp_ns"]); w.writerows(rows)
    with open(os.path.join(a.out, "lidar_poses.csv"), "w", newline="") as f:      # every re-solved pose: lets the cloud cleaner place each LiDAR point in time
        w = csv.writer(f); w.writerow(["stamp_s", "x", "y", "z", "qx", "qy", "qz", "qw"])
        for t_, p_, q_ in zip(ot, op, oq): w.writerow(["%.6f" % t_, *["%.5f" % v for v in p_], *["%.7f" % v for v in q_]])
    json.dump(dict(tool="rs_bundle v7", photo_times=("clap" if clap is not None else "header stamp + tau"),
                   clap=(dict(file=os.path.abspath(a.clap), tool=clap.j.get("tool"), period_s=clap.period, stretches=clap.j["stretches"], breaks=clap.j.get("breaks", [])) if clap is not None else None),
                   odom_minus_gyro_s=d_odom, skip_start_s=a.skip_start, shutter_for_smear_s=shutter,
                   counts=dict(read=n_all, untimed=n_untimed, in_start=n_start, poseable=n_pose, kept=len(kept)),
                   camera_stamps=dict(lead_first_s=float(lead), drift_s=float(drift), frame_count=ladder), constants=rig, principal_point_units="width", image=[IMG_W, IMG_H], frames=len(kept), frames_read=n_all,
                   raw_K=K.tolist(), raw_dist=DIST.tolist(), R_L2C=R_L2C.tolist(), T_L2C=T_L2C.tolist(), odom_poses=int(len(ot)),
                   bag=os.path.abspath(a.bag), odom=os.path.abspath(a.odom), cloud=os.path.abspath(a.cloud)), open(os.path.join(a.out, "bundle.json"), "w"), indent=1)

    print("[4/5] colouring the cloud from the kept frames (z-buffer, best-centred camera)")
    P, inten = read_pcd_xyzi(a.cloud)
    col = np.zeros((len(P), 3), np.float32); best = np.full(len(P), -1.0)
    cx, cy, diag = Kf[0, 2], Kf[1, 2], np.hypot(IMG_W / 2, IMG_H / 2)
    OS = 0.5; w2, h2 = int(IMG_W * OS), int(IMG_H * OS)
    for i, d in enumerate(kept):
        img = cv2.imread(os.path.join(a.out, "images", "img_%d.jpg" % d["ns"]))
        pc = (d["R_cw"] @ P.T + d["t_cw"].reshape(3, 1)).T
        z = pc[:, 2]; infront = z > 0.15
        px = cv2.projectPoints(pc, np.zeros(3), np.zeros(3), Kf, np.zeros(5))[0].reshape(-1, 2)   # the final pinhole image
        u, v = px[:, 0], px[:, 1]
        fin = np.isfinite(u) & np.isfinite(v)
        inframe = infront & fin & (u >= 0) & (u < IMG_W) & (v >= 0) & (v < IMG_H)
        idx = np.where(inframe)[0]
        if not len(idx): continue
        ui = np.zeros(len(P), int); vi = np.zeros(len(P), int)
        ui[idx] = np.clip((u[idx] * OS).astype(int), 0, w2 - 1); vi[idx] = np.clip((v[idx] * OS).astype(int), 0, h2 - 1)
        zb = np.full((h2, w2), 1e9, np.float32)
        np.minimum.at(zb, (vi[idx], ui[idx]), z[idx].astype(np.float32))
        zb = cv2.erode(zb, np.ones((3, 3), np.uint8))      # 3x3 min-filter: a sparse wall still occludes
        visible = inframe.copy()
        visible[idx] = z[idx] <= zb[vi[idx], ui[idx]] * 1.03 + 0.05
        centered = np.zeros(len(P)); centered[idx] = 1.0 - np.hypot(u[idx] - cx, v[idx] - cy) / diag
        score = np.where(visible, centered, -1.0)
        take = visible & (score > best); ti = np.where(take)[0]
        col[ti] = img[np.clip(v[ti].astype(int), 0, IMG_H - 1), np.clip(u[ti].astype(int), 0, IMG_W - 1)]
        best[ti] = score[ti]
        if (i + 1) % 50 == 0: print("      %d/%d frames" % (i + 1, len(kept)))
    pct = 100.0 * (best > 0).mean()
    lo, hi = np.percentile(inten, [2, 98]); g = np.clip((inten - lo) / (hi - lo + 1e-9), 0, 1)
    gray = (255 * np.power(g, 0.6)).astype(np.uint8)
    rgb = np.empty((len(P), 3), np.uint8)
    coloured = best > 0
    rgb[~coloured] = np.stack([gray[~coloured]] * 3, 1)
    rgb[coloured] = np.clip(col[coloured], 0, 255).astype(np.uint8)[:, ::-1]   # BGR -> RGB
    write_ply_rgb(os.path.join(a.out, "cloud_color.ply"), P, rgb)
    print("      photo-coloured %.1f%% of %d points -> cloud_color.ply" % (pct, len(P)))

    print("[5/5] README_RS.txt")
    with open(os.path.join(a.out, "README_RS.txt"), "w") as f:
        f.write("""RealityScan bundle written by rs_bundle v7 (Master 20.13.89).  Processing is scripted: C:\\rig\\rs\\tools\\rs_merge.py, one stage per command.
  images/img_<stamp_ns>.jpg + .xmp   %d frames, rectified to one pinhole (%.3f mm, zero distortion); PosePrior = %s; PrincipalPointV in WIDTH units
  cloud_color.ply                    the re-solved cloud, photo-coloured
  lidar_poses.csv                    every re-solved LiDAR pose (for the cloud cleaner)
  manifest.csv, bundle.json          frames kept; the constants that were applied
Poses = re-solved Point-LIO, extrinsic applied once, tau %+.3f s, mounting rotation %s deg, camera offset %s m.
Photo times: %s
Order of work (each stage reads a saved project and writes a new one):
  1. align                           photos alone, exact priors -> S1_align<tag>.rsproj
  2. poses (after align --priors draft)   CHECK: the time shift it measures should be near 0 for this bundle
  3. clean the cloud, then lidar --merge-georef --cloud <cleaned cloud>   -> MERGED
  4. mesh --texture-from photos      -> the eye
  5. rs_photolidar.py (v1.2+) on images/ against that model, then 1, 3, 4 again on its output
""" % (len(kept), 36.0 * LENS["fx"] / IMG_W, a.prior, a.tau, list(rig["mount_deg"]), list(rig["cam_offset_m"]),
       ("from the clap (%s): the image names carry the TRUE photo time in ns; tau above is only the solve's clock against the gyro's. %d photos around a break and %d in the solve's first %.1f s were left out."
        % (os.path.basename(a.clap), n_untimed, n_start, a.skip_start)) if clap is not None else "the camera's header stamp + tau (the image names carry that stamp)"))
    print("DONE ->", a.out)


if __name__ == "__main__":
    main()
