-- Controller acceptance tests. No third-party Lua or game data is distributed.
local mission,env=g_currentMission,g_currentMission.environment
local originalFruit=FSDensityMapUtil.getFruitTypeIndexAtWorldPos
local originalType=g_fruitTypeManager.getFruitTypeByIndex
local cover,queries
local stages={[18]="greenMiddle",[31]="harvestReady",[12]="cut",[3]="greenSmall"}
local function desc(name)
    return {name=name,getGrowthStateName=function(self,id) return stages[id] end}
end
local types={[102]=desc("MEADOW"),[74]=desc("GRASS"),[41]=desc("WHEAT"),[9]={}}
function FSDensityMapUtil.getFruitTypeIndexAtWorldPos(x,z)
    queries=queries+1
    assert(math.abs(x)<limit and math.abs(z)<limit)
    if cover=="meadow" or cover=="strip" and math.abs(x)<5 then return 102,31 end
    if cover=="regrowth" then return 102,18 end
    if cover=="grass" then return 74,31 end
    if cover=="cut" then return 102,12 end
    if cover=="sprouts" then return 102,3 end
    if cover=="crop" then return 41,31 end
    if cover=="unknown" then return 9,31 end
end
function g_fruitTypeManager:getFruitTypeByIndex(i) return types[i] end
local function start(kind)
    cover,queries=kind,0
    setup("yard",42100924)
    slope=0
    listener:update(16)
    return assert(listener.pollinators)
end
local function unused() error("unexpected call into external provider") end
local function hive(x,state,stock)
    return {spec_beehive={wx=x,wz=0,isFxActive=true},spec_beehiveextended={hiveCount="1"},
        spec_beecare={state=state,bees=stock},getHiveState=unused,getBeePopulation=unused}
end
local function install(...)
    local sys={isFxActive=true,getBeehives=unused,beehivesSortedRadius={...},
        getBeehiveInfluenceHiveCountAt=unused,getBeehiveInfluenceFactorAt=unused}
    mission.beehiveSystem=sys
    return sys
end
local function visible(r) return r~=nil and entities[r.root].visible==true end
local function inspect(v)
    local n=entities[v.rig.root]
    local h=n.y-getTerrainHeightAtWorldPos(42,n.x,0,n.z)
    assert(n.visible and h>.48 and h<2.2 and math.abs(n.dy)<.999)
    assert(math.abs(entities[v.rig.left].roll+entities[v.rig.right].roll)<1e-6)
    return n
end
-- Same fixed observer, weather and seed, one hour in each habitat.
local function hour(kind,managed,fps)
    local p=start(kind)
    if managed then install(hive(5,2,17000),hive(7,2,42000)) end
    local b,q,w,seq=0,0,0,{}
    local last,prev,oldDistance=nil,nil,nil
    local slow,fast=false,false
    for i=1,fps*3600 do
        listener:update(1000/fps)
        local v,r=p.visit,p.returning
        assert(not (visible(p.bee) and visible(p.brown)))
        assert((visible(p.bee) or visible(p.brown))==(v~=nil))
        assert(visible(p.worker)==(r~=nil))
        if v then
            local n=inspect(v)
            assert(v.rig==(v.bee and p.bee or p.brown))
            if v~=last then
                if v.bee then q=q+1 else b=b+1 end
                seq[#seq+1]=string.format("%d/%s/%.7f/%.7f",i,tostring(v.bee),n.x,n.z)
            elseif v.bee then
                local speed=math.sqrt((n.x-v.testX)^2+(n.z-v.testZ)^2)*fps
                slow=slow or speed<.12
                fast=fast or speed>1.25
            end
            v.testX,v.testZ=n.x,n.z
        end
        if r then
            assert(managed and r.x==5 and r.rig==p.worker)
            local n=inspect(r)
            local d=math.sqrt((n.x-5)^2+n.z^2)
            if r~=prev then w=w+1 assert(d>7.5)
            else assert(d<oldDistance and d>1.6,"worker should approach the colony") end
            oldDistance=d
        end
        last,prev=v,r
    end
    if q>0 then assert(slow and fast,"queen needs both inspection and travelling flight") end
    if managed then assert(w>0) else assert(w==0 and not p.worker) end
    print("POLLINATOR hour",fps,kind,managed and "BRE" or "solo","brown",b,"queen",q,"worker",w,"queries",queries)
    local signature=table.concat(seq,";")..p.seed
    finish()
    return b,q,signature
end
for _,fps in ipairs({15,30,60}) do
    local b,q,seq=hour("meadow",false,fps)
    local _,_,managed=hour("meadow",true,fps)
    assert(b>0 and q>0 and seq==managed,"apiary changed wild sightings")
end
local b,q=hour("grass",false,30)
assert(b>0 and q==0)
hour("strip",false,30)
hour("regrowth",false,30)
local cut,bees=hour("cut",true,30)
assert(cut+bees==0)
-- Compare equal numbers of eligible surveys, independent of visit duration.
local function admission(kind)
    local p=start(kind)
    local n=0
    for i=1,2500 do
        p:survey(true,true)
        if p.visit then n=n+1 end
        p.visit=nil
    end
    assert(queries==2500*16)
    finish()
    print("POLLINATOR admitted",kind,n,"/ 2500")
    return n
end
local grass,middle,meadow=admission("grass"),admission("regrowth"),admission("meadow")
assert(grass>0 and grass<middle and middle<meadow and meadow<2500)
for _,kind in ipairs({"sprouts","unknown","crop","yard","cut"}) do assert(admission(kind)==0) end

local p=start("meadow")
local function attempt()
    p.nextSurvey=0 p.nextHive=0
    listener.nextWeather=0
    listener:update(50)
end
local function quiet()
    for i=1,12 do attempt() assert(not p.visit and not p.returning) end
end
surface="water" quiet() surface="yard"
local h=hive(4,2,19000)
local sys=install(h)
env.isSunOn=false quiet() env.isSunOn=true
rain=.7 quiet() rain=0
snow=.7 quiet() snow=0
hail=true quiet() hail=false
temperature=8 quiet() temperature=19
wind=10 quiet() wind=3
env.currentSeason=Season.WINTER env.currentPeriod=SeasonPeriod.MID_WINTER quiet()
env.currentSeason=Season.SPRING env.currentPeriod=SeasonPeriod.MID_SPRING
for i=1,12 do if not p.visit then attempt() end end
assert(p.visit and p.visit.bee and p.returning)
cover="cut"
for i=1,8 do listener:update(50) end
assert(not p.visit and p.returning,"mowing must affect only the meadow visit")
obstacle=true listener:update(50)
assert(not p.returning and not visible(p.worker))
cover="meadow" quiet()
obstacle=false
for i=1,12 do if not p.visit then attempt() end end
assert(p.visit and p.returning)
local n=entities[p.visit.rig.root]
boxes[81]={n.x,n.y,n.z,.25,.25,.25,group=CollisionFlag.VEHICLE}
listener:update(50)
assert(not p.visit and not visible(p.bee))
boxes={}
finish()

-- Unsupported/partial providers and unavailable or inactive colonies.
p=start("yard")
mission.beehiveSystem={getBeehives=unused,isFxActive=true}
quiet()
sys=install(hive(6,1,0),hive(5,3,12000),hive(3,2,0),hive(17,2,10000),hive(4,4,12000),
    false,{spec_beehive={}},hive(3,2,0/0),hive(3,2,math.huge),hive(4,2,"35000"))
quiet()
sys=install(h)
sys.isFxActive=false quiet()
sys.isFxActive=true h.spec_beehive.isFxActive=false quiet()
h.spec_beehive.isFxActive=true
temperature=10 quiet() temperature=19
assert(not p.worker)
local function resumeAndStop(change)
    sys=install(hive(6,2,18000))
    attempt() assert(p.returning)
    change(sys,sys.beehivesSortedRadius[1])
    for i=1,7 do listener:update(50) end
    assert(not p.returning and not visible(p.worker))
end
resumeAndStop(function(s,h) h.spec_beecare.state=3 end)
resumeAndStop(function(s,h) h.spec_beecare.bees=0 end)
resumeAndStop(function(s,h) h.spec_beehive.isFxActive=false end)
resumeAndStop(function(s) s.beehivesSortedRadius={} end)
resumeAndStop(function() mission.beehiveSystem=nil end)
resumeAndStop(function() rain=.4 end) rain=0
resumeAndStop(function() px=32 end) px=0
sys=install(hive(3,1,14000),h)
attempt() assert(p.returning and p.returning.x==3,"active young colony")
finish()
g_dedicatedServer={}
setup("yard") install(h)
listener:update(40) assert(not listener.pollinators)
finish() g_dedicatedServer=nil
mission.beehiveSystem=nil
FSDensityMapUtil.getFruitTypeIndexAtWorldPos=originalFruit
g_fruitTypeManager.getFruitTypeByIndex=originalType
print("PASS pollinators, independent visits, weather, moving obstacles, hive lifecycle and clean teardown")
