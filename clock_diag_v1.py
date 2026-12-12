#!/usr/bin/env python3
# clock_diag_v1.py   (rig project, 2026-12-12)   THE L2 CLOCK DIAGNOSTIC of Sheet 3.
# READ-ONLY. It reads one recording (a rosbag2 folder with a .db3 file) and says, in fixed words, whether the
# L2 driver's clock map worked on that take. It changes nothing. Needs python3 with numpy.
#
#   python clock_diag_v1.py <take B folder> --control <take A folder, today's driver> [--out result.json]
#
# First line, one of three (never softened):
#   CLOCK DIAGNOSTIC: THE CLOCK MAP WORKS ON THIS TAKE.                                            (code 0)
#   CLOCK DIAGNOSTIC: THE CLOCK MAP DOES NOT WORK ON THIS TAKE. THE RIG STAYS ON THE OLD DRIVER.   (code 3)
#   CLOCK DIAGNOSTIC: NO VERDICT. THIS IS NOT A PASS.                                              (code 2)
# The pass marks below are the session's, shown on Sheet 3 for the operator to rule.
import sys, os, glob, sqlite3, struct, argparse, json, time
import numpy as np
VERSION = "1"
IMU, CLOUD, CLOCK, TEMP = "/unilidar/imu", "/unilidar/cloud", "/unilidar/clock", "/unilidar/apd_temperature"
READY_WITHIN_S = 2.0        # C2  the map is ready within this long
RATE_STEADY = 1e-4          # C3  the L2 clock's speed changes by less than this share (0.01%)
EVEN_TIMES = 5.0            # C5  new labels' spacing at least this many times more even than arrival labels'
LATER_THAN_ARRIVAL_S = 0.0002   # C6  a label may sit after its own arrival by no more than this (0.2 ms)
EARLIER_THAN_ARRIVAL_S = 0.020  # C6  a reading's label may sit before its arrival by no more than this (20 ms)
SCAN_START_BEFORE_ARRIVAL_S = (0.0, 0.300)   # C6  a scan's label is its START: this long before its arrival
LABEL_EQUAL_S = 1e-6        # C7  message label equals the record's to this (1 microsecond)
CREEP_S = 0.0005            # C8  recorder's time minus label may creep by no more than this across the take (0.5 ms)
SAME_AS_CONTROL = 0.01      # C9  within 1% of the control take
MIN_TAKE_S = 30.0           # shorter than this: no verdict
W = "CLOCK DIAGNOSTIC: THE CLOCK MAP WORKS ON THIS TAKE."
D = "CLOCK DIAGNOSTIC: THE CLOCK MAP DOES NOT WORK ON THIS TAKE. THE RIG STAYS ON THE OLD DRIVER."
N = "CLOCK DIAGNOSTIC: NO VERDICT. THIS IS NOT A PASS."

def hstamp(d):
    s, ns = struct.unpack_from("<iI", d, 4); return s + ns * 1e-9

def read_take(bag):
    """the L2's streams as the recording holds them; raises on anything unreadable"""
    dbs = sorted(glob.glob(os.path.join(bag, "*.db3")))
    if not dbs: raise RuntimeError("no .db3 file in " + bag)
    out = dict(folder=os.path.basename(bag.rstrip("/\\")))
    c = sqlite3.connect("file:%s?mode=ro" % dbs[0], uri=True)
    tid = {n: i for i, n in c.execute("SELECT id,name FROM topics")}
    def rows(name): return c.execute("SELECT timestamp,data FROM messages WHERE topic_id=? ORDER BY id", (tid[name],)) if name in tid else []
    r = [(ts * 1e-9, hstamp(bytes(d))) for ts, d in rows(IMU)]
    out["imu_recv"], out["imu_stamp"] = (np.array([x[k] for x in r]) for k in (0, 1))
    r = []
    for ts, d in rows(CLOUD):
        d = bytes(d); n = struct.unpack_from("<I", d, 12)[0]; o = 4 + (12 + n + 3) // 4 * 4; h, w = struct.unpack_from("<II", d, o); r.append((ts * 1e-9, hstamp(d), h * w))
    out["cloud_recv"], out["cloud_stamp"], out["cloud_pts"] = (np.array([x[k] for x in r]) for k in (0, 1, 2))
    r = []
    for ts, d in rows(CLOCK):
        d = bytes(d); n = struct.unpack_from("<I", d, 12)[0]
        if n >= 11: r.append((ts * 1e-9,) + struct.unpack_from("<11d", d, len(d) - 8 * n))
    out["clock"] = np.array(r) if r else np.zeros((0, 12))      # recv, kind, seq, dev, arrive, mapped, rate, scatter, offset0, lost, resets, unmapped
    out["temp_n"] = sum(1 for _ in rows(TEMP)); out["has_clock_topic"] = CLOCK in tid
    c.close(); return out

def spread(x):
    """how uneven a set of steps is: the root-mean-square distance from the middle step (seconds). The late arrivals count in full."""
    x = np.asarray(x); return float(np.sqrt(np.mean((x - np.median(x)) ** 2))) if len(x) else float("nan")

def off_beat(x, by=0.001):
    """how many steps sit more than 1 ms from the middle step"""
    x = np.asarray(x); return int(np.sum(np.abs(x - np.median(x)) > by)) if len(x) else 0

def basics(t):
    """rates a take shows whatever its driver"""
    b = {}
    for k in ("imu", "cloud"):
        s = np.sort(t[k + "_stamp"]); b[k + "_n"] = int(len(s)); b[k + "_per_s"] = float((len(s) - 1) / (s[-1] - s[0])) if len(s) > 1 and s[-1] > s[0] else float("nan")
        b[k + "_length_s"] = float(s[-1] - s[0]) if len(s) > 1 else 0.0
    b["pts_per_scan"] = float(np.median(t["cloud_pts"])) if len(t["cloud_pts"]) else float("nan"); b["temp_n"] = t["temp_n"]
    b["label_step_spread_ms"] = 1000 * spread(np.diff(np.sort(t["imu_stamp"]))) if len(t["imu_stamp"]) > 2 else float("nan")
    return b

def unmatched(stamps, labels):
    """how many message labels have no label in the record within one microsecond"""
    if not len(labels): return int(len(stamps))
    L = np.sort(labels); j = np.clip(np.searchsorted(L, stamps), 1, len(L) - 1); near = np.minimum(np.abs(stamps - L[j - 1]), np.abs(stamps - L[j]))
    return int(np.sum(near > LABEL_EQUAL_S))

def judge(t, ctl):
    """returns (first line, lines, result dict)"""
    L = []; R = dict(tool="clock_diag v" + VERSION, take=t["folder"], checks={}); b = basics(t); R["basics"] = b; fails = []; notj = []
    def mark(c, state, text):
        R["checks"][c] = dict(state=state, text=text); L.append("%-3s %-10s %s" % (c, state, text))
        if state == "FAIL": fails.append(c)
        if state == "NOT JUDGED": notj.append(c)
    L.append("take: %s   length %.1f s   readings %d (%.2f a second)   scans %d (%.3f a second)   points a scan %.0f   L2 temperature messages %d" % (
        t["folder"], b["imu_length_s"], b["imu_n"], b["imu_per_s"], b["cloud_n"], b["cloud_per_s"], b["pts_per_scan"], b["temp_n"]))
    if b["imu_n"] < 100 or b["cloud_n"] < 10: return N, L + ["REASON: the take holds too few readings or scans to judge."], R
    if b["imu_length_s"] < MIN_TAKE_S: return N, L + ["REASON: the take is %.1f s long; the diagnostic needs %.0f s or more." % (b["imu_length_s"], MIN_TAKE_S)], R
    k = t["clock"]
    if len(k) == 0:
        L.append("C1  NO RECORD  there is no clock record in this take: it was made with TODAY'S DRIVER (labels are arrival times).")
        L.append("    its labels' spacing is uneven by %.3f ms (kept as the control for C5)." % b["label_step_spread_ms"])
        R["todays_driver"] = True; return N, L + ["REASON: a take of today's driver cannot show whether the clock map works."], R
    im = k[k[:, 1] == 1.0]; cl = k[k[:, 1] == 2.0]
    im = im[np.lexsort((im[:, 2], im[:, 4]))]; cl = cl[np.argsort(cl[:, 4], kind="stable")] if len(cl) else cl      # in the order the driver saw them (by arrival), whatever order the recorder wrote
    if len(im) < 100: return N, L + ["REASON: the clock record holds too few readings to judge."], R
    arr, mp, dev, seq = im[:, 4], im[:, 5], im[:, 3], im[:, 2]; off = k[:, 8]; ok = mp != 0.0
    # C1 the right driver
    first_gap = float(im[0, 0] - t["imu_recv"][0]); off_const = bool(np.ptp(off) == 0.0)
    mark("C1", "PASS" if (abs(first_gap) <= 1.0 and off_const) else "FAIL", "clock record present from %.2f s after the first reading; date-minus-steady read once = %.6f s, %s" % (
        first_gap, off[0], "never changes" if off_const else "CHANGES during the take (by up to %.6f s)" % float(np.ptp(off))))
    # C2 the map holds
    if not ok.any(): mark("C2", "FAIL", "the map was NEVER ready in this take: every label is an arrival time")
    else:
        i0 = int(np.argmax(ok)); t_ready = float(arr[i0] - arr[0]); fell = int(np.sum(~ok[i0:])); resets = float(k[-1, 10]); late_scans = int(np.sum((cl[:, 5] == 0.0) & (cl[:, 4] > arr[i0]))) if len(cl) else 0
        good = t_ready <= READY_WITHIN_S and fell == 0 and resets == 0 and late_scans == 0
        mark("C2", "PASS" if good else "FAIL", "ready after %.2f s (mark %.0f s); readings labelled by arrival after that: %d; rebuilds after an L2 clock jump: %.0f; scans labelled by arrival after ready: %d" % (
            t_ready, READY_WITHIN_S, fell, resets, late_scans))
    # C3 the L2's clock speed
    use = ok & (arr - arr[0] >= min(12.0, 0.2 * (arr[-1] - arr[0])))
    if use.sum() < 100: mark("C3", "NOT JUDGED", "too few readings with the map ready to read the L2 clock's speed")
    else:
        rt = im[use, 6]; med = float(np.median(rt)); var = float(np.ptp(rt) / med) if med else float("inf")
        kind = "TRUE speed" if abs(med - 1) < 0.01 else ("HALF speed (the L2's clock counts one second for every two)" if abs(med - 2) < 0.02 else "an unusual speed")
        mark("C3", "PASS" if var < RATE_STEADY else "FAIL", "steady seconds for one L2 second: %.6f = %s; it changed by %.4f%% across the take (mark %.2f%%)" % (med, kind, 100 * var, 100 * RATE_STEADY)); R["l2_seconds_ratio"] = med
    # C4 lost readings
    d = np.diff(seq) - 1; lost_rec = float(np.sum(d[(d > 0) & (d < 100000)])); lost_drv = float(k[-1, 9] - im[0, 9]); dropped_rec = int(len(t["imu_stamp"]) - len(im))
    agree = abs(lost_rec - lost_drv) <= max(1.0, 0.0)
    mark("C4", "PASS" if agree else "FAIL", "readings the L2 sent that never came, by its running number: %.0f in %.1f s (%.1f a minute); the driver's own count says %.0f: %s. Recorder kept %d reading messages and %d record rows." % (
        lost_rec, b["imu_length_s"], 60 * lost_rec / b["imu_length_s"], lost_drv, "they agree" if agree else "THEY DISAGREE", len(t["imu_stamp"]), len(im))); R["lost_readings"] = lost_rec
    # C5 evenness, on the same parcels; steps across a lost reading left out
    if ok.sum() > 200:
        g = ok[1:] & ok[:-1] & (d == 0); sa = spread(np.diff(arr)[g]); sm = spread(np.diff(mp)[g]); times = sa / sm if sm > 0 else float("inf")
        mark("C5", "PASS" if times >= EVEN_TIMES else "FAIL", "spacing uneven by %.4f ms with the new labels against %.4f ms by arrival, on the same readings: %.0f times more even (mark %.0f times); steps more than 1 ms off the beat: %d new, %d by arrival%s" % (
            1000 * sm, 1000 * sa, min(times, 99999), EVEN_TIMES, off_beat(np.diff(mp)[g]), off_beat(np.diff(arr)[g]), "; today's driver on the control take: %.4f ms" % ctl["label_step_spread_ms"] if ctl else ""))
    else: mark("C5", "NOT JUDGED", "too few readings with the map ready")
    # C6 each label against its own arrival
    if ok.any():
        la = mp[ok] - arr[ok]; worst_late = float(la.max()); worst_early = max(0.0, float(-la.min())); t1 = "readings: latest %.3f ms after arrival (mark %.1f), earliest %.3f ms before (mark %.0f)" % (1000 * worst_late, 1000 * LATER_THAN_ARRIVAL_S, 1000 * worst_early, 1000 * EARLIER_THAN_ARRIVAL_S)
        good = worst_late <= LATER_THAN_ARRIVAL_S and worst_early <= EARLIER_THAN_ARRIVAL_S
        cm = cl[cl[:, 5] != 0.0] if len(cl) else cl
        if len(cm):
            sb = cm[:, 4] - cm[:, 5]; good &= bool(sb.min() >= SCAN_START_BEFORE_ARRIVAL_S[0] and sb.max() <= SCAN_START_BEFORE_ARRIVAL_S[1]); t1 += "; scans: start labelled %.1f to %.1f ms before arrival (mark %.0f to %.0f)" % (1000 * sb.min(), 1000 * sb.max(), 1000 * SCAN_START_BEFORE_ARRIVAL_S[0], 1000 * SCAN_START_BEFORE_ARRIVAL_S[1])
        mark("C6", "PASS" if good else "FAIL", t1)
    else: mark("C6", "NOT JUDGED", "the map was never ready")
    # C7 the label in each message equals the record's
    lab_i = np.where(ok, mp, arr) + im[:, 8]; lab_c = (np.where(cl[:, 5] != 0.0, cl[:, 5], cl[:, 4]) + cl[:, 8]) if len(cl) else np.zeros(0)
    ui = unmatched(t["imu_stamp"], lab_i); uc = unmatched(t["cloud_stamp"], lab_c); allow_i = max(0, len(t["imu_stamp"]) - len(im)); allow_c = max(0, len(t["cloud_stamp"]) - len(cl))
    mark("C7", "PASS" if (ui <= allow_i and uc <= allow_c) else "FAIL", "reading messages whose label is not the record's to a microsecond: %d of %d (the recorder is short %d record rows); scan messages: %d of %d (short %d)" % (
        ui, len(t["imu_stamp"]), allow_i, uc, len(t["cloud_stamp"]), allow_c))
    # C8 an independent witness: the recorder's own time for each reading, less the label
    lag = t["imu_recv"] - t["imu_stamp"]; ts = t["imu_stamp"]; keep = ts >= ts.min() + READY_WITHIN_S + 1.0
    if keep.sum() > 1000:
        tt, ll = ts[keep], lag[keep]; edges = np.linspace(tt.min(), tt.max(), 13); mids, lows = [], []
        for a_, b_ in zip(edges[:-1], edges[1:]):
            s_ = (tt >= a_) & (tt < b_)
            if s_.sum() > 20: mids.append(0.5 * (a_ + b_)); lows.append(np.percentile(ll[s_], 10))
        mids, lows = np.array(mids), np.array(lows); creep = float(np.ptp(lows)); slope = float(np.polyfit(mids, lows, 1)[0]) if len(mids) > 2 else 0.0
        mark("C8", "PASS" if creep <= CREEP_S else "FAIL", "the recorder's time less the label: %.3f ms in the middle; across the take it moved by %.3f ms (mark %.1f), trend %+.4f ms a second" % (
            1000 * float(np.median(ll)), 1000 * creep, 1000 * CREEP_S, 1000 * slope))
    else: mark("C8", "NOT JUDGED", "too few readings")
    # C9 nothing else broke, against the control take
    if not ctl: mark("C9", "NOT JUDGED", "no control take was given (a take of today's driver from the same sitting)")
    else:
        parts = []; good = True
        for key, name in (("cloud_per_s", "scans a second"), ("imu_per_s", "readings a second"), ("pts_per_scan", "points a scan")):
            a_, b_ = ctl[key], b[key]; dif = abs(b_ - a_) / a_ if a_ else float("inf"); good &= dif <= SAME_AS_CONTROL; parts.append("%s %.3f against %.3f (%.2f%%)" % (name, b_, a_, 100 * dif))
        tp = (ctl["temp_n"] == 0) or (b["temp_n"] > 0); good &= tp; parts.append("L2 temperature %s" % ("present" if b["temp_n"] else ("ABSENT, present in the control" if ctl["temp_n"] else "absent in both")))
        mark("C9", "PASS" if good else "FAIL", "; ".join(parts) + " (mark %.0f%%)" % (100 * SAME_AS_CONTROL))
    if fails: return D, L + ["FAILED: " + ", ".join(fails)], R
    if notj: return N, L + ["REASON: could not be judged: " + ", ".join(notj)], R
    return W, L, R

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("take"); ap.add_argument("--control"); ap.add_argument("--out"); A = ap.parse_args()
    head = "=== L2 CLOCK DIAGNOSTIC v%s   read %s ===" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")); R = {}; ctl = None; pre = []
    try:
        if A.control:
            tc = read_take(A.control); ctl = basics(tc)
            pre.append("control take: %s   readings %d (%.2f a second)   scans %d (%.3f a second)   points a scan %.0f   clock record rows %d%s" % (
                tc["folder"], ctl["imu_n"], ctl["imu_per_s"], ctl["cloud_n"], ctl["cloud_per_s"], ctl["pts_per_scan"], len(tc["clock"]), "" if len(tc["clock"]) == 0 else "   (NOT a take of today's driver)"))
        first, lines, R = judge(read_take(A.take), ctl)
    except Exception as e:
        first, lines = N, ["REASON: the recording could not be read: %s: %s" % (type(e).__name__, e)]
    print(first); print(head)
    for l in pre + lines: print(l)
    print("=== END ===")
    R["verdict"] = first
    if A.out: json.dump(R, open(A.out, "w"), indent=1, default=float)
    return {W: 0, D: 3, N: 2}[first]

if __name__ == "__main__":
    sys.exit(main())
