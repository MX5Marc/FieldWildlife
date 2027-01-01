-- Real packaged controller and transforms in the synthetic collision world.
local function start(kind,minutes,sun)
    setup(kind,48141837)
    slope=0
    local e=g_currentMission.environment
    e.currentSeason,e.dayTime,e.isSunOn=Season.SPRING,(minutes or 720)*60000,sun~=false
    e.daylight={logicalNightStartMinutes=1200,logicalNightEndMinutes=360}
    listener:update(25)
    listener.nextVisit,listener.margins.nextOwl=math.huge,math.huge
    local c=assert(listener.country)
    c.nextGroup=math.huge
    return c,e
end

local getFruit=g_fruitTypeManager.getFruitTypeByIndex
local function plant(name)
    g_fruitTypeManager.getFruitTypeByIndex=function(_,i)
        local desc=getFruit(nil,i)
        desc.name=name
        return desc
    end
end
plant("GRASS")
local c,e=start("mown")
assert(not next(c.pool),"eager loading")
assert(c:cover(18,0)=="mown")
plant("WHEAT")
assert(c:cover(18,0)=="stubble")
surface="crop"
assert(c:cover(18,0)=="cereal")
surface="ploughed"
assert(c:cover(18,0)=="worked")
surface="water"
assert(c:cover(18,0)==nil and not c:survey(e))
surface="mown"
assert(not c:window("redFox",e) and not c:window("hedgehog",e))
e.dayTime,e.isSunOn=355*60000,false
assert(c:window("redFox",e) and c:window("europeanRabbit",e))
assert(c:window("hedgehog",e) and not c:window("lapwing",e))
e.currentSeason=Season.WINTER
assert(not c:window("hedgehog",e))
finish()

for _,fps in ipairs({15,30,60}) do
    for _,name in ipairs({"europeanRabbit","hedgehog","redFox","pheasant","lapwing","skylark","greyPartridge","starling","yellowhammer"}) do
        local night=name=="hedgehog"
        plant((name=="pheasant" or name=="greyPartridge" or name=="yellowhammer") and "BARLEY" or "GRASS")
        c,e=start("mown",night and 1330 or 1190,not night)
        c.seed=1
        local g=assert(c:begin(name,18,0,0,e,true),name)
        local n=#g.animals
        if name=="pheasant" then assert(n==2 and g.animals[2].name=="pheasantHen") end
        if name=="starling" or name=="greyPartridge" or name=="europeanRabbit" then assert(n>=2) end
        local a=g.animals[1]
        local states,peak,flight,bank,landed={},0,0,0,false
        local node=entities[a.r.root]
        local x,y,z=node.x,node.y,node.z
        local changed=false
        for frame=1,55*fps do
            listener:update(1000/fps)
            if not c.group then break end
            states[a.state]=true
            if node.visible then
                assert(math.abs(node.x-x)+math.abs(node.z-z)+math.abs(node.y-y)<33/fps,name.." jumped")
                if not g.leaving and a.air then
                    peak=math.max(peak,node.y-34)
                    bank=math.max(bank,math.abs(a.air.roll))
                    if node.y>24+34 then flight=flight+1/fps end
                elseif peak>0 and not g.leaving and not a.air then
                    assert(math.abs(node.y-34-a.r.lift)<.0001)
                    landed=true
                end
                if math.abs(node.x-x)+math.abs(node.z-z)>.00001 then changed=true end
                x,y,z=node.x,node.y,node.z
            end
        end
        assert(changed and not c.group and not node.visible and c.nextGroup-listener.time>=144,name.." lifetime")
        if name=="skylark" then assert(peak>25 and flight>9 and landed,"song flight") end
        if name=="lapwing" then assert(peak>6 and bank>.6 and landed,"spring display") end
        if name=="europeanRabbit" then assert(states.graze and states.upright and states.flee) end
        if name=="hedgehog" then assert(states.sniff and states.flee) end
        if name=="redFox" then assert(states.listen and states.flee and states.pounce and states.trot,"fox sequence") end
        if name=="yellowhammer" or name=="starling" or name=="greyPartridge" or name=="pheasant" then
            assert(states.peck and states.fly,name.." feeding or escape")
        end
        finish()
    end
    print("COUNTRYSIDE",fps,"fps, complete visits, spring display and song flight")
end

-- A tractor approaches from the far side, opposite the observer.
plant("WHEAT")
for _,name in ipairs({"pheasant","greyPartridge","starling"}) do
    c,e=start("mown")
    c.seed=44000
    local g=assert(c:begin(name,18,0,0,e,true))
    local actors={}
    for i,a in ipairs(g.animals) do actors[i]={actor=a,x=a.p.x} end
    assert(#actors>=2)
    boxes[83]={29,35,0,.75,1,1,group=CollisionFlag.VEHICLE}
    local first,last=math.huge,0
    for j=1,120 do
        boxes[83][1]=math.max(21,29-j*.22)
        listener:update(25)
        for _,t in ipairs(actors) do
            if t.actor.air and not t.launched then
                t.launched=j
                first,last=math.min(first,j),math.max(last,j)
            end
        end
    end
    for _,t in ipairs(actors) do
        local node=entities[t.actor.r.root]
        assert(t.launched and node.visible and node.x<t.x-6 and node.y>36,name.." wrong escape")
    end
    assert(first>10 and first<last,"early or synchronised flock")
    finish()
end
print("COUNTRYSIDE tractor scatter, three groups")

-- Thin support, lost support and a broad roof.
c,e=start("mown")
boxes[92]={18,34.5,2,12,.5,.065,group=CollisionFlag.BUILDING}
assert(c:perchAt(18,2))
local g=assert(c:begin("yellowhammer",18,0,0,e,true))
local a=g.animals[1]
assert(a.p.perch and math.abs(entities[a.r.root].y-35-a.r.lift)<.0001)
boxes[92]=nil
listener:update(25)
assert(not c.group and not entities[a.r.root].visible)
boxes[92]={18,34.5,2,12,.5,2,group=CollisionFlag.BUILDING}
assert(not c:perchAt(18,2))
finish()

for _,h in ipairs({0,.025,.12}) do
    for _,name in ipairs({"pheasant","starling","lapwing","yellowhammer"}) do
        c,e=start("mown")
        if h>0 then boxes[91]={18,34+h-.145,0,5,.145,5,group=CollisionFlag.BUILDING} end
        local r=c:rig(name,1)
        local p=assert(c:foot(18,0,r))
        assert(math.abs(p.y-34-h)<.00001)
        local b=c:member(name,1,p,0,r)
        c:launch(b,"away")
        for i=1,65 do assert(c:airStep(b,1/60),name.." take-off") end
        assert(entities[r.root].y>36)
        finish()
    end
end
print("COUNTRYSIDE narrow support and twelve launch cases")

-- Slope, ledge, flooded field, fence and an overhead obstruction.
c,e=start("mown")
local r=c:rig("redFox",1)
slope=1
local p=assert(c:foot(18,0,r))
assert(p.gx>.17 and p.gx<.2)
slope=0
boxes[90]={17,34,0,1,.11,1,group=CollisionFlag.BUILDING}
assert(not c:foot(18,0,r))
boxes[89]={19,34,0,1,.11,1,group=CollisionFlag.BUILDING}
local prev=nil
for k=-20,20 do
    prev=assert(c:foot(18+k*.02,0,r,prev),"seam")
    assert(math.abs(prev.y-34.11)<.00001)
end
boxes[90],boxes[89]=nil,nil
surface="water"
assert(not c:foot(18,0,r))
surface="mown"
boxes[90]={18,35,1,2,1,.018,group=CollisionFlag.BUILDING}
local b=c:member("redFox",1,assert(c:foot(18,0,r)),0,r)
c:travel(b,"trot",5,0)
for i=1,40 do if not c:step(b,1/60) then break end end
assert(b.p.z<.56,"nose through fence")
boxes[90]={18,37,3,2,3,.02,group=CollisionFlag.BUILDING}
local wing=c:rig("starling",1)
b=c:member("starling",1,assert(c:foot(18,0,wing)),0,wing)
c:launch(b,"away")
local clear=true
for i=1,60 do clear=c:airStep(b,1/60) if not clear then break end end
assert(not clear and b.air.last.z<3)
finish()

-- Deterministic field anchor, first a supported perch and then free soaring.
for _,perch in ipairs({true,false}) do
    c,e=start("mown")
    if perch then boxes[92]={0,34.5,26,12,.5,.065,group=CollisionFlag.BUILDING} end
    function c:rand(lo,hi)
        if hi==2*math.pi then return 0 end
        if lo==19 then return 24 end
        if lo==0 and hi==1 then return .1 end
        return DMCountryside.rand(self,lo,hi)
    end
    listener.nextVisit=0
    listener:update(20)
    local v=assert(c.buzzard)
    local node=entities[v.r.root]
    if perch then assert(v.p.perch and node.visible and not v.air) else assert(v.air.kind=="circle") end
    surface="patch"
    e.dayTime=1180*60000
    listener.margins.nextOwl=0
    local count,turn,aloft=0,0,0
    for i=1,1200 do
        if perch and i==50 then px,pz=0,16 end
        listener:update(50)
        assert(not listener.visitor and not listener.margins.flight,"competing raptors")
        if not c.buzzard then break end
        if node.visible then
            count=count+1
            if v.air then
                turn=math.max(turn,math.abs(v.air.roll))
                aloft=math.max(aloft,node.y-34)
            end
        end
    end
    assert(count>80 and not node.visible and not c.buzzard and listener.nextVisit>=listener.time+299)
    assert(listener.margins.nextOwl>=listener.time+299)
    if perch then assert(aloft>5 and count<250) else assert(turn>.1 and aloft>23 and count>900) end
    finish()
end
print("COUNTRYSIDE shared raptor slot, perch, soaring, departure and cooldown")

-- Isolate country visits from previous controllers and count all support rays.
for _,case in ipairs({{"starling",5},{"greyPartridge",4},{"europeanRabbit",3}}) do
    plant("GRASS")
    c,e=start("mown")
    local rays,probes,frames,peak=0,overlaps,0,0
    local cast=RaycastUtil.raycastClosest
    RaycastUtil.raycastClosest=function(...) rays=rays+1 return cast(...) end
    c.seed=121000
    local group=assert(c:begin(case[1],18,0,0,e,true))
    assert(#group.animals==case[2])
    while c.group and frames<60*55 do
        local before=rays
        frames=frames+1
        listener.time=listener.time+1/60
        c:update(1/60,e)
        peak=math.max(peak,rays-before)
    end
    RaycastUtil.raycastClosest=cast
    assert(not c.group)
    print("SPATIAL",case[1],case[2],frames,rays,peak,overlaps-probes)
    finish()
end

-- Survey selection must reach all the group types without direct spawning.
local found={}
local health,lookups=DMFieldHealth.multiplier,0
DMFieldHealth.multiplier=function(x,z) lookups=lookups+1 return health(x,z) end
for _,opts in ipairs({{"mown",720,true,"WHEAT"},{"mown",1180,true,"GRASS"},{"patch",1170,true,"GRASS"},
        {"patch",1300,false,"GRASS"},{"ploughed",720,true,"GRASS"}}) do
    plant(opts[4])
    c,e=start(unpack(opts))
    for i=1,180 do
        local calls=lookups
        local group=c:survey(e)
        if group then
            local k=group.name
            found[k]=(found[k] or 0)+1
            local sensitive=k=="lapwing" or k=="skylark" or k=="yellowhammer" or k=="greyPartridge"
            assert(lookups-calls==(sensitive and 1 or 0),k.." scoring")
            rain=.5
            listener:update(33)
            assert(not c.group,"bad weather")
            rain=0
            listener:weather()
        end
    end
    finish()
end
for _,n in ipairs({"redFox","europeanRabbit","hedgehog","pheasant","lapwing","skylark","yellowhammer","starling","greyPartridge"}) do
    assert(found[n],n.." unreachable")
    print("SURVEY",n,found[n])
end
DMFieldHealth.multiplier=health
g_fruitTypeManager.getFruitTypeByIndex=getFruit
print("PASS phase 6 and 7 encounters, supports, threats, selection, weather, raptor sharing and teardown")
