# Farmland bird rigs · Field Wildlife phases 6 and 7

## Species and scale

The models are original procedural meshes. Profiles, pigmentation, feather patterns and dimensions are informed by the UK wildlife guides linked below. Measurements are bill to tail in the authored neutral pose and wingtip to wingtip with both flight wings extended. They describe one representative adult per rig. Flight ranges and control timing are gameplay decisions.

| Model | Length | Span | Design cues |
| --- | ---: | ---: | --- |
| [Common pheasant cock](https://www.wildlifetrusts.org/wildlife-explorer/birds/grouse-partridges-pheasant-and-quail/pheasant) | 80.5 cm | 82.0 cm | Red wattles, green head, white collar, spurs and long barred bronze tail |
| [Common pheasant hen](https://www.rspb.org.uk/birds-and-wildlife/pheasant/) | 59.6 cm | 74.0 cm | Shorter barred tail, buff flanks and mottled brown coverts |
| [Northern lapwing](https://www.wildlifetrusts.org/wildlife-explorer/birds/wading-birds/lapwing) | 30.0 cm | 84.0 cm | Fine swept crest, black bib, pale cheeks, broad rounded wings and pale underwing coverts |
| [Skylark](https://www.wildlifetrusts.org/wildlife-explorer/birds/larks-sparrows-pipits-wagtails-and-dunnock/skylark) | 18.0 cm | 33.0 cm | Streaked breast, short tuft, pale outer tail and long hind claw |
| [Yellowhammer](https://www.wildlifetrusts.org/wildlife-explorer/birds/finches-and-buntings/yellowhammer) | 16.0 cm | 26.0 cm | Male yellow head and belly, orange breast, conical bill and streaked back |
| [Common starling](https://www.wildlifetrusts.org/wildlife-explorer/birds/thrushes-chats-flycatchers-starling-dipper-and-wren/starling) | 22.0 cm | 40.0 cm | Dark green and purple plumage, pale flecks, pointed bill and short tail |
| [Grey partridge](https://www.wildlifetrusts.org/wildlife-explorer/birds/grouse-partridges-pheasant-and-quail/grey-partridge) | 31.0 cm | 46.0 cm | Orange face, grey breast, short rust tail, chestnut ventral patch and flank bars |

## Original assets

Rebuild with `python source/farmland_birds.py` in the existing model toolchain. This repaints the 2048 square BC7 atlas `farmlandBirds_diffuse.dds`, then exports the seven I3D scenes with external shapes. Pass individual model names to reuse an existing atlas. `source/farmland_plumage.py` provides deterministic, procedural markings. The green and purple sheen is represented by painted colours. The game material does not simulate optical iridescence.

Each bird has a body, jointed neck and head, twelve tail feathers, paired legs and feet, two folded wings and articulated flight wings with wrists. The wing surfaces use feather layers and a shaped leading edge. The distinct open and closed meshes cross over during launch and landing. Hidden wings have a small positive scale to avoid zero transforms. Each model has 14 shape nodes and 36,176 to 43,624 authored triangles across both wing configurations. Actual game cost and distant detail remain unmeasured.

## Engine and pose contract

References are relative to `../References/Fs dataS 1.25 files/scripts_decompiled/`. This is read-only decompiler output. The folder label is unverified. The installed game VERSION reports 1.26.0.0.

- `i3d/I3DManager.lua` 84–88 and `CameraPath.lua` 24–26 show `g_i3DManager:loadI3DFile(path,false,false)`, followed by `getChild(parent,name)` with zero on a missing child. The controller owns loading, linking and lifetime. `DMFarmlandBirdPose.bind(root,name)` starts at the species transform, resolves its required children once and returns nil if a required part is absent.
- `animals/wildlife/WildlifeInstanceMover.lua` 319–324 shows normalised travel along local positive Z with Y up. The common controller owns root position, attitude, clearance, flight trajectory and species visibility. The pose module changes only transforms below the root.
- `vehicles/specializations/AnimatedVehicle.lua` 914–922 and 1214–1218 applies `setTranslation(node,x,y,z)`, `setRotation(node,rx,ry,rz)`, `setScale(node,sx,sy,sz)` and `setVisibility(node,visible)`. Installed `sdk/debugger/scriptBinding.xml` 1229–1237, 6071–6077, 6110–6117, 6512–6519 and 6544–6549 corroborates the signatures, local coordinates, radians and missing-child behaviour. `utils/MathUtil.lua` 146 and 256 uses asin and atan2.
- Call `DMFarmlandBirdPose.animate(rig,state,time,phase,speed,progress)` before showing the root. Inputs are seconds, continuous gait or wing radians, speed in metres per second and action progress from 0 to 1. The routine returns zero additional root height. Use the rig's `lift` above the support surface. Inverting the trunk pitch at each hip and counter-rotating the foot holds the supporting claws on the local plane through standing, perch, walking, running and pecking poses. The gameplay contact solver still determines the actual support and slope. The perch stance uses flat support.
- On launch and landing, lift the feet before curling the toes and delay downstrokes near contact. A full downstroke in flight extends below the resting plane, particularly on the lapwing. Sufficient flight clearance is required before the normal wing beat begins. This pose module does not make collision queries, choose an escape route, update habitat, register a listener or change save data.

## Virtual checks

Run `python source/farmland_pose_checks.py` after packaging. The script uses the packaged Lua and hierarchy with the original model vertices, checks pivots within one micrometre of the authored values, then composes limb transforms for 61 instants in each of nine states per bird. It measures foot support through grounded poses, the first half of launch, the final half of landing and bill height near the bottom of a peck. An optional existing directory argument writes representative JSON transforms for local Blender renders.

In the isolated source test the seven rigs passed 3,843 pose samples. The lowest supported claw was within one micrometre of the neutral plane. At the sampled peck the lowest head vertex was 0.59–1.12 mm above it. Airborne bounds are relative to the original resting pose with no trajectory or terrain added. Converter warnings about nonbinary triangle sets refer to the temporary source file before export. These checks do not establish the appearance of the converted material, ground support, wing clearance or performance in FS25.
