# Pending for Master 20.13.85 — the shape limit is the cloud; what the cloud's error really is (2026-11-28)

Session of 2026-11-28, stopped part-way at the operator's request ("I have to step away, can you save what you have done"). Nothing was run on Shadow. Nothing on Shadow was changed except one small zip written to `C:\rig\rs\` (section 9). Everything below was measured in the sandbox on the original cloud `rsbundle_130955_v3\cloud_color.ply` (5,274,770 points), read from Shadow.

## 1. Corrections to Master 20.13.84 (stated plainly)

1. **"The shape came from only 245 LiDAR positions; that is the cause of the ceiling tear" is wrong.** The 900-position model of 27 Nov midday (`_retime_mount`) and the 245-position model of the evening (`_pl`), rendered with colour off from the same viewpoints, have nearly the same shape: same ragged arch, same lumpy furniture, same rough ceiling patch. Picture: `shape_900_vs_245_2026-11-28.jpg`. The plan "shape from all 900 LiDAR positions" (XV-I item 1) is withdrawn; it would have cost three runs and changed almost nothing.
2. **XV-D says `S4_mesh_pl_photostex` took its geometry "from the LiDAR views only". Wrong.** The mesh log shows only `-enableTexturingAndColoring false` on the LSP views. Photos and LiDAR views both fed the shape (`--mesh-from both`); only colour was restricted to photos. The same holds for `_retime_mount`. Because the shape barely changed while photo registration changed a great deal, the shape is evidently LiDAR-driven anyway.
3. **Master 82 (XIII-A) reads the cloud's thickness as "translation drift between passes of the offline solve" and says "sensor noise would be σ ≤ 8 mm". Both need correcting** (sections 3 and 5).

## 2. Where the model is rough

- **Flat and clean** wherever October's `cloud_snap` moved points onto a plane (74.4 % of points).
- **Rough at the centimetre scale** everywhere else: furniture, arch edge, mantel, patches of ceiling and wall the snap missed.
- **The "ceiling tear" is a snap edge.** Points within 5 cm of a plane were moved onto it; points just beyond stayed where they were. A surface that leaves the plane gradually gets a cliff where it crosses 5 cm.

So the shape limit is the LiDAR cloud, not RealityScan and not the number of views.

## 3. The cloud's error has two parts

**Part A — per-point noise of the L2, about 2 cm.**

| measure | value |
|---|---|
| spread of points across a surface, per 10 cm patch (half the 16–84 % width) | 16–26 mm on the main planes |
| core σ with the rig standing still (first 8 % of points) / moving / standing still at the end | floor 15.1 / 18.8 / 15.1 mm; ceiling 14.5 / 19.1 / 14.8; walls 20–27 in all three |
| scatter inside one burst of 500 consecutive points (about 15 ms) | 21 mm |
| two random halves of the points, surface per 10 cm patch | agree to **1.7–2.6 mm** median (p90 5–8 mm) |

It is the same size standing still as moving, so it is not SLAM drift. It averages out. (The Unitree L2 is specified at ±2 cm.)

**Part B — double layers of 2–10 cm that depend on where the rig was looking from.**

Seen from the rig's start/end position, compared with the same surface measured while walking near it: far floor about 5–7 cm high, far ceiling about 4–5 cm low (the room reads 8–10 cm shorter at 3 m), the near side wall 6–9 cm close. First half of the walk against second half, per 10 cm patch: 4–11 mm median, p90 12–35 mm.

## 4. What does NOT explain the layers (tested, negative)

| hypothesis | test | result |
|---|---|---|
| Pose drift over time (Master 82's reading) | a time-smooth rigid correction of the cloud (6 numbers every 0.06–0.3 s), planes as landmarks, three planes held out | held-out planes did not tighten (19→20, 33→32, 34→36 mm); repeated with duplicate planes merged and a wide capture band: floor improved only partly, held-out planes still not |
| L2 angle bias or angle scale about its axis | standing-still data, exact geometry, scan of the parameter | 28.8 → 24–25 mm at best |
| L2 range bias or range scale | same | no gain |
| Error tied to position in the L2's field of view | residual by off-axis angle and by direction around the axis, after section 5's law | flat: 0 ± 3 mm and ± 7 mm |

## 5. What does explain most of it — the glancing-angle law

**Per-point timing first.** The `.ply` keeps the points in time order but carries no time. Spreading them evenly over the 209 s is wrong by up to 16 s. Recovered instead: the L2 on this rig sees only the half-space in front of it (ADR-004 F5), so for each stretch of 20,000 points I found the time at which the bundle's pose track has the sensor facing them, and fitted one never-backwards timeline through all stretches. With it **99.88 % of all points lie in front of the sensor** (0.57–0.68 with even spreading). Sensor position, range and angle are then known for every point. [APPROXIMATE: built from the bundle's 900 poses; ambiguous by a fraction of a second where the rig neither turns nor moves.]

**The law.** Reference for each 10 cm patch of each plane = its close, square-on looks (range < 2 m, under 45° from square-on). Displacement of all other looks, towards the sensor, median mm:

| range \ angle from square-on | 0–20° | 20–35° | 35–50° | 50–60° | 60–70° | 70–80° |
|---|---|---|---|---|---|---|
| 1.0–1.5 m | −5 | −2 | +10 | +24 | +41 | . |
| 1.5–2.0 m | −6 | −2 | +6 | +23 | +36 | . |
| 2.0–2.5 m | −15 | −9 | +9 | +27 | +45 | +56 |
| 2.5–3.0 m | −23 | −12 | +4 | +48 | +47 | +84 |
| 3.0–4.0 m | −23 | −2 | +4 | +5 | +68 | +70 |

**A surface hit at a glancing angle reads 2.5–8 cm too close to the sensor.** It depends mainly on the angle, weakly on range. 27 % of the cloud's points were measured at more than 60° from square-on. Cause not established (beam footprint at glancing incidence is the likely kind of cause). [MEASURED on one capture, one room; 2.39 M on-plane points.]

**Effect of correcting by this law** (each point moved along its local surface normal by the table value):

| | before | after |
|---|---|---|
| on-plane points, spread about the reference | 30.6 mm | 23.3 mm (about the noise of part A) |
| floor, far end of room, spread | 33.3 mm | **15.5 mm** |
| ceiling, far end, spread; height over the walk | 27.9 mm; −39 … −103 | **13.2 mm; −102 … −114** |
| median by angle band 50–60° / 60–70° | +26.7 / +51.0 mm | −0.4 / +0.5 mm |

## 6. What the law leaves — open

From the start/end viewpoint only, surfaces near the rig still disagree with the walking-phase looks: floor at room centre 3–4 cm (−37 against about 0), floor near the arch about 2.5 cm, side wall 7 by 7–9 cm, side wall 4 by 3–5 cm in the first and last 15 s. Ceiling and the far surfaces agree. A time-dependent pose correction applied after the law tightened the floor (37.6 → 19.3 mm at room centre) but worsened other patches and again did not help held-out planes. Not adopted. Cause open.

## 7. Smoothing prototype (part A)

Local-surface smoothing (points in 2 cm cells; a plane fitted to the neighbours, weighted along the surface, scale 35 mm, wider where points are thin; a second pass for flat sheets that never averages across a crease).

- Synthetic flat sheet with 20 mm noise: 1.1 mm after one pass, 0.3 mm after the flattening pass.
- Real ceiling patch (single layer): 13.0 → 2.1 → 0.7 mm.
- Real floor patch at room centre, picture wall, window wall: stay 11–43 mm thick. Smoothing cannot merge the layers of part B, and curtains and frames are real relief.

So smoothing works on noise and must come after the layers are dealt with.

## 8. In progress when the session stopped (not evaluated — no result to report)

"Look consensus": split the points of each 15 cm surface patch into separate looks (5 s of the walk each), take each look's offset across the surface, and move every look onto the weighted median of all looks. It needs no model of the cause. The code ran once and failed on a bookkeeping error; the fixed run was stopped before it finished.

## 9. Files

- `cloud_prototypes_2026-11-28.zip` (md5 ddafbcc32e503b4195809ed495eaf6b7): all prototype scripts of today, the measured law (`bias_table.npy`) and the recovered timeline (`timewarp2.npz`). Chat download; also written to `C:\rig\rs\` so a later session can read it back. **Prototypes, not tools: nothing in it belongs in `C:\rig\rs\tools`.**
- `shape_900_vs_245_2026-11-28.jpg`: chat download.
- Asked for and refused by the session (not by the operator): read access to `C:\rig\out\r130955` (re-solved scans and pose track). Worked from the bundle's 900 poses instead.

## 10. Plan from here

1. Finish and score the look consensus on top of the law (floor/ceiling/wall tables over the walk; half-against-half per patch).
2. Smooth; render the before/after as depth views from rig positions.
3. Make the cleaned cloud here and write it to Shadow; then two existing stages, one command per turn: `lidar --from S1_align_pl.rsproj --cloud <cleaned cloud>` on a new tag, then `mesh --texture-from photos`. The eye judges.
4. Only if the eye passes: build it into `cloud_snap.py` (same name, v2) with a selftest and the suite; and re-run `rs_photolidar` against the new surface.
5. Carry upstream: the glancing-angle error is a property of the sensor on this rig. It belongs in capture planning (look at surfaces square-on, from close) and, if it holds on a second capture, in the solve.

Status of the scale question: every step above is automatic and uses only the cloud and the bundle's poses. Proven on one room only.
