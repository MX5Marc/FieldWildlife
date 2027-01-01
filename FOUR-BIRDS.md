# Four bird visual update

The approved scope is the robin, pied wagtail, red kite and common kestrel, in the style of the house sparrow and mouse. Use before and after renders at the same scale and in the same light. Preserve the mouse and both sparrows, the flight controller, spawn limits and save behaviour. No deployment for this review.

## Engine inspection before implementation

Relative to ../References/Fs dataS 1.25 files/scripts_decompiled. The last in-game trial reported 1.26.0.0. The reference is decompiled and its folder label alone cannot confirm compatibility.

- i3d/I3DManager.lua 84–88 translates :loadI3DFile(path,false,false) to the engine loader. Keep the named transform under its scene container and the existing child names, including the hand under each raptor arm.
- animals/wildlife/WildlifeInstanceMover.lua 319–324 normalises movement for setDirection(root,dx,0,dz,0,1,0). Keep +Z forward, +Y up and unit root scale. vehicles/specializations/AnimatedVehicle.lua 914–922 applies local setTranslation(node,x,y,z), setRotation(node,rx,ry,rz), setScale(node,sx,sy,sz). The farmyard pose resolves the support and root first, then the body pivot, head, legs, tail and wing scale and angle before showing the rig. Raptor poses retain the body, wrists, head, feet and fanned tail rotation hierarchy.
- Installed FS25 sdk/debugger/scriptBinding.xml 1229, 3722, 3730, 3884, 5178–5187, 6071, 6110, 6512 and 6544 confirm the scene, local transform and visibility signatures. The editor inspection reads vertices with getShapeVertexPositions and transforms them into root space via localToLocal(node,root,x,y,z). See IMPLEMENTATION.md and MOUSE-SPARROW.md for the existing loop and support contracts.

Approximate design references from the Wildlife Trusts are the [robin](https://www.wildlifetrusts.org/wildlife-explorer/birds/thrushes-chats-flycatchers-starling-dipper-and-wren/robin), [pied wagtail](https://www.wildlifetrusts.org/wildlife-explorer/birds/larks-sparrows-pipits-wagtails-and-dunnock/pied-wagtail), [red kite](https://www.wildlifetrusts.org/wildlife-explorer/birds/birds-prey/red-kite) and [kestrel](https://www.wildlifetrusts.org/wildlife-explorer/birds/birds-prey/kestrel). These are species guides, not rigid dimensions for every individual. All mesh and colour patterns are original.
