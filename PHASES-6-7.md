# Field Wildlife 1.6.0.0 · Phases 6 and 7

## Scope and natural history

The local preview adds ten species and eleven distinct adult rigs. The [mammal notes](MAMMALS.md) and [bird notes](FARMLAND-BIRDS.md) give the scale, markings, sources and articulation of the ground visitors. The common buzzard is an original intermediate brown morph with a pale breast band, barred fan tail, fingered primaries, yellow cere and separate folded and flying wings. The converted body measures 53.4 cm nose to tail, with 125.9 cm wings extended. The [RSPB](https://www.rspb.org.uk/birds-and-wildlife/buzzard) and [Wildlife Trusts](https://www.wildlifetrusts.org/wildlife-explorer/birds/birds-prey/buzzard) describe its broad wings and characteristic soaring and perching.

The [lapwing's spring display](https://www.rspb.org.uk/birds-and-wildlife/lapwing/), [grey partridge coveys](https://www.gwct.org.uk/farming/big-farmland-bird-count/farmland-birds-to-count/grey-partridge/), [yellowhammer's farmland feeding](https://www.rspb.org.uk/birds-and-wildlife/yellowhammer/) and [hedgehog's winter inactivity](https://www.wildlifetrusts.org/what-do-if-you-find-wild-animal/help-hedgehog?no_redirect=true) informed these choices. The following encounter sizes, probabilities, distances, durations and seasonal restrictions are gameplay decisions for a UK-style farm.

## How sightings work

| Phase | Species | Eligible places and behaviour |
| --- | --- | --- |
| 6 | Red fox | A recently mown strip or open margin around dawn, dusk and less often at night. Walk or trot, listen, occasionally pounce, sniff and retreat. No prey object or kill. |
| 6 | Common pheasant | A cock, sometimes with a hen, in stubble or beside standing cereals, rough grass and cover. Walk, peck, run and flush into low flight. |
| 6 | European rabbit | Two or three near shorter grassy margins, especially in twilight. Alternate grazing and upright scans, then bound away. |
| 6 | European hedgehog | A single nocturnal visitor on yard verges and grassy edges outside winter. Slow movement, pauses to sniff and a short retreat. |
| 7 | Northern lapwing | Short pasture, cut grass and worked soil. Higher spring preference, with a 12-second banking display and a checked return. |
| 7 | Skylark | Open fields, short grass or stubble. A 21-second climbing display in spring and summer reaches around 26 metres, holds and descends. The song flight is visual only. |
| 7 | Yellowhammer | Stubble or open edges. Feed on the ground or rest on low, narrow collision supports before flying away. |
| 7 | Common starling | Two to five feeding on short grass, grain stubble or a yard verge. Depart in a staggered group. |
| 7 | Grey partridge | Two to four at a margin or on stubble. Peck together and scatter in a low fan when disturbed. |
| 7 | Common buzzard | One daylight visitor, watching from a low support or soaring over a field and gliding out. Shares the original raptor timer. |

All new ground visits share one group at a time. The first opportunity is 38–117 seconds into play. Unsuccessful surveys retry after 31–58 seconds. A finished visit leaves 145–275 seconds before the next opportunity. Normal ground visits last 15–28 seconds plus departure, with extra time for a display and landing. Existing farmyard, margin, hare, swallow and pollinator opportunities continue independently. The buzzard has a 29% selection opportunity only when the original day raptor timer is due. It cannot overlap this mod's kite, kestrel or barn owl. Departure enforces at least five minutes before another raptor. Other mods and native wildlife keep their own schedules.

A survey takes ten samples in the vicinity, preferring the measured edge when one is found. It rejects unsuitable weather, time, water and unavailable cover. Short grass represents short sward, cut cereals represent grain stubble, and other cut crops or stubble tillage can also count as stubble. Non-field ground is a verge proxy. A nearby farm building can qualify yard verges. There is no map-independent identification of hedges, gardens, burrows, diet, land management quality or predator/prey populations. Decorative objects without colliders remain undetectable.

The same optional [environmental score](FIELD-HEALTH.md) as for wild pollinators scales the chance of an otherwise eligible lapwing, skylark, yellowhammer or grey partridge visit by 0.8–1.2. At 50 points, with missing data or on another farm, the multiplier is 1. This is a gameplay incentive. The other new species do not use it. Colony workers still require an active Bees Revamp Extended hive. The existing integrations are read-only and optional. No other mod changes are required.

## Motion and limitations

One lazy pool per client retains each distinct member rig until map teardown. There is no server simulation, persistence, wildlife spawner replacement, economy effect or crop damage. The mod samples the collision directly under each moving animal, with additional centres along fast steps. Four neighbouring rays establish an incline. On continuous ground the last incline can be reused for under 140 ms, within 48% of the sampled radius and within 0.6 mm of its predicted plane. The current centre height and water are always resampled on movement. There are no map or building height offsets. Paws and claws use a common local plane, so small features between support rays and steep or uneven approaches need live inspection.

A horizontal probe and a downward confirmation identify possible perches. Broad flat tops and heights outside 0.55–2.35 m are rejected. These probes recognise geometry, not fence material. An approaching player or nearby vehicle can trigger a response. The threat is estimated from the player's position or the nearest detected node origin. A large implement's pivot can differ from its nearest edge. Group members sort by lateral position before fanning away. Close passes can still occur. Swept boxes check the route ahead. A blocked route, missing support, adverse weather or a map boundary can end an encounter early. No persistent navigation mesh or obstacle detour is guaranteed.

## GIANTS contracts reviewed

Paths below are relative to the local read-only `../References/Fs dataS 1.25 files/scripts_decompiled/` tree. Its label cannot establish version parity. The installed game VERSION reports 1.26.0.0. Line references identify contracts in decompiler output. Installed bindings and isolated Editor measurements provide additional checks. In-game compatibility and multiplayer still need testing.

| Contract | Source and call order |
| --- | --- |
| Listener | `mods.lua` 992, 1016–1022, 1293–1296 sources extra files in descriptor order then the controller registers via `addModEventListener(listener)`. `BaseMission.lua` 332–361 calls `listener:loadMap(filename)`, 718–722 implements `getIsClient()`, 821–828 invokes `listener:update(dt)` after the vehicle system, 180–185 invokes `listener:deleteMap()`. The mod updates yard, field, margin, pollinator and countryside before selecting a daytime visitor. It releases pooled nodes on teardown. |
| Observer and weather | `field/FieldManager.lua` 747–750 and `player/stateMachine/PlayerStateDriving.lua` 98–101 use `g_localPlayer:getPosition()`. `environment/Season.lua` 1–6, `environment/Environment.lua` 395–401, 458–465 and `environment/Daylight.lua` 15–16, 38–39 establish current season, dayTime / 60000 and logical night minutes. `environment/weather/Weather.lua` 711–726 supplies precipitation and hail getters. `environment/weather/WindUpdater.lua` 75–77 returns direction and speed via `getCurrentValues()`. |
| Habitat | `field/FieldGroundSystem.lua` 3, 11, 38, 42, 552–570 uses `getValueAtWorldPos(layer,x,0,z)` for GROUND_TYPE and WATER_LEVEL. `field/FieldGroundType.lua` 1–27 supplies `getTypeByValue`. `utils/FSDensityMapUtil.lua` 2951–2962 supplies `getFruitTypeIndexAtWorldPos(x,z)` returning index and growth. Resolve via `fruits/FruitTypeManager.lua` 204–205, then `fruits/FruitTypeDesc.lua` 176–190, 670–672, 711–713 for name, `getGrowthStateName(state)` and `getIsCut(state)`. See installed `data/foliage/grass/grass.xml` 21–59. |
| Physics | `utils/RaycastUtil.lua` 11–33 uses `raycastClosest(x,y,z,dx,dy,dz,length,mask)` returning id, hit XYZ and distance. `placement/FindPlaceTask.lua` 36–54 uses `overlapBox(x,y,z,rx,ry,rz,hx,hy,hz,callback,target,mask,true,true,true,true)` with half extents and a synchronous node callback. Ignore triggers and terrain. See `CollisionFlag.lua` 62–65, 197–222 and `vehicles/Vehicle.lua` 1256 for `getWorldTranslation(node)`. |
| Scene and pose | `i3d/I3DManager.lua` 84–88, `CameraPath.lua` 24–25, `construction/ConstructionBrushNewFence.lua` 61–74, `FSBaseMission.lua` 2768. Load with `g_i3DManager:loadI3DFile(path,false,false)`, get child by name, hide and bind joints, rename, link to scene root and delete holder. `animals/wildlife/WildlifeInstanceMover.lua` 219 reads terrain height. Lines 319–324 and `vehicles/specializations/AnimatedVehicle.lua` 914–922 use positive Z, unit forward and up vectors for `setDirection` and local translation and rotation for joints. |

Installed `sdk/debugger/scriptBinding.xml` 799, 925, 1229, 1622, 2473, 3093, 3515–3523, 3722, 3730, 4121–4139, 4681–4696, 5178–5188, 5717, 6071, 6110, 6512 and 6544 corroborates node, terrain, query, direction and pose calls. The root remains unit scale. Editor 10.0.14 `scriptBinding.xml` 1303, 2253, 2822, 3797 and 3951 covers the separate converted-geometry inspection. No GIANTS source is included in the package.

## Repeatable checks

Build and run the commands in [README](README.md). `source/country_check.lua` executes through `source/test.py` against the packaged scripts and I3D hierarchies. It combines controlled starts, automatic weighted selection, moving threats, perches, collision seams, raised launch surfaces, display returns, pooled cleanup, optional score call counts and raptor ownership. Flight timings are tested at 15, 30 and 60 simulated updates per second. Query counts describe synthetic fixtures. They do not measure GPU frame time, loading stalls or live map collisions. Test these together in FS25 before release.
