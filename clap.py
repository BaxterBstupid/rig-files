#!/usr/bin/env python3
# clap.py v1 (2026-12-03) - put the photos on the LiDAR's clock, from the motion itself. Read-only.
#
# usage: python clap.py <raw bag folder> [--out clap.json]
#
# WHY: the camera node's stamps count 1/30 s per frame while the camera really delivers about
# 31.4 frames per second, so the stamps drift (bag_clocks, 2026-12-03: +7.3 s growing to +12.6 s
# on fusioncap_125927). The L2's gyro is on the Jetson's clock and is the clock Point-LIO works in.
#
# HOW: the rig's turning is seen twice. The gyro feels it; the photos show it (every point in the
# picture slides when the camera turns). This tool measures the turn between each photo and the
# next from the pictures, takes the turn the gyro felt over the same interval, and finds the time
# at which the two agree. Frame RATE comes from the recorder's clock (a straight line along the
# earliest arrivals, good to about a millisecond over a whole capture); the OFFSET comes from the
# gyro. Then it checks that each part of the recording, taken alone, gives the same answer.
#
# OUT: clap.json = for the photo with frame count k: time = t0_s + k * period_s (middle of the
# exposure, on the gyro's clock), where k = round((stamp - stamp0) * 30) from the node's own stamp.
#
# Needs numpy and OpenCV (the rigstation environment has both). No ROS.
import sys, os, glob, json, sqlite3, struct, argparse, datetime, functools, traceback
import numpy as np
import cv2

print = functools.partial(print, flush=True)

CAM = "/camera/image_raw/compressed"
IMU = "/unilidar/imu"
# raw lens of the B0578 at 1920 x 1200 (verbatim from rs_bundle_v6.py / fuse_pano.py)
K = np.array([[848.759, 0, 921.002], [0, 849.231, 565.962], [0, 0, 1]], dtype=np.float64)
DIST = np.array([-0.014979, -0.013547, -0.001997, 0.000698, 0.003842])
IMG_W, IMG_H = 1920, 1200
RED = 4                      # pictures are read at quarter size for the tracking
HP_DEFAULT = 31


def clock(t):
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%H:%M:%S.%f")[:-3]


def hstamp_ns(b):
    sec, nsec = struct.unpack_from("<iI", b, 4)
    return sec * 1000000000 + nsec


def p_imu(b):
    p = b[4:]
    sec, nsec, n = struct.unpack_from("<iII", p, 0)
    o = (12 + n + 7) // 8 * 8
    return sec + nsec * 1e-9, struct.unpack_from("<3d", p, o + 104)


def kabsch(a, b, w=None):
    """rotation R (det +1) with b ~ R a, rows are vectors."""
    if w is not None:
        a = a * w[:, None]
    A = b.T @ a
    U, _, Vt = np.linalg.svd(A)
    D = np.diag([1.0, 1.0, np.sign(np.linalg.det(U @ Vt)) or 1.0])
    return U @ D @ Vt


def turn_between(prev, cur, dist):
    """turn of the camera body between two pictures, as a rotation vector in the camera frame
    (x right, y down, z forward), radians. Returns (plain turn, turn with travel taken out, tracked, kept)."""
    p0 = cv2.goodFeaturesToTrack(prev, 400, 0.01, 8)
    if p0 is None or len(p0) < 40:
        return None, None, 0 if p0 is None else len(p0), 0
    lk = dict(winSize=(21, 21), maxLevel=3, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))
    p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, p0, None, **lk)
    pb, sb, _ = cv2.calcOpticalFlowPyrLK(cur, prev, p1, None, **lk)
    ok = (st.ravel() == 1) & (sb.ravel() == 1) & (np.linalg.norm((pb - p0).reshape(-1, 2), axis=1) < 0.7)
    n = int(ok.sum())
    if n < 40:
        return None, None, n, 0
    q0 = p0.reshape(-1, 2)[ok] * RED + (RED - 1) / 2.0      # centre of the quarter-size pixel, full-size units
    q1 = p1.reshape(-1, 2)[ok] * RED + (RED - 1) / 2.0
    u0 = cv2.undistortPoints(q0.reshape(-1, 1, 2).astype(np.float64), K, dist).reshape(-1, 2)
    u1 = cv2.undistortPoints(q1.reshape(-1, 1, 2).astype(np.float64), K, dist).reshape(-1, 2)
    b0 = np.c_[u0, np.ones(n)]; b0 /= np.linalg.norm(b0, axis=1)[:, None]
    b1 = np.c_[u1, np.ones(n)]; b1 /= np.linalg.norm(b1, axis=1)[:, None]
    w = np.ones(n)
    for _ in range(4):
        R = kabsch(b0, b1, w)
        e = np.linalg.norm(b1 - b0 @ R.T, axis=1)
        s = max(1.4826 * np.median(e[w > 0]), 0.3 / K[0, 0])
        w = (e < 2.5 * s).astype(float)
        if w.sum() < 30:
            return None, None, n, int(w.sum())
    kept = int(w.sum())
    if kept < 0.4 * n:
        return None, None, n, kept
    rv, _ = cv2.Rodrigues(R)
    # second estimate: turn AND direction of travel fitted together, so that the sideways slide of near
    # things (the rig also moves) is not mistaken for turning. x2 = Re x1 + t in OpenCV's convention.
    rv_e = None
    try:
        E, msk = cv2.findEssentialMat(u0, u1, np.eye(3), method=cv2.RANSAC, prob=0.999, threshold=1.0 / K[0, 0])
        if E is not None and E.shape == (3, 3):
            _, Re, _, _ = cv2.recoverPose(E, u0, u1, np.eye(3), mask=msk)
            re_, _ = cv2.Rodrigues(Re)
            if np.linalg.norm(re_.ravel() - rv.ravel()) < np.radians(3.0):     # must be near the plain estimate
                rv_e = -re_.ravel()
    except cv2.error:
        rv_e = None
    return -rv.ravel(), rv_e, n, kept       # points move by R = (body turn) transposed


def highpass(x, win):
    """x minus its own moving average over 'win' samples (rows)."""
    k = np.ones(win)
    cnt = np.convolve(np.ones(len(x)), k, "same")
    return x - np.stack([np.convolve(x[:, a], k, "same") / cnt for a in range(x.shape[1])], axis=1)


def corr(c, g):
    """how well the camera's turns c match the gyro's g after the best fixed rotation between their frames."""
    M = kabsch(g, c)
    gm = g @ M.T
    den = np.sqrt((c * c).sum() * (gm * gm).sum())
    return (float((c * gm).sum() / den) if den > 0 else 0.0), M


def floor_line(idx, arr, block=50):
    """straight line along the EARLIEST arrivals (arrivals can only be late): arr ~ a + b * idx."""
    n = len(idx); nb = max(2, n // block)
    b = (arr[-1] - arr[0]) / max(idx[-1] - idx[0], 1)
    a = arr[0] - b * idx[0]
    for _ in range(3):
        fx, fy = [], []
        for j in range(nb):
            lo, hi = j * block, (n if j == nb - 1 else (j + 1) * block)
            if hi <= lo:
                continue
            i = lo + int(np.argmin(arr[lo:hi] - b * idx[lo:hi]))
            fx.append(idx[i]); fy.append(arr[i])
        b, a = np.polyfit(np.array(fx, float), np.array(fy, float), 1)
    return a, b


def measure(a, dist):
    """read the recording: gyro samples, and the turn between each photo and the next."""
    bag = a.bag.rstrip("/\\")
    dbs = sorted(glob.glob(os.path.join(bag, "*.db3")))
    if not dbs:
        raise SystemExit("FAIL: no .db3 file in " + bag)
    tg, wg = [], []
    for db in dbs:
        c = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
        ids = dict(c.execute("SELECT name,id FROM topics"))
        if a.imu_topic not in ids or a.topic not in ids:
            raise SystemExit("FAIL: the bag needs %s and %s; it has %s" % (a.imu_topic, a.topic, sorted(ids)))
        for (d,) in c.execute("SELECT data FROM messages WHERE topic_id=? ORDER BY timestamp", (ids[a.imu_topic],)):
            t, w = p_imu(bytes(d)); tg.append(t); wg.append(w)
        c.close()
    arr, st, plain, travel, kidx, ntrk = [], [], [], [], [], []
    prev = None; prev_i = -1; i = -1; bad_decode = 0; size_checked = False
    for db in dbs:
        c = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
        ids = dict(c.execute("SELECT name,id FROM topics"))
        total, = c.execute("SELECT COUNT(*) FROM messages WHERE topic_id=?", (ids[a.topic],)).fetchone()
        print("photos: %d in the recording; reading them at 1/%d size and following points from each to the next ..." % (total, RED))
        for ts, d in c.execute("SELECT timestamp, data FROM messages WHERE topic_id=? ORDER BY id", (ids[a.topic],)):
            i += 1
            if a.max_frames and i >= a.max_frames:
                break
            d = bytes(d)
            arr.append(ts * 1e-9); st.append(hstamp_ns(d))
            j = d.find(b"\xff\xd8\xff", 8)
            img = cv2.imdecode(np.frombuffer(d, np.uint8, offset=j), cv2.IMREAD_REDUCED_GRAYSCALE_4) if j >= 0 else None
            if img is None:
                bad_decode += 1; prev = None
                continue
            if not size_checked:
                h, w_ = img.shape[:2]
                if abs(w_ * RED - IMG_W) > RED or abs(h * RED - IMG_H) > RED:
                    raise SystemExit("FAIL: the photos are about %d x %d, the lens data here is for %d x %d" % (w_ * RED, h * RED, IMG_W, IMG_H))
                size_checked = True
            if prev is not None and prev_i == i - 1:
                rv, rv_e, n, kept = turn_between(prev, img, dist)
                ntrk.append(kept)
                if rv is not None:
                    plain.append(rv); travel.append(rv_e if rv_e is not None else np.full(3, np.nan)); kidx.append(i - 1)
            prev = img; prev_i = i
            if i and i % 500 == 0:
                print("   ... %d" % i)
        c.close()
    return dict(tg=np.array(tg), wg=np.array(wg), arr=np.array(arr), st=np.array(st, dtype=np.int64),
                plain=np.array(plain).reshape(-1, 3), travel=np.array(travel).reshape(-1, 3), kidx=np.array(kidx, dtype=np.int64),
                ntrk=np.array(ntrk, dtype=np.int64), bad_decode=np.array(bad_decode))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bag", help="raw bag folder (or, with --from-cache, the .npz written by an earlier run)")
    ap.add_argument("--out", default=None, help="where to write clap.json (default: clap_<bag name>.json in the current folder)")
    ap.add_argument("--topic", default=CAM)
    ap.add_argument("--imu-topic", default=IMU)
    ap.add_argument("--max-frames", type=int, default=0)
    ap.add_argument("--dist0", action="store_true", help="(tests) treat the lens as distortion-free")
    ap.add_argument("--from-cache", action="store_true", help="skip the photos: fit again from the measurements of an earlier run")
    ap.add_argument("--use", choices=["auto", "plain", "travel"], default="auto")
    ap.add_argument("--hp", type=int, default=0, help="frames in the moving average taken out before matching (default: try 7, 15 and 31)")
    a = ap.parse_args()
    bag = a.bag.rstrip("/\\"); name = os.path.basename(bag)
    if a.from_cache:
        name = name[5:-4] if name.startswith("clap_") and name.endswith(".npz") else os.path.splitext(name)[0]
    out = a.out or ("clap_%s.json" % name)
    print("=== CLAP v1  %s ===" % name)
    if a.from_cache:
        z = np.load(a.bag); meas = {k: z[k] for k in z.files}
        print("(measurements read from %s; the photos are not opened again)" % a.bag)
    else:
        meas = measure(a, np.zeros(5) if a.dist0 else DIST)
        np.savez_compressed(os.path.splitext(out)[0] + ".npz", **meas)
    tg, wg, arr, st, kidx, ntrk = meas["tg"], meas["wg"], meas["arr"], meas["st"], meas["kidx"], meas["ntrk"]
    n = len(arr)

    # ---------- the gyro ----------
    o = np.argsort(tg, kind="stable"); tg, wg = tg[o], wg[o]
    keep = np.r_[True, np.diff(tg) > 0]; tg, wg = tg[keep], wg[keep]
    if len(tg) < 2000:
        raise SystemExit("FAIL: too few gyro samples (%d)" % len(tg))
    hz = (len(tg) - 1) / (tg[-1] - tg[0])
    win = int(2 * hz)                                    # gyro zero = its mean over the quietest 2 s
    mag = np.linalg.norm(wg - np.median(wg, axis=0), axis=1)
    cs = np.r_[0, np.cumsum(mag)]
    q = int(np.argmin(cs[win:] - cs[:-win]))
    bias = wg[q:q + win].mean(0)
    wz = wg - bias
    C = np.vstack([np.zeros(3), np.cumsum(0.5 * (wz[1:] + wz[:-1]) * np.diff(tg)[:, None], axis=0)])   # turn so far, rad
    print("gyro: %d samples at %.1f per second, %s to %s UTC" % (len(tg), hz, clock(tg[0]), clock(tg[-1])))
    print("   zero taken from its quietest 2 s (at +%.1f s): %+.3f %+.3f %+.3f deg/s" % ((tg[q] - tg[0],) + tuple(np.degrees(bias))))

    def gyro_turn(t0, t1):
        return np.stack([np.interp(t1, tg, C[:, k]) - np.interp(t0, tg, C[:, k]) for k in range(3)], axis=1)

    # ---------- the photos ----------
    if n < 300 or len(kidx) < 200:
        raise SystemExit("FAIL: too few usable photos (%d read, %d steps followed)" % (n, len(kidx)))
    kk = np.round((st - st[0]) * 1e-9 * 30).astype(np.int64)             # the node's own frame count
    ladder = bool(np.all(np.abs((st - st[0]) * 1e-9 * 30 - kk) < 0.01) and np.all(np.diff(kk) == 1))
    if not ladder:
        print("   NOTE: the stamps are not a plain 1/30 s frame count here; frame number = order of arrival")
        kk = np.arange(n, dtype=np.int64)
    have_e = ~np.isnan(meas["travel"][:, 0])
    print("   %d photos read (%d could not be opened); %d of %d steps followed; points kept per step: median %d" % (
        n, int(meas["bad_decode"]), len(kidx), n - 1, int(np.median(ntrk)) if len(ntrk) else 0))

    # ---------- rate from the recorder's clock ----------
    a_arr, p0 = floor_line(kk.astype(float), arr)
    late = (arr - (a_arr + p0 * kk)) * 1e3
    print("\nFRAME RATE, from the recorder's clock (a line along the earliest arrivals)")
    print("   %.4f photos per second, one every %.4f ms; the stamps assume 30 (%.3f ms)" % (1 / p0, p0 * 1e3, 1e3 / 30))
    print("   single arrivals run behind that line by: half within %.1f ms, 95 %% within %.1f ms, worst %.1f ms" % (
        np.median(late), np.percentile(late, 95), late.max()))

    # ---------- offset from the gyro ----------
    k0 = kk[kidx].astype(float)                    # frame count at the start of each followed step
    kmid = float(np.median(k0))
    arr_mid = a_arr + p0 * kmid                    # when the middle photo (earliest) arrived
    delays = np.arange(-0.300, 0.800001, 0.004)

    def fit_offset(cam, HP):
        def series(amid, p, sign=1.0):
            t0 = amid + (k0 - kmid) * p
            return highpass(sign * cam, HP), highpass(gyro_turn(t0, t0 + p), HP)
        best = (-2, 0.0, 1.0); curve = {}
        for sign in (1.0, -1.0):
            cv = []
            for dl in delays:
                r, _ = corr(*series(arr_mid - dl, p0, sign)); cv.append(r)
                if r > best[0]:
                    best = (r, dl, sign)
            curve[sign] = np.array(cv)
        _, dl0, sign = best
        cv = curve[sign]
        away = np.abs(delays - dl0) > 0.060
        rival = float(cv[away].max()) if away.any() else -1.0
        fine = np.arange(dl0 - 0.008, dl0 + 0.008001, 0.0005)
        rf = np.array([corr(*series(arr_mid - dl, p0, sign))[0] for dl in fine])
        j = int(np.argmax(rf)); dl_best = fine[j]
        if 0 < j < len(fine) - 1:
            y0, y1, y2 = rf[j - 1], rf[j], rf[j + 1]; den = y0 - 2 * y1 + y2
            if den < 0:
                dl_best += 0.5 * (y0 - y2) / den * 0.0005
        amid = arr_mid - dl_best
        cc, gg = series(amid, p0, sign)
        rbest, M = corr(cc, gg)
        return dict(series=series, sign=sign, rival=rival, dl=dl_best, amid=amid, cc=cc, gg=gg, r=rbest, M=M, hp=HP)

    # The match is made on the QUICK part of the motion: each series has its own moving average taken out
    # first. Slow turning is where the rig's travel past near things looks most like turning, and it is also
    # the part that says least about time. Three lengths of average are tried; they must agree.
    cand = {"plain": meas["plain"]}
    if have_e.mean() > 0.8:
        cand["travel"] = np.where(have_e[:, None], meas["travel"], meas["plain"])
    wins = [a.hp] if a.hp else [7, 15, 31]
    fits = {(k_, h_): fit_offset(v, h_) for k_, v in cand.items() for h_ in wins}
    pool = [k_ for k_ in fits if a.use == "auto" or k_[0] == a.use] or list(fits)
    use = max(pool, key=lambda k_: fits[k_]["r"] - fits[k_]["rival"])
    F = fits[use]; cam_c = cand[use[0]]; HP = use[1]
    series, sign, rival, dl_best, amid, cc, gg, rbest, M = (F[k_] for k_ in ("series", "sign", "rival", "dl", "amid", "cc", "gg", "r", "M"))
    gm = gg @ M.T
    gain = float((cc * gm).sum() / (gm * gm).sum())
    t0_s = amid - kmid * p0                        # time of frame count 0
    turn_dps = np.degrees(np.linalg.norm(cam_c, axis=1)) / p0
    NAMES = {"plain": "turning only", "travel": "turning with the rig's travel taken out"}

    print("\nOFFSET, from the gyro")
    print("   photos read as                             average taken out    match   elsewhere   offset")
    for k_ in fits:
        print("   %-40s   %4.2f s           %.3f    %.3f    %6.1f ms%s" % (NAMES[k_[0]], k_[1] * p0, fits[k_]["r"], fits[k_]["rival"],
                                                                     fits[k_]["dl"] * 1e3, "   <- used" if k_ == use else ""))
    print("   (match: 1 = the photos' turning and the gyro's are identical; 'elsewhere' = the best match at any other offset)")
    same = [fits[k_]["dl"] * 1e3 for k_ in fits if k_[0] == use[0]]
    win_spread = max(same) - min(same)
    if sign < 0:
        print("   NOTE: matched only with the camera's turn direction reversed - the frame convention needs a look")
    print("   size of the turns, photos against gyro: %.3f (1 = same)" % gain)
    print("   each photo was taken %.1f ms before its earliest arrival at the recorder" % (dl_best * 1e3))
    first_t, last_t = t0_s + kk[0] * p0, t0_s + kk[-1] * p0
    print("   first photo %s UTC, last photo %s UTC (gyro's clock, middle of the exposure)" % (clock(first_t), clock(last_t)))
    print("   its stamp was wrong by %+.3f s at the first photo and %+.3f s at the last" % (st[0] * 1e-9 - first_t, st[-1] * 1e-9 - last_t))

    # ---------- does every part of the recording agree? ----------
    shifts = np.arange(-0.080, 0.080001, 0.001)
    stack_c = cc
    stack_g = [highpass(gyro_turn(amid + s_ + (k0 - kmid) * p0, amid + s_ + (k0 - kmid) * p0 + p0), HP) @ M.T for s_ in shifts]

    def best_shift(mask):
        c_ = stack_c[mask]
        cn = (c_ * c_).sum()
        rr = np.array([(c_ * g_[mask]).sum() / np.sqrt(cn * (g_[mask] ** 2).sum() + 1e-30) for g_ in stack_g])
        j = int(np.argmax(rr))
        s_ = shifts[j]
        if 0 < j < len(shifts) - 1:
            y0, y1, y2 = rr[j - 1], rr[j], rr[j + 1]; den = y0 - 2 * y1 + y2
            if den < 0:
                s_ += 0.5 * (y0 - y2) / den * 0.001
        far = np.abs(shifts - shifts[j]) > 0.040
        return s_, float(rr[j]), float(rr[j] - rr[far].max()), j in (0, len(shifts) - 1)

    # six parts holding EQUAL AMOUNTS OF TURNING (so a standstill does not make a part that cannot tell)
    m = len(k0)
    en = np.cumsum((stack_c ** 2).sum(1)); NS = 6
    cuts = [0] + [int(np.searchsorted(en, en[-1] * q_ / NS)) for q_ in range(1, NS)] + [m]
    print("\nDOES EVERY PART AGREE?  (the same fit; six parts holding equal amounts of turning, each allowed to slide on its own)")
    print("   part   from       to        turning     slides by    match")
    segs = []
    for s_ in range(NS):
        mask = np.zeros(m, bool); mask[cuts[s_]:cuts[s_ + 1]] = True
        if mask.sum() < 20:
            continue
        tr = float(np.sqrt(np.mean(turn_dps[mask] ** 2)))
        sh, r, lead_, edge = best_shift(mask)
        told = lead_ >= 0.05 and not edge
        tfrom = t0_s + k0[mask][0] * p0 - first_t; tto = t0_s + k0[mask][-1] * p0 - first_t
        segs.append(dict(from_s=round(tfrom, 1), to_s=round(tto, 1), turn_dps=round(tr, 1), shift_ms=round(sh * 1e3, 1), corr=round(r, 3), informative=bool(told)))
        print("   %2d   +%6.1f s  +%6.1f s   %5.1f deg/s   %s   %.3f%s" % (
            s_ + 1, tfrom, tto, tr, ("%+6.1f ms" % (sh * 1e3)) if told else "   --    ", r, "" if told else "   (no clear match here)"))
    odd = np.arange(m) % 2 == 1
    so = best_shift(odd)[0]; se = best_shift(~odd)[0]
    inf = [s_["shift_ms"] for s_ in segs if s_["informative"]]
    spread = (max(inf) - min(inf)) if len(inf) >= 2 else float("nan")
    print("   odd steps slide by %+.1f ms, even steps by %+.1f ms" % (so * 1e3, se * 1e3))

    # ---------- the rate left free (a check on the recorder's rate) ----------
    bestf = (rbest, 0.0, 0.0)
    for e in np.arange(-1.0e-3, 1.0001e-3, 1.0e-4):
        for da in np.arange(-0.012, 0.012001, 0.002):
            r, _ = corr(*series(amid + da, p0 * (1 + e), sign))
            if r > bestf[0] + 1e-6:
                bestf = (r, e, da)
    span = (kk[-1] - kk[0]) * p0
    print("\nCHECK ON THE RATE  (the gyro fit repeated with the frame rate left free)")
    print("   it prefers a rate %+.3f %% different, which is %+.1f ms from one end of the recording to the other (match %.3f against %.3f)" % (
        bestf[1] * 100, bestf[1] * span * 1e3, bestf[0], rbest))

    # ---------- verdict ----------
    why = []
    if not (rbest - rival >= 0.10 or (rival > 0 and rbest >= 0.15 and rbest >= 1.2 * rival)):
        why.append("the match (%.2f) is not clearly better at this offset than elsewhere (%.2f)" % (rbest, rival))
    if win_spread > 6.0:
        why.append("the three lengths of average give offsets %.1f ms apart" % win_spread)
    if len(inf) < 4:
        why.append("fewer than four of the six parts gave a clear match")
    elif spread > 10.0:
        why.append("the parts disagree by %.1f ms" % spread)
    if abs(bestf[1] * span) > 0.015:
        why.append("the gyro prefers a different frame rate than the recorder's clock gives")
    if sign < 0:
        why.append("the camera's turn direction had to be reversed")
    if not ladder:
        why.append("the node's stamps are not a plain frame count, so a photo cannot be found from its stamp")
    verdict = "CONSISTENT" if not why else "NOT CONSISTENT"
    print("\nVERDICT: %s" % verdict)
    if why:
        for w in why:
            print("   - " + w)
        print("   Do not use this result to time the photos.")
    else:
        print("   The parts agree within %.1f ms. Photo time = %.6f + frame count x %.9f  (seconds, gyro's clock)." % (spread, t0_s, p0))
    res = dict(tool="clap v1", bag=bag, camera_topic=a.topic, imu_topic=a.imu_topic, verdict=verdict, why=why,
               frames=int(n), steps_followed=int(len(kidx)), stamps_are_frame_count=ladder,
               stamp0_ns=int(st[0]), stamp_step_s=1.0 / 30, t0_s=float(t0_s), period_s=float(p0),
               fps=float(1 / p0), delay_before_earliest_arrival_ms=float(dl_best * 1e3),
               photos_read_as=use[0], corr=float(rbest), rival_corr=rival, gain=gain, turn_sign=float(sign), M_cam_from_imu=M.tolist(),
               all_fits=[dict(read_as=k_[0], highpass_frames=int(k_[1]), corr=float(v["r"]), rival=float(v["rival"]), delay_ms=float(v["dl"] * 1e3)) for k_, v in fits.items()],
               window_spread_ms=float(win_spread),
               gyro_zero_dps=np.degrees(bias).tolist(), segments=segs, odd_ms=float(so * 1e3), even_ms=float(se * 1e3),
               spread_ms=None if spread != spread else float(spread), highpass_frames=int(HP),
               rate_free=dict(rate_change=float(bestf[1]), end_to_end_ms=float(bestf[1] * span * 1e3), corr=float(bestf[0])),
               stamp_error_first_s=float(st[0] * 1e-9 - first_t), stamp_error_last_s=float(st[-1] * 1e-9 - last_t),
               how_to_use="photo time [s] = t0_s + round((stamp_ns - stamp0_ns) * 1e-9 * 30) * period_s ; middle of the exposure, gyro's clock")
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    print("wrote %s%s" % (out, "" if a.from_cache else " and %s (the measurements, for fitting again without the photos)" % (os.path.splitext(out)[0] + ".npz")))
    print("=== END ===")
    return 0 if verdict == "CONSISTENT" else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException:
        print("\n!!! clap stopped on an error (this text is also in the saved file):")
        print(traceback.format_exc())
        sys.exit(1)
