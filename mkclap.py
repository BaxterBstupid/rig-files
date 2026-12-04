#!/usr/bin/env python3
# mkclap.py - synthetic raw recordings with a KNOWN photo clock, to test clap.py (sandbox only).
# A camera looks at a textured wall 3 m away while turning (and swaying); frames are rendered
# at the true middle of each exposure; the gyro is the same motion seen in another frame.
# Messages are written with the rosbags library (standard ROS 2 encoding, not clap's own parser).
import sys, json, shutil, math
import numpy as np, cv2
from pathlib import Path
from rosbags.rosbag2 import Writer
from rosbags.typesys import Stores, get_typestore

ts = get_typestore(Stores.ROS2_HUMBLE); T = ts.types
K = np.array([[848.759, 0, 921.002], [0, 849.231, 565.962], [0, 0, 1]], dtype=np.float64)
W, H = 1920, 1200


def ex(v):
    th = np.linalg.norm(v)
    if th < 1e-12: return np.eye(3)
    k = v / th; Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * Kx + (1 - np.cos(th)) * Kx @ Kx


def texture(rng, w=3000, h=2000):
    img = np.zeros((h, w), np.float32)
    for s, amp in ((64, 60), (24, 45), (8, 35), (3, 25)):
        n = rng.normal(0, 1, (h // s + 2, w // s + 2)).astype(np.float32)
        img += amp * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    img = 128 + img
    for _ in range(500):
        x, y = int(rng.integers(0, w - 80)), int(rng.integers(0, h - 80))
        cv2.rectangle(img, (x, y), (x + int(rng.integers(10, 80)), y + int(rng.integers(10, 80))), float(rng.integers(20, 235)), -1)
    return np.clip(img, 0, 255).astype(np.uint8)


def make(path, dur=36.0, head=4.0, tail=3.0, fps=31.41, delay=0.070, sway=0.10, drop=None, still=False, blur=0,
         stalls=0, seed=1, lead=7.261, amp=1.0, near=False, drops=(), rig=False, d_odom=0.008):
    rng = np.random.default_rng(seed); p = Path(path)
    if p.exists(): shutil.rmtree(p)
    T0 = 1796237981.0
    dt = 0.001; tt = np.arange(0, dur + 0.5, dt)
    env = np.clip(np.minimum((tt - head) / 1.0, (dur - tail - tt) / 1.0), 0, 1) * (0 if still else 1)

    def rate(t):   # body rates in the camera frame, rad/s: x = pitch, y = yaw, z = roll
        yaw = 12 * np.sin(2 * np.pi * 0.25 * t) + 15 * np.sin(2 * np.pi * 0.9 * t + 1) + 8 * np.sin(2 * np.pi * 2.3 * t + 2) + 3 * np.sin(2 * np.pi * 5.1 * t)
        pit = 7 * np.sin(2 * np.pi * 0.35 * t + 0.5) + 9 * np.sin(2 * np.pi * 1.3 * t) + 5 * np.sin(2 * np.pi * 3.1 * t + 1) + 2 * np.sin(2 * np.pi * 6.3 * t)
        rol = 4 * np.sin(2 * np.pi * 0.6 * t + 2) + 4 * np.sin(2 * np.pi * 1.9 * t)
        return np.radians(np.stack([pit, yaw, rol], axis=-1)) * amp
    ws = rate(tt) * 0.6
    # plus unsteady hand motion: random, 0.3 to 8 Hz, so that the motion never repeats itself
    f = np.fft.rfftfreq(len(tt), dt)
    for ax, a_dps in enumerate((9.0, 12.0, 5.0)):
        sp = (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))) * ((f > 0.3) & (f < 8.0)) / np.maximum(f, 0.3) ** 0.7
        x = np.fft.irfft(sp, len(tt)); x *= np.radians(a_dps) * amp / x.std()
        ws[:, ax] += x
    ws = ws * env[:, None]
    Rs = np.empty((len(tt), 3, 3)); Rs[0] = np.eye(3)
    for i in range(1, len(tt)):
        Rs[i] = Rs[i - 1] @ ex(0.5 * (ws[i] + ws[i - 1]) * dt)
    pos = np.stack([sway * np.sin(2 * np.pi * 0.4 * tt), 0.4 * sway * np.sin(2 * np.pi * 1.7 * tt), 1.5 * sway * np.sin(2 * np.pi * 0.1 * tt)], axis=1) * env[:, None]
    Q = ex(np.radians([35.0, -80.0, 20.0]))                       # gyro frame from camera frame (arbitrary, large)
    bias = np.radians([0.25, -0.12, 0.18])
    tex = texture(rng); D = 3.0; s = 250.0
    A = np.array([[1 / s, 0, -tex.shape[1] / 2 / s], [0, 1 / s, -tex.shape[0] / 2 / s], [0, 0, D]])

    if near:                                                       # a second, nearer surface (1.2 m) over part of the view
        tex2 = texture(np.random.default_rng(seed + 100), 1100, 800); D2 = 1.2; s2 = 1000.0
        A2 = np.array([[1 / s2, 0, -0.2], [0, 1 / s2, -0.1], [0, 0, D2]])
        one2 = np.full(tex2.shape, 255, np.uint8)

    def render(t):
        i = min(int(round(t / dt)), len(tt) - 1)
        Hm = K @ Rs[i].T @ (A - np.outer(pos[i], [0, 0, 1]))
        img = cv2.warpPerspective(tex, Hm, (W, H), flags=cv2.INTER_LINEAR)
        if near:
            H2 = K @ Rs[i].T @ (A2 - np.outer(pos[i], [0, 0, 1]))
            fg = cv2.warpPerspective(tex2, H2, (W, H), flags=cv2.INTER_LINEAR)
            mk = cv2.warpPerspective(one2, H2, (W, H), flags=cv2.INTER_NEAREST)
            img = np.where(mk > 0, fg, img)
        return img

    hd = lambda t, f: T['std_msgs/msg/Header'](stamp=T['builtin_interfaces/msg/Time'](sec=int(t), nanosec=int(round((t - int(t)) * 1e9)) % 1000000000), frame_id=f)
    V = T['geometry_msgs/msg/Vector3']; Qm = T['geometry_msgs/msg/Quaternion']
    msgs = []
    for i in range(0, len(tt), 4):
        g = Q @ ws[i] + bias + np.radians(rng.normal(0, 0.08, 3))
        t = T0 + tt[i]
        m = T['sensor_msgs/msg/Imu'](header=hd(t, 'unilidar_imu'), orientation=Qm(x=0., y=0., z=0., w=1.), orientation_covariance=np.zeros(9),
                                     angular_velocity=V(x=g[0], y=g[1], z=g[2]), angular_velocity_covariance=np.zeros(9),
                                     linear_acceleration=V(x=0., y=0., z=9.6), linear_acceleration_covariance=np.zeros(9))
        msgs.append((t + 0.0005, 0, ts.serialize_cdr(m, 'sensor_msgs/msg/Imu')))
    per = 1.0 / fps; tc0 = 0.4137; k = 0; n = 0; late = 0.0; expo = 1.0 / 30
    stall_at = set(rng.choice(np.arange(60, int((dur - 1) * fps) - 60), size=stalls, replace=False).tolist()) if stalls else set()
    first_true = None; last_arr = -1.0
    while True:
        t = tc0 + n * per                                          # true middle of exposure, seconds from T0
        if t > dur: break
        n += 1
        if (drop is not None and n - 1 == drop) or (n - 1) in drops:
            continue                                               # lost before the node: its counter never sees it
        if blur:
            img = np.mean([render(t + o * expo) for o in np.linspace(-0.5, 0.5, blur)], axis=0).astype(np.uint8)
        else:
            img = render(t)
        ok, jpg = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if n - 1 in stall_at: late = float(rng.uniform(0.05, 0.35))
        late = max(0.0, late - 0.004)
        arr = t + delay + late
        arr = math.ceil(arr * 60.0) / 60.0 + float(rng.random()) * 0.001      # drained on a 60 Hz timer
        arr = max(arr, last_arr + 1e-4); last_arr = arr                        # the node publishes in order
        stamp = T0 + tc0 + lead + k / 30.0                                     # the node counts frames
        if first_true is None: first_true = T0 + t
        m = T['sensor_msgs/msg/CompressedImage'](header=hd(stamp, 'camera'), format='jpeg', data=np.frombuffer(jpg.tobytes(), np.uint8))
        msgs.append((T0 + arr, 1, ts.serialize_cdr(m, 'sensor_msgs/msg/CompressedImage')))
        k += 1
    with Writer(p, version=8) as w:
        ci = w.add_connection('/unilidar/imu', 'sensor_msgs/msg/Imu', typestore=ts)
        cc = w.add_connection('/camera/image_raw/compressed', 'sensor_msgs/msg/CompressedImage', typestore=ts)
        for t, c, d in sorted(msgs, key=lambda x: x[0]):
            w.write(ci if c == 0 else cc, int(t * 1e9), d)
    if rig:      # also a dense solve (the LiDAR's pose, stamped d_odom late), a small cloud and the true trajectory, for the bundler's test
        R_L2C = np.array([[0.079231956747140869, 0.99456000522703925, -0.067621690549788172], [-0.98716139340257103, 0.087718305377614436, 0.13348364048516903], [0.13868915028045117, 0.056177352237994721, 0.9887413335600036]])
        T_L2C = np.array([0.018336757321533628, -0.053568141733719279, -0.15964461058920226])
        def R2q(R):
            w_ = np.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
            return np.array([(R[2, 1] - R[1, 2]) / (4 * w_), (R[0, 2] - R[2, 0]) / (4 * w_), (R[1, 0] - R[0, 1]) / (4 * w_), w_])
        P_ = T['geometry_msgs/msg/Point']
        with Writer(Path(str(p) + "_odom"), version=8) as w:
            co = w.add_connection('/aft_mapped_to_init', 'nav_msgs/msg/Odometry', typestore=ts)
            for i in range(0, len(tt), 5):
                Rwl = Rs[i] @ R_L2C; twl = pos[i] + Rs[i] @ T_L2C; q = R2q(Rwl)
                pose = T['geometry_msgs/msg/PoseWithCovariance'](pose=T['geometry_msgs/msg/Pose'](position=P_(x=twl[0], y=twl[1], z=twl[2]), orientation=Qm(x=q[0], y=q[1], z=q[2], w=q[3])), covariance=np.zeros(36))
                tw = T['geometry_msgs/msg/TwistWithCovariance'](twist=T['geometry_msgs/msg/Twist'](linear=V(x=0., y=0., z=0.), angular=V(x=0., y=0., z=0.)), covariance=np.zeros(36))
                w.write(co, int((T0 + tt[i]) * 1e9), ts.serialize_cdr(T['nav_msgs/msg/Odometry'](header=hd(T0 + tt[i] + d_odom, 'camera_init'), child_frame_id='aft_mapped', pose=pose, twist=tw), 'nav_msgs/msg/Odometry'))
        npts = 20000; Pc = np.concatenate([rng.uniform(-4, 4, (npts, 2)), np.full((npts, 1), 3.0)], 1); arr_ = np.zeros((npts, 8), np.float32); arr_[:, :3] = Pc; arr_[:, 3] = rng.uniform(0, 255, npts)
        with open(str(p) + ".pcd", 'wb') as f:
            f.write(("# .PCD v0.7\nVERSION 0.7\nFIELDS x y z intensity normal_x normal_y normal_z curvature\nSIZE 4 4 4 4 4 4 4 4\nTYPE F F F F F F F F\nCOUNT 1 1 1 1 1 1 1 1\nWIDTH %d\nHEIGHT 1\nVIEWPOINT 0 0 0 1 0 0 0\nPOINTS %d\nDATA binary\n" % (npts, npts)).encode()); arr_.tofile(f)
        np.savez_compressed(str(p) + "_traj.npz", Rs=Rs.astype(np.float32), pos=pos.astype(np.float32))
    truth = dict(t0_s=first_true, period_s=per, frames=k, delay_s=delay, drop=drop, drops=sorted(drops), still=still, T0=T0, tc0=tc0, d_odom=d_odom)
    json.dump(truth, open(str(p) + "_truth.json", "w"))
    print("made %s: %d frames, true first photo %.6f, period %.6f ms" % (path, k, first_true, per * 1e3))


if __name__ == '__main__':
    which = sys.argv[1:] or ['base']
    if 'base' in which:   make('c_base')
    if 'blur' in which:   make('c_blur', dur=26.0, blur=3, delay=0.120, seed=2)
    if 'drop' in which:   make('c_drop', dur=30.0, drop=450, seed=3)
    if 'still' in which:  make('c_still', dur=20.0, still=True, seed=4)
    if 'stall' in which:  make('c_stall', dur=30.0, stalls=5, delay=0.045, fps=30.0, sway=0.2, seed=5)
    if 'gentle' in which: make('c_gentle', dur=30.0, amp=0.25, sway=0.15, seed=6)
    if 'depth' in which:  make('c_depth', dur=30.0, sway=0.15, near=True, seed=7)
    if 'burst' in which:  make('c_burst', dur=44.0, drops=tuple(range(500, 507)) + (930, 931), stalls=4, near=True, sway=0.12, seed=9)
    if 'spread' in which: make('c_spread', dur=36.0, drops=(500, 504, 509, 512, 518, 523, 530), near=True, sway=0.12, seed=10)
    if 'rig' in which:    make('c_rig', dur=40.0, drops=tuple(range(450, 457)) + (900, 901), near=True, sway=0.12, seed=11, rig=True)
    if 'depthgentle' in which:  make('c_depthgentle', dur=30.0, amp=0.3, sway=0.2, near=True, seed=8)
