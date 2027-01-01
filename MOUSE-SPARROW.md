# House mouse and house sparrow visual study

## Build 1.1.0.4 · collision surfaces for all ground wildlife

This decision supersedes the garage calibration below. The user chose the physical surface supplied by the map or building as the reference for the house mouse, pied wagtail, robin and all four house sparrow slots. Remove the 22 mm exception entirely. A mismatch between a decorative mesh and its collision can cause visible clipping or hovering. Fixing that mismatch belongs to the asset. Keep the existing models, anatomical rest heights, visit timers, raptor controller and visual-only scope.

Take a centre hit on the eligible floor or perch. Four nearby hits at 33 mm in the two horizontal axes establish the local slope. The mouse also checks support under its trailing tail. Reject missing, wet, trigger, stepped or steep support. Treat two coplanar colliders meeting under one animal as a continuous surface. Before committing, check destinations, ground starts and intermediate running samples. Repeat checks at the current location on running updates and at touchdown. While idle, refresh both the point and slope on the existing 160 ms support check. The samples are local approximations and cannot rule out every sub-centimetre feature between rays.

Set the root's forward vector tangent to the support and its up vector perpendicular to it. Use the model's perpendicular leg height of 21 mm for the mouse, 49.5 mm for the wagtail and 47.5 mm for the others. Keep the existing hop arc above the current collision height and blend endpoint slopes during the hop. Flight does not snap to terrain. No surface-specific data is persisted.

For runs, compare the rise between adjacent support points with their average gradient. Sample their connecting line at intervals of at most 50 mm to catch intermediate strips. Reject deviations over 1.5 mm and let the existing choice of routes try again. These additional checks take place when planning a run. For hops, compare successive physical heights independently of the airborne path used for obstacle checks.

### Engine contracts rechecked before development

Paths relative to ../References/Fs dataS 1.25 files/scripts_decompiled. The local game log reports 1.26.0.0. The reference label does not guarantee that version. No new engine API is required.

- BaseMission.lua 821–828 invokes mod update(dt) following the vehicle update. scripts/FieldWildlife.lua passes the yard controller its current time and position. Yard:update runs survey and visits before Yard:tick, which resolves support before posing the root, body and limbs.
- FSBaseMission.lua 2660–2665 probes ground with getTerrainHeightAtWorldPos(g_terrainNode,x,0,z) and RaycastUtil.raycastClosest(x,y,z,0,-1,0,distance,mask). utils/RaycastUtil.lua 11–31 clears the prior hit and synchronously returns id,x,y,z,distance. CollisionFlag.lua 62–65 and 197–222 define the group check and terrain, static, building, road and water flags. field/FieldGroundSystem.lua 552–567 reads getValueAtWorldPos(layer,x,0,z). placement/FindPlaceTask.lua 36–54 confirms overlapBox half extents and trigger filtering. vehicles/specializations/GroundAdjustedNodes.lua 248–272 distinguishes terrain from physical ray hits.
- animals/wildlife/WildlifeInstanceMover.lua 185–208, 217–221 and 318–325 refresh ground references and water information and orient the root using setDirection(node,dx,dy,dz,upX,upY,upZ). The yard uses the synchronous ray above. vehicles/specializations/AnimatedVehicle.lua 914–922 confirms setTranslation, setRotation and setScale in local coordinates. Installed FS25 sdk/debugger/scriptBinding.xml 1622, 3093, 4121–4139, 4681–4696, 5178–5188, 6071, 6110, 6512 and 6544 corroborates these bindings. setDirection uses +Z forward and resets scale, so all wildlife roots stay at unit scale.

### Checks

Run source/contact_test.py against the packaged Lua. Compare transformed source vertices with known flat and inclined planes, including a collision at the measured garage level, an unrelated building and a road. Require sub-millimetre stance clearance. Exercise all seven yard slots across a level road/building seam, refresh idle height, reject a step and exercise bird landing and perching. Use source/test.py for population, collision avoidance and departure checks and source/low_flight_test.py for the separate raptor regression checks. These simulations cannot establish rendered contact or multiplayer behaviour.

## Build 1.1.0.3 · garage apron (superseded)

The approved follow-up corrects mouse ground clearance on the stock Riverbend Springs garage apron. In the earlier yard11 visual test at (−697.6334, 98.3918), the first tested lift that exposed both paws and tail was 22 mm. A 30 mm lift looked excessive. The ray hit a surface 32.684 mm above the origin. A separate Editor inspection showed a 54.8 mm vertex band, which alone does not establish the rendered face height. Treat the offset as a visual calibration.

Apply the lift only to the mouse root, after checking the live owner, collision shape and local height at the existing four body probes and one tail probe. Reject mixed corrected and uncorrected samples. No extra rays, stored object references, world coordinates, route height changes or bird changes. Other garage models, other local levels and terrain retain their previous support. Check both running and resting with a low camera and log sampled distances to physical supports separately from visual judgement.

References checked before the change, relative to ../References/Fs dataS 1.25 files/scripts_decompiled, alongside the existing ray and pose contracts below.

- placeables/Placeable.lua 186–187 and 330–343 set configFileName and the I3D root. finalizePlacement at 530–542 calls collectPickObjects(rootNode) at 987–995 to enumerate rigid bodies recursively, then registers each via g_currentMission:addNodeObject(id,placeable). Lines 600–606 remove the mappings at teardown. BaseMission.lua 598–611 defines addNodeObject, removeNodeObject and getNodeObject(id), which can return nil. FSBaseMission.lua 2708–2712 shows the live lookup. Avoid retaining any owner between probes.
- utils/RaycastUtil.lua 11–30 returns the synchronous hit id and position. BaseMission.lua 1114 reads getName(id). FSBaseMission.lua 2498 converts world coordinates to local x,y,z via worldToLocal(node,x,y,z). Installed FS25 sdk/debugger/scriptBinding.xml 2196, 4681–4696, 6512 and 7446–7458 document these bindings and setTranslation.
- Installed data/placeables/mapUS/garage01/garage01.i3d 212, 484–486 defines the static collision shape under collisions. Its identity transform allows the measured local level of 32.7 mm with 0.5 mm tolerance, independent of the garage's world height and yaw. The observer previously recorded the stock config path and shape name. The 1.25 reference label does not establish compatibility with FS25 1.26.0.0.

The approved work covers the mouse, a correction for its ground contact and the house sparrow. Compare the baseline with the updated meshes using the same cameras, scale, poses and lights for each animal. Leave other species, visit frequency, sounds, gameplay and the shared test environment alone. No persistence, networking, server simulation or dependency changes. Preview before any further species work.

## Engine references inspected before implementation

Local paths relative to ../References/Fs dataS 1.25 files/scripts_decompiled. The last live trial reported 1.26.0.0. The reference folder label alone cannot establish compatibility. See also PHASES-1-3.md for the existing visit loop and collision masks.

- i3d/I3DManager.lua 84–88 passes the filename and two booleans to loadI3DFile. Keep the scene holder, retrieve the named animal, take body and joint children, then link the root to the world, delete the holder and hide until positioned. Preserve the per-slot runtime names.
- animals/wildlife/WildlifeInstanceMover.lua 219 reads getTerrainHeightAtWorldPos(g_terrainNode,x,0,z). Lines 319–324 orient the root with setDirection(node,dx,0,dz,0,1,0). For a mouse use the same forward and up convention on a locally sampled plane.
- FSBaseMission.lua 2662 and utils/RaycastUtil.lua 11–30 confirm synchronous RaycastUtil.raycastClosest(x,y,z,dx,dy,dz,distance,mask) returning id,x,y,z,distance. Reject unusable supports. Sample while the mouse is active, after its current position is resolved and before showing it.
- vehicles/specializations/AnimatedVehicle.lua 914–922 applies setTranslation(node,x,y,z), setRotation(node,rx,ry,rz), setScale(node,sx,sy,sz) in local coordinates. Update the child transforms before making the rig visible. Preserve translation offsets in the exported rest skeleton.
- Installed FS25 sdk/debugger/scriptBinding.xml lines 1229, 3093, 3722, 3730, 3884, 4681–4696, 5178–5187, 6071, 6110, 6512 and 6544 corroborate these calls. setDirection resets scale and uses local +Z as forward. Root scale remains one.

Sources for physical proportions are the [Mammal Society](https://mammal.org.uk/species-hub/full-species-hub/discover-mammals/species-house-mouse) and [Wildlife Trusts](https://www.wildlifetrusts.org/wildlife-explorer/birds/larks-sparrows-pipits-wagtails-and-dunnock/house-sparrow). Mesh and colour design are original. Paw contact tolerance, gait and plumage assignment are visual design choices.

## Build 1.1.0.1

Both sparrow variants share proportions, with slightly shorter primary feathers on the female. Slots 1 and 3 use male plumage and 2 and 4 use female plumage. Counts and visit timers are unchanged. The sparrow moves its head and tail while the feet stay down during feeding. The new articulated mouse has a different rest height. Its gait offsets paw movement independently of body lift. With a mouse visible, four short rays around the body estimate the local slope and one checks the tail. Reject steep, stepped or unsupported patches. The rigid ground plane is a local approximation.

The reproducible contact test samples the mouse at rest and running on a flat patch, a 32.7 mm pad and two slopes. It checks both sparrows during a feeding movement on flat ground. It also checks rejection of a step and a steep slope. Distances refer to perpendicular separation of the authored vertices from each synthetic plane. This does not establish horizontal foot locking, visible clearance over decorative gravel, GPU performance or multiplayer behaviour. Further in-game work should include a close camera at the two trial sites, grass and hardstanding, sloped terrain and the transition into flight.
