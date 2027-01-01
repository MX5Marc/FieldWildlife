-- Black-box checks of the loaded roots and joints. Position relative to an
-- independent flat collision slab, motion bounds, gates, aborts and cleanup.
local function start(kind,season,seed,barn)
    setup(kind,seed)
    slope=0
    g_currentMission.environment.currentSeason=season
    if barn then
        g_currentMission.placeableSystem.placeables={{configFileName="farmBarn.xml",rootNode=90001,
            getPosition=function() return 0,34,24 end}}
        boxes[701]={0,37,24,7,3,6,group=CollisionFlag.BUILDING}
    end
    listener:update(20)
    local f=assert(listener.fields)
    return f,entities[f.hare.root],entities[f.swallow.root]
end
for _,fps in ipairs({15,30,60}) do
    local f,h,b=start("mown",Season.SUMMER,33000000+fps)
    local support=({[15]=CollisionFlag.ROAD,[30]=CollisionFlag.STATIC_OBJECT,[60]=CollisionFlag.BUILDING})[fps]
    boxes[700]={0,34.0625,0,150,.0625,150,group=support}
    local y=34.125
    local fed,watch,run,high,low,bank,up,down=false,false,false,false,false,false,false,false
    local left,right=false,false
    local prev,approach,maxH,minB,bframes=nil,nil,0,999,0
    local side,legs,landings
    local function checkStep(p,n,maxSpeed)
        if p then
            local d=math.sqrt((n.x-p.x)^2+(n.z-p.z)^2)*fps
            assert(d<=maxSpeed,"horizontal jump "..d)
            return d
        end
    end
    local seen=0
    for j=1,210*fps do
        listener:update(1000/fps)
        if h.visible then
            seen=seen+1
            if not approach then
                assert(math.abs(h.y-y)<.0001,"not on physical surface")
                local pitch=entities[f.hare.neck].pitch
                if pitch>1.25 then fed=true end
                if pitch<.1 then watch=true end
                if seen>6*fps then
                    approach=seen
                    local ux,uz=h.x,h.z
                    if fps==30 then
                        boxes[701]={ux-5*h.dx,y+1,uz-5*h.dz,1,1,1,group=CollisionFlag.VEHICLE}
                    else
                        px,pz=ux-14*h.dx,uz-14*h.dz
                    end
                    legs,landings=false,0
                end
            else
                local speed=checkStep(prev,h,12.1)
                if speed>6 then run=true end
                assert(h.y>=y-.0001 and h.y<=y+.241)
                maxH=math.max(maxH,h.y-y)
                if h.y>y+.19 and entities[f.hare[1].hip].pitch>1.1 then legs=true end
                if legs and h.y<y+.1 then landings=landings+1 legs=false end
                local change=prev.dz*h.dx-prev.dx*h.dz
                left=left or change<-.002
                right=right or change>.002
            end
            prev={x=h.x,z=h.z,dx=h.dx,dz=h.dz}
        end
        if b.visible then
            local speed=checkStep(side,b,13)
            if speed then assert(speed>7,"swallow stalled") end
            side={x=b.x,z=b.z}
            bframes=bframes+1
            assert(b.y>y+.7)
            minB=math.min(minB,b.y-y)
            high=high or b.y-y>9
            low=low or b.y-y<1.6
            bank=bank or math.abs(entities[f.swallow.body].roll)>.38
            local wing=entities[f.swallow[1].arm].roll
            up=up or wing>.35
            down=down or wing<-.45
        else side=nil end
    end
    assert(fed and watch and run and left and right and landings>=6 and seen<12*fps and maxH>.23,"hare gait or startle")
    assert(high and low and bank and up and down and bframes>=17*fps and bframes<=28*fps,"flight coverage")
    print(string.format("FIELD %d Hz: hare %d bounds apex %.3f m, swallow %.2f s floor %.3f m",fps,landings,maxH,bframes/fps,minB))
    finish()
end
for _,season in ipairs({Season.SPRING,Season.SUMMER,Season.AUTUMN,Season.WINTER}) do
    local f,h,b=start("yard",season,82910,true)
    f.nextPass,f.nextHare=0,0
    listener:update(40)
    assert(not h.visible)
    assert(b.visible==(season==Season.SPRING or season==Season.SUMMER),"season gate or barn")
    if b.visible then
        boxes[702]={b.x,b.y,b.z,.7,.7,.7,group=CollisionFlag.VEHICLE}
        listener:update(40)
        assert(not b.visible,"flew through obstruction")
    end
    finish()
end
for _,kind in ipairs({"water","crop","yard","night","rain","wind","obstacle","wet"}) do
    local f,h,b=start(kind,Season.SUMMER)
    if kind=="night" then g_currentMission.environment.isSunOn=false end
    if kind=="rain" then rain=1 end
    if kind=="wind" then wind=20 end
    if kind=="obstacle" then obstacle=true end
    if kind=="wet" then boxes[700]={0,35,0,100,.01,100,group=CollisionFlag.WATER} end
    listener.nextWeather,f.nextPass,f.nextHare=0,0,0
    listener:update(40)
    assert(not h.visible,"unsafe hare "..kind)
    if kind~="wet" then assert(not b.visible,"unsafe swallow "..kind) end
    finish()
end
-- Reject a bridge on preflight and stop a live pass if a deck appears ahead.
local f,h,b=start("mown",Season.SPRING)
boxes[790]={0,36,0,150,.20,150,group=CollisionFlag.ROAD}
f.nextPass=0
listener:update(40)
assert(not b.visible,"bridge passed initial circuit test")
boxes[790]=nil
f.nextPass=0
listener:update(40)
assert(b.visible)
for i=1,250 do
    listener:update(40)
    if b.y<36 then break end
end
assert(b.visible and b.y<36)
boxes[790]={b.x+b.dx,b.y,b.z+b.dz,.55,.40,.55,group=CollisionFlag.ROAD}
listener:update(50)
assert(not b.visible,"crossed a road deck in flight")
finish()
f,h,b=start("mown",Season.SPRING)
f.nextHare=0
listener:update(40)
assert(h.visible)
boxes[703]={h.x,h.y+.18,h.z,.14,.18,.14,group=CollisionFlag.BUILDING}
for i=1,8 do listener:update(40) end
assert(not h.visible,"hare ignored obstruction")
finish()
print("FIELD seasonal, yard, water, weather, obstacle and cleanup cases passed")
