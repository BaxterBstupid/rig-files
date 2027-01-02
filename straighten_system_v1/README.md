# Straighten system v1 (tally chat, January 2, 2027)

His order: "create a system that straightens all the objects in a room... straighten all the angles and remove all the blobs."
Nothing is named or picked by hand. Runs in Claude's session on exported files only. NOT a working system yet. Needs photo_camera_check_v1 and its inputs.

| Step | File | State on the XMAS corner |
|---|---|---|
| 1-2 Straight edges | s1_lines.py, s2b.py | WORKS. 216 edges from 89 photos. Control: found the mantel edge he passed, 1 mm and 0.43 degrees off over the left 55 cm; the right 60 cm 3 mm and 2.55 degrees off |
| 3 Blobs | s3_blobs.py, t3.py | PARTLY. Agreement between photos from different sides: failed blob 0.17, shelf front 0.66; but rug 0.26 and mantel objects 0.24, so noise in dark photos looks like a blob |
| 4 Move the surface | s4_move.py | PARTLY. Floor came out flat (tilt 2.76 degrees found, walls squared to it); objects stay lumpy, garland grew spikes |
| 5 Flat pieces | s6_flats.py | FAILS. 173 proposed, 14 accepted, most of them curtain or window |

First version of step 2 missed the mantel: all cameras were near shelf height, so a line alone does not give depth. Fixed by using the edge's ends (corners).

## Step 5, two more tries (January 2, afternoon). Both FAIL, measured; his eye was not asked
| Try | The one change | Result |
|---|---|---|
| s7_closed.py | A piece only where 3D edges close on all four sides | 1 shape found, 0 accepted. The edges' depths are not exact enough to meet at corners |
| s8_rects.py | Start from closed outlines in one photo, as rectangles; other photos vote on the distance | 39 outlines in 23 photos, 0 accepted. The photos are dark and grainy, so most outlines have gaps and never close |

Finding: the weak part is seeing where one object ends and the next begins, not the measuring. By hand (mantel, truck card) the measuring worked.

## Object outlines (January 2, 12:30 PM), by his "Yes." to MobileSAM
m1_sam.py. MobileSAM weights from ChaoningZhang/MobileSAM (Apache-2.0), not kept in this repo. Test on 4 photos, no object named: 85, 52, 49 and 78 objects outlined, about a minute a photo. Truck card (known answer): overlap 0.82 at 110.2 s, 0.64 at 182.5, 0.36 at 71.8, missed at 185.1. Outlines only; nothing built from them yet.

## Object finder, 89 photos (January 2, 2:00 PM), by his GO
Full report with the differences from the OUTSIDE protocol: OBJECT_FINDER_REPORT_2027-01-02.md in the repo's root. Short: 104 green numbers, of which 37 are whole objects by Claude's eye; clock found, truck card found under two numbers, blue vase missed. Nothing built.
