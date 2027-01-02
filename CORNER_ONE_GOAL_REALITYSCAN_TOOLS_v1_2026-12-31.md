# ONE GOAL: a better image of the XMAS corner, with RealityScan's own tools (v1, December 31, 2026, 5:32 PM)

**His plan, 5:32 PM, in his words:** "our goals here until we go to Blender are to use the RS tools to get a better image. Corner is a good example of a complex Sample that we can experiment on. The plan forward: let B finish, then begin to utilize all the tools that RS has."

**BEST SO FAR: B with the MOSAICING paint** (`corner_pair_Bm.rsproj`, his word 6:10 PM, December 31: "The mosaicing looks best." A pick, not a PASS.) **NEXT, his order of 6:37 PM, January 1:** "First we look at the chair with the hand work, then we continue with the tools." So: the hand-cleaned chair shown in the corner (a look, not a PASS or FAIL), then row 10a finished, then the rest of the board. Nothing starts without his GO.

**HIS RULE, 6:15 PM, December 31:** "We have to stay committed to using all of RS tools. No excuses." Every row below gets its trial. None is held in reserve, and none is skipped because an earlier one worked.

**This is the only list to work from.** It replaces the schedule of December 31, the tools course v2, and "only if" for the tools in step list v9: every tool below gets its trial. The OUTSIDE protocol (below) waits until the board is done.

## How each trial goes
1. One tool, one change, one run card, his GO.
2. The same corner, the same box, the same four cameras.
3. He sees it beside the best image so far.
4. **Better: it becomes the new best, and the next tool starts from it. Not better: it is dropped and logged.** No tuning, no second try without his word.

**The yardstick:** the red stocking's name and the ghost beside it; then the chair, the bag, the grey stockings.

## The board
| # | Tool | What changes | Result | His word |
|---|---|---|---|---|
| 0a | Turn check on B | Nothing; reads only | **Done.** Half within 1.2 degrees; no stretch over 6. 7 of the 736 near photos are 18 to 20 degrees off, one burst at 60.3 to 60.6 s | |
| 0b | Misalignment detection on B | Nothing; reads only | **Not read.** Whether it marks the seven photos is not known. Goes with row 5's card | |
| 1 | Mosaicing paint | Paint | **Done, 10.3 min.** Same surface, same unwrap, one 8192 picture. Finer strokes on the red stocking, rug pattern comes through, speckled patch on the bag gone. Adds grain; the red on the post is smaller but sharper. Chair's shape unchanged | "The mosaicing looks best." **NEW BEST** |
| 2 | Photo-consistency paint | Paint | **Done, 6.0 min.** Same marks. The stocking's name not readable, red smear down the post, white patches on the rug | "For now we can drop photo consistency until an opportunity arises." (6:37 PM, January 1). **SET ASIDE, not failed.** Chances: an object painted alone, or after the rematch |
| 3 | Brightened copies | Surface | **OPEN, half done (night of December 31). Waits behind 10a and 10b by his word of January 1.** First try was not a test (old depth maps reused, painted from the copies). Second try: **the surface is built and is new** (588,218 triangles, 29.4 m2; B 572,568, 36.2 m2; median 3.8 mm from B) and saved as `corner_bright2_surface.rsproj`; the paint failed at once ("Invalid or corrupted input data", cause not known), so he has not seen it. **Tally chat's proposal:** on a copy, set the shape layer of the 736 photos back to the originals, then paint with the Mosaicing file that worked on B. Plan as set: surface built from brightened copies, painted from the original photos with Mosaicing; same placing, box and 736 photos. Look first at the chair's dark frame | |
| 3b | Quality map (`-calculateQualityTexture`) | Nothing; on a copy | Runs at the end of row 3's build, same four cameras | |
| 4 | Our own masks on the window glass (no mirror, by his word) | Surface and paint | | |
| 5 | Rematch | Placing, then surface and paint | | |
| 6 | Hand-placed points | Placing, then surface and paint | | |
| 7 | A direction for each photo | Placing, then surface and paint | | |
| 8 | More sensitive detection | Placing, then surface and paint | | |
| 9 | Another lens model | Placing, then surface and paint | | |
| 10a | AI masking, used for SHAPE and PAINT, on the chair alone | Surface and paint | **OPEN, half done (January 1).** The chair stands free of wall and curtain. The AI kept all of the chair in 104 of 622 photos, part in 175, none in 343. Large-triangle selection took most spikes. He cleaned the edges by hand with the Lasso (`chair_by_hand_1.rsproj`, 57 cuts); one leg was cut through (204 triangles), the fourth leg was never built. **Left:** put that leg back, then two paints at 1.698 mm, masks on and masks off | No verdict yet |
| 10b | AI masks for the PLACING | Placing | **Not to be run with these masks:** they black out a middle value of 98.6 % of each photo, walls and mantel with it. The placing test uses the window glass masks (row 4), subject to his word | |
| 11 | 16-bit photos | Surface and paint | Our camera's photos are 8-bit, so what a 16-bit copy can add is not known. Not the 16-bit paint that crashed (GF-22) | as above |
| 12 | Weight in texturing (`inpImageColorsWeight`), BY DISTANCE: far photos turned down | Paint | Added by his "Yes", 8:09 PM, January 1. **Corrected 8:20 PM: not new.** Weights BY SHARPNESS ran on the whole room on December 26 (`tidy7_weights`, 458 sharp at 1.0, 226 at 0.5, 2,805 blurry at 0.15); his eye on it was never asked for again. By distance: not tried | |
| 13 | Clipping box with the Lasso | Cleaning, by hand | Added, same word | |
| 14 | Large triangles by exact size (`-selectLargeTrianglesAbs`, metres) | Cleaning | Added, same word. For the flaps the marginal filter left on B | |
| 15 | Low-texture settings (`mvsLowTextureNoiseFactor` RAISED for walls; `mvsLowTextureGroupingFactor` lowered for dark things), one at a time | Surface | Added, same word. **Corrected 8:20 PM:** the noise factor was tried LOWERED on December 28 with no change (GF-29). Raised, and the grouping factor, are not in the record | |

**The order from here, January 1:** 10a, 10b (his words: "We should step back and run the other two meshes from a clean non meshed Sample. Do that next." The two mask uses never run), then 3, 3b, 0b, 5, 6, 4, 7, 8, 9, 11. The masks are made first and he sees them over their photos before anything is placed or built (GF-24). Shape first, then placing, then the glass, then the rest.

**MASKING: EVERY TEST STANDS ALONE** (his rule, 2:22 PM, January 1: "These masking abilities have to be done independently of one another to see what the real image from the masking is."). Each starts from a clean December 29 Sample and carries only its own mask; masks are never stacked. Same chair box, same 736 photos, same recipe; each gets his own PASS or FAIL. **Cards:** 1, the AI-mask chair (spikes off, then two paints at 1.698 mm: masks on, masks off); 2, the control with no mask; 3, masks made from the cleaned chair; 4, window glass masks alone, then the placing test from the unplaced Sample.

**THE METHOD (the tally chat's proposal, January 1, 8:10 PM; he has not ruled).** RealityScan works in four stages, and a change in one undoes every stage after it. So the tools are run by stage, and a stage is settled before the next begins.

| Stage | Tools (rows) | Settled when |
|---|---|---|
| 1. Cameras | 0b misalignment, 5 rematch, 6 points, 7 directions, 8 detection, 9 lens, 4 glass masks for placing | The finder's offsets stop falling and no marked camera sees the corner |
| 2. Shape | 10a and the masking cards, 3 brightened copies, 15 low-texture, LiDAR for walls (open by his canon) | The Solid view has no new gain |
| 3. Cleaning | 14 exact-size triangles, 13 clipping box and Lasso, Close Holes, Smooth | He calls the outline clean |
| 4. Paint | 12 weights, masks on or off, 3b quality map, photo-consistency again, 11 16-bit | He picks the best |

Every test: (1) name the fault and the photo that shows it; (2) write the forecast; (3) change one thing; (4) run the fault finder on the same eight cameras, four he knows and four never used to tune anything; (5) his eye; (6) log it. **Once, before stage 1:** build B twice with nothing changed, so we know how much the finder moves by itself. A gain smaller than that is not a gain.

**Where:** the corner for all four stages; stage 1 acts on the whole walk anyway. Then one different spot with the same recipe and no changes. Then the whole room, once.

**A row is closed only by** a result he has seen (or, for a check, a result reported to him), with a ledger line. If a tool will not run, the reason goes in the row and he decides.

## The seven turned photos
They helped shape and paint B. They are placed wrong, not blurred, and no photo is dropped for its look (GF-11). RealityScan's rematch (5) is the tool that can put them right. Whether they cause the ghost is not known.

## Between the tools and Blender: BY HAND IN REALITYSCAN
**His words, 10:11 AM, January 1, 2027:** "The next step after the overall clean from the tools is me manually selecting areas and using the tools."

**When:** after the rows above are closed, before the OUTSIDE protocol. He selects; the work chat prepares and records.

1. The work chat makes a COPY of the best project under a new name for him to work in. The best itself is never saved over.
2. He selects an area (lasso, rectangle or box) and uses one tool on it: cut out, close holes, smooth or simplify.
3. RealityScan makes a new model for each smoothing or simplifying and keeps the old one (Documented). One area, one tool, one look.
4. Simplify loses the paint (Documented); any change of shape is painted again with the best paint before he judges it.
5. **One object by itself** (his words, 10:23 AM, January 1: "Thats a good plan."): he selects the object; on a copy everything else is removed, so it is its own model; it is cleaned and painted alone, from photos that see it well; Blender sets it back in its place and closes the cut edge. **First object: the red stocking.** Not tried yet on a cut from B; the chair (December 28) was built and painted alone in its own box.
6. Each area or object gets a ledger line: what, which tool, his word. What the tools cannot fix goes on the OUTSIDE protocol's list.

## After RealityScan: THE OUTSIDE PROTOCOL
**His words, 6:32 PM, December 31:** "Once Reality has done its job, then we begin the OUTSIDE protocol: improvising from other photos (not ignoring our existing data), straightening things that are not straight (the mantle) if we have to use other photos."

**When:** every row on the board is closed, or he says so. **From what:** the best image on the board, not the last one.

**What it is:** the fix loop that passed his eye on OUTSIDE (December 21 and 22: flat walls, windows with the glass set back, a straight roofline, window detail laid in from one good photo, missing roof filled in). Here it is done object by object. Blender or the fix loop's own tools may build the pieces.

| # | Object | Fix | His word |
|---|---|---|---|
| P1 | Mantel, post, wall | Straight pieces; holes closed; the red mark on the post gone | |
| P2 | Window | Flat pane, straight frame, glass set back | |
| P3 | Mirror | **Blank.** A flat, empty pane in its frame; no reflection is made | "Ignore the mirror, we will have to let mirrors be blank space. It's not practical to think that we can create a photo real reflection." (2:20 PM, January 1) |
| P4 | Chair | Frame and legs rebuilt | |
| P5 | Red stocking, grey stockings | Cleaned shape, painted from a sharp photo of each | |
| P6 | Rug and floor | Flat, painted from the best photos | |
| P7 | Wreath | Its own piece, from a good photo | |
| P8 | Dark bag | Simple shape, painted from the close photo | |
| P9 | Curtains, garland | Hardest, last | |

The order is the tally chat's proposal; he may change it.

**The platform: BLENDER.** His words, 6:35 PM, December 31: "Blender sounds like the next step after we exhaust all of Realitys options." The split of the jobs below is the tally chat's proposal:
| Job | Where |
|---|---|
| Measure from the photos and the LiDAR | Our own tools, in the work chat's session |
| Build, straighten, cut, look through a photo's own camera | **Blender** on Shadow, driven by the work chat (5.3.1 on December 28) |
| Paint | RealityScan from the near photos with the best paint. Where one sharp photo is laid in by hand, that piece comes in already painted and is not painted over |
| Window glass, film lights | Unreal |

OUTSIDE's fixes were built by our own tools in the session, with no Blender. The chair (December 28 and 29) was built in Blender.

**The rules**
1. **Our own data first:** the photos, the LiDAR and the best surface say where a thing is and how big. Improvise only what they do not show, and say which part was improvised.
2. **Measure from several photos; never guess a place** (GF-33). A photo used for paint is matched to the model first.
3. **No square patches** (GF-32): a fill follows the real edges.
4. **Not before RealityScan's tools are done** (GF-16: four builds on XMAS failed on December 24).
5. One object at a time, before and after beside the photo. He gives PASS or FAIL. What cannot be fixed goes on the Unreal List.
