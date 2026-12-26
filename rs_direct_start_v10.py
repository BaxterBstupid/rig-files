#!/usr/bin/env python3
# rs_direct_start_v9.py   2026-12-22   FOR SHADOW.
# What it does: starts RealityScan itself, with no window, waits for it, and writes down every word RealityScan
# says, as it says it. It does not open, choose, change or move any photo. Four jobs:
#   --job place     (as v2, the same words in the same order) ONE folder of photos; RealityScan places them itself.
#   --job surface   loads a project RealityScan SAVED after a placing (it is only read; nothing is saved over it),
#                   takes the piece NAMED by --component (if none is named: the piece the project itself has
#                   selected), and has RealityScan build the surface (Normal Detail) and paint it
#                   (colour correction OFF). The words are those of our past chain's "mesh and texture" stage,
#                   less the LiDAR lines and the grouping factor, which belong to a run with a LiDAR cloud.
#                   The new project is SAVED TWICE: after the surface and again after the paint, BEFORE anything
#                   is exported, so a failed export cannot cost the work (the lesson of the runs that saved nothing).
#   <out>\<name>_console.txt    RealityScan's own words, each line as it comes (UTF-8), with the time since start,
#                                and once a minute a line of ours with Windows' own figures for RealityScan
#   <out>\<name>.rsproj         the project RealityScan saves
#   place:   <out>\align.html                         RealityScan's report through the template
#   surface: <out>\<name>.fbx (and its texture), <out>\<name>.html   the model written out, and the report
# It refuses to start while another RealityScan is running (its window counts), or where a project or a text of
# that name already lies.
# v4 against v3 (the operator's ruling of 2026-12-17): (1) the word -selectMaximalComponent is OUT of both jobs;
# the surface job names its piece (--component 3, or --component "Component 3", gives -selectComponent "Component 3").
# (2) --box-scale S (surface job only): RealityScan still sets its own box (-setReconstructionRegionAuto); then it
# writes that box to <out>\<name>_box_auto.rsbox, makes it S times larger on each of the box's own axes about its
# middle (-scaleReconstructionRegion S S S center factor) and writes the larger box to <out>\<name>_box_scaled.rsbox.
# Without --box-scale the surface words are v3's, less -selectMaximalComponent. Nothing else is changed.
# v5 against v4: one new job, nothing else touched:
#   --job clean     loads a project that already holds a surface (it is only read; nothing is saved over it), takes
#                   the piece and the model NAMED (--component N, --model "Model 1"), has RealityScan select by ITS
#                   OWN rule the triangles "that enclose the volume but are not part of the current reconstruction"
#                   (-selectMarginalTriangles) and make a new model without them (-removeSelectedTriangles), names
#                   that model (--new-model, no spaces), saves, then unwraps and paints the new model from the same
#                   photos with the surface job's own words, saves again, writes the model out and the report.
#                   The project it saves holds BOTH models: the one it started from and the new one.
# v6 against v5: one new job, nothing else touched:
#   --job paint     loads a project that already holds a surface (read only; nothing saved over it), takes the piece
#                   and the model NAMED, saves under the new name, then gives RealityScan the surface job's own words
#                   for unwrap and paint and nothing else: the paint steps by themselves, on a surface already built.
# v7 against v6 (the operator's order of 2026-12-20, "Fix the starter", after a surface run went out without the box
# step because the line lacked --box-scale): THE BOX STEP IS CANON, so in the job surface it is now the DEFAULT, x1.5.
#   - Leaving it out takes the deliberate word --own-box (RealityScan's own box only); --own-box and --box-scale
#     together are refused. --box-scale S still sets another factor.
#   - The second line of every start text says it in capitals: "BOX STEP: YES x1.5" or "BOX STEP: NO (own box, by
#     --own-box)"; the other jobs say "BOX STEP: does not apply (job ...)".
#   - At the end, when the box step was asked, both box files must exist: if either is missing the text says
#     "FAIL  THE BOX STEP DID NOT HAPPEN" and the starter ends with code 4.
#   Nothing else is touched: the words given to RealityScan for a surface run with the box step are v6's
#   --box-scale 1.5 words, letter for letter.
# v8 against v7 (the operator's order of 2026-12-21, "I want to be able to auttomate all this"): one new job, nothing
# else touched:
#   --job fix       loads a project RealityScan saved (read only; nothing is saved over it), takes the piece NAMED
#                   (--component N), brings in ONE fixed model file (--model-file X.obj, which must have its info file
#                   X.obj.rsInfo beside it), names it (--new-model, no spaces), saves under the new name, paints it from
#                   the photos with the file's OWN paint layout (no unwrap) at --tex pixels (colour correction OFF),
#                   saves again, writes the model out and the report. The project it saves holds BOTH the model it came
#                   with and the fixed one. At the end the starter counts the painted pictures it finds and their size.
# v9 against v8 (the operator's "Yes" of 2026-12-22 to the two windows, whose detail is already in the paint): one new
# job, nothing else touched:
#   --job bring     as the job fix, but the model file comes WITH its paint (X.obj, X.obj.rsInfo, the X.mtl it names and
#                   the picture that X.mtl names, all beside it) and RealityScan does NOT paint: no -calculateTexture.
#                   It loads the project (read only), takes the piece NAMED, brings the model in, names it, saves under
#                   the new name, writes the model out with its paint, and the report. At the end the starter lists the
#                   pictures written out: none means the paint did not come in.
# v10 against v9 (the operator's "A first then B" of 2026-12-26: RealityScan's own cleaning tools, one at a time): one
# new job, nothing else touched:
#   --job tidy      loads a project RealityScan saved (read only; nothing is saved over it), takes the piece NAMED
#                   (--component) and the model NAMED (--model), gives RealityScan ONE cleaning tool (--tool), names the
#                   model it makes (--new-model, no spaces), saves under the new name, PAINTS the new model again from
#                   the same photos (-calculateTexture; with -unwrap first where the tool changes the triangles, or by
#                   --unwrap yes|no), saves again, writes the model out and the report. One tool per run, by the house
#                   rule "one change per experiment". The tools and RealityScan's own words for them (spellings read
#                   on Epic's command page, 2026-12-25):
#                     floaters   -selectLargestModelComponent -invertTrianglesSelection -removeSelectedTriangles
#                                (keeps the largest connected piece; everything floating free goes)
#                     filler     -selectMarginalTriangles -removeSelectedTriangles   (the filler skin; = the job clean's cut)
#                     large      -selectLargeTrianglesRel N -removeSelectedTriangles  (N by --target, default 3: triangles
#                                with an edge over N times the average edge)
#                     holes      -closeHoles [maxEdges]   (--max-edges, default 100; closes only holes ringed by mesh)
#                     repair     -cleanModel              (non-manifold edges and vertices; small holes)
#                     smooth     -smooth [params.xml]      (--params; without it RealityScan's current settings)
#                     simplify   -simplify N               (--target = the triangle count wanted; staff: 50 % steps)
#                   Each tool makes a NEW model inside the project; the one it started from stays.
import sys, os, time, argparse, subprocess, platform, threading, csv, io

RS = r"C:\Program Files\Epic Games\RealityScan_2.1\RealityScan.exe"
TEMPLATE = r"C:\rig\rs\tools\rs_gate.html"

def say(text):
    """Our own text for the screen or the line's text file. It must never stop the run."""
    try:
        sys.stdout.write(text if text.endswith("\n") else text + "\n"); sys.stdout.flush()
    except Exception:
        pass

def parse_tasklist_csv(text):
    """Windows' 'tasklist /V /FO CSV /NH' -> list of (pid, memory text, processor-time text)."""
    out = []
    for row in csv.reader(io.StringIO(text)):
        if len(row) >= 8 and row[0].lower() == "realityscan.exe":
            out.append((row[1], row[4], row[7]))
    return out

def rs_figures():
    if platform.system() != "Windows": return None
    try:
        r = subprocess.run(["tasklist", "/V", "/FO", "CSV", "/NH", "/FI", "IMAGENAME eq RealityScan.exe"], capture_output=True, text=True, timeout=45)
        return parse_tasklist_csv(r.stdout)
    except Exception:
        return None

def running():
    if platform.system() != "Windows": return False
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq RealityScan.exe"], capture_output=True, text=True)
        return "RealityScan.exe" in r.stdout
    except OSError:
        return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", choices=["place", "surface", "clean", "paint", "fix", "bring", "tidy"], default="place")
    ap.add_argument("--model", default="Model 1"); ap.add_argument("--new-model", default="Model_1_no_filler")
    ap.add_argument("--photos"); ap.add_argument("--project"); ap.add_argument("--out", required=True); ap.add_argument("--name", required=True)
    ap.add_argument("--component"); ap.add_argument("--box-scale", type=float); ap.add_argument("--own-box", action="store_true")
    ap.add_argument("--model-file"); ap.add_argument("--tex", type=int, default=16384, choices=[4096, 8192, 16384])
    ap.add_argument("--tool", choices=["floaters", "filler", "large", "holes", "repair", "smooth", "simplify"]); ap.add_argument("--target", type=float); ap.add_argument("--max-edges", type=int, default=100); ap.add_argument("--params"); ap.add_argument("--unwrap", choices=["auto", "yes", "no"], default="auto")
    ap.add_argument("--rs", default=RS); ap.add_argument("--template", default=TEMPLATE); ap.add_argument("--beat", type=float, default=60.0)
    A = ap.parse_args()
    try: sys.stdout.reconfigure(errors="replace")
    except Exception: pass
    say("=== RS DIRECT START v10   job %s   %s   %s ===" % (A.job, A.name, time.strftime("%Y-%m-%d %H:%M:%S")))
    if A.job == "surface":
        if A.own_box and A.box_scale is not None:
            say("BOX STEP: REFUSED (--own-box and --box-scale together)"); say("FAIL  give one or the other; nothing started"); return 2
        if not A.own_box and A.box_scale is None: A.box_scale = 1.5
        say("BOX STEP: NO (own box, by --own-box)" if A.own_box else "BOX STEP: YES x%g" % A.box_scale)
    else:
        say("BOX STEP: does not apply (job %s)" % A.job)
        if A.own_box: say("FAIL  --own-box belongs to the job surface; nothing started"); return 2
    if A.job == "place":
        if A.component or A.box_scale is not None: say("FAIL  --component and --box-scale belong to the job surface; nothing started"); return 2
        if not A.photos: say("FAIL  the job place needs --photos"); return 2
        if not os.path.isdir(A.photos): say("FAIL  no such folder of photos: " + A.photos); return 2
        n = sum(1 for f in os.listdir(A.photos) if f.lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")))
        say("photos in the folder: %d" % n)
        if n == 0: say("FAIL  the folder holds no photos"); return 2
    else:
        if not A.project: say("FAIL  the job %s needs --project (a project RealityScan saved)" % A.job); return 2
        if not os.path.isfile(A.project): say("FAIL  no such project: " + A.project); return 2
        if A.box_scale is not None and not (1.0 < A.box_scale <= 4.0): say("FAIL  --box-scale must be above 1 and at most 4; nothing started"); return 2
        say("the project it starts from (read, never saved over): " + A.project)
        if A.job in ("fix", "bring"):
            if not A.model_file: say("FAIL  the job %s needs --model-file" % A.job); return 2
            for q in (A.model_file, A.model_file + ".rsInfo"):
                if not os.path.isfile(q): say("FAIL  no such file: " + q); return 2
            if not A.component: say("FAIL  the job %s needs --component" % A.job); return 2
            if A.job == "bring":
                here = os.path.dirname(os.path.abspath(A.model_file)); mtl = None; pic = None
                with open(A.model_file, "r", errors="replace") as h:
                    for _ in range(50):
                        q = h.readline()
                        if q.startswith("mtllib "): mtl = os.path.join(here, q[7:].strip()); break
                if not mtl or not os.path.isfile(mtl): say("FAIL  the model file names no .mtl file that is there; nothing started"); return 2
                with open(mtl, "r", errors="replace") as h:
                    for q in h:
                        if q.strip().startswith("map_Kd "): pic = os.path.join(here, q.strip()[7:].strip())
                if not pic or not os.path.isfile(pic): say("FAIL  the paint picture named in %s is not there; nothing started" % mtl); return 2
                say("its own paint: %s  (%d bytes)" % (pic, os.path.getsize(pic)))
            say("the fixed model it brings in: %s  (%d bytes)" % (A.model_file, os.path.getsize(A.model_file)))
        if A.job == "tidy":
            if not A.tool: say("FAIL  the job tidy needs --tool (floaters, filler, large, holes, repair, smooth, simplify); nothing started"); return 2
            if not A.component: say("FAIL  the job tidy needs --component"); return 2
            if A.tool == "simplify" and not A.target: say("FAIL  --tool simplify needs --target (the triangle count wanted); nothing started"); return 2
            if A.params and not os.path.isfile(A.params): say("FAIL  the settings file is not there: " + A.params); return 2
        if A.job in ("clean", "paint", "fix", "bring", "tidy"):
            if A.box_scale is not None: say("FAIL  --box-scale belongs to the job surface; nothing started"); return 2
            if " " in A.new_model or not A.new_model: say("FAIL  --new-model must be a name without spaces; nothing started"); return 2
    if not os.path.exists(A.rs): say("FAIL  RealityScan is not at " + A.rs); return 2
    if not os.path.exists(A.template): say("FAIL  the report template is not at " + A.template); return 2
    if running(): say("FAIL  a RealityScan is already running (its window counts). Nothing started. Close it first, WITHOUT saving."); return 3
    proj = os.path.join(A.out, A.name + ".rsproj"); log_path = os.path.join(A.out, A.name + "_console.txt")
    if A.job != "place" and os.path.abspath(proj).lower() == os.path.abspath(A.project).lower():
        say("FAIL  the new project would be saved over the one it starts from; give another --out or --name; nothing started"); return 2
    if os.path.exists(proj): say("FAIL  there is already a project at " + proj + " ; nothing started"); return 2
    if os.path.exists(log_path): say("FAIL  there is already a text of RealityScan's words at " + log_path + " ; nothing started"); return 2
    os.makedirs(A.out, exist_ok=True)
    opening = [A.rs, "-stdConsole", "-headless", "-silent", os.path.join(A.out, "crash"), "-set", "appQuitOnError=true"]
    if A.job == "place":
        rep = os.path.join(A.out, "align.html"); model = None
        cmd = opening + ["-newScene", "-addFolder", A.photos, "-selectAllImages", "-setConstantCalibrationGroups", "-setPriorLensGroup", "1",
                         "-align", "-save", proj, "-exportReport", rep, A.template, "-quit"]
    elif A.job == "paint":
        rep = os.path.join(A.out, A.name + ".html"); model = os.path.join(A.out, A.name + ".fbx")
        if A.component and A.component.strip().isdigit(): A.component = "Component " + A.component.strip()
        piece = ["-selectComponent", A.component] if A.component else []
        cmd = opening + ["-load", A.project, "deleteAutosave"] + piece + ["-selectModel", A.model, "-save", proj,
                         "-set", "MvsDoCorrectColors=false", "-set", "unwrapStyle=AdaptiveTexelSize", "-set", "unwrapMaxTexResolution=16384",
                         "-unwrap", "-calculateTexture", "-save", proj,
                         "-exportSelectedModel", model, "-exportReport", rep, A.template, "-quit"]
    elif A.job == "fix":
        rep = os.path.join(A.out, A.name + ".html"); model = os.path.join(A.out, A.name + ".fbx")
        if A.component.strip().isdigit(): A.component = "Component " + A.component.strip()
        cmd = opening + ["-load", A.project, "deleteAutosave", "-selectComponent", A.component,
                         "-set", "MvsDoCorrectColors=false", "-set", "txtImportDefaultTexResolution=%d" % A.tex,
                         "-importModel", A.model_file, "-renameSelectedModel", A.new_model, "-save", proj,
                         "-calculateTexture", "-save", proj,
                         "-exportSelectedModel", model, "-exportReport", rep, A.template, "-quit"]
    elif A.job == "tidy":
        rep = os.path.join(A.out, A.name + ".html"); model = os.path.join(A.out, A.name + ".fbx")
        if A.component.strip().isdigit(): A.component = "Component " + A.component.strip()
        if A.tool == "floaters": tool = ["-selectLargestModelComponent", "-invertTrianglesSelection", "-removeSelectedTriangles"]
        elif A.tool == "filler": tool = ["-selectMarginalTriangles", "-removeSelectedTriangles"]
        elif A.tool == "large": tool = ["-selectLargeTrianglesRel", "%g" % (A.target or 3.0), "-removeSelectedTriangles"]
        elif A.tool == "holes": tool = ["-closeHoles", str(A.max_edges)]
        elif A.tool == "repair": tool = ["-cleanModel"]
        elif A.tool == "smooth": tool = ["-smooth"] + ([A.params] if A.params else [])
        else: tool = ["-simplify", str(int(A.target))]
        unwrap = (A.unwrap == "yes") or (A.unwrap == "auto" and A.tool in ("holes", "repair", "simplify"))
        say("the tool: %s -> %s;  unwrap before the paint: %s" % (A.tool, " ".join(tool), "YES" if unwrap else "NO (the model keeps its UV layout)"))
        paint = (["-set", "unwrapStyle=AdaptiveTexelSize", "-set", "unwrapMaxTexResolution=%d" % A.tex, "-unwrap"] if unwrap else []) + ["-calculateTexture"]
        cmd = opening + ["-load", A.project, "deleteAutosave", "-selectComponent", A.component, "-selectModel", A.model] + tool + \
              ["-renameSelectedModel", A.new_model, "-save", proj, "-set", "MvsDoCorrectColors=false"] + paint + ["-save", proj,
               "-exportSelectedModel", model, "-exportReport", rep, A.template, "-quit"]
    elif A.job == "bring":
        rep = os.path.join(A.out, A.name + ".html"); model = os.path.join(A.out, A.name + ".fbx")
        if A.component.strip().isdigit(): A.component = "Component " + A.component.strip()
        cmd = opening + ["-load", A.project, "deleteAutosave", "-selectComponent", A.component,
                         "-importModel", A.model_file, "-renameSelectedModel", A.new_model, "-save", proj,
                         "-exportSelectedModel", model, "-exportReport", rep, A.template, "-quit"]
    elif A.job == "clean":
        rep = os.path.join(A.out, A.name + ".html"); model = os.path.join(A.out, A.name + ".fbx")
        if A.component and A.component.strip().isdigit(): A.component = "Component " + A.component.strip()
        piece = ["-selectComponent", A.component] if A.component else []
        cmd = opening + ["-load", A.project, "deleteAutosave"] + piece + ["-selectModel", A.model,
                         "-selectMarginalTriangles", "-removeSelectedTriangles", "-renameSelectedModel", A.new_model, "-save", proj,
                         "-set", "MvsDoCorrectColors=false", "-set", "unwrapStyle=AdaptiveTexelSize", "-set", "unwrapMaxTexResolution=16384",
                         "-unwrap", "-calculateTexture", "-save", proj,
                         "-exportSelectedModel", model, "-exportReport", rep, A.template, "-quit"]
    else:
        rep = os.path.join(A.out, A.name + ".html"); model = os.path.join(A.out, A.name + ".fbx")
        if A.component and A.component.strip().isdigit(): A.component = "Component " + A.component.strip()   # --component 3 = "Component 3"
        piece = ["-selectComponent", A.component] if A.component else []
        box_auto = os.path.join(A.out, A.name + "_box_auto.rsbox"); box_scaled = os.path.join(A.out, A.name + "_box_scaled.rsbox")
        if A.box_scale is not None:
            s = "%g" % A.box_scale
            box = ["-setReconstructionRegionAuto", "-exportReconstructionRegion", box_auto,
                   "-scaleReconstructionRegion", s, s, s, "center", "factor", "-exportReconstructionRegion", box_scaled]
        else:
            box = ["-setReconstructionRegionAuto"]
        cmd = opening + ["-load", A.project, "deleteAutosave"] + piece + box + ["-calculateNormalModel", "-save", proj,
                         "-set", "MvsDoCorrectColors=false", "-set", "unwrapStyle=AdaptiveTexelSize", "-set", "unwrapMaxTexResolution=16384",
                         "-unwrap", "-calculateTexture", "-save", proj,
                         "-exportSelectedModel", model, "-exportReport", rep, A.template, "-quit"]
    say("the words given to RealityScan:"); say("  " + " ".join(('"%s"' % a) if " " in a else a for a in cmd))
    say("RealityScan's words go, as they come, into: " + log_path)
    t0 = time.time(); state = {"k": 0, "last_word": t0, "done": False}; lock = threading.Lock()
    log = open(log_path, "w", encoding="utf-8", errors="replace")
    def put(text):
        with lock:
            log.write(text if text.endswith("\n") else text + "\n"); log.flush()
    put("# " + " ".join(cmd)); put("# started " + time.strftime("%Y-%m-%d %H:%M:%S"))
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    def beat():
        while not state["done"]:
            t_end = time.time() + A.beat
            while time.time() < t_end and not state["done"]: time.sleep(0.2)
            if state["done"]: break
            now = time.time(); figs = rs_figures()
            if figs is None: f = "Windows' figures not read"
            elif not figs: f = "Windows lists NO RealityScan"
            else: f = "; ".join("RealityScan %s: memory %s, processor time %s" % g for g in figs)
            text = "%7.1f s | ....  %.1f min since the start; %.0f s since RealityScan's last word; %d lines so far; %s" % (now - t0, (now - t0) / 60.0, max(0.0, now - state["last_word"]), state["k"], f)
            try: put(text)
            except Exception: pass
            say(text)
    th = threading.Thread(target=beat, daemon=True); th.start()
    last_shown = t0
    try:
        for line in p.stdout:
            now = time.time(); state["k"] += 1; state["last_word"] = now; el = now - t0
            try: put("%7.1f s | %s" % (el, line))
            except Exception: pass
            quiet = line.startswith("Detected ") and " features in image" in line
            if not quiet or state["k"] % 500 == 0 or now - last_shown > 60:
                say("%7.1f s | RS| %s" % (el, line)); last_shown = now
    finally:
        rc = p.wait(); state["done"] = True; th.join(timeout=5); el = time.time() - t0
        try: put("# exit %d after %.1f s; %d lines" % (rc, el, state["k"])); log.close()
        except Exception: pass
    say("--- RealityScan ended: exit code %d after %.1f s (%.1f min); %d lines of its words" % (rc, el, el / 60.0, state["k"]))
    say("project saved: %s" % ("YES  " + proj if os.path.exists(proj) else "NO"))
    if model: say("model written out: %s" % ("YES  " + model if os.path.exists(model) else "NO"))
    say("report written: %s" % ("YES  " + rep if os.path.exists(rep) else "NO"))
    if A.job in ("fix", "bring", "tidy"):
        pics = sorted(f for f in os.listdir(A.out) if f.startswith(A.name) and f.lower().endswith("_diffuse.png" if A.job in ("fix", "tidy") else ".png"))
        for f in pics:
            try:
                with open(os.path.join(A.out, f), "rb") as h: b = h.read(24)
                say("paint written out: %s  %d x %d" % (f, int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")))
            except Exception as x: say("paint written out: %s  (size not read: %s)" % (f, x))
        if not pics: say("FAIL  no paint was written out")
    box_failed = False
    if A.job == "surface" and A.box_scale is not None:
        say("RealityScan's own box written: %s" % ("YES  " + box_auto if os.path.exists(box_auto) else "NO"))
        say("the larger box written: %s" % ("YES  " + box_scaled if os.path.exists(box_scaled) else "NO"))
        if not (os.path.exists(box_auto) and os.path.exists(box_scaled)):
            box_failed = True; say("FAIL  THE BOX STEP DID NOT HAPPEN (a box file is missing)")
    if A.job == "surface": say("BOX STEP at the end: %s" % ("NO (own box, by --own-box)" if A.own_box else ("FAILED" if box_failed else "YES x%g, both boxes written" % A.box_scale)))
    say("=== END ===")
    if rc != 0: return 1
    return 4 if box_failed else 0

if __name__ == "__main__":
    sys.exit(main())
