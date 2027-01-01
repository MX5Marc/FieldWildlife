-- Synthetic reference yard in metres. A solid shed, a raised slab, a pallet and shallow water.
local total,perched,triggered,dayMouse,nightMouse={},0,0,0,0
local function yard(seed,night)
    setup("yard",seed)
    g_currentMission.environment.isSunOn=not night
    slope=0
    g_currentMission.placeableSystem.placeables={{rootNode=90001,configFileName="MyMap/cowBarnSmall.xml",
        getPosition=function() return 11,34,0 end}}
    boxes[100]={11,36,0,4,2,8,group=CollisionFlag.BUILDING}
    boxes[101]={1,34.05,4,4,.05,3,group=CollisionFlag.STATIC_OBJECT,filter=CollisionFlag.WATER}
    boxes[102]={-6,34.6,-2,.75,.6,1.2,group=CollisionFlag.DYNAMIC_OBJECT}
    boxes[103]={0,34.01,-8,2,.01,1,group=CollisionFlag.WATER}
    listener:update(33)
    local y=assert(listener.yard)
    assert(not y:floor(0,-8),"accepted shallow water")
    boxes[103][2]=37
    assert(not y:floor(0,-8),"accepted submerged ground")
    boxes[103][2]=34.01
    assert(math.abs(y:floor(1,4).y-34.1)<.001,"wrong pad height")
    local m=y.animals[1]
    assert(not y:path(m,{x=-7,y=34,z=-2},{x=-5,y=34,z=-2},"run"),"accepted path across pallet")
    assert(not y:path(m,{x=6,y=34,z=0},{x=16,y=34,z=0},"run"),"accepted path across shed")
    return y
end
for _,fps in ipairs({15,30,60}) do
    for trial=1,3 do
        local night=trial==3
        local y=yard(19528654+trial*14013+fps*811,night)
        local before,flock,wing,tail={},0,false,false
        local removed,approach
        for frame=1,240*fps do
            listener:update(1000/fps)
            local sparrows=0
            for i,a in ipairs(y.animals) do
                local n=entities[a.r.root]
                if n.visible then
                    assert(i==1 or not night,"night bird")
                    if i==1 and not before[i] then
                        if night then nightMouse=nightMouse+1 else dayMouse=dayMouse+1 end
                    end
                    if i>=4 then sparrows=sparrows+1 end
                    total[i]=(total[i] or 0)+1
                    if i==2 and math.abs(entities[a.r.tail].pitch)>.2 then tail=true end
                    if i>1 and math.abs(entities[a.r.armL].roll)>.5 then wing=true end
                    assert(n.y>=34.015,"under yard")
                    for id,b in pairs(boxes) do
                        if id~=104 and b.group~=CollisionFlag.WATER then
                            assert(math.abs(n.x-b[1])>=b[4] or math.abs(n.z-b[3])>=b[6] or
                                   n.y>=b[2]+b[5],"intersected "..id)
                        end
                    end
                    if n.y>38 and n.y<38.11 and before[i] and n.x==before[i].x and n.z==before[i].z then
                        perched=perched+1
                        if not removed and i==3 then removed=frame end
                    end
                    if not approach and i==2 and n.y<34.16 then
                        approach=frame
                        boxes[104]={n.x+1,34.6,n.z,.38,.6,.6,group=CollisionFlag.VEHICLE}
                    elseif approach and frame==approach+fps and i==2 then
                        assert(n.y>34.5,"ignored tractor")
                        triggered=triggered+1
                    end
                    before[i]={x=n.x,z=n.z}
                else before[i]=nil end
            end
            if removed and frame==removed then boxes[100]=nil end
            if removed and frame==removed+fps then
                local n=entities[y.animals[3].r.root]
                assert(not n.visible or n.y>38.15 or n.y<37.8,"remained on deleted roof")
                boxes[100]={11,36,0,4,2,8,group=CollisionFlag.BUILDING}
            end
            flock=math.max(flock,sparrows)
            for _,b in ipairs(listener.birds) do assert(not entities[b.rig.root].visible,"yard raptor") end
        end
        print("yard",fps,night and "dark" or "day",flock,"sparrows",overlaps,"volume checks")
        if not night then assert(flock>=2 and wing and tail,"missing pose or flock") end
        g_currentMission.placeableSystem.placeables={}
        for j=1,fps*4 do listener:update(1000/fps) end
        for _,a in ipairs(y.animals) do assert(not entities[a.r.root].visible,"remained in removed yard") end
        finish()
    end
end
assert(dayMouse>0 and nightMouse>0 and triggered>0 and perched>0)
print("PASS yard | mice day/night",dayMouse,nightMouse,"stationary perch frames",perched,"tractor departures",triggered)
print("visible frames mouse wagtail robin sparrows 1-4",unpack(total))
