# Why the RealityScan 2.1.1 room mesh blobs, haloes and melts, and what to try, in order

> Outside research report, delivered 2026-12-29, 8:13 PM Central, written from public sources with no access to this repo. Copied here at the operator's word. Our own findings, and where this report conflicts with his rulings, are in `WHY_XMAS_FAILED_REASONS_AND_FIXES_v2_2026-12-30.md`.
>
> **Caution, December 30:** this report was told that switching the LiDAR off removed the chair's blob. That was the tally chat's mistake; the near photos did it. Where the report cites "your chair test" as support for cause 1, that support falls away.

The most likely main cause is that the hand-held LiDAR cloud is being used to build the surface. RealityScan has been told the cloud is "Noise free", yet its walls are about 8 cm thick, and it sits up to 12 cm away from where the photos put the same walls. The mesher treats the cloud as exact and merges it with the photo depth maps, which gives blobs, haloes, dents and doubled edges. The first fix is to keep the LiDAR for alignment and scale only, switch it off for meshing, and repair the photo-to-LiDAR registration. The thin dark chair legs, the mirror, the lit tree and the dark leather are a separate problem. No setting will fix them, because the photos themselves don't carry enough reliable geometry for those objects.

## TL;DR
- **Most likely cause:** the LiDAR is noisy and slightly misplaced, and it is being meshed as if it were exact. Your chair test supports this: switching the scans off removed the chair-to-wall blob. Epic staff describe the standard laser-plus-photo workflow as one source building the geometry, not a blend. The Help says photos can harm a laser mesh, and the reverse can happen too. Fix the registration with control points first, then mesh from photos only, or split the room by region: LiDAR for walls and ceiling, photos for objects.
- **Contributing causes:** the photo position priors come from the LiDAR's path, which is about 17 cm from the real camera position. On top of that, the 3,460 virtual scans are coarse (160x100 cells), and the photo set is dense, blurred and full of near-duplicate video frames. Nothing Epic has published says that thousands of coarse virtual scans cause bad meshes. That link is Inference, but it is cheap to test on one corner.
- **What settings can't fix:** the thin dark legs, the mirror (it reflects a fake room behind the glass), the fairy-light tree and the dark leather fail because of the capture itself: resolution, motion blur, view-dependent light and lack of texture. Professionals handle these by re-shooting the objects close up, modelling proxies, masking, or using Gaussian splats for foliage and glass. RealityScan 2.1.1 and 2.2 contain no fix for LiDAR meshing noise.

## Key Findings: ranked causes

Labels: **Documented** = Epic Help or release notes; **Staff answer** = Epic or Capturing Reality staff on the forums; **Published study** = a paper; **Practitioner** = forum users, vendors, studios; **Inference** = my reasoning from your measurements.

| Rank | Cause | Symptoms it explains | Support | Smallest one-corner test |
|---|---|---|---|---|
| 1 | Noisy LiDAR (8–9 cm thick) meshed as "Noise free" together with photos | Blobs, chair-to-wall bridge, dented ceiling, haloes | Strong: Staff answers + Documented + your chair test | Same corner and photos; mesh once with all LSPs Enable meshing = Disable, once enabled |
| 2 | Photo vs LiDAR misregistration (up to 12 cm); priors from LiDAR path, offset ~17 cm | Doubled images, haloes, warped straight lines, ghost edges | Strong: Staff answers + your measurements | Mesh corner LiDAR-only and photo-only, compare in CloudCompare (cloud-to-mesh distance); check for a constant offset |
| 3 | Edge "depth bleeding" at silhouettes (dark object on dark/busy background) | Haloes, skirts, sheets joining objects to wall | Moderate: Published study (RealityCapture 1.4.1) | Mask the chair in 20 near photos, "Enable masks for meshing", photo-only mesh |
| 4 | Thousands of coarse virtual scans from one merged cloud, posed on the LiDAR path | Lumpy LiDAR surfaces, rounded corners, thickened objects | Weak to moderate: Inference only; nothing published | LiDAR-only mesh of the corner from the current LSPs vs. from a cleaned cloud re-imported with fewer, denser virtual cameras |
| 5 | Photo set: motion blur, small baselines between neighbouring video frames, auto exposure, 1920x1200 wide lens | Melted thin/round objects, missing legs, noisy flat areas | Moderate: Practitioner + Inference | Corner photos thinned by spacing (about every 4th used frame) vs. all frames, photo-only |
| 6 | Mirror, dark leather, lit tree: no stable texture or view-dependent appearance | Dented mirror, bag blob, tree blob | Strong in general: Staff answer (featureless surfaces), Published studies on mirrors | Mask the mirror surface in all its photos, re-mesh; if the dent becomes a hole, the cause is confirmed |
| 7 | Watertight hole-closing | Skins over mirror, ceiling patches, closed gaps | Moderate: Staff answer | Run "Select marginal triangles" / "Remove marginal triangles" on the corner mesh |

Your own experiments narrow things down. Both lens set-ups gave the same blobs, so lens calibration is very unlikely to be the main cause [Inference]. The chair test with no LiDAR and near photos only removed the wall blob, which directly points at causes 1 and 2 [Inference]. Excluding blurred photos (684 left) made things worse, so coverage matters more than sharpness for the blobs. The legs, though, still need sharper and closer images [Inference]. The outdoor front worked with the same settings because façades are large, well-textured and far from the sensor. There, 2–8 cm of LiDAR error is small compared with the features, while in a room it is the same size as a chair back [Inference].

## Details by question

### 1. How RealityScan fuses laser scans and photos, and what the noise settings do

**Fusion model.**
- RealityScan only works with structured (ordered) clouds. An unstructured point cloud from aerial or mobile LiDAR is converted by "generating virtual cameras that can see the point cloud". These become .lsp files used for alignment, meshing and texturing like terrestrial scans [Documented: RealityScan 2.0 Aerial LiDAR course; LiDAR Scans Help].[1]
- At meshing, the photo depth maps and the LSP range images go into one reconstruction. The Help says the "Default grouping factor" balances them: "when both images and LiDAR scans are being used to mesh, increasing this value will mean the laser scans will be prioritized for meshing" [Documented: Reconstruction Settings Help].[2]
- A staff member described the same setting as saying "how worse are depth-maps from images compared to laser scan points". In other words, RealityScan's default assumption is that the laser is the more accurate source [Staff answer, OndrejTrhan, 2023].[3]
- For a hand-held SLAM cloud that is the wrong way round. Your cloud's back-of-chair is 9 cm thick, against 3 cm from photo triangulation.

**Noise profile.**
- The Help says the profile "Defines how the point cloud precision changes with the growing distance from the scanner station and intensity value. You can select Noise free profile, ScanStationP20 or define your own profile based on the LiDAR scanner technical documentation. To add a new profile, edit the noiseprofiles.xml file" in the installation folder [Documented].[4]
- A staff member described the P20 entry as "a set of noise and quality factors that defines the change of point cloud precision with the change of distance and intensity". The staff advice for other scanners was to get the parameters from the manufacturer [Staff answer, 2018 forum thread "Noise Profiles"].[5] For a noisy Leica RTC360 job, staff said reflection noise is best removed "before importing it into RealityCapture". A custom profile is only for general distance-related noise [Staff answer].[6]
- **There is no published description of the XML fields.** In the only staff example, the P20 entry is an image, and I found no other public copy. The only reliable route is to open noiseprofiles.xml in your own install folder (C:\Program Files\Epic Games\RealityScan… or the legacy Capturing Reality path) and copy the P20 block's structure [Inference from staff answer].
- Choosing "Noise free" almost certainly tells the mesher to trust every LiDAR point fully [Inference].
- A distance-and-intensity profile also models the wrong kind of error for SLAM. The 8 cm wall thickness in a Point-LIO cloud mostly comes from trajectory error between passes (the same wall laid down slightly differently on each pass), not from range noise that grows with distance from a "station" [Inference]. Unitree's own specification for the L2 is "Measurement accuracy ≤ 2.0cm" and "Distance resolution 4.5mm".[7] Your 8 cm walls are about four times the range specification, which suggests a SLAM or registration cause [Documented spec + Inference].
- One practitioner's open-source L2 odometry experiments, run in simulation with the L2's measured noise, report wall-thickness p90 falling "from 31 mm to 14 mm (noise floor)" after better motion compensation [Practitioner, GitHub, simulation only].[8] That supports the view that much of the thickness can be removed upstream of RealityScan.

**mvsMinSampleDistanceLaserScan (default 0.002 m).**
- The Help says it defines "the final density of the scan-related parts of the model", while photo parts can be denser [Documented].[2] The Epic tutorial on unordered clouds says points closer together than this value "will be omitted" [Documented].[9]
- At 2 mm, the mesher tries to honour detail at 2 mm in a cloud whose true surface is uncertain by several centimetres. That turns noise into lumps [Inference].
- Raising it to 0.01–0.02 m for a hand-held cloud is a reasonable test value. No Epic figure exists for SLAM data [Inference].
- One user found the usable value depended on the reconstruction-region size: they needed 2 cm for a whole BLK360 site but could use 3 mm, then 2 mm, in a small box [Practitioner].[10] Your 1.5x enlarged box therefore isn't helping.

**mvsDefaultGroupingFactor (default 1.0).**
- Higher values reduce photo vertex density ("If set to 2, then there should be 2x2=4 times less vertices") and give the laser more priority [Documented].[2]
- Staff corrected an earlier post that had said "lower": "To get more influence of the laser scans, you should set higher value there… You can try to change the values up to 10" [Staff answer, OndrejTrhan, Oct 2024].[11] Elsewhere they said "You need to set higher number there (5-10), but you need to test it" [Staff answer, 2023].[3]
- For your data you want the opposite, less laser influence. RealityScan has no documented "photo priority" setting. Leaving it at 1.0 and switching LiDAR meshing off is cleaner than tuning it [Inference].

**Per-input "Enable meshing".**
- "Set this option to Enable if you want to include the selected input(s) in the model computation/meshing… This function applies to all components"[12] [Documented]. In the CLI it is the key inpMeshing (true/false) used with -editInputSelection [Documented].[13]
- Staff have used this switch both ways. One answer disabled images when a clean laser mesh got "noise, blury edges, blobs" from photos [Staff answer].[14] Another described the general workflow as "Laser scans are used for meshing, images for texturing", with the grouping factor as a priority control [Staff answer].[15]

**Staff advice on LiDAR noisier than photos, and on specific SLAM scanners.** I found no Epic staff statement on noise handling for XGRIDS, NavVis, BLK2GO, GeoSLAM, Emesent or Unitree meshing. The 2.1 SLAM tutorial covers import mechanics for XGRIDS Lixel L2 Pro and an OmniSLAM R8+ example [Documented].[16] The nearest advice concerns the BLK360. A forum reply said its noise is "higher than normal" and advised: "Use the scanner for alignment only, meaning, change the 'enable meshing' and 'texturing and coloring' to 'disable' for all the scan inputs. This way your scale will be accurate… and you only use the photos for meshing and texturing" [Practitioner reply in a staff-answered thread].[17]

### 2. LiDAR for alignment and scale only, photos for the surface

**For:**
- The BLK360 advice quoted above [Practitioner].
- The documented per-input switches make it possible [Documented].
- Your chair test showed the improvement [your data].
- For "holes" caused by laser and photos "competing" where there is "a slight mismatch in scale or positioning", forum advice is to reconstruct "using only laser data or only photogrammetry for that section" [Practitioner, Epic forum].[18]

**Against:**
- Staff call the general workflow "laser for meshing, images for texturing" [Staff answer].[15] That assumes a survey-grade scanner, not a hand-held SLAM unit.
- Plain walls and ceilings are exactly where photos fail. Staff say a "basically featureless" surface "is not possible to reconstruct" [Staff answer, OndrejTrhan, 2025].[19]
- RealityScan also closes holes to make the mesh watertight. Staff: "RealityCapture creates watertight meshes, so this fillings have to be removed in post processing" [Staff answer].[20] Photo-only plain ceilings may therefore come out as smooth-but-wrong fills or dents.

**Hybrid by region: yes, there is a documented staff procedure.**
1. Align everything into one component.
2. "Select all images in 1Ds view and disable them for meshing."
3. Select the sparse-cloud part you want from photos with "Point Rect or Point Lasso".
4. Use "Find Images", "then just enable those image for meshing".
5. Staff added: "it is not possible to do it automatically", and "the images will be used only on the parts, where the laser scans aren't" [Staff answer, OndrejTrhan, June 2024].[11]

For you this works the other way round. Keep the LSPs meshing only where they are needed: in practice you can't select LSPs per region, so pre-crop the cloud to walls, ceiling and floor before import. Enable photos only for the objects [Inference]. Staff also said blending problems "could be also the result of not exact alignment of the images. In that case you can improve it using the control points" [Staff answer].[11] So the registration fix comes before any hybrid.

### 3. Thousands of low-resolution virtual scans; Epic's SLAM tutorial

**What the tutorial actually recommends.**
- For both XGRIDS examples, "We will generate the virtual cameras from camera pose priors [or from the imported component] and select the Single camera Camera cluster because we want to only use the original cameras and not add more" [Documented: SLAM Support tutorial].[16]
- The workflow is to import the scanner's own perspective images with their trajectory or COLMAP poses, then the point cloud, then "calculate the model and texture from selected inputs" [Documented].[16]
- The rendered page text I could retrieve has no figure for the number or spacing of virtual cameras, no recommended noise profile, and no rule on which inputs mesh. The exact import settings appear only in screenshots [Documented gap].
- One user following the tutorial reported "Registration: Exact, Georeferenced: Yes" for an XGRIDS K1 import [Practitioner].[21]
- The general LiDAR Help documents a "Camera overlap percentage" ("Higher values result in greater camera density") and Camera cluster options (single, one plus four off-nadir, or six as for terrestrial scans) [Documented].[4]

**So your set-up matches the tutorial's pattern in form, but not in substance.**
- In XGRIDS data, the image poses are the scanner's own cameras, calibrated rigidly to the LiDAR.
- In your case the "camera pose priors" are the LiDAR's path with 0.15 m accuracy, and about 17 cm from where your camera actually was.
- The tutorial also expects one virtual camera per original image. With 3,460 images, that produces 3,460 tiny range images of about 5,700 points each.

**Is that a known cause of poor meshes? Nothing is published.**
- My reasoning [Inference]: each LSP is treated as a separate exact "station". The same noisy wall is therefore entered thousands of times from slightly different coarse samplings, about 0.6° per cell, which is roughly 2–3 cm per cell at 2–3 m.
- That adds up the cloud's thickness rather than averaging it to a thin surface, and at that cell size it can't represent a 1–2 cm chair leg anyway.
- One related staff observation: on Z+F scans, staff found "the data are somehow interfering themselves. When there is only one scan, the seats looks good, but when they are aligned, there are some issues" [Staff answer, 2025].[22] That points the same way: overlapping, slightly inconsistent scans interfere at meshing.
- A known 2.0 issue is also worth ruling out: "'Generate cameras from priors' is incorrect when the calibration prior has no focal length" [Documented, 2.0 known issues].[23]

**Camera path or scanner path?**
- For alignment and meshing, the virtual cameras only render the cloud, so their exact poses don't create the offset. The offset comes from the photos' priors. Even so, virtual cameras placed on the LiDAR path inherit nothing useful from your photos [Inference].
- Two better options [Inference; the options are Documented]:
  - (a) Align the photos first with control points to the LiDAR, then generate virtual cameras "From component" with a few hundred cameras.
  - (b) Use a modest number of evenly spaced virtual positions with higher resolution. If you mesh walls from LiDAR, fewer and denser virtual scans should beat thousands of coarse ones. That is Inference to test, not documented.

### 4. Haloes, skirts and background bleeding round silhouettes

- **Documented and published causes.** A 2026 study in Sensors (26(11):3457, "Multi-Frame Temporal Integration for 3-D Shape Measurement of Freely Falling Small Objects Using a High-Speed Camera Array"), which ran RealityCapture version 1.4.1 (Build 117424) on dark objects, found "Phantom planar surfaces with dark texture adjacent to the rope, produced where the rope's uniform color and the dark background leave the depth estimator without a sharp transition; depth bleeds into the background and bakes out as a flat sheet colored by the background". It also found "Detached phantom floaters… produced by mismatched correspondences between uniformly black background pixels" [Published study, PMC]. That is a close match for a dark-legged striped chair against a wall.
- **LiDAR at edges.** Laser beams that straddle an edge return mixed ranges ("flying pixels"), which form a skirt between object and wall [Practitioner/technical glossary; Inference for the L2].[24]
- **Remedies.**
  - Masks: "Enable masks for meshing" and "Enable masks for texturing and coloring" are per-input switches [Documented].[12] Since RealityCapture 1.5, "Masked areas can now be excluded from the texture projection process" [Documented, release notes].[25] Epic's 2.1.1 release notes list "Fixed an issue where imported masks were applied in the wrong position" [Documented], so update to 2.1.1 or later before testing masks.
  - Remove LiDAR meshing at object edges (cause 1).
  - "Remove marginal triangles" in Mesh calculation, or the "Select marginal triangles" tool [Documented/Staff answer].[20][2][26]
  - Large-triangle filtering with the Filter selection tools [Staff answer].
  - Texture-side haloes: increase the chart gutter if the mesh is edited after texturing [Staff answer].[27]
- **Backlit windows.** No RealityScan-specific statement was found. Auto exposure against windows makes silhouettes dark and low-contrast, which is the depth-bleed condition above [Inference].
- **Settings that don't help.** The Help says Filter radius and Filter strength "should not be modified" [Documented].[2] This matches your finding that noise and smoothing keys didn't fix the problem.

### 5. Near-duplicate video frames, thinning, near photos, sharpness and texture weights

- **Thinning.**
  - Practitioner advice in the Medium article "Reality Capture Alignment Settings, Tips, & Fixes" (section "Less is More: Use 1/2 of the Total Images Captured") is to use "every n'th frame (one out of 15 or 30 frames or so, depending on the video framerate)" for videogrammetry, because "The more photos you have, the more chances you have of a misalignment, which would reflect in both the mesh reconstruction as well as the sharpness of the texture" [Practitioner].
  - Your set keeps every second frame, about 15.5 per second. At walking pace that puts neighbouring photos only a few centimetres apart. Very small baselines give poorly constrained depth, so the extra frames add noise rather than information [Inference].
  - Your blurred-frame cull went too far (684 photos, which left gaps). Thin by spacing instead, for example one frame per 10–20 cm of travel or per 5–10° of turn, and keep the sharpest frame in each window [Inference].
- **Near photos for a region.** The staff "Find Images" procedure above is the documented way to pick images by region [Staff answer]. Your 3.2 m chair test is consistent with it.
- **Sharpness weighting.** I found **no Epic statement** that RealityScan weights images by sharpness in depth-map fusion or texturing.
- **Texture weights.** There is a documented per-input "Weight in texturing": "Set the value lower than 1 to decrease the impact of the selected input(s)". The CLI key is inpImageColorsWeight, value 0–1 [Documented].[12][13] Blurred frames can be set to, say, 0.2, or disabled for texturing with inpTexturing=false.
- **Texturing styles.** "Visibility-based style is fast and sharp, the Photo-consistency based style is slower with more complex results" [Documented].[28] Photo-consistency was extended for laser data in 1.5 [Documented].[25]

### 6. Pre-cleaning the hand-held cloud

- **Staff position.** Clean the cloud before import [Staff answer].[6]
- **Tools and methods [Practitioner/Published].** CloudCompare: SOR, Noise filter, MLS via the PCL wrapper. PDAL: filters.outlier with statistical or radius methods, filters.voxelcentroidnearestneighbor. Open3D: remove_statistical_outlier, voxel_down_sample.[29]
- **Published effects on thickness.**
  - A denoising paper reports the low-precision cloud's "thickness of 2cm against 5cm for the SOR-OD" filter on flat surfaces, and says thickness could be reduced "to a level below the noise level" [Published study, "Denoising of 3D point clouds", GEO WN].[30] In other words, SOR removes outliers but doesn't thin a thick wall much. Surface-fitting methods do.
  - An ISPRS 2023 study ("Evaluation of a SLAM-based point cloud for deflection analysis in historic timber floors", ISPRS Archives XLVIII-M-2-2023, pp. 1411–1418) of a SLAM wearable cloud used SOR (best at k = 10) plus anisotropic or learned denoisers. It found the improvements "seem to be not sufficient" for deflection analysis, with such clouds usable only for "floors with 5-8-meter length and a relative deflection of about L/200 or higher" [Published study].
  - A 2026 LiDAR study (Ikeda et al., Keio University, "Ghost-FWL", CVPR 2026) found conventional statistical outlier filtering (neighbour size 20, 2.0 standard deviations) "insufficient for handling ghost artifacts" from glass reflections; its waveform-based ghost removal further reduced trajectory error (ATE) by 54–76% compared with SOR [Published study]. Mirror ghosts in your cloud need manual deletion.
- **No published study measures wall thickness for the Unitree L2 or Livox in a RealityScan pipeline.** Nothing found.
- **Recommended order [Inference]:**
  1. Fix the SLAM itself: re-run Point-LIO with tuned IMU noise and correct extrinsics, or add loop closure. This attacks the multi-pass offset that SOR can't.
  2. SOR to remove floaters, around k = 10–20 and 2σ.
  3. Plane-aware smoothing or MLS on walls, ceiling and floor only, after segmenting large planes with RANSAC.
  4. Delete the mirror's ghost room and the tree.
  5. Voxel to about 1 cm.
  6. Target under 2 cm wall thickness, measured in CloudCompare as cloud-to-plane distance, before re-import.

### 7. Thin dark legs, dark leather, mirrors, lit trees

- **Thin legs.**
  - Rough numbers [Inference]: at 1920 px across a wide lens (about 0.05° per pixel), a 2 cm leg at 2 m is about 10 px wide. A 15.7 ms exposure while turning at 30°/s smears about 0.5°, roughly 9 px. So the leg is about as wide as its own blur, and its dark tone against shadow gives the matcher nothing to work with.
  - Practitioner advice for missing chair legs: "Try to modell just one leg of the chair from a very close distance (together with the seat)", or add removable texture [Practitioner, Agisoft forum].[31]
  - For thin objects, Epic-forum advice is to shoot closer, because holes come from surfaces intersecting [Practitioner].[32]
  - No setting fixes this. Shoot the chair separately (sharp stills, fixed exposure, 0.5–1 m away) or model the legs as cylinders.
- **Mirror.** It reflects a virtual room, so photos and LiDAR both "see" depth behind the glass, which is the dent [Inference; Published studies on mirror scenes, e.g. MirrorScene3D, use mirror masks].[33] Mask the glass for meshing in every photo, delete mirror ghost points from the cloud, then model the mirror as a flat plane in Unreal or Blender.
- **Dark leather.** Featureless and glossy, so it falls under "not possible to reconstruct" without texture [Staff answer].[19] Use a close re-shoot with cross-polarisation or diffuse light, or a proxy [Practitioner: polarisation workflow by Vlad Kuzmin].[34]
- **Lit tree.** The fairy lights change appearance with exposure and angle, and foliage defeats meshes. Visualskies' virtual-production pipeline uses "A photogrammetry mesh handles solid surfaces, 2D Gaussian splats handle foliage and glass", relit in Unreal on the CoSTAR LED stage at Pinewood [Practitioner, studio].[35] Set-scan vendors describe "LiDAR for scale and registration, and dense, color-calibrated photogrammetry for texture" [Practitioner, Scanable].[36] XGRIDS describe a proxy mesh for "collision, lighting and shadows, while the color on screen still came from the 3DGS scene" [Practitioner, vendor].[37] Treat the tree as a splat or a modelled asset, not a mesh.

### 8. Building the room in parts

- **Documented RealityScan method.** "Sometimes it is more convenient… to split the task into smaller pieces first and then merge them together… align photos covering each room individually, then merge rooms" [Documented: Component Workflow Help].[38]
- **Merging.** Use Align again, Merge Components (no new images, alignment unchanged), or control points [Documented].[39] Merge two components at a time and disable photos you aren't using [Practitioner, University of Melbourne guide].[40] Staff require control points on "at least three images for image component and at least two/three LSPs for laser scan component" [Staff answer].[41]
- **Meshing in parts.** Use reconstruction regions. One Epic CLI sample script divides "the reconstruction region into columns and rows", exporting each region "as an individual file" [Documented].[26] For a dense object inside a room, a practitioner relaying staff advice recommends to "reconstruct the dense object and its surrounding separately using a reconstruction region". Export the region, delete room triangles inside the object's box, and "combine the two meshes in whatever 3D software… or 3D engine" [Practitioner].[42]
- **Unreal.** I found no Epic statement specific to combining RealityScan parts. Meshes exported from one aligned component share a coordinate system, so they line up when imported as separate static meshes [Inference]. Recommended order for you: the chair corner first, then the living room walls, then the dining room, then merge components.

### 9. Release notes 2.1, 2.1.1, 2.2

- **2.1** added SLAM import, trajectory import (renamed from Flight log) and LiDAR classification [Documented].[43][44][45]
- **2.1.1** (Epic's release notes, 31 March 2026) fixed "an issue where intrinsic parameters were ignored during Flight Log imports" and "an issue where imported masks were applied in the wrong position", and importTrajectory replaced the importFlightLog command; the Digital Production summary also lists "raster artifacts in depth and mask exports" and a classified-LiDAR colorize warning. Both the intrinsics and the masks fixes matter if you import trajectories or masks [Documented + release-note summary].
- **2.2** (June 2026) added AMD GPU support. Its fixes include "saved Trajectory settings produced a config file that could not be parsed", "a crash… during alignment when using locked camera positions", COLMAP "end of physical tape" errors for the 3D Maker Pro Eagle SLAM scanner, and "-importLaserScanFolder command misplaced .lsp files" [Documented].[46]
- **Nothing in 2.1.x or 2.2 changes LiDAR meshing noise handling, noise profiles, or aligned scans interfering with meshing** [Documented, by absence].[46]

## Recommendations: fixes in order (test each on one corner first)

Use one reconstruction region about 2.5 m across around the chair, wall corner and mirror edge. Don't enlarge it. Only move on to the next step if the corner still fails.

1. **Update to 2.1.1 or 2.2** for the mask and trajectory fixes [Documented].
2. **Switch LiDAR out of meshing.** Select all LSPs, Selected inputs, set Enable meshing to Disable and Enable texturing and coloring to Disable.[17][13] In the CLI, use -editInputSelection with inpMeshing=false and inpTexturing=false, then -calculateHighModel. If the blobs, the chair halo and the ceiling dent shrink, cause 1 is confirmed [Staff answers + Documented].
3. **Fix registration.**
   - Lower the trust in the LiDAR-path position priors, or turn them off (raise the position accuracy from 0.15 m to about 0.5 m, or disable them). Staff advice for contradicting GPS-type priors is to stop using them [Practitioner/Staff thread].[14]
   - Place 4–8 control points on sharp corners (mantel corners, door frames, ceiling corners) in photos and LSPs, then re-align.
   - Target under 1–2 cm residual and check with LiDAR-only vs photo-only meshes in CloudCompare [Staff answer: "improve it using the control points"].[11]
   - Better still, calibrate the camera-to-LiDAR offset (about 17 cm) once and apply it to the priors [Inference].
4. **Thin the photos by spacing.** Aim for about 800–1,200 for both rooms. In each window keep the sharpest frame, and lower Weight in texturing (inpImageColorsWeight about 0.2) for blurred frames you keep for coverage [Practitioner + Documented].[13][47]
5. **Mask the problem surfaces** (mirror glass, window glare) with Enable masks for meshing [Documented].[12]
6. **If walls or ceiling fail photo-only, go hybrid.**
   - Pre-clean the cloud (fix SLAM, SOR, then plane MLS) to under 2 cm thickness.
   - Crop it to walls, ceiling and floor, and re-import as Mobile, Exact.
   - Generate fewer virtual cameras, preferably "From component" after the photo alignment.
   - Set mvsMinSampleDistanceLaserScan to about 0.01–0.02 and keep "Noise free" only if the cleaned cloud really is under 1 cm.
   - Use the staff Find Images procedure so photos mesh only the objects [Staff answer + Inference].
   - Raising mvsDefaultGroupingFactor (5–10) is the documented alternative if both sources must overlap.[3] Expect lost photo detail [Staff answer].[2]
7. **Clean the mesh.** Remove marginal triangles or Select marginal triangles, then filter selection.[20][2] Remove large triangles [Documented/Staff answer].
8. **Texture.** Use photos only, with Photo-consistency style if colours seam, and a larger gutter if you edit the mesh later [Documented/Staff answer].[27][28]
9. **Build in parts.** Corner, then rooms, then merge components. Export each region and assemble in Unreal [Documented + Practitioner].[38]
10. **Replace what can't be scanned.** Do a close re-shoot of the chair (stills, fixed exposure and shutter of 1/250 s or faster, 0.5–1 m away). Use a flat-plane mirror, a proxy or close-scanned bag, and the tree as a Gaussian splat or modelled asset [Practitioner].[48]

## Caveats
- **What settings cannot fix:**
  - motion blur and resolution limits on the legs;
  - the mirror's reflected room;
  - view-dependent fairy lights and glossy leather;
  - the L2's own ±2 cm range accuracy;
  - SLAM multi-pass offsets baked into the merged cloud;
  - the 17 cm camera-to-LiDAR offset, until it is calibrated.
- **Gaps in what is published:**
  - There is no public noiseprofiles.xml format; the only staff example is an image.
  - Epic's SLAM tutorial gives no published guidance on how many virtual cameras to use or how to space them, or on noise settings for SLAM.
  - There is no staff statement on handling SLAM noise for XGRIDS, NavVis, BLK2GO, GeoSLAM, Emesent or Unitree.
  - There is no Epic statement on sharpness weighting.
  - No published thickness study exists for L2 or Livox data in RealityScan.
- **Weak spot in the ranking.** Cause 4 (coarse virtual scans) rests on Inference only. Test it rather than rely on it.
- **Two staff posts contradict each other.** Staff posts disagree on which direction of Default grouping factor favours the laser. The later correction and the Help both say higher favours the laser.[11]
- **Source quality.** Vendor and studio sources (XGRIDS, Visualskies, Scanable) describe their own pipelines and are partly promotional. The 2.1.1 mask and intrinsics fixes are quoted from Epic's own release notes; the raster-artifact and colorize fixes come from a trade-press summary of those notes.

## Sources

1. https://dev.epicgames.com/community/learning/courses/dXK/introducing-realityscan-2-0/KZWp/realityscan-aerial-lidar-support
2. https://rshelp.capturingreality.com/en-US/appbasics/modelsettings.htm
3. https://forums.unrealengine.com/t/photogrammetry-reconstruction-settings/1191850
4. https://rshelp.capturingreality.com/en-US/tutorials/importlaser.htm
5. https://forums.unrealengine.com/t/noise-profiles/710816
6. https://forums.unrealengine.com/t/noise-reduction-in-reality-capture-with-laser-scans/2123378
7. https://www.unitree.com/L2/
8. https://github.com/spatial-workshops/unitree-lidar-l2-rs/pull/1
9. https://dev.epicgames.com/community/learning/tutorials/oP5v/realityscan-create-ordered-point-cloud-from-unordered
10. https://forums.unrealengine.com/t/laser-photos-reconstruction-problem/708882
11. https://forums.unrealengine.com/t/use-photo-mesh-generation-only-on-uncovered-parts/1890983
12. https://rshelp.capturingreality.com/en-US/appbasics/selectedinputs.htm
13. https://rshelp.capturingreality.com/en-US/tutorials/editselectioncommand.htm
14. https://forums.unrealengine.com/t/laser-scan-with-images-mesh-quality/711091
15. https://forums.unrealengine.com/t/cant-merge-laser-photos/2025288
16. https://dev.epicgames.com/community/learning/tutorials/op1W/realityscan-slam-support
17. https://forums.unrealengine.com/t/laser-scan-mesh-issues-how-can-i-get-a-clean-and-precise-mesh-looking-for-ressources-help/712432
18. https://forums.unrealengine.com/t/holes-in-mesh/2456349
19. https://forums.unrealengine.com/t/mesh-parts-missing-after-the-scan-is-processed-in-reality-scan/2632292
20. https://forums.unrealengine.com/t/avoiding-unwanted-filling-in-3d-building-models/1567219
21. https://forums.unrealengine.com/t/aligning-dslr-photos-to-slam-lidar-component-without-deforming-internal-camera-poses/2707328
22. https://forums.unrealengine.com/t/holes-in-mesh-when-using-laserscans-difference-realitycapture-and-realityscan/2625108
23. https://dev.epicgames.com/community/learning/tutorials/XY9J/realityscan-2-0-release-notes
24. https://www.ultralytics.com/glossary/depth-bleeding
25. https://forums.unrealengine.com/t/realitycapture-1-5-is-now-available/2137070
26. https://dev.epicgames.com/community/learning/knowledge-base/D7OR/realityscan-cli-sample-scripts
27. https://forums.unrealengine.com/t/semi-transparent-artefacts-in-photogrammetry-mesh/731769
28. https://dev.epicgames.com/community/learning/courses/ev9/capturing-reality-introducing-realitycapture-1-3/KeBp/capturing-reality-one-click-model-generation
29. https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10319080
30. https://www.researchgate.net/publication/337644786_DENOISING_OF_3D_POINT_CLOUDS
31. https://www.agisoft.com/forum/index.php?topic=6869.0
32. https://forums.unrealengine.com/t/thin-objects-not-enough-photos/1963658
33. https://arxiv.org/html/2509.18956v1
34. https://madpro.medium.com/reflectance-2dffdb4052cf
35. https://visualskies.com/3d-scanning-for-film-and-tv/gaussian-splats-virtual-production-costar/
36. https://scanable.com/lidar-vs-photogrammetry-vs-gaussian-splatting/
37. https://www.xgrids.com/intl/blogs/tech-insights/film-location-scanning-unreal-engine
38. https://rshelp.capturingreality.com/en-US/appbasics/components.htm
39. https://rshelp.capturingreality.com/en-US/tutorials/mergecomponents.htm
40. https://ms-kb.msd.unimelb.edu.au/next-lab/3d-scanning/guides/photogrammetry/realityscan
41. https://forums.unrealengine.com/t/issue-merging-two-components-acquired-at-different-times-realityscan/2664980
42. https://wizardofaz.medium.com/reality-capture-troubleshooting-solutions-ongoing-503e37e0f6a5
43. https://en.wikipedia.org/wiki/RealityCapture
44. https://www.toolfarm.com/buy/realityscan/
45. https://80.lv/articles/realityscan-2-1-released
46. https://dev.epicgames.com/documentation/realityscan/realityscan-2-2
47. https://wizardofaz.medium.com/reality-capture-alignment-tips-fixes-d49371ee6643
48. https://selectvfx.studio/blog/what-is-gaussian-splatting/
