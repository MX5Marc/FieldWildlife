# Field Wildlife · Phase 6 mammals

## Model references

- [Red fox · The Wildlife Trusts](https://www.wildlifetrusts.org/wildlife-explorer/mammals/red-fox) gives 62–72 cm head and body, a 40 cm brush, dark extremities, white underside and a pale tail tip. Our alert fox has a 67.6 cm nose-to-rump base contour and a draped brush. Guard hairs extend the neutral mesh to 108.7 cm overall. The eyes, lips, whiskers, cheek tufts, ear backs, tail, paws and high hocks have individual geometry.
- [Rabbit · The Wildlife Trusts](https://www.wildlifetrusts.org/wildlife-explorer/mammals/rabbit) gives a typical length of 40 cm, grey-brown coat, a white tail and shorter ears without the black tips of a brown hare. Our compact adult measures 39.8 cm from nose to rump and 44.4 cm including tail. The lowered muzzle grazes, ear flicks vary by side, both hind paws support an upright scan and the forepaws tuck in.
- [European hedgehog · The Wildlife Trusts](https://www.wildlifetrusts.org/wildlife-explorer/mammals/european-hedgehog) gives a 15–30 cm range and describes the yellow-tipped spines and furred face. Our animal is 27.2 cm including the spines. A mantle of 3,020 tapered, individually angled quills, a narrow nose, small ears, five toes per paw and a rapid low gait distinguish it.

Dimensions are measured on the authored neutral vertices. Ear, muzzle and limb poses change these bounds. Spines and fur are a visual simplification. All three models share the original 2048 × 2048 mammalFur_diffuse atlas. The mammal builder uses the existing generic primitives and conversion pipeline.

## Animation and contact

The root faces local positive Z with Y up. DMMammalPose.bind(root,name) resolves the named body, neck, head, ears, tail, paired hips, upper arms, lower limbs and paws. Fox hind legs have additional hocks. A missing required joint invalidates the rig. DMMammalPose.animate(rig,state,time,phase,speed,progress) expects local time in seconds, gait phase in radians, speed in metres per second and normalized action progress. Travel speed enters through the controller's phase advance. The returned offset is in metres and applies only to rabbit bounds. The caller owns support position and orientation, obstacle tests and the fox's pounce height.

The planar two-link leg solver uses the authored joint vectors with opposing elbow and knee bends. It limits horizontal reach to the limb's available extension. The paw stays level with the root's support plane. During a rabbit's upright scan the torso pivots about the hip and its hind legs compensate. Neutral paw contact is zero for all three rigs, with no surface-specific correction. Abrupt changes of terrain under a large animal remain a live-test consideration. Joint stepping can slide, especially at high escape speed.

## Engine contracts checked before authoring

Sources below are relative to ../References/Fs dataS 1.25 files/scripts_decompiled/. The folder name does not verify the source version. The installed game VERSION file reports 1.26.0.0.

- i3d/I3DManager.lua 84–88 and CameraPath.lua 23–27 show g_i3DManager:loadI3DFile(path,false,false), followed by getChild(parent,name) and a zero check. The controller loads the scene and binds the joints before linking the rig to the scene root. The pose helper never loads or deletes scene nodes.
- vehicles/specializations/AnimatedVehicle.lua 900–922 demonstrates applying local setTranslation(node,x,y,z) then setRotation(node,x,y,z). animals/wildlife/WildlifeInstanceMover.lua 318–325 sets direction on the root before updating animation. utils/MathUtil.lua 244–256 uses math.acos and math.atan2 for joint-angle mathematics.
- The installed sdk/debugger/scriptBinding.xml 1229, 3730, 5178, 6071–6079 and 6512 corroborates child lookup, loading, positive Z, local radians and parent-relative translation. The solver does not change GIANTS navigation, saved data or network state.

## Verification boundary

Run source/mammals.py to generate and convert all three rigs. Run source/mammal_poses.py after packaging to sample 101 poses per supported action in the packaged Lua. The optional output directory argument writes JSON pose records for the studio renderer. The test composes authored geometry through the simulated local transforms, checks all vertices against a flat support plane and verifies individual planted paws. The isolated development check used the converted hierarchy and local pose script directly and passed all 2,323 samples. The rabbit's lowest muzzle point during a sampled graze was approximately 9 mm above the plane. Converted mesh appearance, uneven terrain, obstacle response and frame rate still require live testing.
