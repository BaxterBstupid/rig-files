#!/usr/bin/env python3
"""blur_verdict_v1.py (2026-12-11) - THE BLUR VERDICT of a take, in fixed words, from the photo gate's own figures. Read-only.

    python3 blur_verdict_v1.py <gate folder> [--list <photo list> ...] [--out <file>] [--name <words for the head line>]

<gate folder> holds gate.csv and gate_report.txt as photo_gate_v1.py wrote them (the gate reads the recording alone: no solve,
no RealityScan; it ran on the Jetson in 160 s for a 7,045-photo take, so the verdict can exist minutes after the take ends).

THE OPERATOR'S RULINGS OF 2026-12-11 THIS TOOL CARRIES OUT:
  "This blurring issue is not acceptable in any way."   No blurred photo goes into any model.
  Where there is no sharp photo the answer is a re-shoot.
  The flag is to say "These images are too blurry, we need to go again", "IMMEDIATLEY and definitively", not after a render.

THE RULE (the reading of those rulings; the line is the operator's to move):
  A photo is SHARP or it is NOT SHARP. The gate's middle class (UNSURE, used as "WEAK") counts as NOT SHARP.
  GO AGAIN  when any part of the walk was never seen by a SHARP photo: one HOLE or more, or any share of what the camera
            pointed at never seen SHARP.
  CLEAR     when there is none.
  NO VERDICT when the gate's figures are missing or do not agree with each other. NO VERDICT is never CLEAR.
A de-blurred photo does not count as SHARP here. It counts only after the operator's eye has passed it (see the skill).

--list: a list of the photos meant for a model (keep_list.txt of the gate, or keep_used.csv of a bundle). Every photo in it
must be SHARP in the gate's table, or the answer is STOP and the list goes into no model.

Exit code: 0 CLEAR (and every list clean); 3 GO AGAIN; 4 a list holds a photo that is not SHARP; 2 NO VERDICT."""
import sys, os, csv, re, argparse, time
VERSION = "1"
GO = "BLUR VERDICT: THESE IMAGES ARE TOO BLURRY. WE NEED TO GO AGAIN."
CLEAR = "BLUR VERDICT: CLEAR. EVERY PART OF THE WALK WAS SEEN BY A SHARP PHOTO."
NONE = "BLUR VERDICT: NO VERDICT. THIS IS NOT A PASS."
STOP = "STOP. THIS LIST HOLDS PHOTOS THAT ARE NOT SHARP. IT GOES INTO NO MODEL."

def text_of(path):
    """a text file as written on the Jetson (UTF-8) or caught by PowerShell's > (UTF-16 with a mark)"""
    b = open(path, "rb").read()
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"): return b.decode("utf-16")
    if b[:3] == b"\xef\xbb\xbf": return b[3:].decode("utf-8")
    return b.decode("utf-8", "replace")

def read_gate(folder):
    """-> (table, facts, problems). facts come from the gate's report; the table is checked against it."""
    probs = []; table = {}; facts = {}
    pc, pr = os.path.join(folder, "gate.csv"), os.path.join(folder, "gate_report.txt")
    if not os.path.isfile(pc): probs.append("gate.csv is not in " + folder)
    else:
        for r in csv.DictReader(text_of(pc).splitlines()):
            try: table[int(r["number"])] = r
            except Exception: probs.append("gate.csv holds a line that cannot be read"); break
        if not table: probs.append("gate.csv holds no photos")
    if not os.path.isfile(pr): probs.append("gate_report.txt is not in " + folder)
    else:
        t = text_of(pr)
        if "=== END ===" not in t: probs.append("the gate's report does not reach its END line: the gate did not finish")
        m = re.search(r"SHARP (\d+) \(.*?UNSURE.*?\) (\d+) \(.*?BLURRY (\d+) \(", t)
        if m: facts["sharp"], facts["unsure"], facts["blurry"] = map(int, m.groups())
        else: probs.append("the gate's report has no SHARP / UNSURE / BLURRY line")
        m = re.search(r"HOLES \(not wholly seen sharp at any time\): (\d+)", t)
        if m: facts["holes"] = int(m.group(1))
        else: probs.append("the gate's report has no HOLES line")
        m = re.search(r"BY WHERE THE CAMERA POINTED: (\d+) % of what it saw was never seen by any SHARP photo \((\d+) of (\d+)", t)
        if m: facts["never_pct"], facts["never_cells"], facts["cells"] = map(int, m.groups())
        else: probs.append("the gate's report has no BY WHERE THE CAMERA POINTED line")
        m = re.search(r"=== PHOTO GATE v(\S+)\s+(\S+)\s+read (.+?) ===", t)
        if m: facts["gate_version"], facts["take"], facts["gate_read"] = m.groups()
        facts["hole_lines"] = [l.strip() for l in t.splitlines() if l.strip().startswith("HOLE ")]
        m = re.search(r"\.\.\. and (\d+) more", t); facts["holes_not_listed"] = int(m.group(1)) if m else 0
        m = re.search(r"THE STILL LEVEL: .*", t); facts["level_line"] = m.group(0).strip() if m else ""
    if table and "sharp" in facts:
        n = {k: sum(1 for r in table.values() if r.get("verdict") == k) for k in ("SHARP", "UNSURE", "BLURRY")}
        if (n["SHARP"], n["UNSURE"], n["BLURRY"]) != (facts["sharp"], facts["unsure"], facts["blurry"]):
            probs.append("the gate's table and its report do not agree (table SHARP %d / UNSURE %d / BLURRY %d; report %d / %d / %d)" % (n["SHARP"], n["UNSURE"], n["BLURRY"], facts["sharp"], facts["unsure"], facts["blurry"]))
        if sum(n.values()) != len(table): probs.append("the gate's table holds a photo with no SHARP / UNSURE / BLURRY mark")
    if "holes" in facts and "never_cells" in facts and (facts["holes"] > 0) and facts["never_cells"] == 0 and facts["never_pct"] > 0:
        probs.append("the gate's report contradicts itself on what was never seen sharp")
    return table, facts, probs

def read_list(path):
    """photo numbers in a keep_list.txt ("number time kind" lines) or a keep_used.csv (image, photo_number, kind)"""
    t = text_of(path); lines = [l for l in t.splitlines() if l.strip() and not l.lstrip().startswith("#")]; out = []
    if lines and "photo_number" in lines[0]:
        for r in csv.DictReader(lines): out.append(int(r["photo_number"]))
    else:
        for l in lines: out.append(int(l.split()[0]))
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("gate"); ap.add_argument("--list", action="append", default=[]); ap.add_argument("--out"); ap.add_argument("--name", default="")
    A = ap.parse_args(); L = []
    def say(s=""): print(s, flush=True); L.append(s)
    table, f, probs = read_gate(A.gate.rstrip("/\\")); code = 0
    head = "blur_verdict v%s   %s   read %s" % (VERSION, A.name or f.get("take", os.path.basename(A.gate.rstrip("/\\"))), time.strftime("%Y-%m-%d %H:%M:%S"))
    if probs:
        say(NONE); say(head)
        for p in probs: say("   WHY: " + p)
        say("   WHAT THIS MEANS: nothing of this take goes into a model until the gate has been run again and a verdict stands."); code = 2
    else:
        n = len(table); notsharp = f["unsure"] + f["blurry"]; go = f["holes"] > 0 or f["never_cells"] > 0
        say(GO if go else CLEAR); say(head)
        say("PHOTOS: %d.   SHARP %d (%.0f in 100).   NOT SHARP %d (%.0f in 100): %d blurred against their neighbours, %d taken on the move." % (n, f["sharp"], 100.0 * f["sharp"] / n, notsharp, 100.0 * notsharp / n, f["blurry"], f["unsure"]))
        say("NEVER SEEN BY A SHARP PHOTO: %d in 100 of what the camera pointed at (%d of %d ten-degree cells).   HOLES: %d." % (f["never_pct"], f["never_cells"], f["cells"], f["holes"]))
        if go:
            say("WHY GO AGAIN: parts of the walk have no SHARP photo at any time. No blurred photo goes into a model, so those parts cannot be made.")
            say("TAKING THE BLUR OUT: no de-blurred photo counts until the operator's eye has passed it. None has. So these cannot be fixed today.")
            for l in f["hole_lines"]: say("   " + l)
            if f["holes_not_listed"]: say("   ... and %d more holes the gate's report does not list" % f["holes_not_listed"])
            code = 3
        else:
            say("Only the SHARP photos go into a model. The NOT SHARP ones are not used.")
        if f.get("level_line"): say("(the gate's own marks, not ruled by the operator: " + f["level_line"] + "; SHARP also means turning under 5 degrees a second)")
    for p in A.list:
        say("")
        try: nums = read_list(p)
        except Exception as e: say(STOP); say("   WHY: the list %s cannot be read (%s)" % (p, e)); code = code or 4; continue
        if probs: say(STOP); say("   WHY: %s (%d photos) cannot be checked: there is no verdict for its take" % (p, len(nums))); code = code or 4; continue
        bad = [(k, table[k]["verdict"] if k in table else "NOT IN THE GATE'S TABLE") for k in nums if k not in table or table[k]["verdict"] != "SHARP"]
        if not nums: say(STOP); say("   WHY: the list %s is empty" % p); code = code or 4
        elif bad:
            say(STOP); say("   LIST: %s   photos %d   NOT SHARP %d" % (p, len(nums), len(bad)))
            say("   " + ", ".join("%d (%s)" % b for b in bad[:40]) + (" ... and %d more" % (len(bad) - 40) if len(bad) > 40 else "")); code = code or 4
        else: say("LIST CLEAN: %s   every one of its %d photos is SHARP in the gate's table." % (p, len(nums)))
    if A.out: open(A.out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    return code

if __name__ == "__main__":
    sys.exit(main())
