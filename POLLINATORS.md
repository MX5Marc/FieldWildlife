# Field Wildlife 1.4.0.0 · Meadow and apiary visits

## Scope

Add a meadow brown, a wild buff-tailed bumblebee and a distinct honeybee worker near active Bees Revamp Extended colonies. Keep the existing wildlife, the single raptor limit and the ground collision policy. Leave crop values, native insects, beekeeping, finances, saves, network events and other mods alone. Local preview only. Joint gameplay testing is pending.

## Field references and original artwork

- [The Wildlife Trusts’ meadow brown](https://www.wildlifetrusts.org/wildlife-explorer/invertebrates/butterflies/meadow-brown) describes low flight over grass in summer, brown wings with orange forewing patches and a single white pupil. The model has a female pattern, separate upper and lower colouring, fine edge scales and a coiled proboscis. Neutral Editor span is 50.1 mm.
- The [Bumblebee Conservation Trust guide](https://www.bumblebeeconservation.org/learn-about-bumblebees/species-guide/buff-tailed-bumblebee/) distinguishes the queen's buff tail from the lighter worker tail. The [Wildlife Trusts account](https://www.wildlifetrusts.org/wildlife-explorer/invertebrates/bees-and-wasps/buff-tailed-bumblebee) gives the size range. This representation uses the large queen form with a gold collar, second abdominal band and buff pile. The body is about 20 mm. The Editor measures 24.0 mm including antennae.
- [University of California, Riverside](https://insects.ucr.edu/we-ch-9-2) gives 11–15 mm for a honeybee worker. This worker has a roughly 13 mm body, 14.9 mm including antennae, a narrow waist, amber and brown plates, short hairs and pollen loads on her hind legs.

The models in source/pollinators.py are generated in millimetres and exported in metres. Each has two thoracic wing pivots. The shared insectWings_diffuse texture has separate forewing and hindwing areas. The bee wings have a separate transparent material. The studio renders use the authored geometry and source texture before GIANTS compression. The flight poses come from the packaged controller. The fully spread views are neutral reference poses.

## Gameplay decisions

The numbers below are tuning choices. The scenery is local to each client. The simulation does not estimate actual insect populations.

A wild visit needs a dry, sunlit, hail-free period. The butterfly uses early summer through early autumn, at least 14 °C and wind below 7 m/s. It alternates fluttering and gliding at low level. The wild queen uses early spring through early autumn, at least 10 °C and wind below 9 m/s. She slows over patches of meadow. Using the queen model throughout that window simplifies the different bumblebee castes.

Every 24–46 seconds when eligible and idle, sample eight points 2.1–4.7 m from the observer and eight more 6–14 m away. The first check is after 14–44 seconds. Weight each named growth state as follows.

| Local surface | Weight | Eligible wildlife |
| --- | ---: | --- |
| MEADOW harvestReady | 1.00 | Either |
| MEADOW greenMiddle | 0.66 | Either |
| GRASS greenMiddle or harvestReady | 0.14 | Butterfly |
| Water, young shoots, cut, bare or unknown | 0 | Neither |

A suitable nearby patch is mandatory. The admission probability per eligible survey is 0.035 plus 0.715 times the 16-point mean. This is a proxy for standing habitat and possible forage. It does not detect individual flowers, decorative grass, insecticide use or long-term biodiversity. When both wild species qualify, a queen gets 44% of admissions. One shared wild slot lasts 8–14 seconds for the queen or 11–19 seconds for the butterfly. Afterward it rests for 55–100 seconds. Recheck the centre and current vegetation at about 0.28-second intervals, including after mowing. A swept collision box protects the flight path. Occlusion or unsuitable habitat ends the visit. Wings use an animation rate suited to game frames.

A separate worker uses its own random sequence and clock. Poll for a local colony every six seconds when idle, starting after four seconds. Require an active system and individual flight effects, a populated young or economic colony less than 12 m away and dry sunlight above 10 °C outside winter with wind below 9 m/s. A hive can be active before it produces honey. Recheck at about 0.25-second intervals while flying. Never use aggregate field influence to locate a hive. The closest eligible colony is chosen regardless of ownership. The worker returns from 7.8 m to about 1.65 m from its origin in 3.4–5.2 seconds, leaving the final approach to native effects. The hive origin can differ from its actual entrance. Allow 15–36 seconds before the next return. Only one worker may fly even with multiple hives. Missing integration leaves both wild species unchanged and skips the worker model load.

## Local engine verification

Paths below are relative to ../References/Fs dataS 1.25 files/scripts_decompiled/. This is a read-only local reference. The last observed game log reports 1.26.0.0. The folder label alone cannot confirm compatibility. See also [existing lifecycle and Editor contracts](MARGINS.md).

- mods.lua 478–490, 992–1022 and 1293–1296 cover mod environments, loading and listener registration. BaseMission.lua 159–184, 357–361, 718–723 and 813–833 cover load, getIsClient(), environment update, listener update(dt) and hive system update, then disposal of the hive system before deleteMap. Load FieldPollinators before FieldWildlife, update after FieldMargins using the existing clamped seconds value, release rigs on deleteMap and retain no hive objects. field/FieldManager.lua 747–750 and player/stateMachine/PlayerStateDriving.lua 98–101 use g_localPlayer:getPosition() on foot and in a vehicle.
- objects/Butterfly.lua 3–46, 58–80 and 98 use the player, daylight and authored map splines. The mod needs no spline or native butterfly hook. environment/SeasonPeriod.lua 1–16 and environment/Environment.lua 152, 381–401, 438 and 458–465 establish logical currentPeriod, currentSeason, isSunOn and day/night refresh. environment/weather/Weather.lua 711–727 and 765–767 supply getRainFallScale(), getSnowFallScale(), getIsRaining(), getIsHailing() and getCurrentTemperature(). vehicles/VehicleSystem.lua 110–115 and environment/weather/WindUpdater.lua 75–77 corroborate windUpdater:getCurrentValues() returning direction components and speed.
- utils/FSDensityMapUtil.lua 2951–2962 resolves getFruitTypeIndexAtWorldPos(x,z) through the default data plane to a fruit index and growth state, or nil. See field/FieldState.lua 191, field/FieldUpdateTask.lua 42, fruits/FruitTypeManager.lua 204–205, 488–508 and fruits/FruitTypeDesc.lua 176–190, 222–225, 670–678, 844–851. Read getFruitTypeByIndex(index), uppercase fruit.name and the original getGrowthStateName(state) spelling. No fixed state indices. field/FieldGroundSystem.lua 552–567 covers getValueAtWorldPos(FieldDensityMap.WATER_LEVEL,x,0,z).
- Installed game data/foliage/grass/grass.xml 21–59, meadow/meadowEU/meadow.xml 19–86, meadow/meadowUS/meadowUS.xml 19–122 and meadow/meadowAS/meadowAS.xml 19–113 define the sampled stages. Mature meadow can show flowers. Custom map layers can differ.
- i3d/I3DManager.lua 84–88, CameraPath.lua 24–25 and construction/ConstructionBrushNewFence.lua 61–74 support loadI3DFile(path,false,false), getChild(parent,name), hide, link to getRootNode() and delete the holder. animals/wildlife/WildlifeInstanceMover.lua 219 and 319–324, vehicles/specializations/AnimatedVehicle.lua 914–922 and utils/MathUtil.lua 255–257 cover getTerrainHeightAtWorldPos(g_terrainNode,x,0,z), positive Z setDirection(node,dx,dy,dz,ux,uy,uz), setTranslation, setRotation and atan2.
- placement/FindPlaceTask.lua 36–54, utils/RaycastUtil.lua 32–33 and CollisionFlag.lua 62–65, 197–222 inform Yard.occupied and overlapBox(position,rotation,half extents,callback,owner,mask,body flags). Triggers and terrain are ignored by Yard.hit. The flight box includes buildings, trees, vehicles, players, animals, objects, water and roads. Terrain height is checked separately.
- Installed sdk/debugger/scriptBinding.xml 799, 1229, 1622, 2473, 3093, 3515–3524, 3722–3730, 4121–4139, 4681–4696, 5178–5188, 6071, 6110, 6512 and 6544 corroborates native calls. GIANTS_Editor_10.0.14/scriptBinding.xml 1303, 2253, 2822, 3797 and 3951 covers child enumeration, vertex access, loading and localToLocal. The automated Test Runner Editor step alone discovers zero script-only scenes. A separate Editor script loads all 14 hierarchies and measures actual converted vertices.

## Optional colony contract

GIANTS placeables/BeehiveSystem.lua 5–13, 26–48 and 86–118 creates and updates beehivesSortedRadius, which getBeehives() returns. placeables/specializations/PlaceableBeehive.lua 51–55 and 63–96 records spec_beehive.wx/wz from the root, adds or removes the placeable and propagates isFxActive to individual hives.

Compared with ../Repositories/FS25_BeesRevampExtended at 4c9ab5a3957576bf12a86cb456b31c1d96a2d40a, version 1.1.0.0.

- src/main.lua 35–85, 111–117 installs the extended system on the mission. src/beehivesystemextended.lua 25–34 and 46–63 extends the base system and changes updateState(). System effects can lag a weather change. Recheck weather locally.
- src/beecare.lua 13–20, 36–39, 56–65, 145–150, 185–208, 234–257, 338–373 and 517–536 define the young, economic and dead states, the registered getters, initial stock, stream reads and stock-derived population. Lines 584–599 first call native updateBeehiveState, then disable individual effects for nonpositive population. src/placeablebeehiveextended.lua 190–211 and 240–266 register the extended specialization and restrict nectar collection to productive hives.
- Check for system and hive capabilities before reading data. Read only current spec_beecare.state and positive finite spec_beecare.bees with the native flight flags. Do not call the production, influence or population methods, register events, patch the provider or resolve a global by filename. src/beehivesystemextended.lua 106–159 mutates a cache and 174–185 counts productive hives across a much wider area. This mod uses neither result.

## Verification boundary and follow-up

source/pollinator_check.lua runs from source/test.py. It compares the packaged Lua with and without simulated hives, varying FPS, habitat, weather, state changes, obstacles and lifecycle. source/pollinator_poses.py checks the packaged pivot positions and 120 poses per original mesh. The separate local evidence harness also runs selected real BeeCare client stream readers and flight methods in memory using simulated stream values, effects and population, and reads the four installed foliage XML definitions. Neither check exercises the live density map, multiplayer or real renderer.

Version 1.5.0.0 adds an optional [Precision Farming Environmental Score adjustment](FIELD-HEALTH.md) to the wild visit probability above. The weather, habitat requirements, visit limits and independent worker behaviour still apply.
