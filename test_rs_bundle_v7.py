#!/usr/bin/env python3
"""test_rs_bundle_v7.py -- rs_bundle v7.  Part A: v6's own checks, run on v7 (a camera whose stamps are time).
Part B: a camera whose stamps count frames, drift and miss lost photos; times from a clap file.
Part C (if mkclap.py and clap.py are beside this file): recording -> clap -> bundle, scored against the true camera poses.
(original header) synthetic capture (odom bag + compressed-image bag + PCD) through rs_bundle v5 and v6.
    python test_rs_bundle.py [photo.jpg]      (any 1920x1200 jpg gives the frames texture; a generated pattern otherwise)
Proves: v7 with neutral constants = v5 except the PrincipalPointV unit; v7 poses = the analytic pose at stamp + tau with the
mounting rotation and camera offset; the one-pass rectification = undistort then rectify; new outputs; refuses to delete a bundle."""
import os, sys, re, json, csv, shutil, subprocess, tempfile
import numpy as np, cv2
from rosbags.rosbag2 import Writer
from rosbags.typesys import Stores, get_typestore
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
W, H = 1920, 1200; ok = True
def chk(name, cond, detail=""):
    global ok; ok &= bool(cond); print("  %-86s %s" % (name, "ok" if cond else "FAIL " + str(detail)))
def q_from_yaw_pitch(yaw, pitch):
    cy, sy, cp, sp = np.cos(yaw / 2), np.sin(yaw / 2), np.cos(pitch / 2), np.sin(pitch / 2)
    return np.array([-sy * sp, cy * sp, sy * cp, cy * cp])          # z-yaw then y-pitch, xyzw
def traj(t):
    return np.array([0.4 * np.sin(0.3 * t), 0.3 * np.cos(0.25 * t) - 0.3, 0.05 * np.sin(0.7 * t)]), q_from_yaw_pitch(0.5 * t, 0.2 * np.sin(0.4 * t))
def make(root, photo):
    ts = get_typestore(Stores.ROS2_HUMBLE); T = ts.types
    Time, Header = T['builtin_interfaces/msg/Time'], T['std_msgs/msg/Header']
    def hdr(t, frame='map'): return Header(stamp=Time(sec=int(t), nanosec=int(round((t - int(t)) * 1e9))), frame_id=frame)
    t0 = 1790187000.0; odom, cam = os.path.join(root, 'odom'), os.path.join(root, 'cam')
    with Writer(odom, version=8) as w:
        c = w.add_connection('/aft_mapped_to_init', 'nav_msgs/msg/Odometry', typestore=ts)
        for k in range(0, 12 * 12 + 1):
            t = t0 + k / 12.0; p, q = traj(k / 12.0)
            pose = T['geometry_msgs/msg/PoseWithCovariance'](pose=T['geometry_msgs/msg/Pose'](position=T['geometry_msgs/msg/Point'](x=p[0], y=p[1], z=p[2]), orientation=T['geometry_msgs/msg/Quaternion'](x=q[0], y=q[1], z=q[2], w=q[3])), covariance=np.zeros(36))
            tw = T['geometry_msgs/msg/TwistWithCovariance'](twist=T['geometry_msgs/msg/Twist'](linear=T['geometry_msgs/msg/Vector3'](x=0., y=0., z=0.), angular=T['geometry_msgs/msg/Vector3'](x=0., y=0., z=0.)), covariance=np.zeros(36))
            w.write(c, int(t * 1e9), ts.serialize_cdr(T['nav_msgs/msg/Odometry'](header=hdr(t), child_frame_id='body', pose=pose, twist=tw), 'nav_msgs/msg/Odometry'))
    img = cv2.imread(photo) if photo and os.path.exists(photo) else None
    if img is None:
        rng = np.random.default_rng(0); img = cv2.resize(rng.integers(0, 255, (75, 120, 3), dtype=np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    img = cv2.resize(img, (W, H)); stamps = []
    with Writer(cam, version=8) as w:
        c = w.add_connection('/camera/image_raw/compressed', 'sensor_msgs/msg/CompressedImage', typestore=ts)
        for k in range(0, 40):
            t = t0 + 1.0 + k * 0.25 + 0.013; fr = np.roll(img, k * 17, axis=1); okj, buf = cv2.imencode('.jpg', fr, [cv2.IMWRITE_JPEG_QUALITY, 90])
            w.write(c, int(t * 1e9), ts.serialize_cdr(T['sensor_msgs/msg/CompressedImage'](header=hdr(t, 'camera'), format='jpeg', data=np.frombuffer(buf.tobytes(), np.uint8)), 'sensor_msgs/msg/CompressedImage')); stamps.append(t)
    rng = np.random.default_rng(1); n = 20000; P = np.concatenate([rng.uniform(-3, 3, (n, 2)), rng.choice([-1.4, 1.2], (n, 1))], 1); pcd = os.path.join(root, 'scans.pcd')
    arr = np.zeros((n, 8), np.float32); arr[:, :3] = P; arr[:, 3] = rng.uniform(0, 255, n)
    with open(pcd, 'wb') as f:
        f.write(("# .PCD v0.7\nVERSION 0.7\nFIELDS x y z intensity normal_x normal_y normal_z curvature\nSIZE 4 4 4 4 4 4 4 4\nTYPE F F F F F F F F\nCOUNT 1 1 1 1 1 1 1 1\nWIDTH %d\nHEIGHT 1\nVIEWPOINT 0 0 0 1 0 0 0\nPOINTS %d\nDATA binary\n" % (n, n)).encode()); arr.tofile(f)
    return odom, cam, pcd, t0
def run(tool, odom, cam, pcd, out, extra=()):
    r = subprocess.run([sys.executable, os.path.join(HERE, tool), '--bag', cam, '--odom', odom, '--cloud', pcd, '--out', out, '--min-move', '0.0', '--min-rot', '0.0', *(() if '--skip-start' in extra else ('--skip-start', '0')), *extra], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr
def sidecars(d):
    out = {}
    for f in sorted(os.listdir(os.path.join(d, 'images'))):
        if not f.endswith('.xmp'): continue
        t = open(os.path.join(d, 'images', f)).read(); g = lambda k: float(re.search(r'xcr:%s="([^"]*)"' % k, t).group(1))
        out[f[:-4]] = dict(R=np.array(re.search(r"<xcr:Rotation>([^<]+)", t).group(1).split(), float).reshape(3, 3), C=np.array(re.search(r"<xcr:Position>([^<]+)", t).group(1).split(), float),
                           f35=g('FocalLength35mm'), asp=g('AspectRatio'), u=g('PrincipalPointU'), v=g('PrincipalPointV'), text=t)
    return out

# ---------------------------------------------------------------------------------------------------- part B
def make_b(root):
    """a capture as the compressed camera node records it: stamps = anchor + count/30, camera really at 31.46 per second,
    7 photos lost before the node; gyro and a dense solve from the same analytic motion; the solve stamped 10 ms late."""
    ts = get_typestore(Stores.ROS2_HUMBLE); T = ts.types
    Time, Header = T['builtin_interfaces/msg/Time'], T['std_msgs/msg/Header']
    def hdr(t, frame='map'): return Header(stamp=Time(sec=int(t), nanosec=int(round((t - int(t)) * 1e9)) % 1000000000), frame_id=frame)
    import rs_bundle_v7 as B
    t0 = 1790187000.0; odom, raw = os.path.join(root, 'odomB'), os.path.join(root, 'rawB'); D_ODOM = 0.010
    V = T['geometry_msgs/msg/Vector3']; Q = T['geometry_msgs/msg/Quaternion']
    with Writer(odom, version=8) as w:
        c = w.add_connection('/aft_mapped_to_init', 'nav_msgs/msg/Odometry', typestore=ts)
        for k in range(0, 200 * 14 + 1):
            tt = k / 200.0; p, q = traj(tt)
            pose = T['geometry_msgs/msg/PoseWithCovariance'](pose=T['geometry_msgs/msg/Pose'](position=T['geometry_msgs/msg/Point'](x=p[0], y=p[1], z=p[2]), orientation=Q(x=q[0], y=q[1], z=q[2], w=q[3])), covariance=np.zeros(36))
            tw = T['geometry_msgs/msg/TwistWithCovariance'](twist=T['geometry_msgs/msg/Twist'](linear=V(x=0., y=0., z=0.), angular=V(x=0., y=0., z=0.)), covariance=np.zeros(36))
            w.write(c, int((t0 + tt) * 1e9), ts.serialize_cdr(T['nav_msgs/msg/Odometry'](header=hdr(t0 + tt + D_ODOM), child_frame_id='body', pose=pose, twist=tw), 'nav_msgs/msg/Odometry'))
    rng = np.random.default_rng(5); img = cv2.resize(rng.integers(0, 255, (75, 120, 3), dtype=np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    per = 1 / 31.46; lost = set(range(60, 67)); anchor = t0 + 3.5 + 7.26; first = t0 + 3.5; msgs = []; truth = {}; k = 0
    for n in range(0, 190):
        if n in lost: continue
        t_true = first + n * per; stamp = anchor + k / 30.0; arr = t_true + 0.031
        okj, buf = cv2.imencode('.jpg', np.roll(img, k * 11, axis=1), [cv2.IMWRITE_JPEG_QUALITY, 85])
        msgs.append((arr, 'cam', ts.serialize_cdr(T['sensor_msgs/msg/CompressedImage'](header=hdr(stamp, 'camera'), format='jpeg', data=np.frombuffer(buf.tobytes(), np.uint8)), 'sensor_msgs/msg/CompressedImage')))
        truth[k] = t_true; k += 1
    dt = 0.004
    for i in range(0, int(14 / dt)):
        tt = i * dt; R0 = B.quat_to_R(traj(tt - dt / 2)[1]); R1 = B.quat_to_R(traj(tt + dt / 2)[1]); wv = cv2.Rodrigues(R0.T @ R1)[0].ravel() / dt + np.radians([0.2, -0.1, 0.15])
        m = T['sensor_msgs/msg/Imu'](header=hdr(t0 + tt, 'unilidar_imu'), orientation=Q(x=0., y=0., z=0., w=1.), orientation_covariance=np.zeros(9), angular_velocity=V(x=wv[0], y=wv[1], z=wv[2]),
                                     angular_velocity_covariance=np.zeros(9), linear_acceleration=V(x=0., y=0., z=9.6), linear_acceleration_covariance=np.zeros(9))
        msgs.append((t0 + tt + 0.0003, 'imu', ts.serialize_cdr(m, 'sensor_msgs/msg/Imu')))
    with Writer(raw, version=8) as w:
        cc = w.add_connection('/camera/image_raw/compressed', 'sensor_msgs/msg/CompressedImage', typestore=ts); ci = w.add_connection('/unilidar/imu', 'sensor_msgs/msg/Imu', typestore=ts)
        for tt, kind, d in sorted(msgs, key=lambda x: x[0]): w.write(cc if kind == 'cam' else ci, int(tt * 1e9), d)
    # the clap file, written from the truth: two stretches, the photos around the break untimed
    n_k = k; stamp0 = int(round(anchor * 1e9)); stamp0 = int(anchor) * 1000000000 + int(round((anchor - int(anchor)) * 1e9)) % 1000000000
    A_to, B_from = 50, 70                                   # counts 51..69 untimed (the 7 photos were lost between counts 59 and 60)
    clapf = os.path.join(root, 'clap_B.json')
    json.dump(dict(tool="clap v1.1", verdict="CONSISTENT", why=[], frames=n_k, stamps_are_frame_count=True, stamp0_ns=stamp0, stamp_step_s=1 / 30, period_s=per, photos_timed=n_k - 19,
                   stretches=[dict(count_from=0, count_to=A_to, t0_s=first), dict(count_from=B_from, count_to=n_k - 1, t0_s=first + 7 * per)], breaks=[dict(after_count=A_to, before_count=B_from, jump_ms=7 * per * 1e3, jump_frames=7.0)]), open(clapf, 'w'))
    return odom, raw, clapf, t0, truth, per, D_ODOM, (A_to, B_from, n_k)

def part_b(root, B):
    print("  -- part B: a camera whose stamps count frames (drift, lost photos); photo times from a clap file")
    odomA = os.path.join(root, 'odom'); pcd = os.path.join(root, 'scans.pcd')
    odom, raw, clapf, t0, truth, per, D, (A_to, B_from, n_k) = make_b(root)
    rc, log = run('rs_bundle_v7.py', odom, raw, pcd, os.path.join(root, 'bB0'))
    chk("without --clap, a recording whose camera stamps drift is REFUSED, and told to use the clap", rc != 0 and 'drift' in log and '--clap' in log and not os.path.exists(os.path.join(root, 'bB0', 'manifest.csv')), log[-300:])
    oB = os.path.join(root, 'bB'); rc, log = run('rs_bundle_v7.py', odom, raw, pcd, oB, ('--clap', clapf, '--pick', '1', '--skip-start', '1.0'))
    chk("with --clap it runs", rc == 0, log[-600:])
    if rc != 0: return
    bj = json.load(open(os.path.join(oB, 'bundle.json'))); s = sidecars(oB); rows = list(csv.DictReader(open(os.path.join(oB, 'manifest.csv'))))
    chk("the solve's clock against the gyro's is measured: %+.4f s (true %+.4f)" % (bj['odom_minus_gyro_s'], D), abs(bj['odom_minus_gyro_s'] - D) < 0.002)
    chk("photos around the break are left out (%d untimed; none kept with a count from %d to %d)" % (bj['counts']['untimed'], A_to + 1, B_from - 1),
        bj['counts']['untimed'] == B_from - A_to - 1 and not any(A_to < int(r['frame_count']) < B_from for r in rows))
    chk("every other photo is kept (%d)" % len(rows), len(rows) == n_k - (B_from - A_to - 1))
    E = B.small_R(B.RIG['mount_deg']); off = np.array(B.RIG['cam_offset_m']); errR = []; errC = []; errT = []
    for r in rows:
        k = int(r['frame_count']); tt = truth[k]; errT.append(abs(int(r['image'][4:]) * 1e-9 - tt))
        p, q = traj(tt - t0); Rwl = B.quat_to_R(q); R0 = B.R_L2C @ Rwl.T; R = E @ R0; C = -R0.T @ (B.T_L2C - R0 @ p) + R.T @ off
        errR.append(np.degrees(np.arccos(np.clip((np.trace(R.T @ s[r['image']]['R']) - 1) / 2, -1, 1)))); errC.append(np.linalg.norm(C - s[r['image']]['C']))
    chk("image names carry the TRUE photo time (worst %.3f ms)" % (max(errT) * 1e3), max(errT) < 2e-6 + 1e-9)
    chk("poses = the analytic pose at the TRUE photo time, both sides of the break (rotation %.3f deg, centre %.1f mm)" % (max(errR), max(errC) * 1e3), max(errR) < 0.08 and max(errC) < 0.003, (max(errR), max(errC)))
    # what v7's way gives on the same recording (stamp + tau), for the record
    oT = os.path.join(root, 'bBt'); rc, log = run('rs_bundle_v7.py', odom, raw, pcd, oT, ('--trust-stamps', '--tau', '0'))
    if rc == 0:
        sT = sidecars(oT); bad = []; st0 = json.load(open(clapf))['stamp0_ns']
        rT = list(csv.DictReader(open(os.path.join(oT, 'manifest.csv'))))
        for r in rT:
            tt = truth.get(int(round((int(r['node_stamp_ns']) - st0) * 1e-9 * 30)))
            if tt is None: continue
            p, q = traj(tt - t0); R = E @ B.R_L2C @ B.quat_to_R(q).T; bad.append(np.degrees(np.arccos(np.clip((np.trace(R.T @ sT[r['image']]['R']) - 1) / 2, -1, 1))))
        chk("the same recording matched on the stamp, as v6 did, is wrong by a median %.0f deg (shown, not used)" % (np.median(bad) if bad else -1), bool(bad) and np.median(bad) > 20)
    rc, log = run('rs_bundle_v7.py', odom, raw, pcd, os.path.join(root, 'bBs'), ('--clap', clapf, '--pick', '1', '--skip-start', '5.0'))
    bs = json.load(open(os.path.join(root, 'bBs', 'bundle.json'))) if rc == 0 else None
    rs_ = list(csv.DictReader(open(os.path.join(root, 'bBs', 'manifest.csv')))) if rc == 0 else []
    chk("--skip-start 5 leaves out the photos of the solve's first 5 s (%s left out)" % (bs and bs['counts']['in_start']), rc == 0 and bs['counts']['in_start'] > 20 and min(float(r['stamp_s']) for r in rs_) + D >= t0 + D + 5.0 - 1e-6)
    rc, log = run('rs_bundle_v7.py', odom, raw, pcd, os.path.join(root, 'bB6'), ('--clap', clapf, '--skip-start', '1.0'))
    r6 = list(csv.DictReader(open(os.path.join(root, 'bB6', 'manifest.csv')))) if rc == 0 else []
    chk("choosing by least turning: one photo kept of each six (%d), each with its turn rate and smear" % len(r6), rc == 0 and 20 <= len(r6) <= 40 and all(float(r['turn_dps']) > 0 and float(r['smear_px']) > 0 for r in r6))
    rd = open(os.path.join(oB, 'README_RS.txt')).read(); m = re.search(r"tau\s*([+-]?\d+\.\d+)\s*s", rd)
    chk("README: tau = the solve's clock against the gyro's (what rs_merge's poses stage reads), and says the times are from the clap", m and abs(float(m.group(1)) - bj['odom_minus_gyro_s']) < 6e-4 and 'from the clap' in rd)
    j2 = json.load(open(clapf)); j2['verdict'] = 'NOT CONSISTENT'; f2 = os.path.join(root, 'clap_bad.json'); json.dump(j2, open(f2, 'w'))
    rc, log = run('rs_bundle_v7.py', odom, raw, pcd, os.path.join(root, 'bBx'), ('--clap', f2)); chk("a clap file that says NOT CONSISTENT is refused", rc != 0 and 'NOT CONSISTENT' in log, log[-200:])
    j3 = json.load(open(clapf)); j3['stamp0_ns'] += 33333333; f3 = os.path.join(root, 'clap_other.json'); json.dump(j3, open(f3, 'w'))
    rc, log = run('rs_bundle_v7.py', odom, raw, pcd, os.path.join(root, 'bBy'), ('--clap', f3)); chk("a clap file from another recording is refused", rc != 0 and 'does not belong' in log, log[-200:])
    rc, log = run('rs_bundle_v7.py', odomA, raw, pcd, os.path.join(root, 'bBz'), ('--clap', clapf)); chk("a solve that does not belong to the recording is refused (its turning does not match the gyro's)", rc != 0 and ('does not match' in log or 'do not cover' in log), log[-200:])

# ---------------------------------------------------------------------------------------------------- part C
def part_c(root, B):
    if not (os.path.exists(os.path.join(HERE, 'mkclap.py')) and os.path.exists(os.path.join(HERE, 'clap.py'))):
        print("  -- part C skipped: mkclap.py and clap.py are not beside this test"); return
    print("  -- part C: a rendered recording with real motion -> clap.py -> rs_bundle v7, scored against the true camera poses")
    cwd = os.getcwd(); os.chdir(root)
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, 'mkclap.py'), 'rig'], capture_output=True, text=True)
        chk("the recording is made (frames, gyro, a dense solve, a cloud; 7 photos lost, then 2)", r.returncode == 0 and os.path.exists('c_rig_truth.json'), (r.stdout + r.stderr)[-300:])
        if r.returncode != 0: return
        r = subprocess.run([sys.executable, os.path.join(HERE, 'clap.py'), 'c_rig', '--dist0', '--out', 'clap_c_rig.json'], capture_output=True, text=True); cj = json.load(open('clap_c_rig.json')) if os.path.exists('clap_c_rig.json') else {}
        chk("clap: CONSISTENT with %d breaks" % len(cj.get('breaks', [])), r.returncode == 0 and cj.get('verdict') == 'CONSISTENT' and len(cj.get('breaks', [])) == 2, (r.stdout + r.stderr)[-400:])
        if r.returncode != 0: return
        neutral = 'neutral_c.json'; json.dump(dict(mount_deg=[0, 0, 0], cam_offset_m=[0, 0, 0], lens=dict(fx=B.K[0, 0], fy=B.K[1, 1], cx=B.K[0, 2], cy=B.K[1, 2], k1=0.0, k2=0.0)), open(neutral, 'w'))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'rs_bundle_v7.py'), '--bag', 'c_rig', '--odom', 'c_rig_odom', '--cloud', 'c_rig.pcd', '--out', 'bC', '--clap', 'clap_c_rig.json', '--constants', neutral], capture_output=True, text=True)
        chk("bundle v7 runs on it", r.returncode == 0, (r.stdout + r.stderr)[-600:])
        if r.returncode != 0: return
        tr = json.load(open('c_rig_truth.json')); z = np.load('c_rig_traj.npz'); s = sidecars('bC'); rows = list(csv.DictReader(open(os.path.join('bC', 'manifest.csv')))); bj = json.load(open(os.path.join('bC', 'bundle.json')))
        eR, eC, eT = [], [], []
        for row in rows:
            te = int(row['image'][4:]) * 1e-9 - tr['T0']; n = int(round((te - tr['tc0']) / tr['period_s'])); tt = tr['tc0'] + n * tr['period_s']; i = int(round(tt / 0.001))
            Rcw = z['Rs'][i].T; eT.append(abs(te - tt)); eR.append(np.degrees(np.arccos(np.clip((np.trace(Rcw.T @ s[row['image']]['R']) - 1) / 2, -1, 1)))); eC.append(np.linalg.norm(z['pos'][i] - s[row['image']]['C']))
        chk("%d photos kept; their times are right (median %.2f ms, worst %.2f ms)" % (len(rows), np.median(eT) * 1e3, max(eT) * 1e3), len(rows) >= 20 and max(eT) < 0.004, max(eT))
        chk("their poses are the TRUE camera poses (rotation: median %.3f deg, worst %.3f; centre: worst %.1f mm)" % (np.median(eR), max(eR), max(eC) * 1e3), max(eR) < 0.5 and np.median(eR) < 0.15 and max(eC) < 0.01, (max(eR), max(eC)))
        chk("the solve's clock against the gyro's: %+.4f s (true %+.4f)" % (bj['odom_minus_gyro_s'], tr['d_odom']), abs(bj['odom_minus_gyro_s'] - tr['d_odom']) < 0.003)
        lostk = []                                           # counts at which photos were lost: none of the kept photos may sit within 5 counts
        cnt = 0
        for n in range(0, 100000):
            if cnt >= tr['frames']: break
            if n in tr['drops']: lostk.append(cnt); continue
            cnt += 1
        chk("no kept photo within 5 counts of a place where photos were lost", all(min(abs(int(r_['frame_count']) - k_) for k_ in lostk) > 5 for r_ in rows))
    finally:
        os.chdir(cwd)

def main():
    import rs_bundle_v7 as B
    root = tempfile.mkdtemp(); odom, cam, pcd, t0 = make(root, sys.argv[1] if len(sys.argv) > 1 else "")
    print("synthetic capture in", root)
    # 1 -- the lens map: one pass = undistort, then rectify
    img = cv2.imread(os.path.join(root, 'x.jpg')) if False else None
    rng = np.random.default_rng(2); src = cv2.GaussianBlur(cv2.resize(rng.integers(0, 255, (150, 240, 3), dtype=np.uint8), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 2)
    mx, my = B.rectify_maps(B.RIG['lens']); one = cv2.remap(src, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    und = cv2.undistort(src, B.K, B.DIST); L = B.RIG['lens']; u, v = np.meshgrid(np.arange(W, dtype=np.float64), np.arange(H, dtype=np.float64)); x = (u - L['cx']) / L['fx']; y = (v - L['cy']) / L['fy']; r2 = x * x + y * y; f = 1 + L['k1'] * r2 + L['k2'] * r2 * r2
    two = cv2.remap(und, (L['fx'] * x * f + L['cx']).astype(np.float32), (L['fy'] * y * f + L['cy']).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    d = np.abs(one[60:-60, 60:-60].astype(float) - two[60:-60, 60:-60]); chk("lens: one-pass rectification = undistort then rectify (mean grey difference < 1.0 of 255)", d.mean() < 1.0, d.mean())
    (dx, dy), _ = cv2.phaseCorrelate(cv2.cvtColor(one, cv2.COLOR_BGR2GRAY).astype(np.float32), cv2.cvtColor(two, cv2.COLOR_BGR2GRAY).astype(np.float32)); chk("lens: no shift between the two (< 0.05 px)", abs(dx) < 0.05 and abs(dy) < 0.05, (dx, dy))
    # 2 -- v5 and v7-neutral agree
    o5, o6n, o6 = (os.path.join(root, n) for n in ('b5', 'b6n', 'b6'))
    neutral = os.path.join(root, 'neutral.json'); json.dump(dict(tau=0.18, mount_deg=[0, 0, 0], cam_offset_m=[0, 0, 0], lens=dict(fx=B.K[0, 0], fy=B.K[1, 1], cx=B.K[0, 2], cy=B.K[1, 2], k1=0.0, k2=0.0)), open(neutral, 'w'))
    have5 = os.path.exists(os.path.join(HERE, 'rs_bundle_v5.py'))
    rc5, log5 = run('rs_bundle_v5.py', odom, cam, pcd, o5, ('--tau', '0.18')) if have5 else (0, ''); rc6n, log6n = run('rs_bundle_v7.py', odom, cam, pcd, o6n, ('--constants', neutral)); rc6, log6 = run('rs_bundle_v7.py', odom, cam, pcd, o6)
    chk("v5, v7-neutral and v7 all run on the synthetic capture", rc5 == 0 and rc6n == 0 and rc6 == 0, (log5[-300:], log6n[-300:], log6[-300:]))
    if not (rc5 == 0 and rc6n == 0 and rc6 == 0): print("TEST FAIL"); return 1
    s6n, s6 = sidecars(o6n), sidecars(o6); s5 = sidecars(o5) if have5 else s6n
    if not have5: print("  (rs_bundle_v5.py is not beside this test: the v5 comparison checks compare v7-neutral with itself and prove nothing; the rest stands)")
    chk("same frames kept by all three (%d)" % len(s5), set(s5) == set(s6n) == set(s6) and len(s5) >= 10, (len(s5), len(s6n), len(s6)))
    chk("v7 with neutral constants: poses, focal, aspect, PrincipalPointU identical to v5", all(np.abs(s5[k]['R'] - s6n[k]['R']).max() < 1e-8 and np.abs(s5[k]['C'] - s6n[k]['C']).max() < 1e-5 and s5[k]['f35'] == s6n[k]['f35'] and s5[k]['u'] == s6n[k]['u'] and s5[k]['asp'] == s6n[k]['asp'] for k in s5))
    k0 = sorted(s5)[0]; cy = B.K[1, 2]
    chk("PrincipalPointV: v5 wrote (cy-H/2)/H, v7 writes (cy-H/2)/W", (not have5 or abs(s5[k0]['v'] - (cy - H / 2) / H) < 1e-6) and abs(s6n[k0]['v'] - (cy - H / 2) / W) < 1e-6, (s5[k0]['v'], s6n[k0]['v']))
    chk("the only sidecar difference between v5 and v7-neutral is that value", all(re.sub(r'xcr:PrincipalPointV="[^"]*"', '', s5[k]['text']) == re.sub(r'xcr:PrincipalPointV="[^"]*"', '', s6n[k]['text']) for k in s5))
    a5 = cv2.imread(os.path.join(o5 if have5 else o6n, 'images', k0 + '.jpg')).astype(float); a6 = cv2.imread(os.path.join(o6n, 'images', k0 + '.jpg')).astype(float)
    chk("v7-neutral frames = v5 frames (mean grey difference < 1.5: cubic remap against undistort's linear)", np.abs(a5 - a6)[40:-40, 40:-40].mean() < 1.5, np.abs(a5 - a6)[40:-40, 40:-40].mean())
    # 3 -- v7 default: analytic pose at stamp + tau, mount, offset; lens in the sidecar
    E = B.small_R(B.RIG['mount_deg']); off = np.array(B.RIG['cam_offset_m']); errR = []; errC = []
    for k in s6:
        t_img = int(k[4:]) * 1e-9; p, q = traj(t_img + B.RIG['tau'] - t0); Rwl = B.quat_to_R(q); R = E @ B.R_L2C @ Rwl.T; C0 = -(B.R_L2C @ Rwl.T).T @ (B.T_L2C - (B.R_L2C @ Rwl.T) @ p); C = C0 + R.T @ off
        errR.append(np.degrees(np.arccos(np.clip((np.trace(R.T @ s6[k]['R']) - 1) / 2, -1, 1)))); errC.append(np.linalg.norm(C - s6[k]['C']))
    chk("v7 poses = analytic pose at stamp + tau, with mount and offset (rotation < 0.05 deg, centre < 3 mm; odom is 12 Hz)", max(errR) < 0.05 and max(errC) < 0.003, (max(errR), max(errC)))
    d56 = [np.degrees(np.arccos(np.clip((np.trace(s5[k]['R'].T @ s6[k]['R']) - 1) / 2, -1, 1))) for k in s5]
    chk("v7 poses differ from the v5 / neutral poses (time shift 0.488 s and the mount): median %.1f deg" % np.median(d56), np.median(d56) > 2.0)
    L = B.RIG['lens']; g = s6[k0]
    chk("v7 sidecar lens: focal %.3f mm, centre back to (%.1f, %.1f) px with BOTH values times the width" % (g['f35'], g['u'] * W + W / 2, g['v'] * W + H / 2), abs(g['f35'] - 36 * L['fx'] / W) < 1e-4 and abs(g['u'] * W + W / 2 - L['cx']) < 0.01 and abs(g['v'] * W + H / 2 - L['cy']) < 0.01 and abs(g['asp'] - L['fy'] / L['fx']) < 1e-5)
    chk("exact priors, zero distortion, groups -1 kept", 'xcr:PosePrior="exact"' in g['text'] and 'xcr:CalibrationPrior="exact"' in g['text'] and '<xcr:DistortionCoeficients>0 0 0 0 0 0</xcr:DistortionCoeficients>' in g['text'] and 'xcr:CalibrationGroup="-1"' in g['text'])
    rows = list(csv.DictReader(open(os.path.join(o6, 'lidar_poses.csv')))); bj = json.load(open(os.path.join(o6, 'bundle.json')))
    chk("lidar_poses.csv holds every re-solved pose (%d)" % len(rows), len(rows) == 145 and abs(float(rows[0]['stamp_s']) - t0) < 1e-3)
    chk("bundle.json records the constants and the unit", bj['constants']['tau'] == B.RIG['tau'] and bj['principal_point_units'] == 'width' and bj['frames'] == len(s6))
    rd = open(os.path.join(o6, 'README_RS.txt')).read(); m = re.search(r"tau\s*([+-]?\d+\.\d+)\s*s", rd)
    chk("README states the tau where rs_merge's poses stage looks for it", m and abs(float(m.group(1)) - B.RIG['tau']) < 1e-6, m and m.group(0))
    chk("only photos and sidecars in images/", all(f.endswith(('.jpg', '.xmp')) for f in os.listdir(os.path.join(o6, 'images'))) and len(os.listdir(os.path.join(o6, 'images'))) == 2 * len(s6))
    chk("the cloud is written with every point", os.path.getsize(os.path.join(o6, 'cloud_color.ply')) > 20000 * 15)
    before = sorted(os.listdir(os.path.join(o6, 'images'))); rc, log = run('rs_bundle_v7.py', odom, cam, pcd, o6)
    chk("a second run into the same folder is REFUSED and deletes nothing", rc != 0 and 'not empty' in log and sorted(os.listdir(os.path.join(o6, 'images'))) == before, log[-200:])
    rc, log = run('rs_bundle_v7.py', odom, cam, pcd, os.path.join(root, 'b6t'), ('--tau', '0.0'))
    chk("--tau on the command line wins over the constant", rc == 0 and json.load(open(os.path.join(root, 'b6t', 'bundle.json')))['constants']['tau'] == 0.0)
    bad = os.path.join(root, 'bad.json'); json.dump(dict(taus=1), open(bad, 'w')); rc, log = run('rs_bundle_v7.py', odom, cam, pcd, os.path.join(root, 'b6x'), ('--constants', bad))
    chk("an unknown key in --constants is refused", rc != 0 and 'unknown key' in log, log[-200:])
    part_b(root, B); part_c(root, B)
    print("%s" % ("TEST PASS" if ok else "TEST FAIL")); shutil.rmtree(root, ignore_errors=True); return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
