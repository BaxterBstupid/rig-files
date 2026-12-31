**Replaced by CORNER_ONE_GOAL_REALITYSCAN_TOOLS_v1_2026-12-31.md, by the operator's plan of December 31, 5:32 PM.**

# The course after build C: RealityScan's tools, in order (v2, December 30, 2026, 8:35 PM)

**For the working chat, from the tally chat. This is a plan, not a GO. It replaces v1: build C has ended and its placing is split. Each step below waits for the operator's word.**

## The goal and the rules
- **The goal is PHOTO REAL.** Blender is a step in that direction.
- One change per test, judged on the same box and the same three cameras, plus ...763926691517 (1.47 m from the red stocking).
- **Yardstick: the red stocking.** Is the name sharper? Is the pink ghost on the mantel post gone?
- Second look, every time: dark bag, striped chair, grey stockings.
- Photos lead. The LiDAR stays in the project and out of the surface for these tests.
- Every test saves under a new name. Before each run: free space on C:, and the FAIL list.

## Step 0. Choose the base
- **C holds two groups of photos that point about 17 degrees apart,** inside one piece (the working chat's measure). Its surface was shaped by both, and the mantel shelf is drawn twice.
- **So C cannot be a fair test of anything after it.** The advice is B. The operator's eye picks.
- **Run turn_check_v1.py on B's placing first** (the whole-walk placing of December 29). It has not been tested for where its cameras point. It compares every photo with the LiDAR's own path, not with another placing. Reads only.
- Then run it on the corner's own placing, to see which group is the wrong one.
- What to compare with: the 12-24 whole-walk placing holds a median of 1.5 degrees, 90 % under 3.5, largest 9.1.
- Quality Analysis on the base, with its Advanced part: **misalignment detection** marks cameras RealityScan itself judges misplaced. Never run here. Window only: the operator's hand. Save nothing.

**The lesson for the FAIL list, if the operator rules it:** placing only separate stretches of a walk. "One piece" did not mean the photos agreed. Likely reason (inference): with the walk between them left out, the groups shared too little picture detail and were held together by position alone, and position does not say which way a photo points. **Place the whole walk; choose near photos only for the surface and paint.**

## Step 1. Paint only: Mosaicing
- **One change:** txtStyle from VisibilityBased to MosaicingBased. Same surface, same unwrap, same photos.
- **Why first:** the photo from 1.47 m reads the name crisply and B's paint is softer. The present style blends many photos. Mosaicing takes one photo per area (Documented, marked experimental, slower).
- **Expect:** sharper paint, perhaps visible seams or brightness jumps. No change in any shape.
- **Time:** the present paint takes about 3 minutes; this will be longer, not known how much.
- **If the ghost stays,** the photos disagree in that spot, or the shape there is wrong. Go to step 2.

## Step 2. Placing: hand-placed points
- **On the whole-walk placing, not on the corner's own.**
- **One change:** 4 to 6 control points between photos, on crisp corners spread through the box and at different depths, then Align again. Never tried on XMAS.
- **Where:** a corner of the red stocking's white band, the two ends of the mantel shelf, a corner of the record player, a corner of the fire screen. Not the mirror, the chair's stripes or the curtains.
- **How:** each point marked in several photos from every pass that sees it, near and far.
- **Why:** only if the turn check, Quality Analysis or the ghost shows B's photos disagreeing near the corner.
- **Keep out of GF-17:** touch neither the LiDAR path nor the scans.
- **Marks:** as many photos held as before; no stretch over 6 degrees in the turn check; the points agree between photos; the walls no further from the LiDAR than now.
- **Time:** the whole walk takes longer to place than the corner's 14 minutes; surface and paint about 8 to 15, plus the clicking.
- **If step 1 clears the ghost and the turn check is clean, skip this.**

## Step 3. Shape: brightened copies (image layers)
- **One change:** lifted copies of the same photos shape the surface; the originals do the paint. Lift only, **no denoising**.
- **Measured today** on 85 of our photos, 160 pairs, with our own matcher, not RealityScan's. Matches found per pair:

| Object | As taken | Lifted | Lifted and denoised |
|---|---|---|---|
| Grey stocking | 3.9 | **7.4** | 5.9 |
| Garland | 2.6 | 3.6 | 2.9 |
| Chair back | 0.9 | 1.4 | 1.1 |
| Dark bag | 0.0 | 0.6 | 0.5 |
| Red stocking | 3.1 | 3.2 | 2.9 |

- **Expect:** better grey stockings and garland. Little for the bag: it goes from nothing to almost nothing.
- **Keep the placing fixed** so only the surface changes. Our record lists `-setImagesLayer <file> <type>` for this; Epic's layer page does not say it works on a project already placed. **Prove it on a copy first.**
- Layer names (Documented): photo.jpg is the geometry layer, photo.jpg.texture.jpg is the paint. Lifted copies go in a NEW folder on D:. The originals are never touched. Set the paint to use the texture layer.

## Step 4. Only if they still spoil the picture: masks on glass
- **One change:** mask the mirror glass and the bright window, for surface and paint only.
- **The trap is GF-24:** a mask that covers a part we want removes it. The chair's back stands in front of the window, and the things on the mantel stand in front of the mirror. No mask goes on without being checked over the photos first.
- Holes will remain. They are Blender's.

## Then Blender
- Chair legs, the pale rim, the bag's shape, the curtain and mirror holes. RealityScan paints it again, in the paint style that won step 1. Then the operator's eye: photo real or not.

## Not now
| Tool | Why |
|---|---|
| Another lens model | Three lens set-ups have already failed as whole rooms. Only if steps 1 and 2 point to the lens |
| AI masking | Made for objects on a plain background |
| Upgrading to 2.2 | Fixes, no new quality tool. Changing versions now would break the comparison |
| Thinning photos, dropping blurry ones | Against the rulings (GF-11, GF-20) |
| 16-bit photos | Ours are 8-bit; nothing to gain |

## Stop rule
- If a step shows the operator no gain, drop it, log it, and go on. Do not tune it.
- **After step 3 at the latest, the corner goes to Blender.**

**How sure:** what the tools do is Documented. What they will do for this corner is a forecast. The figures from C and B are from the ledger.
