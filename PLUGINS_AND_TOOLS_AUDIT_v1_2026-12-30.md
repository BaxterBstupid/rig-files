# What we have and have not used (audit, December 30, 2026, 9 PM)

**For the working chat, from the tally chat. A list, not a GO.** Read from the ledger (2,593 lines), Master 123, the tally and what is installed tonight. The operator's canon: "we use all Reality Scans utilities... We use RS and then try a build."

## A. Use these next
| # | Tool | State | Where it helps now |
|---|---|---|---|
| 1 | **Quality Analysis, Advanced: misalignment detection** (RealityScan) | Never run. On our open list since December 26 | Marks cameras RealityScan itself judges misplaced. The witness we lacked for build C. Window only: his hand. Save nothing |
| 2 | **turn_check_v1.py** (ours, new) | Tested on the 12-24 placing and on a planted fault | After EVERY placing: do the photos point where the LiDAR's path says? Run it on B's placing first |
| 3 | **Mesh quality paint:** `-calculateQualityTexture` | Never run | Shows where too few photos see the surface. By a line, no window |
| 4 | **Mosaicing paint** | Never run | Step 1 of the course |
| 5 | **Control points** on XMAS | Used on an older room, never on XMAS | Step 2. The measurement import command is already in our record: `importControlPointsMeasurements` |
| 6 | **Image layers:** `-setImagesLayer <file> <type>` | Never run | Step 3. Our record lists it as a command that sets a layer on photos in a project, so the placing may be able to stay. Prove it on a copy |
| 7 | **Hand masks** for mirror and window | Never run | Step 4, with the GF-24 warning |

## B. Blender's connection to Claude (on Shadow)
- **Used:** December 28, for the chair (takes 10 to 12). It answers tonight.
- **Not used, or no sign of it in the ledger:**
  - Blender's own manual and Python guide, searchable from the chat. Look a tool up there BEFORE writing a script.
  - Looking through a photo's own camera in Blender, with the photo behind the model, to place legs and edges by eye. GF-33 was a part placed by guess.
  - UV Project from our placed cameras: up to ten cameras at once, each face takes the one that faces it best. A way to paint the bag or a wall from chosen photos.
  - Pictures of Blender's window, so the operator sees the work before anything is exported.
- **Before it is used:** Blender open on Shadow, a new file name, nothing saved over.

## C. The Unreal plug-in
- **Installed, never connected.** Unreal has been driven by Python files typed in its Cmd box.
- It needs two plug-ins turned on inside Unreal (ModelContextProtocol and AllToolsets), Unreal open, and its server started. Our record also ties it to Unreal 5.9; Shadow runs 5.8.2. Not checked on 5.8.2.
- **Not now.** Set it up when the corner has passed and goes to Unreal.

## D. The engineering plug-in
| Skill | Used | Opportunity |
|---|---|---|
| debug, code-review, tech-debt, system-design, incident-response | Yes | Keep: debug after every FAIL |
| **deploy-checklist, testing-strategy** | Named once each | **Before every run:** a control for each new check. A planted fault would have shown that the placing check could not see a turn |
| architecture | No sign | One page when a route changes, such as "place the whole walk" |

## E. GitHits (open-source code search)
- No sign of use. Worth one search when step 2 or 3 needs a tool: marking the same point in many photos, or making masks from our cameras. Public code only; none of our photos or files go to it.

## F. Leave alone
| Plug-in | Why |
|---|---|
| Image Enhancer (MegaScenes) | **His ruling, December 16: off the table.** Not connected |
| Meshy (makes 3D models) | It invents shapes; ours are measured. It sends photos to an outside service. Only his word could bring it in, for a stand-in object |
| GitKraken | Fails to start on Shadow (it needs a missing program, npx). GitHub already works without it |
| Synthflow, WalkMyPlan | Phone agents and floor plans. Nothing to do with this |

## G. Not used, and right not to
AI masking, Masking from Mesh (GF-24), thinning, sorting by blur (GF-20), 16-bit, another lens model.

## The habit from now on
1. **Before a step:** say which tool in A to E could help, and use it or say why not.
2. **After a placing:** marks, turn check, misalignment detection.
3. **After a FAIL:** the tally first, then debug, then a proposal.
4. **When a tool is used:** one ledger line, so this list stays true.
