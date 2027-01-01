-- Small, client-local visits. Local vegetation determines eligibility.
-- The optional farm score adjusts only the chance of a wild visit.
DMFieldPollinators={}
local P=DMFieldPollinators
local sin,cos,pi,abs,min,max=math.sin,math.cos,math.pi,math.abs,math.min,math.max
local function length(x,z) return math.sqrt(x*x+z*z) end
local function smooth(t)
    t=min(1,max(0,t))
    return t*t*(3-2*t)
end
local function loadRig(dir,name)
    local holder=g_i3DManager:loadI3DFile(dir..name..".i3d",false,false)
    if not holder or holder==0 then return end
    local function child(n,k)
        if n and n~=0 then return getChild(n,k) end
    end
    local root=child(holder,name)
    local body=child(root,"body")
    local left,right=child(body,"wingL"),child(body,"wingR")
    if not left or left==0 or not right or right==0 then delete(holder) return end
    setVisibility(root,false)
    link(getRootNode(),root)
    delete(holder)
    return {root=root,body=body,left=left,right=right}
end
function P:rand(lo,hi)
    self.seed=self.seed*16807%2147483647
    return lo+(hi-lo)*self.seed/2147483647
end
function P.new(o)
    local self=setmetatable({owner=o,seed=1+(o.seed+514033)%2147483646,
        mask=o.mask+CollisionFlag.WATER+CollisionFlag.ROAD}, {__index=P})
    self.brown=loadRig(o.directory,"meadowBrown")
    self.bee=loadRig(o.directory,"buffTailedBumblebee")
    if not self.brown or not self.bee then
        print("[FieldWildlife] Missing pollinator model or joint")
        self:delete()
        return nil
    end
    self.nextSurvey=self:rand(14,44)
    -- Keep colony visits on their own clock and random sequence.
    self.hiveSeed=1+(o.seed+1037071)%2147483646
    self.nextHive=4
    return self
end
function P:delete()
    if self.brown then delete(self.brown.root) self.brown=nil end
    if self.bee then delete(self.bee.root) self.bee=nil end
    if self.worker then delete(self.worker.root) self.worker=nil end
    self.returning=nil
    self.visit=nil
end

-- Read named growth states, never assume a particular density map index.
-- A mature meadow is a proxy for available flowers, not a flower location.
function P:habitat(x,z)
    if not self.owner:inside(x,z,2) then return 0 end
    local idx,state=FSDensityMapUtil.getFruitTypeIndexAtWorldPos(x,z)
    if not idx or not state or state<=0 then return 0 end
    local fruit=g_fruitTypeManager:getFruitTypeByIndex(idx)
    if not fruit or (fruit.name~="MEADOW" and fruit.name~="GRASS") or not fruit.getGrowthStateName then return 0 end
    local stage=fruit:getGrowthStateName(state)
    if stage~="greenMiddle" and stage~="harvestReady" then return 0 end
    local sys=g_currentMission.fieldGroundSystem
    if (sys:getValueAtWorldPos(FieldDensityMap.WATER_LEVEL,x,0,z) or 0)>0 then return 0 end
    if fruit.name=="MEADOW" then return stage=="harvestReady" and 1 or .66 end
    return .14
end
local function windows(o,env)
    local period=env.currentPeriod
    if not o.day or not env.isSunOn or not period or period<SeasonPeriod.EARLY_SPRING or period>SeasonPeriod.EARLY_AUTUMN then return false,false end
    local w=env.weather
    if w:getRainFallScale()>.05 or w:getSnowFallScale()>.05 or w:getIsHailing() then return false,false end
    local temp=w:getCurrentTemperature()
    if not temp then return false,false end
    return period>=SeasonPeriod.EARLY_SUMMER and temp>=14 and o.windSpeed<7,
        temp>=10 and o.windSpeed<9
end
function P:survey(butterfly,bee)
    local o=self.owner
    local total,rich,grass=0,nil,nil
    local theta=self:rand(0,2*pi)
    -- Eight possible flight centres near the player and eight wider samples.
    -- A good patch elsewhere cannot create an insect on bare ground here.
    for i=1,16 do
        local a=theta+i*2.399963
        local r=i<=8 and self:rand(2.1,4.7) or self:rand(6,14)
        local x,z=o.px+r*sin(a),o.pz+r*cos(a)
        local score=self:habitat(x,z)
        total=total+score
        if i<=8 and score>0 then
            if score>=.66 and (not rich or score>rich.score) then rich={x=x,z=z,score=score}
            elseif not grass then grass={x=x,z=z,score=score} end
        end
    end
    local anchor=rich or grass
    if not anchor or not butterfly and not (bee and rich) then return end
    local quality=total/16
    local chance=(.035+.715*quality)*DMFieldHealth.multiplier(anchor.x,anchor.z)
    if self:rand(0,1)>chance then return end
    local queen=bee and rich~=nil and (not butterfly or self:rand(0,1)<.44)
    local v={x=anchor.x,z=anchor.z,bee=queen,rig=queen and self.bee or self.brown,
        age=0,phase=self:rand(0,2*pi),angle=self:rand(-pi,pi),check=0,
        duration=queen and self:rand(8,14) or self:rand(11,19)}
    self.visit=v
end

-- Wings pivot about the thorax. Use a small rapid sweep for the translucent
-- bee wings rather than aliasing a biological wing frequency at game FPS.
function P:pose(v,bank)
    local t=v.age
    local beat,twist
    if v.bee then
        beat=.15+.48*sin(2*pi*6.8*t+v.phase)
        twist=.085*cos(2*pi*6.8*t+v.phase)
    else
        local effort=smooth(.89+sin(2.43*t+v.phase))
        beat=.26+effort*(.19+.87*sin(2*pi*4.58*t+v.phase))
        twist=.081*effort*cos(2*pi*4.58*t+v.phase)
    end
    setRotation(v.rig.body,v.bee and .09 or .045,0,bank)
    setRotation(v.rig.left,0,-twist,-beat)
    setRotation(v.rig.right,0,twist,beat)
end

function P:fly(v,dt)
    local o=self.owner
    v.age=v.age+dt
    if v.age>=v.duration or length(v.x-o.px,v.z-o.pz)>11 then return false end
    local t=v.age
    -- Alternate short, purposeful flights with a slow inspection of the sward.
    local inspect=v.bee and smooth((sin(t*2.34+v.phase)-.15)*1.57) or 0
    local omega=v.bee and 1.65-1.57*inspect or .94+.19*sin(t*2.81)
    v.phase=v.phase+dt*omega
    local u=v.phase
    local rx,rz=v.bee and 1.04 or 1.55,v.bee and .59 or .91
    local a=rx*sin(u)
    local b=rz*cos(u)+.16*sin(u*2.6)
    local ax,az=rx*cos(u),-rz*sin(u)+.416*cos(u*2.6)
    local c,s=cos(v.angle),sin(v.angle)
    local x,z=v.x+c*a+s*b,v.z-s*a+c*b
    if not o:inside(x,z,1) then return false end
    if t>=v.check then
        v.check=t+.28
        local value=self:habitat(v.x,v.z)
        if value==0 or v.bee and value<.66 or self:habitat(x,z)==0 then return false end
    end
    local approach=1-smooth(min(t,v.duration-t)/1.8)
    local h=v.bee and (.88-.29*inspect+.035*sin(7*t)) or (.91+.19*sin(3.8*t)+.057*sin(11.5*t))
    local y=getTerrainHeightAtWorldPos(g_terrainNode,x,0,z)+h+.85*approach
    return self:move(v,dt,x,y,z,math.atan2(ax,az)+v.angle)
end

function P:move(v,dt,x,y,z,yaw)
    local o=self.owner
    local dx,dy,dz=x-(v.ax or x),y-(v.ay or y),z-(v.az or z)
    if abs(dy)>.15+dt*2 or o.yard:occupied(x-.5*dx,y-.5*dy,z-.5*dz,
        .095+abs(dx)*.5,.095+abs(dy)*.5,.095+abs(dz)*.5,self.mask) then return false end
    local delta=yaw-(v.yaw or yaw)
    local bank=-.19*math.atan2(math.atan2(sin(delta),cos(delta)),dt)
    local pitch=dy/max(dt*.84,length(dx,dz))
    v.pitch=(v.pitch or 0)+(pitch-(v.pitch or 0))*min(1,dt*6)
    local f=length(1,v.pitch)
    setTranslation(v.rig.root,x,y,z)
    setDirection(v.rig.root,sin(yaw)/f,v.pitch/f,cos(yaw)/f,-sin(yaw)*v.pitch/f,1/f,-cos(yaw)*v.pitch/f)
    self:pose(v,bank)
    setVisibility(v.rig.root,true)
    v.ax,v.ay,v.az,v.yaw=x,y,z,yaw
    return true
end

-- Bees Revamp Extended 1.1.0.0. Its field-wide influence count is a
-- capability check only. A distant hive within crop range is not local.
local YOUNG_HIVE,ECONOMIC_HIVE=1,2
local function activeColony(hive)
    -- BeeCare streams the stock and state to clients. Reading these directly
    -- avoids invoking a foreign yield calculation or modifying its cache.
    local care=hive.spec_beecare
    if type(care)~="table" or (care.state~=YOUNG_HIVE and care.state~=ECONOMIC_HIVE) then return false end
    local stock=care.bees
    return type(stock)=="number" and stock>0 and stock<math.huge
end
local function colony(o,v)
    local system=g_currentMission.beehiveSystem
    if type(system)~="table" or system.isFxActive~=true
        or type(system.getBeehiveInfluenceHiveCountAt)~="function"
        or type(system.getBeehives)~="function" then return end
    local hives=system.beehivesSortedRadius
    if type(hives)~="table" then return end
    local nearest,x,z=12*12,nil,nil
    for i=1,#hives do
        local h=hives[i]
        local spec=type(h)=="table" and h.spec_beehive
        if type(spec)=="table" and spec.isFxActive==true and type(h.spec_beehiveextended)=="table"
            and type(spec.wx)=="number" and type(spec.wz)=="number"
            and (not v or v.x==spec.wx and v.z==spec.wz)
            and type(h.getHiveState)=="function" and type(h.getBeePopulation)=="function" then
            local d=(spec.wx-o.px)^2+(spec.wz-o.pz)^2
            if d<nearest and activeColony(h) then nearest,x,z=d,spec.wx,spec.wz end
        end
    end
    return x,z
end
function P:hiveRand(lo,hi)
    self.hiveSeed=self.hiveSeed*16807%2147483647
    return lo+(hi-lo)*self.hiveSeed/2147483647
end
function P:honeyFlight(v,dt)
    v.age=v.age+dt
    local u=v.age/v.duration
    if u>=1 or length(v.x-self.owner.px,v.z-self.owner.pz)>=12 then return false end
    -- A pollen carrier approaching the apiary. Finish outside the hive's
    -- own effects. The placeable origin need not be its entrance.
    local a=v.angle+.15*sin(8*u+v.phase)
    local r=7.8-6.15*u
    local x,z=v.x+r*sin(a),v.z+r*cos(a)
    if not self.owner:inside(x,z,1) then return false end
    local y=getTerrainHeightAtWorldPos(g_terrainNode,x,0,z)+1.69-.7*u+.13*sin(11*u+v.phase)
    local yaw=a+math.atan2(1.2*r*cos(8*u+v.phase),-6.15)
    return self:move(v,dt,x,y,z,yaw)
end
function P:apiary(t,dt,env)
    local v=self.returning
    if not v and t<self.nextHive then return end
    if not v or t>=v.check then
        local w=env.weather
        local x,z
        if g_currentMission.beehiveSystem and env.isSunOn and env.currentSeason~=Season.WINTER
            and self.owner.windSpeed<9 and not w:getIsRaining() and w:getSnowFallScale()<=.05
            and not w:getIsHailing() and (w:getCurrentTemperature() or 0)>10 then
            x,z=colony(self.owner,v)
        end
        if not x then
            if v then setVisibility(v.rig.root,false) self.returning=nil end
            self.nextHive=t+6
            return
        end
        if not v then
            if not self.worker then
                self.worker=loadRig(self.owner.directory,"honeybeeWorker")
                if not self.worker then
                    self.nextHive=math.huge
                    print("[FieldWildlife] Missing honeybee model or joint")
                    return
                end
            end
            local bearing=math.atan2(self.owner.px-x,self.owner.pz-z)
            v={x=x,z=z,bee=true,rig=self.worker,age=0,phase=self:hiveRand(0,2*pi),
                angle=bearing+self:hiveRand(-.52,.52),duration=self:hiveRand(3.4,5.2)}
            self.returning=v
        end
        v.check=t+.25
    end
    if not self:honeyFlight(v,dt) then
        setVisibility(v.rig.root,false)
        self.returning=nil
        self.nextHive=t+self:hiveRand(15,36)
    end
end

function P:update(dt,env)
    local t=self.owner.time
    self:apiary(t,dt,env)
    if not self.visit and t<self.nextSurvey then return end
    local butterfly,bee=windows(self.owner,env)
    if not self.visit then
        self.nextSurvey=t+self:rand(24,46)
        if butterfly or bee then self:survey(butterfly,bee) end
    end
    local v=self.visit
    if v and ((v.bee and not bee) or (not v.bee and not butterfly) or not self:fly(v,dt)) then
        setVisibility(v.rig.root,false)
        self.visit=nil
        self.nextSurvey=t+self:rand(55,100)
    end
end
