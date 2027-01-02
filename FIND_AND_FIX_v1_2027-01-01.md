# FIND AND FIX: how a distortion is found and fixed (v1, January 1, 2027)

**His words:** "You HAVE THE PHOTO." "This is what I want you to learn: how to find and fix distortions and make the rooms photo real."

## The loop
1. **Find.** Compare the render with the photo from the same camera (`fault_finder_v1.py`). Flat things are also held against OUTSIDE, which he passed: middle bump 0.8 mm after its fixes, 9.8 mm before, on the same spots.
2. **Name it** by the table below. Check the GOLDEN FAIL ledger before choosing a fix.
3. **Fix one thing** with one tool, on a copy, on his GO.
4. **Find again,** same cameras. Fewer marks there, and no new ones elsewhere.
5. **His eye.** PASS or FAIL is his alone. His word goes in the table. A mark he calls false, or a fault he sees that was not marked, is written down and the finder is corrected.

## The table
| What is wrong | Fix | How sure |
|---|---|---|
| Soft paint | Mosaicing | His pick, one corner |
| Object fused to the wall behind it | AI masks for the shape, its own tight box | Seen once, the chair |
| Big spikes round an object | Large-triangle selection | Took most; also 26 triangles of the chair's own size |
| Small teeth on an outline | Lasso by hand | His hand, the chair; one leg was cut through |
| Wall, window or roofline not straight | Straight pieces built to measure | Passed on OUTSIDE |
| Thin legs missing | Modelled in Blender | One view passed |
| Dark things without detail | Brightened copies | Built, not seen |
| Ghosts, doubles | Rematch; control points | Not tried |
| Mirror | Blank, by his word | Ruled |
| Curtains, garland, other soft things | Not known | Not tried |

## First readings (share of spots marked, B's surface, December 31's paints)
| Camera | Mosaicing | Photo-consistency |
|---|---|---|
| 1, chair side | 14.1 % | 16.6 % |
| 2 | 27.2 % | **16.9 %** |
| 3 | 11.6 % | **7.9 %** |
| Close on the stockings | 14.3 % | 45.9 % |
| All four together | 16.9 % | 25.5 % |

So the finder agrees with his pick over all, and mostly because of the close camera; on cameras 2 and 3 it puts photo-consistency first. Not explained yet.
Controls: a photo against itself 0 %; against another camera's photo 87 %.

## What the finder cannot do yet
- It has been run on four cameras of one corner. Its limits were set by hand, not learned.
- It cannot judge where the photo is blown out (it missed the flap on the white wall).
- Some marks on the rug's edge look false.
- It says where, not why. Naming the fault is still a person's or a chat's reading.
