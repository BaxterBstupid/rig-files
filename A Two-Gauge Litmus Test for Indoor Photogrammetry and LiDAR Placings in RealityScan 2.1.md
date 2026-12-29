# A Two-Gauge Litmus Test for Indoor Photogrammetry + LiDAR Placings (RealityScan 2.1)

The best early warning is not a photo count and not RealityScan's mean reprojection error. It is two readings taken on every 25 cm patch of the LiDAR surface. A **CLASH gauge** asks whether the tie points and the cameras that see the patch agree with the LiDAR wall and path. A **COVERAGE gauge** asks how many truly independent viewpoints see the patch, and at what angles. Your own three placings show why. Placing 2 had the *lowest* reprojection error (0.805 px) and the *worst* wall (22–38 cm off). So "the photos fit each other" and "the photos fit the room" are separate questions, and only the LiDAR can answer the second.

## TL;DR

- **Too many photos is not, by itself, the harm.** The published harm comes from photos too close together (tiny baselines and sharp-angle triangulation), blurred frames, and alignment failures on near-duplicate video frames. A RealityScan staff member says RS "may struggle to align very close-together frames extracted from a video." A videogrammetry study found that using every frame "is usually unfavorable to accuracy." Manuals from Agisoft and others still say more photos is better than too few.
- **CLASH gauge (per 25 cm patch):** measure how far the patch's tie points sit from the LiDAR surface (median offset and spread), and what share of the photos seeing the patch sit more than 15 cm from the Point-LIO path. Starting thresholds: green below 3 cm offset and 4 cm spread, red above 6 cm or a two-peak "double wall"; camera red above 25% off-path. **COVERAGE gauge:** count independent views of the patch, using LiDAR ray-casting so that blank walls count. Starting thresholds: green at 5 or more views with the widest pair at least 15° apart, red at 2 or fewer views or under 5°. These thresholds are inference anchored to published minimums (Agisoft at least 3 photos, Pix4D more than 5, COLMAP 1.5° minimum angle). **No published ghosting threshold exists.** Calibrate the numbers on your three placings against your eye.
- **RealityScan 2.0+ gives you visual helpers but no per-patch numbers:** Tie Point / Mesh Quality heatmaps, Advanced Quality Analysis (camera relations, point-cloud uncertainty, misalignment detection), and reports with per-component and per-camera reprojection error and track length. Use them as cross-checks. The gauges need the sparse cloud and camera poses exported to a small script, or to CloudCompare for the distance part.

## Key Findings

### 1. Do too many photos harm the result?

**Documented (vendor manuals):**
- Agisoft's Metashape manual says: "Number of photos: more than required is better than not enough," and "Taking more images than needed is always better than having insufficient image overlap or incomplete dataset."\[1\]\[2\]
- Metashape also ships a "Reduce Overlap" tool to "optimize the coverage in case of excessive overlap."\[3\]\[4\] That is a sign the vendor treats excess as a speed and efficiency problem, not mainly an accuracy problem.

**Staff answers (Epic):**
- In September 2026, Jakub Vanko (Epic) answered a user whose 4K video frames split into several components: "RS currently doesn't support sequential feature matching, and the algorithm may struggle to align very close-together frames extracted from a video."\[5\]
- Another staff reply (Ondrej Trhan, RealityScan 2 era) said "from the video you'll get worse model as just from images."\[6\] I saw that quote only in a search snippet, so treat it as unverified.
- The official "Video as an Input" help extracts key frames using a user-set "jumps' length."\[7\] It recommends no interval.
- Staff also explain why grouping helps: "by grouping calibration parameters together RealityCapture will need to calculate less parameters."\[8\]

**Published studies:**
- **Sun & Zhang (2019, *Sensors* 19(3):496):** 30 fps video, walking at about 1 m/s, PhotoScan, checked against laser scanning. Adjacent frames were "only 3.3 cm" apart. "A shorter B/D ratio gives rise to more tie points, but it also increases reconstruction uncertainties and yields more noise in 3D models," and "a full employment is usually unfavorable to accuracy and excessive for computation." But sparser baselines "do not necessarily generate higher accuracy." Replacing blurred frames with sharp neighbours "could reduce global errors by 5–15%." Relative accuracy ranged from 1/500 to 1/2000. Their every-20th-frame set had baselines of 0.6–0.7 m.\[9\]
- **Classic network design (Fraser, 1984 and later):** accuracy rises with the base-to-depth (B/D) ratio and with convergent views. Secondary sources summarise that depth error rises sharply below a B/D of about 0.3.\[10\]\[11\]\[12\]
- **Diminishing returns, not harm:** a study of additively manufactured parts ("Investigating the Three-Dimensional Reconstruction Accuracy of Additively Manufactured Parts using Structure from Motion") found that "increasing the number of viewpoints improves accuracy up to approximately 360 images, beyond which additional viewpoints yield little benefit," and that "a smart-sampled set of just 15 images provides comparable accuracy to 60 equally spaced images." Godfrey, Cooper, Bezombes & Plater (2020, *Earth Surface Processes and Landforms* 45(11):2478–2494), using GoPro SfM-MVS checked against TLS, found "above four images, there are only slight inconsistent changes in accuracy and precision with the number of images."

**Practitioner opinion:** a community answer on Epic's forum says "you can almost never have too many pictures" with RealityCapture.\[13\] The same forum's power users advise extracting about one frame every 1–2 s for slow video and 2–5 frames per second for faster video.\[14\]

**What this means for you (inference):**
- Your 3,489 frames over 224 s average about 15.6 frames per second.
- At an indoor walking pace of roughly 0.3–0.6 m/s (an assumption; check it against the Point-LIO path), neighbouring frames are only about 2–4 cm apart. That is Sun & Zhang's regime.
- At 1.5–3 m from a wall, neighbouring frames therefore see each point at about 1° or less apart. That is below COLMAP's default 1.5° minimum for a "stable" point.\[15\]
- Redundancy itself is harmless to bundle adjustment. More observations of the same geometry do not bias it. The risks are three:
  - RealityScan's non-sequential matcher pairs near-identical frames and splits components.
  - Blurred frames enter texturing.
  - Many weakly-angled tracks let a wrong pose look self-consistent.
- Your rule is "all photos go in," so the test must grade the *placing*. It must not prune frames.

### 2. Published coverage metrics and thresholds

| Metric | Published value | Source type |
|---|---|---|
| Views per surface point | "each point should be visible on at least three photos" (60–70% overlap) | Agisoft manual and interior-shooting helpdesk article\[3\]\[16\] |
| Views per pixel | Pix4D quality report: green = "overlap over 5 images for every pixel"; "for precise 3D modeling… more than 5 images" | Pix4D documentation\[17\]\[18\] |
| Minimum geometry | Metashape "is able to reconstruct only geometry visible from at least two cameras" | Agisoft manual\[19\] |
| Neighbour overlap | RealityScan: "For the best quality, the neighboring images should have overlap greater than 60%" | Epic RealityScan Help (Alignment Settings)\[20\] |
| Triangulation angle (sparse) | COLMAP `filter_min_tri_angle` 1.5° for "stable 3D points"; initial pair 16° | COLMAP docs\[15\] |
| Triangulation angle (dense) | COLMAP PatchMatch: 1° minimum, 3° "to be stable"; learned-MVS view selection favours about 5° (MVSNet); a visibility-aware MVS method takes 10–30° source views; a UAV view-planning study pushed toward a 45° cap | COLMAP docs; peer-reviewed MVS papers\[21\]\[22\]\[23\] |
| Base/depth | Accuracy rises with B/D; below about 0.3 depth error grows | Fraser network-design literature (secondary summaries)\[11\] |
| Indoor shooting | "Do not shoot from one point in the center of the room"; shoot around the perimeter and close to walls for detail | Agisoft manual / helpdesk\[3\]\[16\] |
| Keypoints/matches | Pix4D OK if more than 10,000 keypoints per image and more than 1,000 matches per calibrated image (full scale) | Pix4D quality report\[17\]\[18\] |

**Where nothing is published:**
- I found no published per-region threshold for blank walls. All the sources say is "add texture/targets," or that weak texture causes components.
- I found no ASPRS number usable for a 25 cm indoor patch. I did not retrieve the ASPRS standard in this research, so I quote none.
- On blank walls, tie-point counts collapse even when plenty of photos see the wall. A coverage gauge built only on tie points would wrongly call blank walls "too few photos." That is why the gauge below counts views by ray-casting onto the LiDAR surface (inference).

### 3. Published metrics for clashing or misregistered photos

- **Reprojection error:**
  - RealityScan reports component mean, median and maximum error and per-camera error statistics.\[24\]\[25\]\[26\]
  - The alignment default "Max feature reprojection error" is 2.0 px. COLMAP filters observations above 4 px.\[15\]\[27\]
  - **Your data show its limit:** free-lens Placing 2 has the best error and the worst wall. Per-image intrinsics can soak up misplacement (inference consistent with the docs: ungrouped calibration means "each camera calibration will be optimized independently").\[28\]
  - Use it only as a sanity floor.
- **Cloud-to-LiDAR distance:**
  - The standard published tools are cloud-to-cloud (C2C), cloud-to-mesh (C2M) and M3C2 distances (Lague et al., 2013).\[29\]\[30\]
  - M3C2 measures along the surface normal and reports a confidence interval that includes registration error.\[31\]
  - In Soulakellis et al.'s comparison of photogrammetry and laser scanning after the 12 June 2017 Mw 6.3 earthquake at Vrisa, Lesvos (ISPRS Archives XLII-3/W4, 2018), M3C2 gave "the mean of the absolute distances between the two clouds is 0.038 m while the 94.9% of the point distances are less than 0.1 m."
  - This is the most direct published gauge for "wall off the LiDAR."
- **Double-surface / ghosting:** I found no standard published detector or threshold. Inference: a doubled wall shows as two peaks (or a wide spread) in the signed distance of tie points to the LiDAR plane within a patch. That is how the gauge below detects it.
- **Trajectory comparison:**
  - Absolute Trajectory Error (ATE, after similarity alignment) and Relative Pose Error are the standard published metrics.\[32\]\[33\]
  - RealityScan's "Registration and Georeferencing Accuracy Report" lists camera deviations from prior positions.\[34\]
- **Held-out photo tests:**
  - Render the model from a held-out camera and compare it with PSNR/SSIM/LPIPS. Papers use every 8th frame held out, and use view-synthesis PSNR explicitly as a pose-accuracy proxy because SfM "ground truth" is itself only an estimate.\[32\]\[35\]
  - This conflicts with your all-photos rule. Use it only as a one-off calibration experiment, not in production.
- **RealityScan's own misalignment detection** (2.0+) colours "misaligned components" in the sparse cloud.\[36\] It is qualitative: it marks a user-chosen percentage of the "most likely misaligned" points.\[36\]

### 4. What RealityScan 2.x offers (with versions)

**Documented, introduced in 2.0 (June 2025):**
- **Quality Analysis tool**, in ALIGNMENT or MESH & COLOR → Analyze:\[37\]\[38\]
  - **Tie point quality** "primarily indicates the camera coverage for each tie point," on a green-to-red scale.\[37\]
  - **Mesh quality** is "primarily based on camera coverage for triangle," and can be baked to a texture or vertex colours.\[37\]
- **Advanced Quality Analysis:**
  - **Camera relations** builds virtual components using "apical angle," feature consistency and match count. Separately coloured groups mean weak links: "we recommend adding images in these areas."\[36\]
  - **Point cloud uncertainty** has a relative mode (default: 70% of points taken as reference) and an absolute mode in scene units (e.g., 0.01 = 1 cm).\[36\] "Add more images in the direction perpendicular to the uncertainty lines."\[36\]
  - **Misalignment detection** marks misaligned points, camera pairs and components, with a sensitivity setting that "can create false positives."\[36\]
- The 2.0 release notes say "High" feature detection quality is the new default, with "fewer components, and more aligned images." They also list COLMAP-format export among the 2.x features.\[39\]\[40\]

**Documented fixes in 2.1:** "Tie point quality does not respect the Clipping Box" and "The Quality Analysis layer reappears after moving the Clipping Box" were fixed. A 2.1 known issue: "Enhanced COLMAP export shows quality degradation when using the original images."\[41\] Check exports before trusting them.

**Command line (current docs; I could not confirm the version each command first appeared):**
- `exportReport` with templates in the install's Reports folder:\[34\]\[42\]
  - Overview
  - Registration and Georeferencing Accuracy (camera-vs-prior deviations)
  - Selected Component
  - Tie Points of Selected Component (reprojection-error and track-length histograms)\[34\]
- Report variables include `componentCameraCount`, `componentPointCount`, `componentAverageTrackLength`, `componentMeanError`, `componentMedianError` and `componentMaximalError`. The `CameraErrors` function gives per-camera min/max/mean/median/stdev and a histogram of reprojection error.\[25\]\[43\]\[44\]
- Other commands: `exportSparsePointCloud`, `selectMaximalComponent`, `selectComponentWithLeastReprojectionError`, `calculatePreviewModel`, `calculateQualityColors`, `calculateQualityTexture`.\[45\]\[46\]\[47\]
- Keys: `sfmMaxFeatureReprojectionError` (default 2.0), camera prior accuracy (defaults 10/10/20 m, so your 0.15 m must be set explicitly), `sfmForceComponentRematch`, `appGroupCalibrationByExif` (default false).\[27\]\[48\]

**Useful trick (inference from docs):** Preview mode "Only tie points computed in the alignment step are used in the mesh calculation."\[49\] So the following runs *before* dense reconstruction and gives RealityScan's own coverage colours per vertex:

`-calculatePreviewModel -calculateQualityColors -exportModel`

**What is missing:** I found no documented way to export the Quality Analysis or misalignment values as numbers per point. Treat them as pictures.

### 5. View-planning rules for redundancy vs coverage

- **Published rules (studies):**
  - Minimal-camera-network work in cultural heritage keeps cameras that preserve coverage and a good B/D, and drops weak-intersection ones.\[50\]
  - Video keyframe-selection literature selects frames for "sufficient baselines… data redundancy, and the avoidance of degeneracy."\[51\]
  - One mapping system adds a keyframe only when less than 65% of the new frame is already explained by the map.\[52\]
- **Common rule across the literature:** each surface point needs roughly 3–5 views, spread over a meaningful angle. Beyond that, extra views add diminishing returns, not damage.
- **No published single number fits a hand-held indoor walk at 15 frames per second.** For your rule, it becomes a grading rule: a patch is "redundant but fine" when it has many views and good angles.

### 6. Calibration grouping, multiple focal lengths, and split components

**Documented:**
- "All images with the same number (other than -1) will share the same calibration parameters after images are aligned." Lens group (distortion) is a separate field from calibration group (focal length, principal point).\[53\]\[54\]
- Registered calibration is "applicable for this input only in the selected component."\[54\]
- Components split when "object texture is weak, there are not enough images or the change in perspective is too high, overlap among images is small."\[55\]
- Epic's tip: align with grouped calibration first, then ungroup and align again to fine-tune.\[28\]

**Why your "one shared lens" run returned 14 focal lengths (inference, ranked):**
1. Calibration is solved *per component*. If the run produced 14 components (or 13 plus leftovers), each carries its own copy of the "shared" focal length. Check the Overview report's component count.
2. Calibration group and lens group were set inconsistently.
3. Video frames carry no reliable EXIF, so "Group by EXIF" may not have grouped them.\[56\] Set the group integer manually.
4. Old components kept stale calibrations. A community expert, not staff, advises deleting components before regrouping.\[57\]

**Why a shared lens costs photos (inference):** one rigid calibration cannot flex to absorb small errors, so frames that disagree get rejected (497 left out). That is a feature for a CLASH test: fewer, more honest placements (4.8 cm median from the path). The cost is coverage, with tie points down 75%.

## The Recommended Litmus Test

### Grid and inputs
- **Grid:** cut the Point-LIO LiDAR map into 25 cm surface patches (walls, floor, ceiling). Give each a centre, a normal, and the LiDAR plane fitted inside it.
- **From RealityScan (CLI):**
  - the sparse cloud with per-point observations (COLMAP-format export is easiest, since it lists which photos see each point)
  - solved camera poses
  - the Registration/Georeferencing report
- **From Point-LIO:** the pose at each frame's timestamp.
- **Tools:** a helper can script this in a few hundred lines of Python. The tie-point-to-LiDAR distance part can be done in CloudCompare (C2M or M3C2) with no code.

### CLASH gauge (worst of two readings)
**C-a: Wall offset.** For tie points in the patch, take the signed distance to the LiDAR plane along the normal.
- Green: median |offset| below 3 cm and 10–90% spread below 4 cm.
- Amber: 3–6 cm.
- Red: above 6 cm, or two separate peaks more than 5 cm apart (the doubled wall).
- How sure: low to medium. These are inference, sized so that your Placing 1 walls (4 cm and 9 cm) land amber and red, and Placing 2 (22–38 cm) is unmistakably red. The lower bound is set by LiDAR map noise, which you should measure on a known flat wall; I have no sourced figure for the Unitree L2/Point-LIO noise.

**C-b: Camera disagreement.** Of the photos that see the patch, the share whose solved position is more than 15 cm from the Point-LIO pose at the same time.
- Green: below 10%.
- Amber: 10–25%.
- Red: above 25%.
- How sure: low. The 15 cm is simply your prior sigma, and the percentages are inference.
- Note: Placing 2's 411 photos over 30 cm should light this up.

**Not in the gauge:** mean reprojection error. Keep it only as a sanity check. Any patch whose observations show a 90th-percentile error above 2 px (RealityScan's own default limit) gets an asterisk.\[27\]

### COVERAGE gauge (geometry-based, so blank walls count)
**V-a: Independent views.** Ray-cast from each solved camera to the patch centre against the LiDAR mesh. Count a view if it is unobstructed, the patch is in frame, and the viewing angle to the wall normal is below about 70°. Then merge views whose directions to the patch differ by less than 5°, because 30 near-identical frames count as about one.
- Green: 5 or more independent views, and the widest pair at least 15° apart.
- Amber: 3–4 views, or widest pair 5–15°.
- Red: 2 or fewer views, or widest pair under 5°.
- How sure: medium. The 3 and 5 counts are published (Agisoft, Pix4D). The 5° merge and the 15° spread are inference bracketed by COLMAP's 1.5°/3° stability limits and MVS practice (about 5° to 10–30°).

**V-b: Anchors (a flag, not a grade).** Count tie points with track length 3 or more in the patch.
- If V-a is green but anchors are near zero, label the patch **"blank but seen."** That is a texture-poor surface, not too few photos. The LiDAR geometry carries the shape, and texturing should still work.
- If anchors are near zero *and* V-a is red, it is genuinely under-photographed.

**Optional sharpness check:** ground sample distance is about 2 × distance × tan(half-FOV) ÷ 1920 px. Decide the mm/px your previs needs and flag patches seen only from far away. No published film-previs threshold exists.

### What each outcome means

| | **Coverage OK** | **Coverage low** |
|---|---|---|
| **Clash low** | **Healthy.** Proceed to dense reconstruction and texturing. | **Too few photos.** Expect holes or thin detail. Re-shoot that area, or accept LiDAR geometry with weaker texture. If it is "blank but seen," it is not a coverage failure. |
| **Clash high** | **Clashing photos.** Fix the placing, not the photo set. Options: tighten the pose priors; use a shared calibration group then ungroup and refine (Epic's tip); add control or tie points on that wall; Force component rematch; compare with Placing 3's grouping. Do not texture yet.\[28\]\[58\] | **Weak region.** The clash is probably caused by thin, small-angle coverage, so the clash reading is unreliable there. Treat it as coverage first (re-shoot, or anchor with control points), then re-grade. |

### Calibrating on your three placings
1. Run both gauges on Placings 1, 2 and 3, and print each as a floor-plan heat map (an unrolled wall strip works well).
2. For each placing, build a cheap tie-point-only Preview mesh with a quick texture, or your fastest render. Mark patches you see as "ghost/doubled," "hole/thin," or "OK." This is your eye as the judge.
3. Check the expected pattern:
   - Placing 2 should be red on CLASH at the 22–38 cm wall.
   - Placing 3 should show COVERAGE red or amber where its 497 frames dropped out, with lower CLASH.
   - Placing 1 should be mostly green, with amber or red at its 9 cm wall.
   If not, the gauge is wrong, not your eye.
4. Slide each threshold until the gauge's red best matches your marks: fewest patches you called ghosted that the gauge called green, then fewest false alarms. Keep the thresholds that work across all three placings, not just one.
5. Freeze the numbers and record them with the RealityScan version (2.1). Re-check them after any RealityScan update, because alignment defaults changed in 2.0.\[40\]

## Caveats

- **Labels used:**
  - "Documented": Epic, Agisoft, Pix4D and COLMAP documentation.
  - "Staff": Epic employees on the forum.
  - "Studies": peer-reviewed papers.
  - "Practitioner": community posts.
  - "Inference": my own reasoning.
- All gauge thresholds are inference unless tied to a named source. No source I found publishes a per-patch ghosting or doubled-wall threshold.
- The LiDAR is the reference, but Point-LIO drift and timestamp offset between camera and LiDAR feed straight into C-b. Check the time sync first, because a constant lag looks like "clash" everywhere.
- RealityScan's heatmaps are qualitative and not exportable as numbers (as far as the docs show). Its misalignment detector can give false positives.\[36\]
- The Sun & Zhang numbers come from a 360° camera in PhotoScan, so they apply only by analogy.\[9\] The forum quotes are staff opinion, not specifications.
- Interpretations of your three placings (why 14 focal lengths, why Placing 2's low error misleads) are reasoned from the documentation, not confirmed by Epic. Verify the component count in the Overview report.

## Sources

1. [Agisoft Metashape User Manual Professional Edition, Version 2.2](https://www.agisoft.com/pdf/metashape-pro_2_2_en.pdf)
2. [Agisoft Metashape User Manual Professional Edition, Version 1.6](https://www.agisoft.com/pdf/metashape-pro_1_6_en.pdf)
3. [Agisoft Metashape User Manual - Standard Edition, Version 2.2](https://www.agisoft.com/pdf/metashape_2_2_en.pdf)
4. [Agisoft Metashape User Manual - Professional Edition, Version 1.7](https://www.agisoft.com/pdf/metashape-pro_1_7_en.pdf)
5. [Sequential Image Alignment](https://forums.unrealengine.com/t/sequential-image-alignment/2757155)
6. [Reality Scan 2 -360 Video Sequence Workflow - Photogrammetry - Epic Developer Community Forums](https://forums.unrealengine.com/t/reality-scan-2-360-video-sequence-workflow/2614898)
7. [Video as an Input - RealityScan Help](https://rshelp.capturingreality.com/en-US/tools/videoimport.htm)
8. [Using two different cameras to scan one object - Photogrammetry - Epic Developer Community Forums](https://forums.unrealengine.com/t/using-two-different-cameras-to-scan-one-object/1371089)
9. [Accuracy Evaluation of Videogrammetry Using A Low-Cost Spherical Camera for Narrow Architectural Heritage: An Observational Study with Variable Baselines and Blur Filters - PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6386977/)
10. [(PDF) Network design considerations for non-topographic photogrammetry](https://www.researchgate.net/publication/243702234_Network_design_considerations_for_non-topographic_photogrammetry)
11. [A platform of network design for close- Range photogrammetry](https://www.researchgate.net/publication/266463918_A_platform_of_network_design_for_close-_Range_photogrammetry)
12. [Image-based 3D modeling: a review - NRC Publications Archive](https://nrc-publications.canada.ca/eng/view/ft/?id=138f3cc3-cbf4-4ee6-ba6f-319f2a08f67c)
13. [First project with a photo camera - Asset Creation - Epic Developer Community Forums](https://forums.unrealengine.com/t/first-project-with-a-photo-camera/2457103)
14. [Can i use a Video as Source ? - World Creation - Epic Developer Community Forums](https://forums.unrealengine.com/t/can-i-use-a-video-as-source/708781)
15. [GitHub - mwtarnowski/colmap-parameters: Some information about parameters and options available in COLMAP - SfM & MVS software. https://colmap.github.io · GitHub](https://github.com/mwtarnowski/colmap-parameters)
16. [Suggested scenario for photo shooting an interior : Helpdesk Portal](https://agisoft.freshdesk.com/support/solutions/articles/31000163324-suggested-scenario-for-photo-shooting-an-interior)
17. [Quality report specifications](https://support.pix4d.com/hc/en-us/articles/202558679-Quality-report-specifications)
18. [Quality Report Help - PIX4Dmapper](https://support.pix4d.com/hc/en-us/articles/202558689)
19. [Agisoft Metashape User Manual - Standard Edition, Version 1.7](https://www.agisoft.com/pdf/metashape_1_7_en.pdf)
20. [Alignment Settings - RealityScan Help](https://rshelp.capturingreality.com/en-US/appbasics/alignsettings.htm)
21. [(PDF) UAV-based Autonomous Image Acquisition with Multi-View Stereo Quality Assurance by Confidence Prediction](https://www.researchgate.net/publication/302377246_UAV-based_Autonomous_Image_Acquisition_with_Multi-View_Stereo_Quality_Assurance_by_Confidence_Prediction)
22. [Visibility-Aware Pixelwise View Selection for Multi-View Stereo Matching](https://arxiv.org/pdf/2302.07182)
23. [Learning-based Multi-View Stereo: A Survey](https://arxiv.org/pdf/2408.15235)
24. [Alignment Quality - RealityScan Help](https://rshelp.capturingreality.com/en-US/tools/alignquality.htm)
25. [Components (Functions and Variables Available in the Reports) - RealityScan Help](https://rshelp.capturingreality.com/en-US/appbasics/reports_fav_components.htm)
26. [Cameras (Functions and Variables Available in the Reports) - RealityScan Help](https://rshelp.capturingreality.com/en-US/appbasics/reports_fav_cameras.htm)
27. [Keys and Values](https://dev.epicgames.com/documentation/realityscan/keys-and-values?lang=en-US)
28. [Camera Settings - RealityScan Help](https://rshelp.capturingreality.com/en-US/appbasics/camerasettings.htm)
29. [L2M-Reg: Building-level Uncertainty-aware Registration of Outdoor LiDAR Point Clouds and Semantic 3D City Models](https://arxiv.org/pdf/2509.16832)
30. [COMPARING THE PERFORMANCE OF POINT CLOUD REGISTRATION METHODS](https://isprs-archives.copernicus.org/articles/XLII-4-W9/11/2018/isprs-archives-XLII-4-W9-11-2018.pdf)
31. [Analyses · tyson-swetnam/srer-wgew Wiki · GitHub](https://github.com/tyson-swetnam/srer-wgew/wiki/Analyses)
32. [CrossFit-GS: Out-of-Fold Pose Estimation for COLMAP-Free 3D Gaussian Splatting](https://arxiv.org/pdf/2610.28190)
33. [COLMAP-Free 3D Gaussian Splatting](https://arxiv.org/pdf/2312.07504)
34. [Reports - RealityScan Help](https://rshelp.capturingreality.com/en-US/appbasics/reports.htm)
35. [SAIL-Recon: Large SfM by Augmenting Scene Regression with Localization](https://arxiv.org/pdf/2508.17972)
36. [Advanced Quality Analysis - RealityScan Help](https://rshelp.capturingreality.com/en-US/tools/inspection.htm)
37. [Quality Analysis - RealityScan Help](https://rshelp.capturingreality.com/en-US/tools/qualityanalysis.htm)
38. [Quality Analysis Tool](https://dev.epicgames.com/community/learning/tutorials/Y59o/realityscan-quality-analysis-tool)
39. [Epic Games RealityScan - ArcTron](https://arctron.de/products/realitycapture-en)
40. [RealityScan 2.0 Release Notes](https://dev.epicgames.com/community/learning/tutorials/XY9J/realityscan-2-0-release-notes)
41. [RealityScan 2.1](https://dev.epicgames.com/documentation/realityscan/realityscan-2-1)
42. [Model Tools - RealityScan Help](https://rshelp.capturingreality.com/en-US/tutorials/commandline_3.htm)
43. [Available Functions (ComponentFunctionSet)](https://dev.epicgames.com/documentation/realityscan/available-functions-componentfunctionset?lang=en-US)
44. [Available Functions (CameraErrorsExportFunctionSet)](https://dev.epicgames.com/documentation/realityscan/available-functions-cameraerrorsexportfunctionset?lang=en-US)
45. [Alignment Commands - RealityScan Help](https://rshelp.capturingreality.com/en-US/tutorials/commandline_1.htm)
46. [All Commands](https://dev.epicgames.com/documentation/realityscan/all-commands)
47. [List of All CLI Commands - RealityScan Help](https://rshelp.capturingreality.com/en-US/appbasics/allcommands.htm)
48. [Keys and Values - RealityScan Help](https://rshelp.capturingreality.com/en-US/tutorials/setkeyvaluetable.htm)
49. [Map Wizard - RealityScan Help](https://rshelp.capturingreality.com/en-US/tools/mapwiz.htm)
50. [Minimal Camera Networks for 3D Image Based Modeling of Cultural Heritage Objects](https://doi.org/10.3390/s140405785)
51. [Optimal keyframe selection algorithm for three-dimensional reconstruction in uncalibrated multiple images](https://www.researchgate.net/publication/243484257_Optimal_keyframe_selection_algorithm_for_three-dimensional_reconstruction_in_uncalibrated_multiple_images)
52. [iMAP: Implicit Mapping and Positioning in Real-Time](https://arxiv.org/pdf/2103.12352)
53. [Camera Priors - RealityScan Help](https://rshelp.capturingreality.com/en-US/appbasics/camerasettings_priors.htm)
54. [Selected Input - RealityScan Help](https://rshelp.capturingreality.com/en-US/appbasics/selectedinputs.htm)
55. [Merging Components - RealityScan Help](https://rshelp.capturingreality.com/en-US/tutorials/mergecomponents.htm)
56. [(PDF) Video frame extraction for 3D reconstruction](https://www.researchgate.net/publication/313120943_Video_frame_extraction_for_3D_reconstruction)
57. [Proper workflow to solve misaligned cameras? - Asset Creation - Epic Developer Community Forums](https://forums.unrealengine.com/t/proper-workflow-to-solve-misaligned-cameras/707580)
58. [How to Put Together More Components?](https://dev.epicgames.com/community/learning/tutorials/wdej/realityscan-how-to-put-together-more-components)
