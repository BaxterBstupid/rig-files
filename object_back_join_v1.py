# object_back_join_v1.py (2027-01-01)  --  OBJECT OUT, HAND CLEAN, OBJECT BACK: the joining step.
#
# Makes ONE model file that RealityScan 2.1.1 takes back in by -importModel, in place and with its paint:
#   the room's surface, less the object's old shape (cut by FOOTPRINT, never by a box: GF-31),
#   plus the hand-cleaned object, its points untouched (no move, no turn, no scale),
#   with ONE material and ONE picture (two materials are refused by RealityScan: measured 2027-01-01).
# Holes are left open. Nothing is filled, closed, smoothed or painted (no patch: GF-32).
#
# It reads only. It writes four new files into --out and refuses to overwrite:
#   <name>.obj   <name>.mtl   <name>_u1_v1_diffuse.png   <name>.obj.rsInfo
#
# INPUTS (all made beforehand from RealityScan's own exports; see the pipeline report):
#   --room       folder made by prep_model_v1.py from the room's exported FBX (mesh_0.npz: v, li, mi, uv)
#   --room-pic   the room's paint picture (PNG, as RealityScan wrote it)
#   --obj        folder made by prep_model_v1.py from the hand-cleaned object's exported FBX
#   --obj-pic    the object's paint picture (PNG)
#   --foot       the object AS THE ROOM HOLDS IT, used only to find what to cut out of the room:
#                an .npz (v, li) made by read_mesh.py from the object built alone BEFORE cleaning (spikes are left aside here)
#   --info       an .rsInfo written by RealityScan when it exported a model of the SAME project (it only places the model)
# SETTINGS (the values of the first use, XMAS striped chair):
#   --dist 0.020        a room triangle is cut when its centre lies within this many metres of the footprint
#   --foot-edge 0.033   footprint triangles with an edge longer than this (metres) are spikes and are left aside
#   --floor-z -0.05     flat triangles (facing up or down) whose centre is below this height are floor and are never cut
#
# Needs python3 with numpy, scipy and Pillow. No Blender, no RealityScan.
import argparse, os, shutil, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import binary_dilation
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None

ap = argparse.ArgumentParser()
for a in ("room", "room-pic", "obj", "obj-pic", "foot", "info", "out", "name"): ap.add_argument("--" + a, required=True)
ap.add_argument("--dist", type=float, default=0.020); ap.add_argument("--foot-edge", type=float, default=0.033)
ap.add_argument("--floor-z", type=float, default=-0.05); ap.add_argument("--note", default="")
A = ap.parse_args()
NAME = A.name; MAT = NAME + "_u1_v1"
OUTS = [os.path.join(A.out, f) for f in (NAME + ".obj", NAME + ".mtl", MAT + "_diffuse.png", NAME + ".obj.rsInfo")]
for p in OUTS:
    if os.path.exists(p): print("REFUSED, exists already:", p); sys.exit(2)
os.makedirs(A.out, exist_ok=True)

# ---- 1. the room, and what to cut out of it (the object's footprint)
b = np.load(os.path.join(A.room, "mesh_0.npz")); V = b["v"].astype(np.float64); T = b["li"].reshape(-1, 3); UV = b["uv"].reshape(-1, 3, 2).astype(np.float64)
if len(set(b["mi"].tolist())) != 1: print("REFUSED: the room must carry one material"); sys.exit(2)
C = V[T].mean(1); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
f = np.load(A.foot); Vf = f["v"].astype(np.float64); Tf = f["li"].reshape(-1, 3)
Lf = np.stack([np.linalg.norm(Vf[Tf[:, i]] - Vf[Tf[:, (i + 1) % 3]], axis=1) for i in range(3)], 1).max(1)
core = Tf[Lf < A.foot_edge]
P = np.r_[Vf[np.unique(core)], Vf[core].mean(1), (Vf[core[:, 0]] + Vf[core[:, 1]]) / 2, (Vf[core[:, 1]] + Vf[core[:, 2]]) / 2, (Vf[core[:, 0]] + Vf[core[:, 2]]) / 2]
d, _ = cKDTree(P).query(C)
near = d < A.dist; floor = (np.abs(n[:, 2]) > 0.9) & (C[:, 2] < A.floor_z); take = near & ~floor
print("room: %d triangles | footprint: %d of %d triangles used (spikes aside)" % (len(T), len(core), len(Tf)))
print("within %.0f mm of the footprint: %d | of those floor, LEFT: %d | CUT OUT: %d | farthest cut %.2f mm | floor triangles cut: %d"
      % (A.dist * 1000, near.sum(), (near & floor).sum(), take.sum(), d[take].max() * 1000 if take.any() else 0, (take & floor).sum()))
Tk = T[~take]; UVk = UV[~take]
used = np.unique(Tk); remap = -np.ones(len(V), np.int64); remap[used] = np.arange(len(used)); Vb = V[used]; Tb = remap[Tk]

# ---- 2. the hand-cleaned object, untouched
h = np.load(os.path.join(A.obj, "mesh_0.npz")); Vh = h["v"].astype(np.float64); Th = h["li"].reshape(-1, 3); UVh = h["uv"].reshape(-1, 3, 2).astype(np.float64)
print("object: %d triangles, %d points (put in as written; no move, no turn, no scale)" % (len(Th), len(Vh)))

# ---- 3. one picture: the object's picture set into an empty place of the room's picture
R = Image.open(A.room_pic); O = Image.open(A.obj_pic); W = R.size[0]; w = O.size[0]
if R.size[0] != R.size[1] or O.size[0] != O.size[1] or W % 4 or w % 4: print("REFUSED: pictures must be square, sides divisible by 4"); sys.exit(2)
S = W // 4; im = Image.new("L", (S, S), 0); dr = ImageDraw.Draw(im)
for p in np.c_[UVk[:, :, 0].ravel() * S, (1 - UVk[:, :, 1]).ravel() * S].reshape(-1, 6): dr.polygon(p.tolist(), fill=255, outline=255)
m = np.asarray(im) > 0; mg = binary_dilation(m, iterations=8)
I = np.pad(np.cumsum(np.cumsum(mg.astype(np.int64), 0), 1), ((1, 0), (1, 0)))
k = 2 * (w // 4); place = None                      # an empty square twice the object picture's side
for y in range(0, S - k + 1, 64):
    for x in range(0, S - k + 1, 64):
        if I[y + k, x + k] - I[y, x + k] - I[y + k, x] + I[y, x] == 0: place = (x, y); break
    if place: break
if not place: print("REFUSED: no empty place in the room's picture for the object's picture"); sys.exit(2)
x0 = place[0] * 4 + w // 2; y0 = place[1] * 4 + w // 2
a0 = np.asarray(R).copy(); R2 = R.copy(); R2.paste(O, (x0, y0)); a2 = np.asarray(R2); chg = (a2 != a0).any(2); ys, xs = np.where(chg)
inside = bool(chg.sum() == 0 or (xs.min() >= x0 and xs.max() < x0 + w and ys.min() >= y0 and ys.max() < y0 + w))
print("room picture %d px, %.1f %% filled by the kept room | object picture %d px set at pixels (%d, %d) to (%d, %d) | pixels changed %d, all inside that place: %s"
      % (W, m.mean() * 100, w, x0, y0, x0 + w, y0 + w, chg.sum(), inside))
if not inside: print("REFUSED: a pixel outside the place changed"); sys.exit(2)
UVh2 = UVh.copy(); UVh2[:, :, 0] = (x0 + UVh[:, :, 0] * w) / W; UVh2[:, :, 1] = 1 - (y0 + (1 - UVh[:, :, 1]) * w) / W

# ---- 4. write: the layout of RealityScan's own OBJ (one group, one material named <name>_u1_v1, faces as v/vt)
Vall = np.r_[Vb, Vh]; Tall = np.r_[Tb, Th + len(Vb)]; UVall = np.r_[UVk, UVh2]
q = np.round(UVall.reshape(-1, 2), 8); uu, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1, 3)
if UVall.min() < 0 or UVall.max() > 1: print("REFUSED: a UV lies outside 0 to 1"); sys.exit(2)
with open(OUTS[0], "w", newline="\n") as fh:
    fh.write("#\n# Wavefront OBJ file\n# %s\n# %d vertices, %d faces\n#\nmtllib %s.mtl\n\n" % (A.note or "object_back_join_v1.py", len(Vall), len(Tall), NAME))
    fh.write("".join("v %.6f %.6f %.6f\n" % tuple(x) for x in Vall)); fh.write("".join("vt %.8f %.8f\n" % tuple(x) for x in uu))
    fh.write("g default\nusemtl %s\n" % MAT); Rw = np.c_[Tall[:, 0] + 1, inv[:, 0] + 1, Tall[:, 1] + 1, inv[:, 1] + 1, Tall[:, 2] + 1, inv[:, 2] + 1]
    fh.write("".join("f %d/%d %d/%d %d/%d\n" % tuple(r) for r in Rw))
open(OUTS[1], "w", newline="").write("#\r\n# Wavefront material file\r\n# %s, written in the layout of RealityScan's own\r\n#\r\n\r\nnewmtl %s\r\nKa 1 1 1\r\nKd 1 1 1\r\nd 1\r\nNs 0\r\nillum 1\r\nmap_Kd %s_diffuse.png\r\n" % (A.note.split(":")[0] if A.note else "object_back_join_v1.py", MAT, MAT))
R2.save(OUTS[2], compress_level=6); shutil.copyfile(A.info, OUTS[3])
print("JOINED: room kept %d + object %d = %d triangles; %d points; one material %s; one picture" % (len(Tb), len(Th), len(Tall), len(Vall), MAT))
for p in OUTS: print("written", p, os.path.getsize(p), "bytes")
print("DONE")
