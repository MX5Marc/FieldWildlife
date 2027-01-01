-- The "patch" fixture is a field x=12..76, |z|<=42, surrounded by dry terrain.
local function start(kind,time,sun,seed)
    setup(kind,seed)
    px,pz,slope=8,0,0
    local env=g_currentMission.environment
    env.dayTime,env.isSunOn=time*60000,sun
    env.daylight={logicalNightStartMinutes=1200,logicalNightEndMinutes=360}
    listener:update(20)
    local m=assert(listener.margins)
    assert(not listener.yard.home)
    return m,entities[m.mouse.r.root],entities[m.owl.root]
end
for _,rate in ipairs({15,30,60}) do
    local m,a,b=start("patch",1170,true)
    local count,flight,moving,still,peak,low,prev,reversal,bank,flap,glide=0,0,0,0,0,100,nil,0,0,false,false
    local sign=0
    for j=1,240*rate do
        listener:update(1000/rate)
        if a.visible then
            count=count+1
            assert(a.x<12 and a.x>4 and math.abs(a.z)<12 and math.abs(a.y-34.021)<.00001,"off margin or ground")
            if prev and math.abs(a.x-prev.x)+math.abs(a.z-prev.z)<.00001 then still=still+1 else moving=moving+1 end
            prev={x=a.x,z=a.z}
        else prev=nil end
        if b.visible then
            assert(not listener.visitor and not entities[listener.kite.rig.root].visible and not entities[listener.falcon.rig.root].visible)
            flight=flight+1
            local y=b.y-34
            peak,low=math.max(peak,y),math.min(low,y)
            assert(b.x>-25 and b.x<54 and math.abs(b.z)<70 and y>1.1,"unsafe or distant flight")
            if math.abs(b.dz)>.55 then
                local s=b.dz>0 and 1 or -1
                if s~=sign and sign~=0 then reversal=reversal+1 end
                sign=s
            end
            bank=math.max(bank,math.abs(entities[m.owl.body].roll))
            local arm=entities[m.owl[2].arm].roll
            flap=flap or arm>.46
            glide=glide or math.abs(arm-.087)<.001
        end
    end
    assert(moving>rate and still>rate and count<rate*32,"mouse should dash and pause")
    assert(flight>24*rate and flight<39*rate and peak>9 and low<2.2 and reversal>=2 and bank>.25 and flap and glide,"quartering")
    print(string.format("MARGIN %d Hz | mouse %.2fs moving %.2fs paused | owl %.2fs %.2f..%.2fm %d reversals",rate,moving/rate,still/rate,flight/rate,low,peak,reversal))
    finish()
end
for _,kind in ipairs({"water","crop","mown","yard","noon","rain","hail","blocked","limit"}) do
    local m,a,b=start(kind=="noon" and "patch" or (kind=="rain" or kind=="hail" or kind=="blocked" or kind=="limit") and "patch" or kind,
        kind=="noon" and 780 or 1170,true)
    if kind=="rain" then rain=.7 elseif kind=="hail" then hail=true elseif kind=="blocked" then obstacle=true
    elseif kind=="limit" then px,pz=1022,1022 end
    m.nextMouse,m.nextOwl=0,0
    for i=1,60 do listener:update(50) assert(not a.visible and not b.visible,kind) end
    finish()
end
local m,a,b=start("patch",380,true)
m.nextMouse,m.nextOwl=0,0
listener:update(25)
assert(a.visible and b.visible,"dawn")
boxes[804]={b.x,b.y,b.z,.8,.8,.8,group=CollisionFlag.ROAD}
px,pz=a.x-1.7,a.z
listener:update(40)
assert(not b.visible,"road bridge")
for i=1,6 do listener:update(40) end
assert(m.mouse.retreat,"player disturbance")
for i=1,60 do listener:update(40) end
assert(not a.visible,"escape")
finish()
m,a,b=start("patch",1170,true)
boxes[812]={0,34.0625,0,100,.0625,100,group=CollisionFlag.STATIC_OBJECT}
m.nextMouse=0
listener:update(25)
assert(a.visible and math.abs(a.y-34.146)<.0001,"raised support")
boxes[813]={a.x-1.62,a.y+.61,a.z,.42,.53,.51,group=CollisionFlag.VEHICLE}
for i=1,7 do listener:update(40) end
assert(m.mouse.retreat or not a.visible,"machine disturbance")
finish()
m,a,b=start("patch",1170,true)
boxes[812]={0,34.0625,0,100,.0625,100,group=CollisionFlag.ROAD}
m.nextMouse=0
listener:update(25)
assert(not a.visible,"road pavement")
finish()
m,a,b=start("patch",1340,false)
m.nextMouse=0
listener:update(25)
assert(a.visible,"night mouse")
g_currentMission.environment.isSunOn=true
g_currentMission.environment.dayTime=720*60000
listener:update(25)
assert(not a.visible and not b.visible,"day reset")
finish()
m,a,b=start("patch",1170,true)
m.nextOwl=0
listener.nextVisit=0
listener:update(25)
assert(b.visible and not listener.visitor,"simultaneous arrival")
for i=1,100 do listener:update(33) assert(b.visible and not listener.visitor) end
wind=16
for i=1,18 do listener:update(33) end
assert(not b.visible and listener.nextVisit>listener.time+295 and m.nextOwl>listener.time+295,"wind or shared cooldown")
finish()
-- Let a daytime bird arrive first and keep the slot until departure and cooldown.
m,a,b=start("mown",780,true)
-- Exercise the original kite or kestrel departure path. Buzzard has a separate slot test.
listener.country.seed=80000
listener.nextVisit=0
for i=1,300 do
    listener:update(50)
    if listener.visitor then break end
end
local visitor=assert(listener.visitor,"daytime raptor")
surface="patch"
local env=g_currentMission.environment
env.dayTime=1195*60000
m.nextOwl=0
for i=1,10 do listener:update(50) assert(listener.visitor and not b.visible,"overlapping arrivals") end
env.isSunOn=false
env.dayTime=1205*60000
for i=1,700 do
    listener:update(50)
    assert(not b.visible,"owl arrived before the raptor finished leaving")
    if not listener.visitor then break end
end
assert(not listener.visitor and not entities[visitor.rig.root].visible,"daytime bird did not leave")
for i=1,2999 do listener:update(100) assert(not b.visible,"owl ignored shared cooldown") end
for i=1,12 do listener:update(100) if b.visible then break end end
assert(b.visible,"slot did not reopen")
finish()
-- Actual collision plane on a continuous incline, then a discontinuous ledge.
m,a,b=start("patch",1170,true)
local terrain=getTerrainHeightAtWorldPos
function getTerrainHeightAtWorldPos(_,x,_,z) return 34+.15*x-.085*z end
m.nextMouse=0
local frames=0
for i=1,150 do
    listener:update(1000/60)
    if a.visible then
        local ny=1/math.sqrt(1+.15^2+.085^2)
        assert(math.abs(a.uy-ny)<.00001 and math.abs(a.ux+.15*ny)<.00001 and math.abs(a.uz-.085*ny)<.00001)
        assert(math.abs(a.y-(34+.15*a.x-.085*a.z)-.021/ny)<.00001)
        frames=frames+1
    end
end
assert(frames>100,"sloped mouse")
getTerrainHeightAtWorldPos=terrain
boxes[815]={7,34.015,0,.025,.015,2,group=CollisionFlag.STATIC_OBJECT}
assert(not m:path(m.mouse,assert(m:floor(6,0)),assert(m:floor(8,0)),"run"),"mouse crossed ledge")
finish()
g_currentMission.environment.daylight=nil
print("PASS margin weather, daylight, obstacle, disturbance, shared raptor limit and cleanup")
