# Timecode, photos and LiDAR: what is joined, what is not (v1)

**Your questions, December 30, 11:51 AM.** Can the Custom noise setting be made for a room, and does it sync the photos? Why are photos and LiDAR hard to join? Can a time stamp join them?

## Short answers
1. **Custom noise setting:** it describes a scanner, not a room. It changes how far RealityScan trusts the points. It moves nothing, so it cannot sync the photos.
2. **Time stamp:** already used. Every photo's file name is its time. That time picks the photo's place on the L2 path.
3. **What is still missing is direction and the lens's true place.** We tell RealityScan where each photo was taken, using the LiDAR's place, not the lens's. We never tell it which way the photo looked.

## The timecode record
| Date | What | Where |
|---|---|---|
| Aug 26 | Your idea: treat it as timecode; jam-sync the two. The gap then was about 175 ms | Master 20.8, 8K |
| Dec 3 | The L2 has no sync wire. It is already on the Jetson's clock | Layer XX-8 |
| Dec 8 | The camera's stamps were found to be a photo count, not a time | Layer of 12-08 |
| Dec 10 | Camera program v2.0: each photo carries the camera driver's real time | Layer of 12-10 |
| Dec 12 | CHRISTMAS ROOM: photos 11.0 ms early against the L2's motion sensor | XXXIV-7 |
| Dec 12 | A new L2 clock driver tried twice on the bench: does not work, not used | XXXV |

**What 11 ms costs on XMAS's walk:** 0.7 cm at 3 m at the middle turning speed, 2.2 cm at the fastest 5 %. It cannot explain a wall 12 cm off. **The 11 ms was measured on CHRISTMAS ROOM, not on XMAS.** A try on XMAS today, from camera places alone, gave no steady answer.

**A published check:** at 40 ms, one study of a camera and a LiDAR saw errors of about 3 cm and 0.8 degrees (arXiv 2006.16081).

## Why the two are hard to join in RealityScan
1. **No place for time.** The trajectory page lists no time field (Documented). We match by time before it goes in; inside, rows go by photo name.
2. **Nothing in common to match.** The L2 has no colour. On December 25, with the photos' positions taken away, the photos and scans did not join at all (Measured).
3. **The place given is the LiDAR's, about 17 cm from the lens.** Correcting it through the trajectory file failed: the scans are made from the same positions, and no photo was placed (GF-17).
4. **RealityScan treats a position as a hint.** Ours has 15 cm of slack, and the photos then settle among themselves.
5. **The LiDAR map is itself centimetres thick.**

## The Custom noise setting
- Written in `noiseprofiles.xml`, in RealityScan's program folder (Documented). It sets how precision falls with distance and with weak returns.
- Epic publishes no guide to the numbers. Staff say to take them from the scanner's maker.
- We could write one "L2 indoors" profile from our own measurements. First we need to see the file on Shadow. (Not tried.)

## What could join them better, in order
1. **The small test already planned:** the LiDAR shaping the surface, against placing only.
2. **Give each photo its place AND its direction, at the lens.** RealityScan accepts both (Documented). The road for it is a small file beside each photo, which leaves the scans alone. Written down as untested on December 25.
   - First, from files we already hold: measure the offset and the angle between lens and LiDAR. August's figures were passed by eye only.
   - As a hint, not locked. The LiDAR's path wanders by about 1 degree (measured on an earlier take, December 3), which is 5 cm at 3 m.
3. **Hand-placed points** on corners seen by both.

## Rulings this touches
- Fix time at the source, not after the take (December 9).
- Photos first; the LiDAR must not dictate them (December 13).
