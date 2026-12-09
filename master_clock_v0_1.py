#!/usr/bin/env python3
"""master_clock.py v0.1 (2026-12-08) - IS EVERYTHING DANCING TO THE SAME TUNE?   Read-only.

THE MASTER CLOCK OF THE RIG IS THE JETSON'S CLOCK. The recorder writes, beside every message, the moment the Jetson received it:
that is the master clock's own reading. Every message also carries a time stamp of its own (what the stream SAYS the time was).
This tool sets the two side by side for every stream of a recording and answers one question per stream: does this stream's own
time keep step with the master clock from the first message to the last, or does it walk away from it?

    python master_clock.py <recording folder> [--outdir <folder>]

For each stream it prints: how many messages; its rate by the master clock and by its own stamps; whether its stamps are a plain
COUNT (every step the same to a microsecond); how far its own time stands from the master clock at the start and at the end; and
how much that changed. ON THE CLOCK = the change over the whole recording is inside the mark. It exits 0 only if every stream is.
It judges NOTHING about delay: a stream may be steadily late (that is a constant, measured elsewhere); it may not WALK.

Built on bag_clocks.py v1 (2026-12-03). Standard library only.
MINE, not ruled by the operator: the mark (a stream may change by at most 2.0 ms against the master clock over the recording);
the first 1.0 s of every stream is left out (streams start raggedly); the line is laid through the EARLIEST arrivals of 40 equal
stretches (a delay can only make an arrival late, never early).
"""
import sys, os, glob, sqlite3, struct, json, argparse, time

VERSION = "0.1"
MARK_MS = 2.0          # MINE
SKIP_S = 1.0           # MINE
STRETCHES = 40         # MINE


def hstamp(b):
    sec, nsec = struct.unpack_from("<iI", b, 4)
    return sec + nsec * 1e-9


def line(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    k = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else 0.0
    return k, my - k * mx


def study(arr, stamp):
    """arr: master clock at arrival (s); stamp: the stream's own time (s). Both in arrival order."""
    n = len(arr); out = {"messages": n}
    keep = [i for i in range(n) if arr[i] - arr[0] >= SKIP_S]
    if len(keep) < 50: out["verdict"] = "TOO FEW"; out["why"] = "under 50 messages after the first second"; return out
    a = [arr[i] for i in keep]; h = [stamp[i] for i in keep]
    span = a[-1] - a[0]; out["span_s"] = round(span, 3)
    out["rate_by_master_clock"] = round((len(a) - 1) / span, 4)
    hs = h[-1] - h[0]; out["rate_by_own_stamps"] = round((len(h) - 1) / hs, 4) if hs > 0 else None
    steps = sorted(h[i + 1] - h[i] for i in range(len(h) - 1)); mid = steps[len(steps) // 2]
    same = sum(1 for s in steps if abs(s - mid) < 1e-6) / len(steps)
    out["own_step_ms"] = round(mid * 1e3, 4); out["share_of_steps_equal_to_a_microsecond"] = round(same, 4)
    out["stamps_are_a_count"] = same > 0.99
    out["largest_own_step_ms"] = round(steps[-1] * 1e3, 3)
    # own time minus master clock; the line through the EARLIEST arrivals of each stretch (= the largest "own minus arrival")
    d = [hh - aa for hh, aa in zip(h, a)]
    xs, ys = [], []
    for s in range(STRETCHES):
        lo = len(d) * s // STRETCHES; hi = len(d) * (s + 1) // STRETCHES
        if hi > lo:
            j = max(range(lo, hi), key=lambda i: d[i]); xs.append(a[j] - a[0]); ys.append(d[j])
    k, c = line(xs, ys)
    out["own_minus_master_at_start_ms"] = round(c * 1e3, 3); out["own_minus_master_at_end_ms"] = round((c + k * span) * 1e3, 3)
    out["change_over_recording_ms"] = round(k * span * 1e3, 3); out["change_per_second_ms"] = round(k * 1e3, 4)
    res = sorted((y - (k * x + c)) * 1e3 for x, y in zip(xs, ys)); out["scatter_about_the_line_ms"] = [round(res[0], 3), round(res[-1], 3)]
    out["verdict"] = "ON THE CLOCK" if abs(out["change_over_recording_ms"]) <= MARK_MS else "OFF THE CLOCK"
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("bag"); ap.add_argument("--outdir")
    A = ap.parse_args(); bag = A.bag.rstrip("/\\"); name = os.path.basename(bag)
    dbs = sorted(glob.glob(os.path.join(bag, "*.db3")))
    L = []
    def say(s=""): print(s); L.append(s)
    say("=== MASTER CLOCK v%s   %s   read %s ===" % (VERSION, name, time.strftime("%Y-%m-%d %H:%M:%S")))
    say("The master clock is the Jetson's clock, as the recorder wrote it beside every message.")
    if not dbs: say("FAIL  no .db3 file in " + bag); return 2
    result = {"tool": "master_clock v" + VERSION, "recording": name, "mark_ms": MARK_MS, "streams": {}}
    streams = {}
    for db in dbs:
        c = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
        for tid, tname in c.execute("SELECT id,name FROM topics").fetchall():
            rows = c.execute("SELECT timestamp, substr(data,1,16) FROM messages WHERE topic_id=? ORDER BY timestamp", (tid,)).fetchall()
            s = streams.setdefault(tname, ([], []))
            for ts, head in rows:
                if head is not None and len(head) >= 12: s[0].append(ts * 1e-9); s[1].append(hstamp(bytes(head)))
    off = []
    for tname in sorted(streams):
        arr, st = streams[tname]
        if not arr: continue
        if abs(st[len(st) // 2] - arr[len(arr) // 2]) > 3.2e8:        # more than ten years apart: this stream carries no time of its own
            say(""); say("%-34s %d messages   carries no time of its own: not judged" % (tname, len(arr))); result["streams"][tname] = {"messages": len(arr), "verdict": "NO OWN TIME"}; continue
        r = study(arr, st); result["streams"][tname] = r
        say(""); say("%-34s %d messages" % (tname, r["messages"]))
        if r["verdict"] == "TOO FEW": say("   not judged: " + r["why"]); continue
        say("   rate by the master clock %.3f a second; by its own stamps %s a second" % (r["rate_by_master_clock"], "%.3f" % r["rate_by_own_stamps"] if r["rate_by_own_stamps"] else "none"))
        if r["stamps_are_a_count"]: say("   ITS STAMPS ARE A COUNT: every step is %.4f ms to a microsecond (%.1f %% of steps); a count is not a time" % (r["own_step_ms"], 100 * r["share_of_steps_equal_to_a_microsecond"]))
        say("   its own time against the master clock: %+.3f ms at the start, %+.3f ms at the end" % (r["own_minus_master_at_start_ms"], r["own_minus_master_at_end_ms"]))
        say("   CHANGE over the recording: %+.3f ms (%+.4f ms every second); allowed %.1f ms" % (r["change_over_recording_ms"], r["change_per_second_ms"], MARK_MS))
        say("%s  %s" % ("PASS" if r["verdict"] == "ON THE CLOCK" else "FAIL", r["verdict"]))
        if r["verdict"] != "ON THE CLOCK": off.append((tname, r))
    say("")
    judged = [t for t, r in result["streams"].items() if r.get("verdict") in ("ON THE CLOCK", "OFF THE CLOCK")]
    if not judged: say("IS EVERYTHING DANCING TO THE SAME TUNE?   NOT JUDGED: no stream could be read"); result["answer"] = "NOT JUDGED"; code = 2
    elif off:
        say("IS EVERYTHING DANCING TO THE SAME TUNE?   NO")
        for t, r in off: say("   %s walks away from the master clock by %+.1f ms every second: %+.3f s over this recording" % (t, r["change_per_second_ms"], r["change_over_recording_ms"] / 1e3))
        say("   Do not time anything in that stream by its own stamps."); result["answer"] = "NO"; code = 1
    else: say("IS EVERYTHING DANCING TO THE SAME TUNE?   YES: %d streams, each inside %.1f ms of the master clock from first to last" % (len(judged), MARK_MS)); result["answer"] = "YES"; code = 0
    say("=== END ===")
    if A.outdir:
        os.makedirs(A.outdir, exist_ok=True)
        open(os.path.join(A.outdir, "master_clock_%s.txt" % name), "w", encoding="utf-8").write("\n".join(L) + "\n")
        json.dump(result, open(os.path.join(A.outdir, "master_clock_%s.json" % name), "w", encoding="utf-8"), indent=1)
    return code


if __name__ == "__main__":
    sys.exit(main())
