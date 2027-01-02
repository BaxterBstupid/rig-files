# REALITYSCAN TOOLS, THE FULL LIST v2 (January 1, 2027, evening)

**His word:** "when I ask if we know all the tools, I mean all the tools."

**List v1 was not all the tools.** It had 71 rows and named 34 of 208 commands and 29 of 99 settings. v1 still holds the verdict on each tool it names; this page adds everything it left out.

## 1. The count

- **Commands:** 208 on RealityScan's own page. 64 are in our files or ledger, 10 are named in the Masters only, 134 were not found.
- **Settings:** 99 on RealityScan's own page. 28 are in our files or ledger, 5 are named in the Masters only, 66 were not found.
- **How it was counted:** each name was searched for in 195 files of the repo and the session, the whole ledger (2,808 lines) and Master 125. "In our files or ledger" means the name occurs; it does not prove a run. "NOT FOUND" is not proof of never used: work done by hand in RealityScan's window leaves no command name.
- **Most of the unfound ones are housekeeping** (file handling, maps and survey, running several copies).

## 2. Left out of v1, and may help this project (none has been tried for the use named; each is an experiment, not a cure)

| Part | RealityScan's name | What it does | What it could help with here |
|---|---|---|---|
| Level the model | `setCamerasGravityDirection` | Turns the model so the cameras agree with gravity. Needs gravity written in each photo's XMP | The corner leans about 2.7 degrees |
| Level the model | `setGroundPlaneFromReconstructionRegion` | Sets the model on the grid by the box | The lean. Check what it does to the coordinates before use |
| Cameras | `lockPoseForContinue; inpPose 3 (Locked); inpPosePriorRelative` | Holds good photos where they are while others are placed again | The 84 shifted photos, without disturbing the good ones |
| Cameras | `update` | Moves a whole component to fit control points, without bending it | After control points are set |
| Cameras | `selectMeasurementByError; deleteControlPointMeasurement` | Finds and removes the worst control point marks | Cleaning up control points |
| Cameras | `setPriorLensGroup` | Photos share one lens distortion | A bent edge that comes from the lens |
| Cameras | `sfmCameraPriorWeightOrientation` | How hard the given direction is held (missing from list v1; what it does is read from its name) | Turned photos |
| Cameras | `sfmImageDownscaleFactor; sfmFeatureDetectionQuality` | The photo size and quality used when looking for matching details | Dark and plain areas |
| Surface | `setDownscaleForDepthMaps` | Sets the detail per photo, for selected photos only | Close, sharp photos at full size; far ones lighter |
| Surface | `mvsMinSampleDistance` | Smallest spacing between surface points (read from its name) | Fine parts such as chair legs; noise |
| Surface | `rotateReconstructionRegion; offsetReconstructionRegion; moveReconstructionRegion` | Turns and moves the box | A box that follows the mantel, which stands at an angle to the axes |
| Surface | `setReconstructionRegionOnCPs; setReconstructionRegionByDensity` | A box set from control points, or round the densest part | One object boxed closely |
| Cleaning | `selectTrianglesInsideReconReg; selectTrianglesOutsideReconReg` | Picks every triangle inside or outside the box, by a line | Halo, flaps and scraps, cut with no hand work |
| Cleaning | `dtmClassify; selectClass; selectVerticesOfSelectedClass` | Sorts the surface into named classes and picks one | Made for ground survey; may be little use indoors |
| Paint | `enableColorNormalization; enableColorNormalizationReference` | Evens the colours, with chosen photos kept as the standard | Patchy brightness |
| Paint | `calculateVertexColors` | Colours the points without a picture | A quick look |
| Checks | `exportMapsAndMask` | Writes the depth map, normal map and mask of each photo | Shape compared photo by photo; the next step for the fault finder |
| Checks | `renderMeshFromCustomPositionLookAt; renderMeshFromCustomPositionYPR` | Draws the model from any place | Views no photo took, where a bent shape shows |
| Photos | `importHDRimages` | Takes HDR photos | For a later capture; our camera gives 8-bit |

## 3. Every command and every setting


### COMMANDS


**Project and images**

- in our files or ledger (17): `-headless`, `-newScene`, `-load`, `-save`, `-start`, `-addFolder`, `-importLaserScan`, `-importImageSelection`, `-selectImage`, `-selectAllImages`, `-deselectAllImages`, `-generateAIMasks`, `-exportMasks`, `-setImagesLayer`, `-clearCache`, `-execRSCMD`, `-quit`
- named in the Masters only (1): `-removeImageLayer`
- NOT FOUND in our record (13): `-hideUI`, `-showUI`, `-unlockPPIProject`, `-add`, `-importVideo`, `-importLeicaBlk3D`, `-importLaserScanFolder`, `-importHDRimages`, `-addImageWithCalibration`, `-invertImageSelection`, `-removeCalibrationGroups`, `-setImageLayer`, `-importCache`

**Selected photos**

- in our files or ledger (9): `-enableAlignment`, `-enableMeshing`, `-enableTexturingAndColoring`, `-setWeightInTexturing`, `-setDownscaleForDepthMaps`, `-setConstantCalibrationGroups`, `-lockPoseForContinue`, `-setPriorLensGroup`, `-editInputSelection`
- NOT FOUND in our record (6): `-setFeatureSource`, `-enableColorNormalizationReference`, `-enableColorNormalization`, `-enableInComponent`, `-setCalibrationGroupByExif`, `-setPriorCalibrationGroup`

**Running several copies**

- in our files or ledger (1): `-delegateTo`
- named in the Masters only (1): `-waitCompleted`
- NOT FOUND in our record (6): `-setInstanceName`, `-getStatus`, `-pauseInstance`, `-unpauseInstance`, `-abortInstance`, `-execRSCMDIndirect`

**Cameras (alignment)**

- in our files or ledger (5): `-align`, `-mergeComponents`, `-selectComponent`, `-selectMaximalComponent`, `-importControlPointsMeasurements`
- named in the Masters only (1): `-update`
- NOT FOUND in our record (39): `-draft`, `-detectFeatures`, `-exportXMP`, `-exportXMPForSelectedComponent`, `-importComponent`, `-importBundler`, `-importColmap`, `-exportLatestComponents`, `-setMinComponentSize`, `-exportSelectedComponentDir`, `-exportSelectedComponentFile`, `-exportRegistration`, `-exportUndistortedImages`, `-exportSTMap`, `-exportSparsePointCloud`, `-selectComponentWithLeastReprojectionError`, `-renameSelectedComponent`, `-deleteSelectedComponent`, `-deleteComponent`, `-deleteAllComponents`, `-importFlightLog`, `-importGroundControlPoints`, `-editControlPointSelection`, `-listControlPoints`, `-selectControlPoint`, `-invertControlPointSelection`, `-renameControlPoint`, `-renameSelectedControlPoint`, `-deleteControlPoint`, `-selectMeasurementByError`, `-selectMeasurementByIndex`, `-deleteControlPointMeasurement`, `-exportGroundControlPoints`, `-exportControlPointsMeasurements`, `-defineDistance`, `-editConstraintSelection`, `-deleteConstraint`, `-detectMarkers`, `-setCamerasGravityDirection`

**Surface (reconstruction)**

- in our files or ledger (6): `-setReconstructionRegionAuto`, `-setReconstructionRegion`, `-scaleReconstructionRegion`, `-exportReconstructionRegion`, `-calculateNormalModel`, `-calculateHighModel`
- NOT FOUND in our record (9): `-resetGround`, `-setGroundPlaneFromReconstructionRegion`, `-setReconstructionRegionOnCPs`, `-setReconstructionRegionByDensity`, `-moveReconstructionRegion`, `-rotateReconstructionRegion`, `-offsetReconstructionRegion`, `-calculatePreviewModel`, `-continueModelCalculation`

**Model tools**

- in our files or ledger (21): `-selectModel`, `-duplicateSelectedModel`, `-renameSelectedModel`, `-unwrap`, `-calculateTexture`, `-calculateQualityTexture`, `-simplify`, `-smooth`, `-closeHoles`, `-cleanModel`, `-selectMarginalTriangles`, `-selectLargeTrianglesRel`, `-selectLargestModelComponent`, `-invertTrianglesSelection`, `-removeSelectedTriangles`, `-cutByBox`, `-exportSelectedModel`, `-importModel`, `-exportReport`, `-generateMaskFromMesh`, `-exportSelectedCamerasSnapshots`
- named in the Masters only (6): `-correctColors`, `-reprojectTexture`, `-calculateQualityColors`, `-exportModel`, `-exportCameraSnapshots`, `-renderMeshFromCustomPositionYPR`
- NOT FOUND in our record (33): `-deleteSelectedModel`, `-calculateVertexColors`, `-calculatePreviewVertexColors`, `-selectTrianglesInsideReconReg`, `-selectTrianglesOutsideReconReg`, `-selectLargeTrianglesAbs`, `-deselectModelTriangles`, `-exportModelToZip`, `-calculateOrthoProjection`, `-selectOrthoProjection`, `-editOrthoProjectionSelection`, `-exportOrthoProjection`, `-calculateCrossSections`, `-exportCrossSections`, `-renameCrossSections`, `-selectCrossSections`, `-computeContours`, `-exportContours`, `-renameContours`, `-selectContours`, `-exportShapes`, `-importShapesToSelectedOrtho`, `-importShapesToOrtho`, `-selectShape`, `-addShapeToSelection`, `-printReport`, `-exportMapsAndMask`, `-exportLod`, `-export3dTiles`, `-renderMeshFromCustomPositionLookAt`, `-renderMeshFromCustomGridPositionYPR`, `-renderMeshFromCustomGridPositionLookAt`, `-uploadToSketchfab`

**Classification (ground, walls, plants as named classes)**

- NOT FOUND in our record (21): `-dtmClassify`, `-selectClassification`, `-renameSelectedClassification`, `-transferClassification`, `-exportClassificationSettings`, `-importClassificationSettings`, `-overrideSelectedVertices`, `-selectClass`, `-deselectClass`, `-renameSelectedClass`, `-setSelectedClassAsGroundForDTM`, `-setSelectedClassAsGroundForExport`, `-setSelectedClassLasFormat`, `-selectVerticesOfSelectedClass`, `-selectClassificationFormat`, `-renameSelectedClassificationFormat`, `-exportSelectedClassificationFormat`, `-exportClassificationFormat`, `-importClassificationFormat`, `-colorModelBySelectedClassification`, `-deleteSelectedClassification`

**Settings and errors**

- in our files or ledger (5): `-set`, `-silent`, `-tag`, `-stdConsole`, `-exportGlobalSettings`
- named in the Masters only (1): `-preset`
- NOT FOUND in our record (7): `-reset`, `-writeProgress`, `-printProgress`, `-disableOnlineCommunication`, `-importGlobalSettings`, `-setProjectCoordinateSystem`, `-setOutputCoordinateSystem`

### SETTINGS


**Program**

- in our files or ledger (2): `appCacheLocation`, `appQuitOnError`
- named in the Masters only (1): `appMaxPointsToDisplay`
- NOT FOUND in our record (20): `appIncSubdirs`, `appLog`, `operationLog`, `appAutoSaveMode`, `appAutoSaveCliHandling`, `appCacheCustomLocation`, `appAutoClearCache`, `appCacheImageMetadata`, `allowReadOnly`, `appThemeZoom`, `appUIAnim`, `UserInterfaceLanguageId`, `appGroupCalibrationByExif`, `appCopyImportedComponentsToCache`, `appIgnoreExifGPS`, `appProcessActionTime`, `appProcessAction`, `appProcessExecCmd`, `appQuitOnReset`, `suppressErrors`

**Cameras**

- in our files or ledger (4): `sfmMaxFeatureReprojectionError`, `sfmEnableCameraPrior`, `sfmForceComponentRematch`, `sfmMergeGeoreferencedComponents`
- NOT FOUND in our record (26): `sfmFeatureDetectionQuality`, `sfmMaxFeaturesPerMpx`, `sfmMaxFeaturesPerImage`, `sfmImagesOverlap`, `sfmImageDownscaleFactor`, `sfmCameraPriorAccuracyX`, `sfmCameraPriorAccuracyY`, `sfmCameraPriorAccuracyZ`, `sfmCameraPriorWeight`, `sfmCameraPriorAccuracyYaw`, `sfmCameraPriorAccuracyPitch`, `sfmCameraPriorAccuracyRoll`, `sfmCameraPriorWeightOrientation`, `sfmControPointImageMeasAccuracy`, `sfmControlPointXAccuracy`, `sfmControlPointYAccuracy`, `sfmControlPointZAccuracy`, `sfmDefinedDistanceAccuracy`, `sfmImagesOverlapDraftMode`, `sfmImageDownscaleFactorDraftMode`, `sfmFinalModelOptimizationDraftMode`, `sfmAutoReconRegionAfterAlignment`, `sfmPreselectorFeatures`, `sfmDetectorSensitivity`, `sfmDistortionModel`, `lisPreferImagesAsFeatureSource`

**Surface**

- in our files or ledger (5): `MvsDepthMapsLibVersion`, `mvsSmoothingWeight`, `mvsDefaultGroupingFactor`, `mvsDefaultNoiseFactor`, `mvsLowTextureNoiseFactor`
- named in the Masters only (2): `mvsNormalDownscaleFactor`, `mvsLowTextureGroupingFactor`
- NOT FOUND in our record (15): `mvsPreviewDownscaleFactor`, `mvsMinSampleDistanceLaserScan`, `mvsMaxSampleDistanceLaserScan`, `mvsMinIntensityLaserScan`, `MvsGeometryGpuAccel`, `MvsGeometryMarginStyle`, `mvsMinSampleDistance`, `mvsPreviewMeshStrategy`, `mvsPreviewMaxVetrexCountInModel`, `mvsMaxVertexCountInPart`, `mvsDecimationFactor`, `mvsAdaptiveBlendingStart`, `mvsFilteringRadius`, `mvsFilteringStrength`, `mvsImportMaxTrianglesPerPart`

**Paint**

- in our files or ledger (17): `unwrapMaxTexResolution`, `unwrapStyle`, `unwrapFixedTexelSizeType`, `unwrapFixedTexelSize`, `txtImportDefaultTexResolution`, `txtMethod`, `colStyle`, `ImageLayerForColoring`, `txtStyle`, `ImageLayerForTexturing`, `txtImageDownscaleTexture`, `txtImageDownscaleColor`, `txtFillInUncoloredParts`, `txtRecolorAfterTexturing`, `MvsDoCorrectColors`, `MvsIgnoreCorrectColors`, `MvsGeometryTexturingDoHdr`
- named in the Masters only (2): `unwrapLargeTriangleRemovalThr`, `txtFillInUntextoredParts`
- NOT FOUND in our record (5): `unwrapGutter`, `unwrapMinTexResolution`, `unwrapMaximalTexCount`, `unwrapMinTexelSize`, `unwrapMaxTexelSize`

## 4. Sources and limits

Read January 1, 2027, 9:1x PM: https://rshelp.capturingreality.com/en-US/appbasics/allcommands.htm (commands), https://rshelp.capturingreality.com/en-US/tutorials/setkeyvaluetable.htm (settings). Both were read through a summarising tool, so each spelling is checked on the live page before it goes into a run. The settings of a single photo, control point or constraint have their own page (https://rshelp.capturingreality.com/en-US/tutorials/editselectioncommand.htm), read only in part. Buttons that exist only in the window (Lasso, Clipping box, Misalignment detection, Check Topology) have no command; they are in list v1 as far as known.
