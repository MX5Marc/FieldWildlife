-- Acceptance conditions are observable positions, rotations, weather gating and cleanup.
local function run(seconds,fps,inspect)
    for i=1,seconds*fps do
        listener:update(1000/fps)
        if inspect then inspect(i/fps) end
    end
end
local function hidden()
    for _,b in ipairs(listener.birds) do
        assert(not entities[b.rig.root].visible,"unexpected bird")
    end
end
g_dedicatedServer={}
setup("mown")
run(20,30)
assert(lastId==1)
finish()
g_dedicatedServer=nil
setup("mown")
client=false
run(20,30)
assert(lastId==1)
finish()
setup("mown")
broken=true
run(1,30)
assert(not listener.active)
finish()
for _,kind in ipairs({"water","road","rain","snow","hail","night","gale","blocked"}) do
    setup(kind)
    rain=kind=="rain" and .75 or 0
    snow=kind=="snow" and .6 or 0
    hail=kind=="hail"
    obstacle=kind=="blocked"
    wind=kind=="gale" and 22 or 3
    g_currentMission.environment.isSunOn=kind~="night"
    run(720,15,hidden)
    finish()
end
local dives,visits,maxSpeed,maxStep,hoverSeconds={0,0},{0,0},{0,0},{0,0},0
local first={}
local sawFlap,sawTurn=false,false
for _,kind in ipairs({"mown","ploughed","patch","crop"}) do
    for _,fps in ipairs({15,30,60}) do
        setup(kind,37991218+fps*1024)
        local last,near,hover,hasTurn,hasFlap={}, {},0,false,false
        local reached={false,false}
        local prevRoll
        local wasFlying,exited=false,nil
        run(3800,fps,function(t)
            local count=0
            for i,b in ipairs(listener.birds) do
                local n=entities[b.rig.root]
                if n.visible then
                    local alt=n.y-getTerrainHeightAtWorldPos(42,n.x,0,n.z)
                    assert(alt>=.18, "underground")
                    if kind=="crop" then assert(alt>7,"attempted dive into tall crops") end
                    count=count+1
                    local prev=last[i]
                    if not prev then
                        visits[i]=visits[i]+1
                    else
                        local step=math.sqrt((n.x-prev.x)^2+(n.z-prev.z)^2)
                        maxSpeed[i]=math.max(maxSpeed[i],step*fps)
                        maxStep[i]=math.max(maxStep[i],math.abs(n.y-prev.y)*fps)
                        assert(step*fps<20 and math.abs(n.y-prev.y)*fps<30,
                            string.format("%s t=%.3f %s speed=%.3f climb=%.3f",kind,t,b.state,step*fps,(n.y-prev.y)*fps))
                        if i==1 and alt>17 and math.abs(entities[b.rig.body].roll)>.14 then hasTurn=true end
                        if i==2 and step<.00001 and alt>=10 and alt<21 then
                            hover=hover+1/fps
                            if hover>2 then
                                hoverSeconds=hoverSeconds+1/fps
                                assert(n.dx*wx+n.dz*wz<-.98,"not facing into wind")
                                local roll=entities[b.rig.right].roll
                                if prevRoll and math.abs(roll-prevRoll)>.07 then hasFlap=true end
                                prevRoll=roll
                            end
                        elseif i==2 then hover=0 end
                        if alt<.65 and not near[i] then
                            dives[i]=dives[i]+1
                            reached[i]=true
                            if not first[i] then first[i]=t end
                            if i==1 then assert(step*fps>6,"kite stalled") end
                            if kind=="patch" then assert(n.x>10 and n.x<79 and math.abs(n.z)<45) end
                        end
                    end
                    near[i]=alt<.65
                    last[i]={x=n.x,y=n.y,z=n.z}
                else
                    last[i]=nil
                end
            end
            assert(count<=1,"overlapping visible raptors")
            if count==1 and not wasFlying then
                assert(t>=120 and (not exited or t-exited>=300),"arrival too early")
            elseif count==0 and wasFlying then exited=t end
            wasFlying=count==1
        end)
        sawFlap,sawTurn=sawFlap or hasFlap,sawTurn or hasTurn
        assert(samples<40000 and overlaps<22000,"too many spatial queries")
        print(kind,fps,samples,overlaps,reached[1],reached[2])
        finish()
    end
end
assert(sawFlap and sawTurn and dives[1]>0 and dives[2]>0,"hunting coverage incomplete")
for i=1,2 do
    setup("mown",38006578)
    local tested=false
    run(6500,15,function()
        local b=listener.birds[i]
        if not tested and (b.state=="sweep" or b.state=="stoop") then
            tested=true
            obstacle=true
        elseif obstacle and b.state=="escape" then
            assert(b.y-getTerrainHeightAtWorldPos(42,b.x,0,b.z)>3,"late abort")
            obstacle=false
        end
    end)
    assert(tested and not obstacle,"did not abort attack")
    finish()
end
local lowFrames = 0
for i=1,8 do
    setup("mixed",45718943+i*1317)
    slope=1.5
    run(1150,24,function()
        for _,b in ipairs(listener.birds) do
            local n=entities[b.rig.root]
            if n.visible and n.y-getTerrainHeightAtWorldPos(42,n.x,0,n.z)<1.5 then
                lowFrames=lowFrames+1
                assert(n.x%8>=2,"crossed uncut rows at low altitude")
            end
        end
    end)
    finish()
end
assert(lowFrames>0,"no low passes through mixed fixture")
print("Mixed fields, low frames over open strips",lowFrames,"over standing crop",0)
setup("mown")
for j=1,12000 do
    listener:update(100)
    if listener.visitor and listener.visitor.state~="arrive" then break end
end
assert(listener.visitor,"no dusk trial visitor")
g_currentMission.environment.isSunOn=false
run(28,30)
hidden()
g_currentMission.environment.isSunOn=true
px,pz=990,-987
run(110,30,hidden)
px,pz=-850,960
wind,wx,wz=0,0,0
run(90,30,hidden)
finish()
for i=1,2 do
    print(string.format("species %d | visits %d strikes %d first %.1fs peak horizontal %.2f m/s peak vertical %.2f m/s",i,visits[i],dives[i],first[i],maxSpeed[i],maxStep[i]))
end
print("PASS | steady upwind hover seconds",math.floor(hoverSeconds))
