# REALITYSCAN TOOL INVENTORY v1 (January 1, 2027, 8:30 PM)

Made from RealityScan's own command list and key list, checked against the ledger (2,803 lines), Master 125, the tally v7 and 21 command files of December 27 to January 1. NEVER USED means no use on XMAS was found in those; it is not proof. Exact names must be read again on RealityScan's page before a run. WORKED means it did its job here; it is not his PASS.

**Rule from now on:** no tool is called new or unused until it has been looked up here, in the ledger and in the Masters. Each run changes its row.

| State | Count |
|---|---|
| WORKED | 14 |
| RUN, NO VERDICT | 17 |
| NO GAIN OR FAILED | 8 |
| NEVER USED | 29 |
| DOES NOT APPLY | 3 |

## 1. Cameras

| Tool | RealityScan's name | State | What the record says | Fault it could fix |
|---|---|---|---|---|
| Align, lens per photo | `-align; inpCalibrationGroup=-1` | **WORKED** | B stands on it (December 29): 3,414 photos placed. 75 photos left out | Every other step stands on this |
| Align, one shared lens | `inpCalibrationGroup=1` | **NO GAIN OR FAILED** | December 29: the placing broke into 57 pieces (GF-41) |  |
| Trajectory (the L2 gives each photo its place) | `Import Trajectory` | **WORKED** | In every XMAS placing. Gives the place, not the direction |  |
| Misalignment detection | `Quality Analysis > Advanced` | **NEVER USED** | Tried December 31, stopped before a reading | Ghosts, doubled cuffs, turned photos |
| Camera relations; point uncertainty | `Quality Analysis > Advanced` | **NEVER USED** |  | Groups of photos weakly tied together |
| Force component rematch | `sfmForceComponentRematch` | **NEVER USED** | On record only as switched off | Ghosts, the seven turned photos |
| Control points by hand | `-importControlPointsMeasurements` | **NEVER USED** | Used on an older room, never on XMAS | Ghosts the rematch misses |
| Measured distance between two points | `-defineDistance` | **NEVER USED** |  | True size |
| A direction for each photo | `sfmCameraPriorAccuracyYaw / Pitch / Roll; inpPose` | **NEVER USED** |  | Turned photos |
| How hard the photo places are held | `sfmCameraPriorWeight; sfmCameraPriorAccuracyX / Y / Z` | **NEVER USED** | 0.15 m is set at import; the hardness was never varied | Drift, small doubles |
| Detector sensitivity | `sfmDetectorSensitivity` | **NEVER USED** |  | Dark and plain areas |
| More features per photo | `sfmMaxFeaturesPerImage; PerMpx; sfmPreselectorFeatures` | **NEVER USED** |  | Dark and plain areas |
| Image overlap setting | `sfmImagesOverlap` | **NEVER USED** |  | Weak ties between photos |
| Reprojection error limit | `sfmMaxFeatureReprojectionError` | **RUN, NO VERDICT** | Set to 3 in the old chain; not varied on XMAS | Loose matches |
| Another lens model | `sfmDistortionModel` | **NEVER USED** | Model 2 used on December 29; no other tried | Bent straight edges |
| Use a mask when placing | `inpMaskOpts 1 or 3` | **NEVER USED** | AI masks black out 98.6 %: not with those | Window glare in the matching |
| Lidar or photo as the feature source | `-setFeatureSource` | **NEVER USED** |  | Not known here |
| Merge components | `-mergeComponents` | **DOES NOT APPLY** | B is one component |  |
| Detect printed markers | `-detectMarkers` | **DOES NOT APPLY** | No markers in the room |  |

## 2. Shape

| Tool | RealityScan's name | State | What the record says | Fault it could fix |
|---|---|---|---|---|
| High detail | `-calculateHighModel` | **WORKED** | The setting of B and of the chair |  |
| Normal detail | `-calculateNormalModel` | **RUN, NO VERDICT** | December 26, whole room; High is used since |  |
| Box set in the same run | `-setReconstructionRegion; -scaleReconstructionRegion` | **WORKED** | Canon |  |
| Near photos only for the surface | `-enableMeshing` | **WORKED** | Took the blob off the chair (GP-15) | Blobs |
| Blurry photos kept out of the surface | `-enableMeshing false` | **NO GAIN OR FAILED** | December 27 (GF-20) |  |
| LiDAR in the surface | `scans on for meshing` | **RUN, NO VERDICT** | Build A had it, he picked B without it. Walls and rooms stay open by his canon | Bumpy walls, ceiling |
| AI masks | `-generateAIMasks` | **WORKED** | January 1: the chair stands free of the wall; skipped the chair in 343 of 622 photos | Objects fused to a wall |
| Masks from a model | `-generateMaskFromMesh` | **NO GAIN OR FAILED** | December 28: the model had no legs (GF-24). The cleaned chair is a better source | Objects fused to a wall |
| Our own masks | `<photo>.mask.png` | **NEVER USED** |  | Window glass |
| Brightened copies for the shape | `-setImagesLayer geometry` | **RUN, NO VERDICT** | December 31: built, paint failed, he has not seen it | Dark wood, leather |
| Smoothing in the build, lowered | `mvsSmoothingWeight 0.5` | **NO GAIN OR FAILED** | December 28 (GF-27) |  |
| Smoothing in the build, raised | `mvsSmoothingWeight above 1.5` | **NEVER USED** |  | Bumpy walls |
| Noise filter, lowered | `mvsDefaultNoiseFactor; mvsLowTextureNoiseFactor` | **NO GAIN OR FAILED** | December 28 (GF-29) |  |
| Noise filter for plain areas, raised | `mvsLowTextureNoiseFactor above 2.0` | **NEVER USED** |  | Bumpy walls, ceiling |
| More points on plain or dark areas | `mvsLowTextureGroupingFactor below 0.25` | **NEVER USED** |  | Dark bag, black jug |
| Grouping factor | `mvsDefaultGroupingFactor` | **RUN, NO VERDICT** | 2.0 in the old chain; default since |  |
| Filter radius and strength | `mvsFilteringRadius; mvsFilteringStrength` | **NEVER USED** |  | Noise, stray bits |
| Detail decimation; blending start | `mvsDecimationFactor; mvsAdaptiveBlendingStart` | **NEVER USED** |  | Not known here |
| No filler skin from the start | `MvsGeometryMarginStyle` | **NEVER USED** |  | Spikes, flaps |
| Older depth engine | `MvsDepthMapsLibVersion 0` | **NO GAIN OR FAILED** | December 28 (GF-30) |  |
| Clear the cache first | `-clearCache` | **WORKED** | Needed when the shape pictures change |  |

## 3. Cleaning

| Tool | RealityScan's name | State | What the record says | Fault it could fix |
|---|---|---|---|---|
| Marginal triangles (filler skin) | `-selectMarginalTriangles` | **WORKED** | In every build; flaps and spikes survive it | Filler |
| Large triangles, relative | `-selectLargeTrianglesRel` | **RUN, NO VERDICT** | Halo: no gain (GF-26). Chair spikes: took most, and 26 good ones | Spikes |
| Large triangles, exact size | `-selectLargeTrianglesAbs` | **NEVER USED** |  | Spikes, flaps |
| Largest piece only | `-selectLargestModelComponent` | **RUN, NO VERDICT** | December 26, whole room | Floaters |
| Lasso, Rect, Box by hand | `SCENE 3D > TOOLS` | **WORKED** | January 1, his hand: clean edges, one leg cut through | Teeth on an outline |
| Clipping box | `SCENE 3D > VIEW` | **NEVER USED** |  | Protects what lies behind a lasso |
| Cut by box | `-cutByBox` | **RUN, NO VERDICT** | December 28: a box too large took the curtain (GF-31); a footprint cut held (GP-17) | Taking an object out |
| Close Holes | `-closeHoles` | **RUN, NO VERDICT** | December 26, whole room. Never on a picked area | Gaps in the mantel |
| Smooth | `-smooth` | **RUN, NO VERDICT** | December 26, whole room. Never on a picked area | Bumpy strips |
| Simplify | `-simplify` | **RUN, NO VERDICT** | December 26, whole room | Flat walls |
| Clean Model | `-cleanModel` | **RUN, NO VERDICT** | December 26, whole room | Small defects |
| Check Topology | `MESH & COLOR > Analyze` | **NEVER USED** |  | Counts the holes |

## 4. Paint

| Tool | RealityScan's name | State | What the record says | Fault it could fix |
|---|---|---|---|---|
| Mosaicing | `txtStyle` | **WORKED** | His pick, December 31 | Soft paint |
| Visibility-based | `txtStyle` | **RUN, NO VERDICT** | B as first built |  |
| Photo-consistency | `txtStyle` | **RUN, NO VERDICT** | Set aside by his word; fewer faults than Mosaicing in two of four views | Mismatched patches |
| Blend: Linear or Multi-band | `txtMethod` | **NEVER USED** | Always Multi-band | Patchy brightness |
| Photo weights by sharpness | `-setWeightInTexturing` | **RUN, NO VERDICT** | December 26, whole room; his eye still owed | Soft paint |
| Photo weights by distance | `-setWeightInTexturing` | **NEVER USED** |  | Soft paint |
| Masks off for the paint, on for the shape | `inpMaskOpts 2` | **RUN, NO VERDICT** | Chair takes of December 28; not yet on the clean chair | Blurry chair |
| Correct colours | `-correctColors; MvsDoCorrectColors` | **NO GAIN OR FAILED** | December 10: failed twice (GF-37). Never tried on XMAS | Patchy brightness |
| Reproject Texture | `-reprojectTexture` | **NEVER USED** |  | Keeps the paint after a cut or a smooth |
| Fixed texel size | `unwrapStyle; unwrapFixedTexelSize` | **WORKED** | B 1.83 mm. "Optimal" gave the chair 5.7 mm |  |
| Long triangles to one texel | `unwrapLargeTriangleRemovalThr` | **NEVER USED** | Left at RealityScan's own value | Smears on long triangles |
| Fill unpainted parts | `txtFillInUntextoredParts` | **RUN, NO VERDICT** | Left on. Off would show what no photo reached | Hidden gaps |
| 16-bit paint | `MvsGeometryTexturingDoHdr` | **NO GAIN OR FAILED** | December 27: crashed (GF-22) |  |
| 16-bit photos |  | **NEVER USED** | Our camera gives 8-bit | Little expected |

## 5. Checks and hand-over

| Tool | RealityScan's name | State | What the record says | Fault it could fix |
|---|---|---|---|---|
| Quality map | `-calculateQualityTexture; -calculateQualityColors` | **NEVER USED** |  | Where good views are missing |
| Render from each photo's camera | `-exportSelectedCamerasSnapshots` | **WORKED** | Feeds the fault finder |  |
| Import a model | `-importModel` | **WORKED** | January 1, 8:17 PM: works with ONE material and ONE picture; two are refused | Bringing Blender's work back |
| Export a model | `-exportSelectedModel` | **WORKED** |  |  |
| Ortho views, cross sections, 3D tiles, classification |  | **DOES NOT APPLY** | Survey and map tools |  |
