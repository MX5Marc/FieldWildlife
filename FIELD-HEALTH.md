# Environmental Score and wild pollinators · Field Wildlife 1.5.0.0

## Agreed behaviour

Use the optional [Precision Farming Environmental Score](https://www.farming-simulator.com/dlc-detail.php?country=ca&dlc_id=fs25precisionfarming&lang=en) to adjust wild sighting frequency. This is a gameplay incentive. The score measures farm practices and cannot measure local biodiversity or tell us where flowers are.

Apply one multiplier to the probability of a [wild visit](POLLINATORS.md) after the weather, season, nearby habitat and species gates. The score belongs to the local farm. The selected vegetation patch must be on land that farm operates. Crossing a boundary can change the result even while the observer remains still. Look up the farm and parcel when choosing a new visit. Do not poll per frame, store score data, interrupt a flight on a score change or change native wildlife.

| Farm score | Relative chance | Eligible survey in a mature meadow |
| ---: | ---: | ---: |
| 0 | 0.8 | 60% |
| 25 | 0.9 | 67.5% |
| 50 | 1.0 | 75% |
| 75 | 1.1 | 82.5% |
| 100 | 1.2 | 90% |

The multiplier is 1 + (score − 50) × 0.004, bounded between 0.8 and 1.2. These are chances per eligible survey. Cooldowns, visit durations, obstacles and the shared slot still limit the number seen. Mowing and unsuitable weather continue to prevent wild visits even at 100. Species selection, the time between attempts, the independent honeybee worker sequence and all other animals are unchanged.

## Data and compatibility

- Without Precision Farming or with an unknown score configuration, keep the normal probability. Use the familiar five component names with their loaded weights totalling 100. The checked 1.5.1.0 XML uses nitrogen 30, lime 15, herbicide 30, soil sampling 15 and tillage 10.
- Match GIANTS' area-weighted farm total over operated parcels with more than 0.01 ha of field area. An operated margin can qualify using that farm's other fields. Spectators, other farms, unassigned land and farms with no qualifying area stay neutral.
- GIANTS' normal getters can allocate persistent defaults. Read each existing server component through its own getter. Substitute the native neutral fraction 0.5 for an unworked, absent server component. Do not call a getter on a missing row. A server with no records therefore stays at 50. The farm total is calculated without swapping ownership tables, changing source records or touching money, yields, saves or score events.
- A remote client only considers its own farm's received clientScore values. Any missing value for a contributing parcel leaves the whole multiplier at 1.0. PF sends existing records only. Opening the map can refresh the data but may still leave gaps. Unavailable or stale data and individual random timing can produce different results on different clients. Wildlife sends no requests and has no network state.
- With Realistic Farm Administration (RFA), wait for its repository, current PF score integration and, on remote clients, its access snapshot. Use its existing read-only mapping for active tenancy rights. Unknown RFA bridges leave the normal probability in place. No edits to RFA, Precision Farming or Bees Revamp Extended are needed.
- Bees Revamp Extended already supplies the flight flags, stock and live colony states used in 1.4.0.0. The honeybee is a managed worker returning to the apiary. Hives never increase the wild multiplier and the farm score never changes the worker clock.

## Contracts inspected before implementation

Core paths are relative to ../References/Fs dataS 1.25 files/scripts_decompiled/. The local game VERSION is 1.26.0.0. The reference label does not establish the same version. The installed sdk/debugger/gameSource.zip supplies the Precision Farming reference missing from the decompiled tree.

- mods.lua 478–489 and 992–1011 provide per-mod environments and loader identity. BaseMission.lua 718–723 and 821–828 supply getIsClient(), getIsServer() and listener update(dt). FSBaseMission.lua 1084–1103 provides getFarmId() on host and remote client. farms/FarmManager.lua 2–8 defines regular farm and spectator IDs. Use the local active client only, as in [the prior lifecycle notes](POLLINATORS.md).
- field/FieldState.lua 87–90 calls getFarmlandIdAtWorldPosition(x,z) and looks up the owning farm. economy/FarmlandManager.lua 2–3, 284–310, 312–348 and 390–401 define the owner mapping, missing map fallback, world coordinate lookup, ownership change and getFarmlandById(id). SDK dataS/scripts/economy/FarmlandManager.lua 49, 407–455 and 492 corroborate these. FieldHealth reads farmlandMapping and does not replace it.
- Under SDK dataS/scripts/internalMods/FS25_precisionFarming/scripts/, events/EnvironmentalScoreEvent.lua 32–55 accesses g_precisionFarming.environmentalScore. [EnvironmentalScore.lua](https://gdn.giants-software.com/documentation_scripting_fs25.php?category=1&class=31&version=script) in environmentalScore/ at 54–61, 123–148, 210–227, 333–342, 357–364, 402–433 and 449–452 defines scoreValues, id, object and maxScore, the map's current-farm request, getTotalScore(farmId), the field-area threshold, the 50 fallback and the 100-point display scale. The local FS25_precisionFarming.zip 1.5.1.0 PrecisionFarming.xml 802–826 confirms the five IDs and weights.
- [EnvironmentalScoreValue.lua](https://gdn.giants-software.com/documentation_scripting_fs25.php?category=1&class=37&version=script) in the same folder at 33–46, 52–68 and 88–115 shows getFarmlandData(id) can allocate and persist previously missing records and the network stream only includes existing rows for the requested farm. Component getScore(id), initFarmlandData() and readFarmlandDataFromStream(data, streamId, connection) were checked in EnvironmentalScoreHerbicide.lua 44–80 and 103–106, EnvironmentalScoreNitrogen.lua and EnvironmentalScorePH.lua 66–90 and 109–112, EnvironmentalScoreSoilSample.lua 50–70 and 86–89, EnvironmentalScoreTillage.lua 27–32, 54–85 and 111–114.
- Hub profiles/full-integration.json 127–130 identifies FS25_DM_RealisticFarmFinance. In ../Repositories/RealisticFarmFinance at 4658149778978d5014b72d4b80083e4a1e6cc2d8, scripts/Main.lua 562, 714 and 769 expose the mission manager, release it and update the integration. scripts/PrecisionFarmingIntegration.lua 7–54 and 83–89 supplies getScoreFarmlandMapping(original), wraps PF calls and resolves FS25_precisionFarming.g_precisionFarming or g_precisionFarming. scripts/TenancyAccessService.lua 11–20, 106–139 and 418–437 define agricultural access and readiness. RFA remains responsible for possession decisions.
- Runtime order is FieldHealth, FieldPollinators, then FieldWildlife after the existing yard, field and margin modules. On an eligible survey, read the selected coordinates, local farm, current mapping, data availability and weighted score, then make the original single admission draw. There is no additional event listener, save schema, mod dependency or network call.

## Verification

Run source/package.py and source/test.py. The latter runs source/health_check.lua against the packaged controller. It includes five controlled probability levels for both species, land boundaries, tenancy, invalid inputs, weather, mowing, incomplete client data, mid-score equivalence and unchanged hive returns. The local Hub comparison harness checks the same calculation against installed GIANTS methods and RFA's actual mapping and score wrapper, with simulated farms, curves and transport. No third-party or game source is included in the package or tests here.

Joint live checks are pending. Compare visibility and timings at the same meadow in similar weather at different farm scores, cross an ownership boundary, test an RFA tenancy, try a nearby active colony, repeat without PF and verify logs and frame time. Check remote clients before and after a map refresh. Offline results do not establish live or multiplayer compatibility.
