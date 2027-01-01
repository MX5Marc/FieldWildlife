-- The installed PF comparison is a separate, local-only test. Here the
-- providers are deliberately minimal, with distinct parcel and farm IDs.
local m=g_currentMission
local crop,typeById=FSDensityMapUtil.getFruitTypeIndexAtWorldPos,g_fruitTypeManager.getFruitTypeByIndex
local farm,remote,anchor,queries,lastX,lastZ=2,false,31,0
local function reject() error("unexpected provider access") end
FarmManager={MAX_FARM_ID=8,SPECTATOR_FARM_ID=0}
function m:getFarmId() return farm end
function m:getIsServer() return not remote end
local parcels={[31]={totalFieldArea=1},[47]={totalFieldArea=3},[88]={totalFieldArea=.01},[99]={totalFieldArea=90}}
local owners={[31]=2,[47]=2,[88]=2,[99]=3}
g_farmlandManager={farmlandMapping=owners,
    getFarmlandById=function(_,id) return parcels[id] end,
    getFarmlandIdAtWorldPosition=function(_,x,z) queries=queries+1 lastX,lastZ=x,z return anchor end}
local values={}
local function providers(a,b)
    local defs={{"LIME",15},{"TILLAGE",10},{"SOIL_SAMPLING",15},{"NITROGEN",30},{"HERBICIDE",30}}
    for i,s in ipairs(defs) do
        local object={farmlandDatas={[31]={fraction=a},[47]={fraction=b}}}
        function object:getScore(id)
            assert(not remote and self.farmlandDatas[id],"unavailable data must never be initialized")
            return self.farmlandDatas[id].fraction
        end
        values[i]={id=s[1],maxScore=s[2],object=object}
    end
    local score={scoreValues=values,getTotalScore=reject}
    FS25_precisionFarming={g_precisionFarming={environmentalScore=score}}
    return score
end
local function check(want)
    local f=DMFieldHealth.multiplier(-7.1,13)
    assert(math.abs(f-want)<1e-10,"unexpected multiplier "..f.." wanted "..want)
end
check(1)
assert(queries==0)
local score=providers(0,1)
check(1.1)
assert(lastX==-7.1 and lastZ==13)
for _,v in ipairs(values) do assert(v.object.farmlandDatas[88]==nil) end
local first=values[1]
first.object.farmlandDatas[31]=nil
check(1.1075)
assert(first.object.farmlandDatas[31]==nil)
first.maxScore=16 check(1) first.maxScore=15
first.id="FUTURE" check(1) first.id="LIME"
first.object.farmlandDatas[31]={fraction=0/0} check(1)
first.object.farmlandDatas[31]={fraction=1.2} check(1)
first.object.farmlandDatas[31]={fraction=math.huge} check(1)
score=providers(1,1)
check(1.2)
anchor=0 check(1) anchor=99 check(1) anchor=31
owners[31]=0 check(1) owners[31]=2
farm=0 check(1) farm=9 check(1) farm=2
parcels[31].totalFieldArea=0 parcels[47].totalFieldArea=.01 check(1)
parcels[31].totalFieldArea=1 parcels[47].totalFieldArea=3
remote=true check(1)
for _,v in ipairs(values) do v.object.farmlandDatas[31].clientScore=1 v.object.farmlandDatas[47].clientScore=0 end
check(.9)
remote=false
g_precisionFarming=FS25_precisionFarming.g_precisionFarming FS25_precisionFarming=nil
check(.9) g_precisionFarming=nil check(1)
score=providers(1,0)
m.realisticFarmFinance={repository={loaded=true},multiplayer={ready=false}}
check(1)
local bridge={scoreModule=score}
function bridge:getScoreFarmlandMapping(actual)
    assert(actual==owners)
    return {[31]=2,[47]=2,[88]=2,[99]=3}
end
FS25_DM_RealisticFarmFinance={RFF_PrecisionFarmingIntegration=bridge}
owners[31]=3 check(.9)
assert(owners[31]==3 and g_farmlandManager.farmlandMapping==owners)
m.realisticFarmFinance.repository.loaded=false check(1)
m.realisticFarmFinance.repository.loaded=true
remote=true check(1)
remote=false
m.realisticFarmFinance=nil FS25_DM_RealisticFarmFinance=nil
check(1) owners[31]=2 check(.9)

-- Stratified draws independent of the controller random sequence, exactly
-- 1000 uniformly spaced samples for each habitat / species window.
local cover="MEADOW"
local stage="harvestReady"
function FSDensityMapUtil.getFruitTypeIndexAtWorldPos() return 74,31 end
function g_fruitTypeManager:getFruitTypeByIndex(idx)
    return {name=cover,getGrowthStateName=function() return stage end}
end
setup("yard",41234567)
listener:update(20)
local p=listener.pollinators
local original=p.rand
local draw
p.rand=function(self,lo,hi)
    if lo==0 and hi==1 then return draw end
    return original(self,lo,hi)
end
for _,case in ipairs({{0,600},{.25,675},{.5,750},{.75,825},{1,900}}) do
    providers(case[1],case[1])
    for _,queen in ipairs({false,true}) do
        local n=0
        queries=0
        for i=1,1000 do
            draw=(i-.5)/1000
            p:survey(not queen,queen)
            if p.visit then
                assert(p.visit.x==lastX and p.visit.z==lastZ and p.visit.bee==queen)
                n=n+1 p.visit=nil
            end
        end
        assert(n==case[2] and queries==1000)
        print("HEALTH",case[1]*100,queen and "bumblebee" or "butterfly",n,"/ 1000 eligible")
    end
end
queries=0
stage="cut" p:survey(true,true)
cover="GRASS" stage="harvestReady" p:survey(false,true)
assert(queries==0 and not p.visit)
cover="MEADOW" rain=1 p.nextSurvey=0 listener:update(50)
assert(queries==0 and not p.visit)
finish()

-- End-to-end fixed observer. The worker schedule must be invariant even
-- when the wild trajectory and admissions change. The mid-point must be
-- identical to a standalone run, including every random draw.
local function trial(level)
    setup("yard",41234567) slope=0
    if level then providers(level,level) else FS25_precisionFarming=nil end
    local h={spec_beehive={isFxActive=true,wx=4,wz=0},spec_beecare={state=1,bees=14500},
        spec_beehiveextended={},getHiveState=reject,getBeePopulation=reject}
    m.beehiveSystem={isFxActive=true,getBeehives=reject,getBeehiveInfluenceHiveCountAt=reject,beehivesSortedRadius={h}}
    local lastWorker,lastWild,workers,wild=nil,nil,{},{}
    queries=0
    for frame=1,18000 do
        listener:update(1000/30)
        p=listener.pollinators
        local w,v=p.returning,p.visit
        if w and w~=lastWorker then workers[#workers+1]=frame.."/"..w.angle end
        if v and v~=lastWild then wild[#wild+1]=frame.."/"..tostring(v.bee).."/"..v.x end
        lastWorker,lastWild=w,v
    end
    assert(#workers>0 and #wild>0 and queries<35 and (not level or queries>0))
    print("HEALTH ten minutes",level and level*100 or "standalone",#workers,"worker returns",queries,"lookups")
    local signature=table.concat(wild,",")..p.seed
    finish()
    return table.concat(workers,","),signature
end
local workers,wild=trial(nil)
for _,level in ipairs({0,.5,1}) do
    local observed,sequence=trial(level)
    assert(workers==observed and (level~=.5 or wild==sequence))
end
m.beehiveSystem=nil m.getFarmId=nil m.getIsServer=nil
FarmManager=nil g_farmlandManager=nil FS25_precisionFarming=nil
g_fruitTypeManager.getFruitTypeByIndex=typeById
FSDensityMapUtil.getFruitTypeIndexAtWorldPos=crop
print("PASS farm score, habitat gates, tenancy, remote and standalone fallback, independent worker")
