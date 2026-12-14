#!/usr/bin/env python3
# scan_table_v2.py   2026-12-13   READ-ONLY on the recording. Standard library only. Writes only into --out.
# What it does: opens a take's recording (the .db3 file) read-only and writes, for the L2's scans:
#   scans_<tag>.csv   one line per scan: when it arrived at the recorder, its own stamp, how many points,
#                     the first and last point's time inside the scan, how many bursts, the step between shots
#   bursts_<tag>.csv  one line per burst of shots inside each scan: its first and last time, points kept
#   motion_<tag>.csv  one line per motion reading: when it arrived, its own stamp, AND (new in v2) the reading itself:
#                     attitude (qx qy qz qw, as the driver wrote it), turning (wx wy wz), push (ax ay az)
#   points_<tag>_at_<s>s.csv   every point (x y z intensity time, scan number) of the scans in a stretch of the take
#                     starting at each moment given with --at (seconds into the take), --secs long (1 second if not given)
# NEW IN v2 (everything else is v1 unchanged): the motion readings in full; --secs; an out folder that already holds
# files is refused with one line; the report says what the motion readings look like (length of the attitude, size of the push).
# It changes nothing in the recording. It does not solve, fit or judge anything.
import sys, os, glob, sqlite3, struct, argparse, csv, time, math

CLOUD = "/unilidar/cloud"; IMU = "/unilidar/imu"; GAP = 1.5e-3

def parse_cloud(b):
    o = 4; sec, nsec = struct.unpack_from("<iI", b, o); o += 8
    n, = struct.unpack_from("<I", b, o); o += 4 + n; o = (o + 3) & ~3
    h, w = struct.unpack_from("<II", b, o); o += 8
    nf, = struct.unpack_from("<I", b, o); o += 4; F = {}
    for _ in range(nf):
        o = (o + 3) & ~3; n, = struct.unpack_from("<I", b, o); o += 4; nm = b[o:o + n - 1].decode(); o += n
        o = (o + 3) & ~3; off, = struct.unpack_from("<I", b, o); o += 4; dt = b[o]; o += 1
        o = (o + 3) & ~3; o += 4; F[nm] = (off, dt)
    o += 1; o = (o + 3) & ~3; ps, rs = struct.unpack_from("<II", b, o); o += 8
    n, = struct.unpack_from("<I", b, o); o += 4
    return sec + nsec * 1e-9, w * h, F, ps, o, n

def parse_motion(b):
    """one motion reading as recorded -> own stamp, frame name, attitude (x y z w), turning (3), push (3).
    Layout: 4 bytes of wrapper; stamp; the frame's name; then 37 eight-byte numbers on an 8-byte boundary counted
    from the end of the wrapper: attitude 4, its table 9, turning 3, its table 9, push 3, its table 9."""
    sec, nsec = struct.unpack_from("<iI", b, 4)
    n, = struct.unpack_from("<I", b, 12); frame = b[16:16 + max(n - 1, 0)].decode("ascii", "replace")
    o = 16 + n; o = 4 + ((o - 4 + 7) & ~7)
    if len(b) < o + 37 * 8: raise ValueError("motion reading too short: %d bytes, need %d" % (len(b), o + 296))
    v = struct.unpack_from("<37d", b, o)
    return sec + nsec * 1e-9, frame, v[0:4], v[13:16], v[25:28]

def column(b, start, n, ps, off):
    return [struct.unpack_from("<f", b, start + i * ps + off)[0] for i in range(n // ps)]

def median(v):
    s = sorted(v); m = len(s)
    return s[m // 2] if m else float("nan")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("bag"); ap.add_argument("--out", required=True)
    ap.add_argument("--tag", required=True); ap.add_argument("--at", default="10,60"); ap.add_argument("--secs", type=float, default=1.0)
    A = ap.parse_args(); bag = A.bag.rstrip("/\\"); t0 = time.time()
    print("=== SCAN TABLE v2   %s   read %s ===" % (os.path.basename(bag), time.strftime("%Y-%m-%d %H:%M:%S")))
    dbs = sorted(glob.glob(os.path.join(bag, "*.db3")))
    if not dbs: print("FAIL  no .db3 file in " + bag); return 2
    if len(dbs) > 1: print("NOTE  %d .db3 files; only the first is read: %s" % (len(dbs), os.path.basename(dbs[0])))
    if os.path.isdir(A.out) and os.listdir(A.out):
        print("FAIL  the out folder already holds files; nothing written; give a folder that is new or empty: " + A.out); return 2
    if not (A.secs > 0): print("FAIL  --secs must be more than 0"); return 2
    c = sqlite3.connect("file:%s?mode=ro" % dbs[0].replace("\\", "/"), uri=True)
    tid = {n: i for i, n in c.execute("SELECT id,name FROM topics")}
    for need in (CLOUD, IMU):
        if need not in tid: print("FAIL  the recording has no " + need + " ; it holds: " + ", ".join(sorted(tid))); return 2
    os.makedirs(A.out, exist_ok=True)
    first, = c.execute("SELECT MIN(timestamp) FROM messages").fetchone()
    at = [float(x) for x in A.at.split(",") if x.strip() != ""]
    # motion readings, in full
    n_imu = 0; bad = 0; qlen = []; alen1 = []; wlen1 = []; frames = {}
    with open(os.path.join(A.out, "motion_%s.csv" % A.tag), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["number", "arrived", "own_stamp", "qx", "qy", "qz", "qw", "wx", "wy", "wz", "ax", "ay", "az"])
        for ts, b in c.execute("SELECT timestamp,data FROM messages WHERE topic_id=? ORDER BY timestamp", (tid[IMU],)):
            n_imu += 1
            try: stamp, frame, q, g, a = parse_motion(b)
            except Exception:
                bad += 1; sec, nsec = struct.unpack_from("<iI", b, 4)
                w.writerow([n_imu, "%.6f" % (ts / 1e9), "%.9f" % (sec + nsec * 1e-9)] + [""] * 10); continue
            frames[frame] = frames.get(frame, 0) + 1; qlen.append(math.sqrt(sum(x * x for x in q)))
            if (ts - first) / 1e9 < 1.0: alen1.append(math.sqrt(sum(x * x for x in a))); wlen1.append(math.sqrt(sum(x * x for x in g)))
            w.writerow([n_imu, "%.6f" % (ts / 1e9), "%.9f" % stamp] + ["%.9g" % x for x in q + g + a])
    # scans
    fs = open(os.path.join(A.out, "scans_%s.csv" % A.tag), "w", newline=""); ws = csv.writer(fs)
    ws.writerow(["scan", "seconds_into_take", "arrived", "own_stamp", "points", "first_time", "last_time", "bursts", "step_us"])
    fb = open(os.path.join(A.out, "bursts_%s.csv" % A.tag), "w", newline=""); wb = csv.writer(fb)
    wb.writerow(["scan", "burst", "first_time", "last_time", "points"])
    fp = {}; wp = {}
    for a in at:
        f = open(os.path.join(A.out, "points_%s_at_%ds.csv" % (A.tag, int(a))), "w", newline=""); fp[a] = f
        wp[a] = csv.writer(f); wp[a].writerow(["scan", "x", "y", "z", "intensity", "time"])
    n_scan = 0; n_pts = 0; no_time = 0; odd = 0; fields = None
    for ts, b in c.execute("SELECT timestamp,data FROM messages WHERE topic_id=? ORDER BY timestamp", (tid[CLOUD],)):
        n_scan += 1; into = (ts - first) / 1e9
        stamp, npt, F, ps, start, nbytes = parse_cloud(b)
        if fields is None: fields = sorted(F); print("each point carries: " + ", ".join(fields) + "   (%d bytes a point)" % ps)
        if "time" not in F:
            no_time += 1; ws.writerow([n_scan, "%.3f" % into, "%.6f" % (ts / 1e9), "%.9f" % stamp, npt, "", "", "", ""]); continue
        T = column(b, start, nbytes, ps, F["time"][0]); n_pts += len(T)
        if len(T) < 2:
            odd += 1; ws.writerow([n_scan, "%.3f" % into, "%.6f" % (ts / 1e9), "%.9f" % stamp, len(T), "", "", "", ""]); continue
        d = [T[i + 1] - T[i] for i in range(len(T) - 1)]
        small = [x for x in d if 0 < x < 1.2e-5]; step = median(small) if small else float("nan")
        cuts = [i for i, x in enumerate(d) if x > GAP]; s = [0] + [i + 1 for i in cuts]; e = cuts + [len(T) - 1]
        ws.writerow([n_scan, "%.3f" % into, "%.6f" % (ts / 1e9), "%.9f" % stamp, len(T), "%.9f" % T[0], "%.9f" % T[-1], len(s), "%.4f" % (step * 1e6)])
        for k in range(len(s)): wb.writerow([n_scan, k + 1, "%.9f" % T[s[k]], "%.9f" % T[e[k]], e[k] - s[k] + 1])
        for a in at:
            if a <= into < a + A.secs:
                X = column(b, start, nbytes, ps, F["x"][0]); Y = column(b, start, nbytes, ps, F["y"][0]); Z = column(b, start, nbytes, ps, F["z"][0])
                I = column(b, start, nbytes, ps, F["intensity"][0]) if "intensity" in F else [0.0] * len(T)
                for i in range(len(T)): wp[a].writerow([n_scan, "%.4f" % X[i], "%.4f" % Y[i], "%.4f" % Z[i], "%.1f" % I[i], "%.9f" % T[i]])
    fs.close(); fb.close()
    for a in at: fp[a].close()
    print("%d scans, %d points in all, %d motion readings" % (n_scan, n_pts, n_imu))
    if qlen:
        print("motion readings read in full: %d; frame name as written: %s" % (len(qlen), ", ".join("'%s' (%d)" % kv for kv in sorted(frames.items()))))
        print("   length of the attitude's four numbers: middle %.6f, least %.6f, most %.6f   (1 = a true attitude)" % (median(qlen), min(qlen), max(qlen)))
        if alen1: print("   in the take's first second: size of the push, middle %.4f; size of the turning, middle %.5f   (units as the driver wrote them)" % (median(alen1), median(wlen1)))
    if bad: print("NOTE  %d motion readings could not be read in full (their line holds number, arrival and own stamp only)" % bad)
    if no_time: print("NOTE  %d scans carry no time for their points" % no_time)
    if odd: print("NOTE  %d scans hold fewer than 2 points" % odd)
    for name in sorted(os.listdir(A.out)): print("written: %s  (%d bytes)" % (os.path.join(A.out, name), os.path.getsize(os.path.join(A.out, name))))
    print("took %.1f s" % (time.time() - t0)); print("=== END ===")
    return 0

if __name__ == "__main__":
    sys.exit(main())
