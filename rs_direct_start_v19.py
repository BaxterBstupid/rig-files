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
# v11 against v10 (the operator's list of 2026-12-26, step 2: the paint weighted by the gate): one new job, nothing else
# touched:
#   --job weights   loads a project RealityScan saved (read only), takes the piece and the model NAMED, and gives every
#                   photo a WEIGHT IN TEXTURING by three lists (the gate's SHARP, UNSURE and BLURRY photos, as .imagelist
#                   files of full paths): --sharp-list W (default 1.0), --unsure-list W (default 0.5), --blurry-list W
#                   (default 0.15; 0 = -enableTexturingAndColoring false, the photos left out of the paint altogether).
#                   Before each list: -deselectAllImages, then -importImageSelection <list>, then -setWeightInTexturing W.
#                   The placing is NOT touched (no align); the model keeps its UV layout (no unwrap); then -calculateTexture,
#                   saved under the new name, FBX and report. RealityScan blends every enabled photo and has no sharpness
#                   sense of its own (Staff): the weights are ours, from the gate's table (photo_gate_v1).
# v12 against v11 (the operator's list of 2026-12-26, step 3: the surface at High detail): one switch, nothing else touched:
#   --detail normal|high   (job surface only; default normal = v3's -calculateNormalModel, every run so far). high sends
#                   -calculateHighModel: RealityScan reads the photos WHOLE instead of at half size (Documented); more true
#                   detail on the furniture and walls, two to four times the time and memory of Normal (forecast, not measured
#                   here). THE BOX STEP stays the default (x1.5). The paint words are unchanged.
# v13 against v12 (his "keep going" of 2026-12-26 and his ruling that passed tools become automatic steps with ONE paint at
# the end): two switches, nothing else touched:
#   --paint yes|no   (job tidy; default yes): no = the tool, the new model named and saved, no unwrap, no paint, no FBX, no
#                    report: the geometry step alone, in minutes, for a chain that paints once at its end.
#   --unwrap yes|no  (job weights; default no): yes = -unwrap (AdaptiveTexelSize, --tex) before -calculateTexture, needed
#                    when the model's triangles changed since its last layout (holes, repair, simplify).
# v14 against v13 (his "Yes, write SHARPMESH" of 2026-12-27, after the striped chair came out without legs and with half a
# back: the 2,805 BLURRY frames vote in every surface because meshing takes every enabled photo, whatever its paint weight):
#   --mesh-skip <list.imagelist>   (job surface only): before the surface, the photos in the list are taken OUT OF MESHING
#                    and nothing else: -deselectAllImages -importImageSelection <list> -enableMeshing false -deselectAllImages
#                    (Epic's page "project and image commands", read 2026-12-27: "Enable/disable selected images in the model
#                    computation/meshing"). The placing is not touched; the photos stay in the paint; the LiDAR scans are
#                    not in the list and stay in the mesh. The start text says MESH FROM: all photos minus N, LiDAR in.
#   --sharp-list/--unsure-list/--blurry-list with --w-*   now also taken by the job surface: the gate's weights are set
#                    before the paint, as the job weights does (one run: surface, unwrap, weighted paint).
#   DISK GUARD: the job surface refuses to start with under --min-free-gb (default 10) free on the drive of --out, since
#                    every project copies its data and three runs died of a full C: on 12-26. The start text reads the free
#                    space of the --out drive and of C: first. GPU: the start text prints what "nvidia-smi -L" answers, as a
#                    note only (on Shadow it answers "insufficient permissions" to a plain user; no guard can be built on it).
# v15 against v14 (his "Yes, start X0b" of 2026-12-27, the placing-error reading from the deep research): one new job, nothing
# else touched:
#   --job report    loads a project (read only; NOTHING is saved), takes the piece NAMED (--component), and writes ONE report
#                   through the template given by --template to <out>\<name>.html, then quits. No model, no paint, no save.
#                   With C:\rig\rs\tools\rs_err_v1.html it writes one ERR line per camera: index, name, tie points in the
#                   image, coverage %, reprojection error min|max|mean|median|stdev (px) and track length mean|median
#                   (Epic's CameraErrorsExportFunctionSet, read 2026-12-27), and one COMP line per piece with its mean, median
#                   and maximal error. The "already a project of that name" refusal does not apply (no project is written).
# v16 against v15 (his "Yes" to X1 of 2026-12-27): two switches on the job paint, nothing else touched:
#   --unwrap-xml <file>    the unwrap runs as -unwrap <file>, a settings file EXPORTED FROM THE UNWRAP TOOL IN THE WINDOW (the
#                          only way RealityScan reads unwrap settings on a command line: a standalone -unwrap ignores -set keys,
#                          Staff answer Oct 2025; "You can export these settings from the Unwrap tool", Epic's Model Commands page).
#                          The -set unwrapStyle/unwrapMaxTexResolution words are then NOT sent. The start text prints the file's keys.
#   --texture-xml <file>   the paint runs as -calculateTexture <file>, a settings file exported from the Color and Texture Settings
#                          panel, so the paint's own settings are explicit (txtStyle, downscales, colour correction). The start text
#                          prints its keys. -set MvsDoCorrectColors=false and -set txtImageDownscaleTexture=1 are still sent first.
# v17 against v16 (his "continue with the X0" of 2026-12-27): one new job, nothing else touched:
#   --job snap      loads a project (read only; NOTHING is saved), takes the piece and the model NAMED, selects the photos given
#                   by --images (full paths, comma-separated; -selectImage <path> set/union), and has RealityScan render the model
#                   from those cameras' own positions and lenses: -exportSelectedCamerasSnapshots <out folder> (Epic's Model
#                   Commands page, read 2026-12-27: "Render images of a model from the selected camera positions"). The renders
#                   are the ruler: each is laid beside its photo at 1:1. Headless behaviour of this command is not documented;
#                   the start text counts the pictures that came out.
# v18 against v17 (12-27 evening, after X1 crashed with exit 3 and no dump): the crash folder <out>\crash is CREATED before
# RealityScan starts, so a minidump has somewhere to land (Epic: -silent "redirects crash report minidumps to the specified
# folder"; exit code 3 = a crash with a minidump). At the end the start text lists what the crash folder holds. Nothing else touched.
# v19 against v18 (12-28, his canon "we use all Reality Scan's utilities"): one new job, nothing else touched:
#   --job rscmd     runs ONE command file through RealityScan's own -execRSCMD <file>.rscmd (Epic: "Execute commands from an
#                   .rscmd file"; each line one command starting with -; # lines are comments). The file holds the whole run,
#                   so hundreds of commands fit (the 8,191-character limit is cmd.exe's). The start text prints the file's lines
#                   first. --project and --name are for the record only; the file decides what is loaded and saved.
#                   Also: an early "Processing failed" (within the first 60 s, before any load completed) ends RealityScan by
#                   taskkill, so no window-less RealityScan is left behind (the 12-27 zombie).
import sys, shutil, os, time, argparse, subprocess, platform, threading, csv, io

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
    ap.add_argument("--job", choices=["place", "surface", "clean", "paint", "fix", "bring", "tidy", "weights", "report", "snap", "rscmd"], default="place")
    ap.add_argument("--model", default="Model 1"); ap.add_argument("--new-model", default="Model_1_no_filler")
    ap.add_argument("--photos"); ap.add_argument("--project"); ap.add_argument("--out", required=True); ap.add_argument("--name", required=True)
    ap.add_argument("--component"); ap.add_argument("--box-scale", type=float); ap.add_argument("--own-box", action="store_true")
    ap.add_argument("--model-file"); ap.add_argument("--tex", type=int, default=16384, choices=[4096, 8192, 16384])
    ap.add_argument("--tool", choices=["floaters", "filler", "large", "holes", "repair", "smooth", "simplify"]); ap.add_argument("--target", type=float); ap.add_argument("--max-edges", type=int, default=100); ap.add_argument("--params"); ap.add_argument("--unwrap", choices=["auto", "yes", "no"], default="auto")
    ap.add_argument("--sharp-list"); ap.add_argument("--unsure-list"); ap.add_argument("--blurry-list"); ap.add_argument("--w-sharp", type=float, default=1.0); ap.add_argument("--w-unsure", type=float, default=0.5); ap.add_argument("--w-blurry", type=float, default=0.15)
    ap.add_argument("--detail", choices=["normal", "high"], default="normal"); ap.add_argument("--paint", choices=["yes", "no"], default="yes")
    ap.add_argument("--mesh-skip"); ap.add_argument("--min-free-gb", type=float, default=10.0)
    ap.add_argument("--unwrap-xml"); ap.add_argument("--texture-xml"); ap.add_argument("--images"); ap.add_argument("--rscmd")
    ap.add_argument("--rs", default=RS); ap.add_argument("--template", default=TEMPLATE); ap.add_argument("--beat", type=float, default=60.0)
    A = ap.parse_args()
    try: sys.stdout.reconfigure(errors="replace")
    except Exception: pass
    say("=== RS DIRECT START v19   job %s   %s   %s ===" % (A.job, A.name, time.strftime("%Y-%m-%d %H:%M:%S")))
    if A.detail == "high" and A.job != "surface": say("FAIL  --detail belongs to the job surface; nothing started"); return 2
    if A.mesh_skip and A.job != "surface": say("FAIL  --mesh-skip belongs to the job surface; nothing started"); return 2
    lists = []
    if A.job == "surface":
        if A.mesh_skip:
            if not os.path.isfile(A.mesh_skip): say("FAIL  no such list for --mesh-skip: " + A.mesh_skip); return 2
            k = sum(1 for q in open(A.mesh_skip, "r", errors="replace") if q.strip())
            say("MESH FROM: all photos minus the %d in %s (-enableMeshing false on them); the LiDAR scans stay in the mesh; the placing untouched" % (k, A.mesh_skip))
        else:
            say("MESH FROM: every enabled photo and the LiDAR scans (no --mesh-skip)")
        lists = [(n, f, w) for n, f, w in (("SHARP", A.sharp_list, A.w_sharp), ("UNSURE", A.unsure_list, A.w_unsure), ("BLURRY", A.blurry_list, A.w_blurry)) if f]
        for n, f, w in lists:
            if not os.path.isfile(f): say("FAIL  no such list: " + f); return 2
            if not (0.0 <= w <= 1.0): say("FAIL  a weight must be 0 to 1 (%s %g)" % (n, w)); return 2
            k = sum(1 for q in open(f, "r", errors="replace") if q.strip()); say("PAINT WEIGHT %-6s %5d photos  weight %g  %s" % (n, k, w, f))
        if not lists: say("PAINT WEIGHT: every photo 1.0 (no lists given)")
        try:
            for drive in sorted({os.path.splitdrive(os.path.abspath(A.out))[0] + "\\", "C:\\"}):
                du = shutil.disk_usage(drive); say("DISK %s free %.1f GB of %.1f GB" % (drive, du.free / 1e9, du.total / 1e9))
            du = shutil.disk_usage(os.path.splitdrive(os.path.abspath(A.out))[0] + "\\")
            if du.free / 1e9 < A.min_free_gb: say("FAIL  under %g GB free on the drive of --out; nothing started" % A.min_free_gb); return 2
        except Exception as x:
            say("DISK: not read (%s)" % x)
        try:
            r = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True, timeout=20); say("GPU (nvidia-smi -L): " + (r.stdout or r.stderr).strip().splitlines()[0])
        except Exception as x:
            say("GPU (nvidia-smi -L): not read (%s)" % x)
        say("DETAIL: %s (%s)" % (A.detail, "-calculateHighModel: the photos read whole" if A.detail == "high" else "-calculateNormalModel: the photos read at half size"))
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
        if A.job == "rscmd" and not A.project: A.project = A.rscmd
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
        if A.job == "weights":
            if not A.component: say("FAIL  the job weights needs --component"); return 2
            lists = [(n, f, w) for n, f, w in (("SHARP", A.sharp_list, A.w_sharp), ("UNSURE", A.unsure_list, A.w_unsure), ("BLURRY", A.blurry_list, A.w_blurry)) if f]
            if not lists: say("FAIL  the job weights needs at least one of --sharp-list --unsure-list --blurry-list"); return 2
            for n, f, w in lists:
                if not os.path.isfile(f): say("FAIL  no such list: " + f); return 2
                if not (0.0 <= w <= 1.0): say("FAIL  a weight must be 0 to 1 (%s %g)" % (n, w)); return 2
                k = sum(1 for q in open(f, "r", errors="replace") if q.strip()); say("%-6s %5d photos  weight %g  %s" % (n, k, w, f))
        if A.job == "rscmd":
            if not A.rscmd or not os.path.isfile(A.rscmd): say("FAIL  the job rscmd needs --rscmd <file> that exists"); return 2
            say("COMMAND FILE " + A.rscmd + ":")
            for q in open(A.rscmd, "r", errors="replace"): say("    " + q.rstrip())
        if A.job == "snap":
            if not A.component or not A.images: say("FAIL  the job snap needs --component and --images"); return 2
            imgs = [q.strip() for q in A.images.split(",") if q.strip()]
            for q in imgs:
                if not os.path.isfile(q): say("FAIL  no such photo: " + q); return 2
            say("SNAP ONLY: nothing is saved; %d cameras to render from" % len(imgs))
        if A.job == "report":
            if not A.component: say("FAIL  the job report needs --component"); return 2
            say("REPORT ONLY: nothing is saved; template " + A.template)
        if A.job in ("clean", "paint", "fix", "bring", "tidy", "weights"):
            if A.box_scale is not None: say("FAIL  --box-scale belongs to the job surface; nothing started"); return 2
            if " " in A.new_model or not A.new_model: say("FAIL  --new-model must be a name without spaces; nothing started"); return 2
    if not os.path.exists(A.rs): say("FAIL  RealityScan is not at " + A.rs); return 2
    if not os.path.exists(A.template): say("FAIL  the report template is not at " + A.template); return 2
    if running(): say("FAIL  a RealityScan is already running (its window counts). Nothing started. Close it first, WITHOUT saving."); return 3
    proj = os.path.join(A.out, A.name + ".rsproj"); log_path = os.path.join(A.out, A.name + "_console.txt")
    if A.job not in ("place", "report", "snap", "rscmd") and os.path.abspath(proj).lower() == os.path.abspath(A.project).lower():
        say("FAIL  the new project would be saved over the one it starts from; give another --out or --name; nothing started"); return 2
    if A.job in ("report", "snap", "rscmd"): proj = None
    if proj and os.path.exists(proj): say("FAIL  there is already a project at " + proj + " ; nothing started"); return 2
    if os.path.exists(log_path): say("FAIL  there is already a text of RealityScan's words at " + log_path + " ; nothing started"); return 2
    os.makedirs(A.out, exist_ok=True); os.makedirs(os.path.join(A.out, "crash"), exist_ok=True)
    opening = [A.rs, "-stdConsole", "-headless", "-silent", os.path.join(A.out, "crash"), "-set", "appQuitOnError=true"]
    if A.job == "rscmd":
        rep = None; model = None
        cmd = opening + ["-execRSCMD", A.rscmd]
    elif A.job == "snap":
        rep = None; model = None
        if A.component.strip().isdigit(): A.component = "Component " + A.component.strip()
        sel = []
        for i, q in enumerate(imgs): sel += ["-selectImage", q, "set" if i == 0 else "union"]
        snapdir = os.path.join(A.out, A.name)
        cmd = opening + ["-load", A.project, "deleteAutosave", "-selectComponent", A.component, "-selectModel", A.model] + sel + ["-exportSelectedCamerasSnapshots", snapdir, "png", "-quit"]
    elif A.job == "report":
        rep = os.path.join(A.out, A.name + ".html"); model = None
        if A.component.strip().isdigit(): A.component = "Component " + A.component.strip()
        cmd = opening + ["-load", A.project, "deleteAutosave", "-selectComponent", A.component, "-exportReport", rep, A.template, "-quit"]
    elif A.job == "place":
        rep = os.path.join(A.out, "align.html"); model = None
        cmd = opening + ["-newScene", "-addFolder", A.photos, "-selectAllImages", "-setConstantCalibrationGroups", "-setPriorLensGroup", "1",
                         "-align", "-save", proj, "-exportReport", rep, A.template, "-quit"]
    elif A.job == "paint":
        rep = os.path.join(A.out, A.name + ".html"); model = os.path.join(A.out, A.name + ".fbx")
        if A.component and A.component.strip().isdigit(): A.component = "Component " + A.component.strip()
        piece = ["-selectComponent", A.component] if A.component else []
        for lab, f in (("UNWRAP SETTINGS", A.unwrap_xml), ("TEXTURE SETTINGS", A.texture_xml)):
            if f:
                if not os.path.isfile(f): say("FAIL  no such settings file: " + f); return 2
                keys = [q.strip() for q in open(f, "r", errors="replace") if "<entry" in q]
                say("%s from %s (%d keys): %s" % (lab, f, len(keys), "; ".join(k.replace('<entry key="', "").replace('" value="', "=").replace('"/>', "") for k in keys)))
            else:
                say("%s: RealityScan's own (no file given)" % lab)
        uw = ["-unwrap", A.unwrap_xml] if A.unwrap_xml else ["-set", "unwrapStyle=AdaptiveTexelSize", "-set", "unwrapMaxTexResolution=16384", "-unwrap"]
        tx = ["-calculateTexture", A.texture_xml] if A.texture_xml else ["-calculateTexture"]
        cmd = opening + ["-load", A.project, "deleteAutosave"] + piece + ["-selectModel", A.model, "-save", proj,
                         "-set", "MvsDoCorrectColors=false", "-set", "txtImageDownscaleTexture=1"] + uw + tx + ["-save", proj,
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
        if A.paint == "no":
            say("PAINT: no (the geometry step alone; no unwrap, no paint, no FBX, no report)"); model = None; rep = None
            cmd = opening + ["-load", A.project, "deleteAutosave", "-selectComponent", A.component, "-selectModel", A.model] + tool + \
                  ["-renameSelectedModel", A.new_model, "-save", proj, "-quit"]
        else:
            cmd = opening + ["-load", A.project, "deleteAutosave", "-selectComponent", A.component, "-selectModel", A.model] + tool + \
                  ["-renameSelectedModel", A.new_model, "-save", proj, "-set", "MvsDoCorrectColors=false"] + paint + ["-save", proj,
                   "-exportSelectedModel", model, "-exportReport", rep, A.template, "-quit"]
    elif A.job == "weights":
        rep = os.path.join(A.out, A.name + ".html"); model = os.path.join(A.out, A.name + ".fbx")
        if A.component.strip().isdigit(): A.component = "Component " + A.component.strip()
        wt = []
        for n, f, w in lists:
            wt += ["-deselectAllImages", "-importImageSelection", f]
            wt += (["-enableTexturingAndColoring", "false"] if w == 0.0 else ["-setWeightInTexturing", "%g" % w])
        wt += ["-deselectAllImages"]
        uw = ["-set", "unwrapStyle=AdaptiveTexelSize", "-set", "unwrapMaxTexResolution=%d" % A.tex, "-unwrap"] if A.unwrap == "yes" else []
        say("unwrap before the paint: %s" % ("YES" if uw else "NO (the model keeps its UV layout)"))
        cmd = opening + ["-load", A.project, "deleteAutosave", "-selectComponent", A.component, "-selectModel", A.model] + wt + \
              ["-save", proj, "-set", "MvsDoCorrectColors=false"] + uw + ["-calculateTexture", "-save", proj,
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
        skip = ["-deselectAllImages", "-importImageSelection", A.mesh_skip, "-enableMeshing", "false", "-deselectAllImages"] if A.mesh_skip else []
        wt = []
        for n, f, w in lists:
            wt += ["-deselectAllImages", "-importImageSelection", f]
            wt += (["-enableTexturingAndColoring", "false"] if w == 0.0 else ["-setWeightInTexturing", "%g" % w])
        if wt: wt += ["-deselectAllImages"]
        cmd = opening + ["-load", A.project, "deleteAutosave"] + piece + skip + box + ["-calculateHighModel" if A.detail == "high" else "-calculateNormalModel", "-save", proj] + wt + [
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
            if "Processing failed" in line and el < 60 and platform.system() == "Windows":
                say("%7.1f s | the starter ENDS RealityScan (an early 'Processing failed' leaves a window-less RealityScan behind)" % el)
                try: subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, text=True, timeout=30)
                except Exception as x: say("taskkill: %s" % x)
            quiet = line.startswith("Detected ") and " features in image" in line
            if not quiet or state["k"] % 500 == 0 or now - last_shown > 60:
                say("%7.1f s | RS| %s" % (el, line)); last_shown = now
    finally:
        rc = p.wait(); state["done"] = True; th.join(timeout=5); el = time.time() - t0
        try: put("# exit %d after %.1f s; %d lines" % (rc, el, state["k"])); log.close()
        except Exception: pass
    say("--- RealityScan ended: exit code %d after %.1f s (%.1f min); %d lines of its words" % (rc, el, el / 60.0, state["k"]))
    if proj: say("project saved: %s" % ("YES  " + proj if os.path.exists(proj) else "NO"))
    else: say("project saved: none (the job report writes no project)")
    if model: say("model written out: %s" % ("YES  " + model if os.path.exists(model) else "NO"))
    if rep: say("report written: %s" % ("YES  " + rep if os.path.exists(rep) else "NO"))
    if A.job == "snap":
        got = sorted(os.listdir(snapdir)) if os.path.isdir(snapdir) else []
        say("renders written: %d in %s%s" % (len(got), snapdir, ("  (" + ", ".join(got[:8]) + ")") if got else ""))
        if not got: say("FAIL  no render came out")
    if A.job in ("fix", "bring", "tidy", "weights", "paint") and not (A.job == "tidy" and A.paint == "no"):
        pics = sorted(f for f in os.listdir(A.out) if f.startswith(A.name) and f.lower().endswith("_diffuse.png" if A.job in ("fix", "tidy", "weights", "paint") else ".png"))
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
    try:
        dumps = os.listdir(os.path.join(A.out, "crash"))
        say("crash folder %s: %s" % (os.path.join(A.out, "crash"), (", ".join(dumps) if dumps else "empty")))
        if rc == 3: say("EXIT CODE 3 = RealityScan CRASHED (Epic: a crash with a minidump returns 3). Read the last memory beat above.")
    except Exception: pass
    say("=== END ===")
    if rc != 0: return 1
    return 4 if box_failed else 0

if __name__ == "__main__":
    sys.exit(main())
