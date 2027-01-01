![Field Wildlife by Derwen Modding](docs/FieldWildlife.jpg)

# Field Wildlife

**Mod for Farming Simulator** by Derwen Modding · Farming Simulator 25 on PC · 1.6.0.0

Watch a red kite circle the field as you mow, spot a hare in the stubble or catch a barn owl hunting along a field edge at dusk. **22 species** visit without any other mod. An active colony from Bees Revamp Extended adds the honeybee worker.

[**Download the playable ZIP**](https://github.com/MX5Marc/FieldWildlife/releases/download/v1.6.0.0/FS25_DM_FieldWildlife.zip)   ·   [**Illustrated user guide and sightings checklist (PDF)**](https://github.com/MX5Marc/FieldWildlife/releases/download/v1.6.0.0/FieldWildlife-User-Guide.pdf)   ·   [Release notes](https://github.com/MX5Marc/FieldWildlife/releases/tag/v1.6.0.0)

## Installation

1. Close the game and back up your save. Download **FS25_DM_FieldWildlife.zip** from the release assets. The automatic GitHub source archives are for development.
2. Put one copy of the ZIP in your active mods folder. The usual location is `Documents/My Games/FarmingSimulator2025/mods`. Keep the original filename and leave it zipped.
3. Select **Field Wildlife** when loading your save. Sightings start automatically on existing and new farms. There are no items to buy or controls to assign.

## When and where to look

In daylight and fair weather, stop near a broad area of mown grass, stubble or cultivated soil. Leave some open space between you and the birds. The first daytime raptor opportunity comes after two to eight minutes of play. Only one raptor from this mod visits at once. Expect five to fifteen minutes or longer between visits. You can stay on foot or in a vehicle.

The red kite has a pale head, white patches under its wings and a forked tail. Follow its circling flight to spot an occasional low, moving sweep. The smaller common kestrel faces into the wind, beats its wings while watching one spot, then relocates or plunges and flares. Both can pass over standing crops. They look for open ground to strike and can abandon an approach near machinery. Sightings vary, and bad weather, darkness or a very small field can limit activity.

Around farm buildings, look for small groups of house sparrows, a running pied wagtail and a robin that can move between a perch and the ground. Watch near cover for short mouse runs, especially after dark. Approach slowly to see how they respond. Yard detection relies on recognised farm building filenames and physical collisions. Some decorative yards or unusual mod buildings may provide no usable locations.

Look for an occasional brown hare on cut grass, stubble or worked fields. Watch for its ears turning and head lowering to graze. Walk closer to see it lift its head and bound away. In spring and summer a barn swallow can make low, banked passes beside a farm building or over open fields. Both need fair daylight and clear space. Each species has one slot and its own interval between visits.

At dusk and dawn, stand near an open field edge. Look on the non-field side for a golden-brown wood mouse making short runs and pausing to sniff. A barn owl may fly back and forth along the edge, turning its face towards the ground. Both can visit at night. The owl shares the single raptor limit with the red kite, kestrel and common buzzard. Field margins need a detectable transition in the ground data. The mod cannot identify every decorative hedgerow.

Look for a red fox listening and pouncing beside cut grass at dusk. European rabbits graze in twos and threes and sit up to scan the edge. A European hedgehog can forage along grassy yard verges after dark outside winter. Common pheasants run and flush from stubble or standing cereal edges. Look for both the long-tailed cock and the mottled hen.

In spring, watch a lapwing turn above short grass or worked soil. Skylarks can climb over open fields and descend in spring and summer. The display has no added birdsong. Yellowhammers can feed on stubble or rest on low rails. Small groups of starlings and grey partridges scatter when approached. A common buzzard may watch from a perch or soar overhead.

The [Phase 6 and 7 encounter guide](PHASES-6-7.md) explains the habitats, shared visit intervals and limitations. The new ground visitors share one group at a time. The same optional farm score used for wild pollinators also influences lapwings, skylarks, yellowhammers and grey partridges.

On a warm, dry day, walk beside mature meadow grass and watch for a buff-tailed bumblebee slowing to investigate the vegetation. In summer a meadow brown butterfly can flutter past. Leaving more of the meadow standing makes wild sightings more likely. Mowing removes that habitat until it grows back.

With Precision Farming, the Environmental Score of your farm can raise or lower the chance of a wild pollinator visit by up to 20% on the land you farm. A score of 50 leaves the odds unchanged. Active tenancies follow Realistic Farm Administration's Precision Farming mapping when available. The butterfly and bumblebee still need suitable local habitat and weather. Other farms and clients without complete score data keep the usual odds.

With Bees Revamp Extended, stand within 12 metres of an active colony to see an occasional honeybee worker carrying pollen back towards the hive. Wild bumblebees have their own habitat rules. No extra mod is required for either wild insect.

All ground visitors stand on the collision surface supplied by the map or building. They follow its slope and avoid unsupported footing. If a decorative floor sits above or below its collision, feet may appear buried or floating. Field Wildlife applies no building-specific height adjustments.

The animals are visual wildlife with no purchases, prey objects, animal husbandry, costs, crop changes or saved state. Each client sees its own sightings. Multiplayer behaviour is unverified. Field Gulls is a design reference only and is not required.

## Release checks and limitations

The release ZIP passed all 15 GIANTS Test Runner 0.9.25 groups. The built-in Editor check found no script-loaded scenes, so we opened and measured all 25 models separately with GIANTS Editor 10.0.14. The descriptor and all 25 scenes passed their installed XML schemas. The Lua tests use simulated conditions. Field edges, collision quality, performance and multiplayer still need testing across real maps.

## Licence

This is a free mod. You can play, make private edits and share gameplay videos. Please share the official download link. Get written permission before redistributing files, publishing edits, bundling the mod with a map or reusing scripts or assets. Third-party rights remain in place.

Read the [Derwen Modding Licence v1.0](LICENSE.txt) or see the end of `modDesc.xml` in the playable ZIP.

## Local development

Run `python source/bird_detail.py` to rebuild the robin, pied wagtail, red kite, kestrel and their shared texture from `source/bird_plumage.py`. The mouse and both sparrows have a separate generator, `python source/yard_detail.py`. The older `source/preview.py` renders the original icon artwork. Rebuilding requires NumPy, Pillow and the local GIANTS i3dConverter and textureTool. The I3D_CONVERTER, TEXTURE_TOOL and FS25_GAME environment variables override the Windows defaults.

Run `python source/field_species.py` to regenerate the brown hare and barn swallow and their shared atlas. Run `python source/margin_models.py` to rebuild the two field margin models. Run `python source/pollinators.py` to build all three insects and their shared texture. Run `python source/mammals.py`, `python source/farmland_birds.py` and `python source/buzzard.py` for the eleven new models and three atlases. Run `python source/package.py` to generate the descriptor and assemble the 70 runtime files into `FS25/FS25_DM_FieldWildlife.zip`.

Run `python source/test.py`, `python source/contact_test.py`, `python source/low_flight_test.py` and `python source/field_poses.py` with Lupa and its Lua 5.1 runtime available. The simulation runs packaged Lua in a synthetic world. The pose check uses the local controller and authored vertices. See [hare and swallow](HARE-SWALLOW.md), [four birds](FOUR-BIRDS.md) and [mouse and sparrow](MOUSE-SPARROW.md) for the scope of these checks.

Run `python source/margin_poses.py` to check the [wood mouse and barn owl](MARGINS.md) against the poses captured from the packaged code.

Run `python source/pollinator_poses.py` for the [insect models and flight rules](POLLINATORS.md). The habitat, colony and [environmental score](FIELD-HEALTH.md) checks run as part of `python source/test.py`.

Run `python source/mammal_poses.py` and `python source/farmland_pose_checks.py` to check the [mammal](MAMMALS.md) and [farmland bird](FARMLAND-BIRDS.md) poses after packaging. The countryside visit and buzzard flight checks run in `python source/test.py`.
