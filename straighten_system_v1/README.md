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
