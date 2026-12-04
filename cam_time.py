#!/usr/bin/env python3
# cam_time.py v1.1 (2026-12-03) - can the recorder's clock give each photo its time? Read-only.
# usage: python cam_time.py <bag folder> [camera topic]
# The camera node's stamps count 1/30 s per frame (bag_clocks, 2026-12-03), so they drift.
# The recorder's arrival time is on the Jetson's clock, the same clock as the LiDAR and IMU,
# but each arrival is late by a small, varying amount. This lays a straight line through
# arrival time against frame number and reports how well the arrivals keep to it, whether
# the camera's frame rate held steady, and whether any frame went missing on the way.
# Needs only the standard library.
# v1.1: the search for a lost frame could loop for ever (v1 stalled on the first real recording);
#       every line is written out as it is printed, and an error is printed where Tee can save it.
import sys, os, glob, sqlite3, struct, functools

print = functools.partial(print, flush=True)

CAM = "/camera/image_raw/compressed"


def hstamp(b):
    sec, nsec = struct.unpack_from("<iI", b, 4)
    return sec + nsec * 1e-9


def med(a):
    a = sorted(a)
    return a[len(a) // 2] if a else float("nan")


def pct(a, p):
    a = sorted(a)
    return a[min(len(a) - 1, int(p * len(a)))] if a else float("nan")


def line(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    sxx = sum((u - mx) ** 2 for u in x)
    b = sum((u - mx) * (v - my) for u, v in zip(x, y)) / sxx
    return my - b * mx, b


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: python cam_time.py <bag folder> [camera topic]")
    bag = sys.argv[1].rstrip("/\\"); topic = sys.argv[2] if len(sys.argv) > 2 else CAM
    dbs = sorted(glob.glob(os.path.join(bag, "*.db3")))
    if not dbs:
        raise SystemExit("FAIL: no .db3 file in " + bag)
    bt, ht = [], []
    t0 = None
    for db in dbs:
        c = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
        ids = dict(c.execute("SELECT name,id FROM topics"))
        if topic not in ids:
            raise SystemExit("FAIL: no %s in the bag; it has %s" % (topic, sorted(ids)))
        a, = c.execute("SELECT MIN(timestamp) FROM messages").fetchone()
        t0 = a if t0 is None else min(t0, a)
        for ts, d in c.execute("SELECT timestamp, substr(data,1,16) FROM messages WHERE topic_id=? ORDER BY id", (ids[topic],)):
            bt.append(ts); ht.append(hstamp(bytes(d)))
        c.close()
    n = len(bt)
    if n < 300:
        raise SystemExit("FAIL: only %d camera frames" % n)
    t = [(x - t0) * 1e-9 for x in bt]                     # arrival, seconds from the start of the recording
    k = [round((h - ht[0]) * 30) for h in ht]             # the node's own frame count
    print("=== CAM TIME v1.1  %s ===" % os.path.basename(bag))
    print("%d photos; the recorder received them from +%.2f s to +%.2f s" % (n, t[0], t[-1]))
    onladder = sum(1 for i in range(n) if abs((ht[i] - ht[0]) * 30 - k[i]) < 0.01)
    skips = sum(1 for i in range(n - 1) if k[i + 1] - k[i] != 1)
    back = sum(1 for i in range(n - 1) if t[i + 1] < t[i])
    print("the node's stamps: %d of %d sit on a 1/30 s ladder; places where its count does not go up by one: %d" % (onladder, n, skips))
    if back:
        print("NOTE: %d photos arrived out of order" % back)
    if onladder < n or skips:
        print("NOTE: the stamps are not a plain frame count here; the frame number used below is the order of arrival")
    # Arrivals can only be LATE (the node stalls now and then and catches up), never early, so the
    # line is laid along the EARLIEST arrivals: the floor of each block of 50 photos.
    B = 50
    nb = n // B
    b = (t[-1] - t[0]) / (n - 1)
    for _ in range(3):
        fx, fy = [], []
        for j in range(nb):
            lo, hi = j * B, (n if j == nb - 1 else (j + 1) * B)
            i = min(range(lo, hi), key=lambda u: t[u] - b * u)
            fx.append(i); fy.append(t[i])
        a, b = line(fx, fy)
    late = [(t[i] - (a + b * i)) * 1e3 for i in range(n)]            # ms above the floor line
    fl = [(fy[j] - (a + b * fx[j])) * 1e3 for j in range(nb)]        # each block's floor, off the line
    print("\nA STRAIGHT LINE ALONG THE EARLIEST ARRIVALS, AGAINST FRAME NUMBER")
    print("   the camera delivers %.4f frames per second (one every %.3f ms); its stamps assume 30" % (1 / b, b * 1e3))
    print("   so its stamps gain %+.1f ms on the Jetson's clock every second" % ((1 / 30.0 / b - 1) * 1e3))
    print("   stamp minus recorder: %+.3f s at the first photo, %+.3f s at the last" % (ht[0] - bt[0] * 1e-9, ht[-1] - bt[-1] * 1e-9))
    print("   how late arrivals run behind that line: half within %.1f ms, 95 %% within %.1f ms, worst %.1f ms" % (
        med(late), pct(late, 0.95), max(late)))
    d = [(t[i + 1] - t[i]) * 1e3 for i in range(n - 1)]
    print("   time between arrivals: median %.1f ms; shortest %.1f, longest %.1f; longer than two frames: %d" % (
        med(d), min(d), max(d), sum(1 for v in d if v > 2 * b * 1e3)))
    print("\nDID THE RATE HOLD?  (twelve equal parts; 'floor' is the earliest arrival against the line, near 0 if the rate is steady)")
    print("   part   from     photos   floor    typical lateness   worst lateness   (ms)")
    seg = max(1, n // 12); worst = 0.0
    for s_ in range(12):
        lo = s_ * seg; hi = n if s_ == 11 else (s_ + 1) * seg
        q = late[lo:hi]; f = min(q); worst = max(worst, abs(f))
        print("   %2d   +%6.1f s   %5d   %+6.1f        %6.1f           %7.1f" % (s_ + 1, t[lo], len(q), f, med(q), max(q)))
    print("\nDID A FRAME GO MISSING?  (a lost frame lifts the floor by one frame from that point on, for good)")
    steps = []
    for j in range(3, nb - 3):
        jj = med(fl[j:j + 3]) - med(fl[j - 3:j])
        if abs(jj) > 0.5 * b * 1e3 and (not steps or j - steps[-1][0] >= 3):
            steps.append((j, jj))
    if steps:
        for j, jj in steps:
            print("   near photo %d (+%.1f s): the floor steps by %+.1f ms = %+.1f frames" % (j * B, t[j * B], jj, jj / (b * 1e3)))
    else:
        print("   no step of half a frame or more in the floor anywhere in the recording")
    print("\nREADING")
    if not steps and worst < 0.35 * b * 1e3:
        print("   The frame rate held and no frame went missing. Frame number through this line puts every photo")
        print("   on the Jetson's clock, the LiDAR's clock. What is left is one fixed delay between exposure and")
        print("   the earliest arrival, the same for every photo: that is what the clap measures.")
        if pct(late, 0.95) > 0.75 * b * 1e3:
            print("   Single arrivals run late too often to time a photo from its own arrival; use the line.")
    else:
        print("   The earliest arrivals do NOT keep to one straight line (see the tables). Do not re-time from one line.")
    print("=== END ===")


if __name__ == "__main__":
    import traceback
    try:
        main()
    except SystemExit:
        raise
    except BaseException:
        print("\n!!! cam_time stopped on an error (this text is also in the saved file):")
        print(traceback.format_exc())
        raise SystemExit(1)
