# PIPELINE REPORT: OBJECT OUT, HAND CLEAN, OBJECT BACK

**Take:** XMAS 114923, the chair's corner. **Object:** the striped chair. **Date:** January 1, 2027.
**Written by:** the work chat, for the pipeline and the tally chat. **Place on Shadow:** `C:\rig\rs\for_repo_2027-01-01\`

---

## 1. His verdict and what it covers

His words, January 1, 2027, looking at the model in RealityScan's window:

> "If the goal was to place the chair back into its original location: Pass. I'm ignoring the obvious distortions and looking at the placement, this is a win and should be in the Pipeline when we need to take a complex object out of the space, use a hand tool to eliminate distortions then place it back into its original position."

- **The PASS is for placement.** The object went back to its original place.
- **The PASS is not for photo real.** He set the distortions aside in so many words. His standing rule holds: the PASS for an image is given only on photo real.
- **What becomes a pipeline method:** take a complex object out of the space, clean it with a hand tool, put it back in its original position.

How sure each statement in this report is, is said with these words and no stronger ones: **His word**, **Measured** (on this project, with figures), **Measured with a control**, **Seen** (once, on screen), **Documented** (RealityScan's own help), **Staff answer** (Epic's forum), **Not known**.

---

## 2. When to use this method

- A complex object in a room comes out distorted in the room's own surface: thin legs melt, a halo joins it to the wall.
- The object has enough near photos to be built alone.
- The room round it is worth keeping as it is.

It does **not** repair the object's shape by itself, and it does **not** fill the hole the old shape leaves. Those are separate steps (section 9).

---

## 3. The background in short

- **The room's best build so far:** build B with the Mosaicing paint. Project `D:\rig_all\corner_114923\corner_pair\corner_pair_Bm.rsproj`, model `Corner_Bm`. 572,568 triangles. One 8192 picture at 1.698 mm a texel. Built from the whole-take placing of December 29, the 736 near photos, the scans out of the surface, High detail. His word on it, December 31: "The mosaicing looks best." A pick, not a PASS.
- **The fault in B:** the chair's legs are melted and a halo joins the chair to the wall and curtain (his name for the halo: penumbra).
- **What had failed before, looked up first in the tally:**
  - GF-24: masks made from a model that lacked the legs hid the legs.
  - GF-26: the large-triangle filter on the halo, little change.
  - GF-31: a cut box larger than the object took the curtain and the pilaster.
  - GF-32: a rectangle patch for the wall and floor behind the chair. His words: "I can still see the patch in the drapes and the square where the patch was made."
- **What RealityScan cannot do (Staff answers, eight posts, November 2021 to October 2025):** it cannot join two models into one, cannot show two models at once, and cannot replace one part of a built surface. The join is made outside and the one joined model is imported back.
- **His canons that shape the method:** the LiDAR always goes into RealityScan and gives every photo its place. Photos lead the LiDAR. For single objects the scans stay out of the surface. Blender comes after RealityScan and before Unreal. Every masking test starts from a clean Sample.

---

## 4. The chain of events

There are seven links. Each names who did it, with what, on what, and what came out.

### Link 1. The starting point: the Sample and the room

| | |
|---|---|
| The Sample | `D:\rig_all\xmas_rslens\direct_114923_half_lidar_rslens_aligned.rsproj`: 6,948 inputs, photos placed with the LiDAR, RealityScan's own lens per photo, no model, no mask. Loaded, never written. |
| The room | `corner_pair_Bm.rsproj`, model `Corner_Bm` (section 3). Loaded, never written. |
| The near photos | `C:\rig\rs\for_repo_2026-12-30\corner_near736.imagelist`: the 736 photos near the corner. |

### Link 2. The object taken out: built alone from RealityScan's AI masks

**Who:** RealityScan, by two starts, on his GO each time. **Tool:** its own AI masks.

**Start A, the masks** (10:13 to 10:19 AM, 6.2 minutes, exit 0). Command file `corner_aimasks_make.rscmd`:
- A copy of the placed Sample is saved as `D:\rig_all\corner_114923\corner_masks\corner_aimasks_set.rsproj`.
- The 736 near photos are selected and `-generateAIMasks` is run. The tool has no settings.
- **Measured over all 736 masks:** the chair is in view in 622 photos. The mask kept all of the chair in 104, part of it in 175, none of it in 343. The mask keeps one small thing per photo and leaves walls, floor, mantel and curtain out.
- The masks were shown to him over their photos before anything was built (the gate from GF-24).

**Start B, the chair alone** (11:07 to 11:16 AM, 9.2 minutes, exit 0). Command file `chair_masks_build.rscmd`:
- Loads the masks project. Saves under a new name. Clears the cache with RealityScan's own command.
- Enables the 736 near photos for the surface and the paint, scans out of the surface.
- Sets a box round the chair in the same run (`chair_box_v2.rsbox`: 0.88 by 1.10 by 1.35 m; room x 3.42 to 4.30, y -0.50 to 0.60, z -0.20 to 1.15). The box must be set in the run that builds (GF-23).
- `-calculateHighModel`, then `-selectMarginalTriangles` and `-removeSelectedTriangles`. The model is named `Chair_Mf`.
- Unwrap, then the Mosaicing paint.
- **Measured:** 33,744 triangles. The surface holds the chair and almost nothing else: no wall, almost no floor. Its points lie a median 3.1 mm from B's chair. The paint came out as one 512 picture at 5.70 mm a texel, against B's 1.698 mm.
- **What lay where:** the chair free of wall and curtain; large flat triangles fanning out round it like spikes; a grey mass under the seat.
- His words: "The chair stands free of the wall, and that is progress. I have given no PASS."
- Result: `D:\rig_all\corner_114923\chair_masks\chair_masks.rsproj`.

### Link 3. The first clean, by RealityScan's own tool

**Who:** RealityScan, one start, on his GO (2:30 PM, 53 seconds, exit 0). Command file `chair_masks_clean.rscmd`:
- `-selectModel "Chair_Mf"`, `-selectLargeTrianglesRel 8`, `-removeSelectedTriangles`. The new model is named `Chair_Mc`. Saved as `chair_masks_clean.rsproj`.
- **Measured:** 286 triangles came off, about half the area. One piece remained. 33,458 triangles.
- **Finding:** the tool did not go by a triangle's own longest edge, though its help says it goes by edge length. It left 78 triangles with an edge over 67 mm and took 54 smaller ones. How it decides: **Not known.**

### Link 4. The hand edit, by him

**Who:** the operator, by his own hand, in RealityScan's window.

- The project `chair_masks_clean.rsproj` was opened in the window with `Chair_Mc` picked.
- **Seen on his screen picture:** the blue TOOLS tab of the 3D view, group Model & Texture, with **Lasso** lit.
- **Documented:** each removal by Filter Selection makes a new model and leaves the one before it.
- **Measured afterwards:** 57 new models, `Model 1` to `Model 57`, stand in Component 0 after `Chair_M`, `Chair_Mf`, `Chair_Mc`. The last, `Model 57`, is the result.
- His exact strokes are not on record.
- **The save:** his work stood only in the open window and in RealityScan's autosave. It was saved at his word, by the work chat's hand, with **Save As** under a new name: `D:\rig_all\corner_114923\chair_masks\chair_by_hand_1.rsproj`. This is the one exception to the habit that the work chat never saves in the window.

**The check of the hand edit** (one start, 53 seconds, no build, no paint). Command file `chair_by_hand_check.rscmd`:
- His file is loaded, a copy `chair_by_hand_1_check.rsproj` is saved, `Model 57` is picked in the copy and written out as `chair_hand_Model57_surface.fbx` with its picture.
- **Measured against `Chair_Mc`:**
  - 30,143 triangles, 15,539 points. 3,315 triangles came off by hand, about a quarter of the area.
  - Nothing was moved or added: every point sits exactly on a point of `Chair_Mc`.
  - Six pieces: the chair, a 12 cm stump on the floor, four crumbs.
  - Under the seat three columns remain. One runs floor to seat. One is cut through by the hand edit. One thin strand ends 15 cm above the floor, as it did before his cut. There is nothing at the fourth corner, before or after.
- **Mark held:** his file's fingerprint was the same after the check.

### Link 5. The object's old shape taken out of the room, by its footprint

**Who:** the work chat, in its own workspace, with a script. **Program:** Blender 5.3.1 used as a reader of RealityScan's exported files, then plain arithmetic. Nothing ran on Shadow and no project was opened.

- **Inputs:** `corner_Bm.fbx` with its Mosaicing picture `corner_Bm_u1_v1_diffuse_2.png`, both written by RealityScan on December 31.
- **The rule:** a triangle of the room is cut when its centre lies within **20 mm** of the chair as the AI masks built it (`Chair_Mf`), with that chair's spikes left aside (its triangles with an edge over 33 mm are not used).
- **The floor is never cut:** flat triangles below room height -0.05 m stay.
- **Why 20 mm:** 9 in 10 of that chair's points lay within 19 mm of B's chair.
- **Measured:** 31,938 triangles lie within 20 mm; 151 of them are floor and stay; **31,787 are cut** out of 572,568. The farthest cut triangle is 19.99 mm away. No floor triangle is cut.
- **Against GF-31:** the chair's box would have taken 70,058 triangles, 26,446 of them floor.
- **What stays by design:** about 4,800 triangles of B's old surface between 2 and 8 cm from the chair (the halo's outer part). They show as loose scraps round the chair's place.
- **Holes are left open.** Nothing is filled, closed, smoothed or patched (GF-32).

### Link 6. The join: one model, one material, one picture

**Who:** the same script, in the same pass.

- **The object is put in untouched.** The points of `Model 57` are written exactly as RealityScan wrote them, in the project's own coordinates. No move, no turn, no scale. Both models came from the same placing, so they already share one frame.
- **One picture.** B's picture is only 17 % filled. The chair's 512 picture is set into an empty place of it, at pixels 256 to 768 both ways. No other pixel of B's picture changes, and no pixel of the chair's picture changes. The chair's paint coordinates are moved to that place by whole pixels.
- **One material.** The file is written in the layout of RealityScan's own OBJ export: one group, one material named `<file>_u1_v1`, faces as point and paint coordinate pairs, no normals. The material file names the one picture.
- **The info file** beside the model is one RealityScan itself wrote when it exported a model of this project. It only places the model.
- **Measured:** 540,781 room triangles kept plus 30,143 of the chair make 570,924 triangles and 286,193 points.
- **The work chat's own check before sending:** the joined model drawn from a photo's own camera shows the chair standing in the corner where B's chair stood.
- **The tool:** `object_back_join_v1.py`. Run again on the same inputs it gives the same model and the same picture, byte for byte, as the ones RealityScan took in.

### Link 7. The object placed back: RealityScan's own Import Model

**Who:** RealityScan, one start, on his GO (8:17 PM, 46.5 seconds, exit 0). Command file `corner_look_t5.rscmd`:

```
-load "D:\rig_all\corner_114923\corner_pair\corner_pair_Bm.rsproj"
-selectComponent "Component 0"
-save "D:\rig_all\corner_114923\corner_look\t5\t5_import.rsproj"
-importModel "D:\rig_all\corner_114923\corner_look\t5\corner_look_v2.obj"
-renameSelectedModel Look_chair_back
-save "D:\rig_all\corner_114923\corner_look\t5\t5_import.rsproj"
-exportSelectedModel "D:\rig_all\corner_114923\corner_look\t5\t5_echo.fbx"
-quit
```

- The room's project is only loaded. The import goes into a **copy**, `t5_import.rsproj`. The new model is `Look_chair_back`.
- The last line writes the imported model out again. That file is the control of its place.
- **Marks, all held (Measured with a control):**
  - RealityScan's words: "Importing Model completed in 5.061 seconds."
  - The model written out again has the file's 570,924 triangles and 286,193 points.
  - Every point sits on the file's point to 0.0008 mm, which is the file's own rounding.
  - The picture written out again equals the one sent, pixel for pixel.
  - `corner_pair_Bm.rsproj` is unchanged. `chair_by_hand_1.rsproj` was not opened.
- **Seen by him** in RealityScan's window (`open_corner_look_t5.cmd`; blue VIEW tab, Model Render, Color/Texture). His verdict is in section 1.

---

## 5. How the import was made to work: five tests

The first import failed. Five short tests, one change each, found why. Each went into its own copy of the room's project.

| Test | What was imported | Result |
|---|---|---|
| First try | The joined model, two materials, two pictures, an info file changed by hand | Failed: "Importing Model failed ... Operation failed [0x11\0x11\0x11\0x5577]" |
| 1, the control | RealityScan's own OBJ of the room, written out and taken back in | Came in, in place, with its picture |
| 2 | The joined model, two materials, RealityScan's own info file | Failed, same words |
| 3 | The joined model, two materials, no info file | Failed, same words |
| 4 | The joined model, material lines taken out | Came in, in place, no paint |
| 5 | The joined model, one material, one picture | Came in, in place, with its paint |

**What this proves (Measured with controls):**
- RealityScan 2.1.1 takes a model made outside back in by a command line, in place and painted, when it carries **one material and one picture**.
- With two materials and two pictures it refuses.
- The info file does not decide it. With its own, with a changed one, or with none, the result was the same.

**Not known:** whether the refusal comes from two materials or from the unequal picture sizes (8192 and 512). The failure code is explained in no help page, release note or forum post found.

---

## 6. The method as a pipeline step

**Name:** OBJECT OUT, HAND CLEAN, OBJECT BACK.
**Where it sits:** after the room's surface and paint in RealityScan, inside the clean-and-fix stage. The join is the Blender-side step that his canon puts after RealityScan. The joined model then goes back into RealityScan.

| # | Action | Who | Gate before going on |
|---|---|---|---|
| 1 | Check the tally for FAILs on this object | work chat | GF-24, GF-26, GF-31, GF-32 read |
| 2 | Make RealityScan's AI masks on the near photos, in a copy of the clean placed Sample | RealityScan | He sees the masks over their photos and says GO |
| 3 | Build the object alone: box round it set in the same run, masks on, scans out, High | RealityScan | The surface holds the object and not the room |
| 4 | First clean with the large-triangle selection, on a copy | RealityScan | One piece; he sees the shape without paint |
| 5 | Hand clean in RealityScan's window with the Lasso | **the operator** | The project is saved under a new name with Save As |
| 6 | Check the hand edit: write the last model out from a copy, compare | work chat | His file's fingerprint unchanged; what came off is counted and shown |
| 7 | Cut the object's old shape out of the room by footprint, and join: `object_back_join_v1.py` | work chat | No floor triangle cut; no pixel changed outside the place; the tool's own refusals passed |
| 8 | Import the joined model into a copy of the room's project and write it out again | RealityScan | Exit 0; every point on its place; the picture came in whole |
| 9 | Open the copy in RealityScan's window | work chat | His eye |

**Standing rules inside the step**
- The Sample, the room's project and his hand-edited project are loaded, never written. Every result is saved under a new name.
- RealityScan must be closed before a start. The starter refuses otherwise.
- C: free space is read to him before every start.
- One material and one picture in any model that goes back into RealityScan.
- No box for the cut. No rectangle patch. Holes stay open until a step of their own.
- The object is never moved, turned or scaled. Its place comes from the shared placing.

**Times, measured on this chair**

| Part | Time |
|---|---|
| AI masks on 736 photos | 6.2 min |
| The object built alone | 9.2 min |
| First clean | 53 s |
| Hand edit | his own time |
| Check of the hand edit | 53 s |
| Cut and join, the join tool alone | 28 s |
| Reading the two exported files for the join tool | not timed |
| Import and control | 46.5 s |

---

## 7. What is proven and what is not

**His word**
- Placement of the object back in its original location: Pass.

**Measured with a control**
- A model joined outside goes back into RealityScan in place and with its paint (section 5).
- The hand edit removed triangles only and moved nothing.

**Measured**
- The footprint cut leaves the floor, and takes less than half of what a box would.

**Seen once, this object only**
- The whole chain has been run on one object, in one corner, of one take.

**Not known**
- Whether two materials or unequal picture sizes cause the refusal.
- How the large-triangle selection decides.
- Whether the import lands the same way in a copy of the clean Sample itself. It was imported into a copy of the room's project, which holds the same placing.
- Whether RealityScan can paint the joined model anew from the photos, and what it does with surface no photo sees.
- How the footprint's 20 mm holds on another object.

---

## 8. What the PASS does not cover: the distortions still there

What lies where in the joined model (no verdict):
- The chair's paint is the 512 picture, softer than the corner round it.
- The chair is in six pieces. One column under the seat is cut through. There is no fourth leg.
- Loose scraps of B's old surface stand round the chair's place.
- Holes are open where B's chair was cut out, beside the chair's back and under the seat.
- The wall and floor behind the chair were never photographed cleanly.

---

## 9. What comes next, by his orders of January 1

1. The chair's leg put back.
2. The cleaned chair painted twice with Mosaicing at 1.698 mm typed in: masks on for the paint, and masks off for the paint.
3. The real version of the put-back waits for those two.
4. His masking cards in order, each from a clean Sample: the control with no masks, masks from the cleaned chair, window glass masks.
5. The hole behind the object: a fill from the room's own torn edge is not yet tried. Close Holes closes only holes fully ringed by surface (Documented).

**For Unreal, read and not tried here:** Epic documents that a room with its furniture in one mesh "is not expected to work with Lumen". Published pipelines keep each object its own piece and join by position in Unreal. The joined model of this report is for looking and painting inside RealityScan. For Unreal the chair may travel as its own piece at the same place.

**For the masking cards, read and not tried here:** masks do not act on laser scan files (Staff answer).

---

## 10. Files and tools

All paths are on Shadow.

**Tools** (`C:\rig\rs\for_repo_2027-01-01\`)

| File | What it does |
|---|---|
| `object_back_join_v1.py` | The footprint cut and the join. Writes the model, its material file, its one picture and its info file. Reads only; refuses to overwrite. |
| `prep_model_v1.py`, `read_mesh.py` | Read RealityScan's exported FBX files for the join tool. They need Blender's Python. |
| `make_look_tests_v2.py` | Copies the four files to D: for the import. Copies only. |
| `clay_views_v1.py` | Draws a shape without paint from four places, for the shape sheets. |
| `mask_chair_count_v1.py` | Counts, photo by photo, whether a mask kept the object. |
| `C:\rig\rs\for_repo_2026-12-27\rs_direct_start_v19.py` | The starter for every RealityScan run. |

**Command files** (same folder): `corner_aimasks_make.rscmd`, `chair_masks_build.rscmd`, `chair_masks_clean.rscmd`, `chair_by_hand_check.rscmd`, `corner_look_t1.rscmd` to `corner_look_t5.rscmd`, and their start files.

**Projects and models** (`D:\rig_all\corner_114923\`)

| File | What it is |
|---|---|
| `corner_masks\corner_aimasks_set.rsproj` | The placed Sample's copy with the AI masks |
| `chair_masks\chair_masks.rsproj` | The chair alone (`Chair_M`, `Chair_Mf`). He ordered it kept as it is. |
| `chair_masks\chair_masks_clean.rsproj` | After the first clean (`Chair_Mc`) |
| `chair_masks\chair_by_hand_1.rsproj` | **His hand edit.** The last model is `Model 57`. Kept as it is. |
| `chair_masks\chair_hand_Model57_surface.fbx` | His last model written out, with its picture |
| `corner_look\t5\corner_look_v2.obj` and its three files | The joined model RealityScan took in |
| `corner_look\t5\t5_import.rsproj` | **The copy of the room with the chair back in** (`Look_chair_back`) |
| `corner_look\t5\t5_echo.fbx` | The control: the imported model written out again |
| `corner_look\t1` to `t4` | The four tests of section 5 |

**Sheets** (`C:\rig\rs\for_repo_2027-01-01\`): `XMAS_CORNER_AI_MASKS_SHEET_1`, `XMAS_CHAIR_FROM_AI_MASKS_SHEET_1` to `4`, `XMAS_AI_MASKS_CHAIR_TABLE`, `XMAS_CHAIR_SHAPE_NO_PAINT_SHEET_1` to `4`, `XMAS_CHAIR_BY_HAND_SHAPE_SHEET_1` to `4`.

**Research:** `RESEARCH Putting a model back into RealityScan 2027-01-01.md`, with its sources.

**The record:** the ledger `C:\rig\rs\LEDGER.jsonl`, lines 2,681 to 2,808, and the Pipeline tally, section 2c rows 41 to 48, GOLDEN PASS GP-22.
