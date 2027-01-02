# Photo camera check v1 (tally chat, January 1, 2027)

Runs in Claude's session. Reads exported files only; never opens a RealityScan project.

| File | What it does |
|---|---|
| lib.py | Reads an exported FBX with its UVs and RealityScan's camera export; draws the model from a photo's own place and lens |
| pose.py | Compares the drawing with the photo; says how far the camera would have to turn and move |
| occ.py | Lays the LiDAR cloud into each photo; says how much of the object is hidden behind something |
| lists.py | Writes the photo lists and the camera page |
| m4.py, m7.py | The mantel's corners and moulding steps, measured from the photos (the marks are typed in) |
| mant.npz | Those measures |
| m8.py | Cuts the lumpy edge, puts the straight shelf in, paints it from the photos |
| score.py, page.py | The match before and after; the page for his eye |

Paths are the session's own and must be changed for another take. The mesh.npz they load is made from corner_Bm.fbx by lib.fbx().
Controls: drawings match RealityScan's own to 0.996 to 0.998; cameras turned on purpose were found again in four of five photos.
