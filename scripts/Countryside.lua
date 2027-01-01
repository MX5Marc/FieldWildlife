-- Small groups on a single visit clock. The buzzard draws from the existing
-- raptor clock. Loading and hiding the meshes does not change map wildlife.
DMCountryside={}
local C=DMCountryside
local sin,cos,pi,abs,min,max=math.sin,math.cos,math.pi,math.abs,math.min,math.max
local function norm(x,z) return math.sqrt(x*x+z*z) end
local function ground(x,z) return getTerrainHeightAtWorldPos(g_terrainNode,x,0,z) end
local function ease(t) t=min(1,max(0,t)) return t*t*(3-2*t) end
local function turn(a) return math.atan2(sin(a),cos(a)) end
local function point(x,y,z) return {x=x,y=y,z=z} end
local function action(a,state,duration)
    a.state,a.duration,a.age=state,duration,0
end
local species={
    redFox={mammal=true,alert=11,walk=1.05,stride=.65,run=5.5,bound=1.30},
    europeanRabbit={mammal=true,alert=8,walk=.48,stride=.22,run=3.4,bound=.84,group=3,space=1.25},
    hedgehog={mammal=true,alert=3,walk=.17,stride=.09,run=.46,bound=.15},
    pheasant={alert=10,walk=.77,stride=.26,wing=5.4,air=13,space=1.6,front=.28,rear=.63},
    pheasantHen={alert=10,walk=.74,stride=.26,wing=5.6,air=12.8,front=.24,rear=.44},
    lapwing={alert=10,walk=.67,stride=.18,wing=4.1,air=10,sensitive=true},
    skylark={alert=7,walk=.27,stride=.07,wing=7.8,air=8,sensitive=true},
    yellowhammer={alert=6,walk=.24,stride=.07,wing=8.1,air=8,sensitive=true},
    starling={alert=7,walk=.35,stride=.075,wing=7.1,air=10,group=5,space=.86},
    greyPartridge={alert=9,walk=.45,stride=.15,wing=6.4,air=12,group=4,space=.97,sensitive=true},
    commonBuzzard={alert=16,wing=3.2,air=10}
}
local choices={"redFox","europeanRabbit","hedgehog","pheasant","lapwing","skylark","yellowhammer","starling","greyPartridge"}
function C:rand(lo,hi)
    self.seed=self.seed*16807%2147483647
    return lo+(hi-lo)*self.seed/2147483647
end
function C.new(o)
    local self=setmetatable({owner=o,seed=1+(o.seed+826139)%2147483646,pool={},mask=o.mask+CollisionFlag.WATER,
        moving=o.yard.moving,edge=o.edge-1,field=DMFieldMargins.field,inside=DMFieldYard.inside}, {__index=C})
    self.nextGroup=self:rand(38,117)
    return self
end
function C:delete()
    for _,r in pairs(self.pool) do if r then delete(r.root) end end
    self.pool,self.group,self.buzzard={},nil,nil
end
function C:rig(name,n)
    local key=name.."_"..n
    if self.pool[key]~=nil then return self.pool[key] end
    local api=species[name].mammal and DMMammalPose or name=="commonBuzzard" and DMBuzzardPose or DMFarmlandBirdPose
    local holder=g_i3DManager:loadI3DFile(self.owner.directory..name..".i3d",false,false)
    if holder and holder~=0 then
        local root=getChild(holder,name)
        if root and root~=0 then
            setVisibility(root,false)
            local r=api.bind(root,name)
            if r then
                setName(root,"dmWild_"..key)
                link(getRootNode(),root)
                delete(holder)
                r.api=api
                r.front=r.front or species[name].front or r.radius*1.4
                r.rear=r.rear or species[name].rear or r.radius*1.65
                self.pool[key]=r
                return r
            end
        end
        delete(holder)
    end
    self.pool[key]=false
    print("[FieldWildlife] Missing countryside model or joint in "..name)
end

local function light(env)
    local d=env.daylight
    if not d or not d.logicalNightStartMinutes or not d.logicalNightEndMinutes or not env.dayTime then return false end
    local t=env.dayTime/60000
    return min(abs(t-d.logicalNightStartMinutes),abs(t-d.logicalNightEndMinutes))<=65
end
local function fair(o,env)
    local w=env.weather
    return o.windSpeed<14 and not w:getIsHailing() and w:getRainFallScale()<.31 and w:getSnowFallScale()<.18
end
function C:window(name,env)
    if not fair(self.owner,env) then return false end
    if name=="hedgehog" then return not env.isSunOn and env.currentSeason~=Season.WINTER end
    if name=="redFox" then return not env.isSunOn or light(env) end
    if name=="europeanRabbit" then return env.isSunOn or light(env) end
    return env.isSunOn and self.owner.day
end
-- Distinguish grain stubble from mown grass and standing crops. Unknown
-- crops are left alone. Short pasture is a proxy for grazing.
local grains={WHEAT=true,BARLEY=true,OAT=true,SORGHUM=true,RYE=true,SPELT=true,TRITICALE=true}
function C:cover(x,z)
    local inField=self:field(x,z)
    if inField==nil then return end
    local idx,state=FSDensityMapUtil.getFruitTypeIndexAtWorldPos(x,z)
    local f=idx and g_fruitTypeManager:getFruitTypeByIndex(idx)
    local cut=f and state and f.getIsCut and f:getIsCut(state)
    local grass=f and (f.name=="GRASS" or f.name=="MEADOW")
    if cut and grains[f.name] then return "stubble" end
    if grass then
        if cut then return "mown" end
        local stage=f.getGrowthStateName and state and f:getGrowthStateName(state)
        if stage=="greenMiddle" or stage=="harvestReady" then return "tall" end
        return "pasture"
    end
    if not inField then return "verge" end
    local t=FieldGroundType.getTypeByValue(g_currentMission.fieldGroundSystem:getValueAtWorldPos(FieldDensityMap.GROUND_TYPE,x,0,z))
    if t==FieldGroundType.GRASS_CUT then return "mown" end
    if cut or t==FieldGroundType.STUBBLE_TILLAGE then return "stubble" end
    if f and state and state>0 then return grains[f.name] and "cereal" or "crop" end
    if t==FieldGroundType.GRASS then return "pasture" end
    if t==FieldGroundType.PLOWED or t==FieldGroundType.CULTIVATED or t==FieldGroundType.SEEDBED then return "worked" end
    if t==FieldGroundType.HARVEST_READY or t==FieldGroundType.HARVEST_READY_OTHER then return "crop" end
    return "open"
end
local function weight(name,k,edge,yard,env)
    if not k then return 0 end
    local short=k=="pasture" or k=="mown"
    local grain=k=="stubble"
    if name=="redFox" then return k=="mown" and 1 or edge and (k=="verge" or short or grain) and .73 or 0 end
    if name=="hedgehog" then return (edge or yard) and (k=="verge" or short) and 1 or 0 end
    if name=="europeanRabbit" then return edge and (k=="verge" or short) and (light(env) and 1.8 or .82) or 0 end
    if name=="pheasant" then return grain and 1.25 or edge and (k=="cereal" or k=="tall" or k=="verge" or short) and .8 or 0 end
    if name=="lapwing" then return (short or k=="worked") and (env.currentSeason==Season.SPRING and 1.6 or .66) or 0 end
    if name=="skylark" then return (short or k=="worked" or grain or k=="open") and .75 or 0 end
    if name=="yellowhammer" then return grain and 1.2 or edge and (short or k=="verge") and .5 or 0 end
    if name=="starling" then return short and 1.2 or grain and .84 or yard and k=="verge" and .82 or 0 end
    if name=="greyPartridge" then return grain and 1 or edge and (k=="verge" or k=="tall" or short) and .64 or 0 end
    return 0
end

-- Downward collision samples follow continuous slopes, including seams
-- between two distinct colliders. No surface-specific offset is applied.
function C:foot(x,z,r,prev)
    if not self:inside(x,z) then return end
    local sys=g_currentMission.fieldGroundSystem
    if (sys:getValueAtWorldPos(FieldDensityMap.WATER_LEVEL,x,0,z) or 0)>0 then return end
    local field=self.owner.fields
    local y=field:floor(x,z,ground(x,z),.4)
    if not y then return end
    local water,_,h=RaycastUtil.raycastClosest(x,y+60,z,0,-1,0,60,CollisionFlag.WATER)
    if water and water~=0 and h and h>y then return end
    local d=min(.19,max(.038,r.radius))
    -- Always measure the current support and water. Reuse the surrounding
    -- plane only within the last sampled footprint while it still fits.
    local base=prev and (prev.base or prev)
    if base and base.at and self.owner.time-base.at<.14 then
        local dx,dz=x-base.x,z-base.z
        if dx*dx+dz*dz<(d*.48)^2 and abs(base.y+base.gx*dx+base.gz*dz-y)<.0006 then
            return {x=x,y=y,z=z,gx=base.gx,gz=base.gz,base=base}
        end
    end
    local a,b=field:floor(x+d,z,y,.08),field:floor(x-d,z,y,.08)
    local c,e=field:floor(x,z+d,y,.08),field:floor(x,z-d,y,.08)
    local tol=max(.001,d*.026)
    if not a or not b or not c or not e or abs(a+b-2*y)>tol or abs(c+e-2*y)>tol then return end
    local gx,gz=(a-b)/(2*d),(c-e)/(2*d)
    if gx*gx+gz*gz>.09 then return end
    if prev and not prev.perch then
        local rise=((prev.gx+gx)*(x-prev.x)+(prev.gz+gz)*(z-prev.z))*.5
        if abs(rise+prev.y-y)>tol then return end
    end
    return {x=x,y=y,z=z,gx=gx,gz=gz,at=self.owner.time}
end
function C:solid(p,r,yaw,prev,jump)
    local dx,dz=sin(yaw),cos(yaw)
    local f,b=r.front or r.radius,r.rear or r.radius
    local mid,half=(f-b)*.5,(f+b)*.5
    local x,z=p.x+mid*dx,p.z+mid*dz
    local ax=prev and (p.x-prev.x)*.5 or 0
    local az=prev and (p.z-prev.z)*.5 or 0
    local rx=norm(dx*half,dz*r.radius)+abs(ax)
    local rz=norm(dz*half,dx*r.radius)+abs(az)
    local low=.009+abs(p.gx)*rx+abs(p.gz)*rz
    local height=max(.04,r.height+.04+(jump or 0)-low)
    return self.owner.yard:occupied(x-ax,p.y+low+height*.5,z-az,rx,height*.5,rz,self.mask)
end
function C:perchAt(x,z)
    local y=self.owner.yard:support(x,z)
    if not y or y.y-ground(x,z)>2.35 then return end
    local inside=true
    for _,delta in ipairs({{.32,0},{-.32,0},{0,.32},{0,-.32}}) do
        local pt=self.owner.yard:support(x+delta[1],z+delta[2])
        if not pt or abs(pt.y-y.y)>.13 then inside=false break end
    end
    if inside then return end
    y.gx,y.gz=0,0
    return y
end
-- Search the physical collision at likely fence height, then confirm the
-- top with a down ray. No arbitrary placement on invisible fence lines.
function C:perch(x,z,r)
    local yard=self.owner.yard
    local start=self:rand(0,2*pi)
    for j=0,15 do
        local angle=start+j*pi/8
        local dx,dz=sin(angle),cos(angle)
        if self:inside(x+dx*10,z+dz*10) then
            local id,hx,_,hz=RaycastUtil.raycastClosest(x,ground(x,z)+.84,z,dx,0,dz,10,yard.structures)
            if id and id~=0 and not getHasTrigger(id) then
                local p=self:perchAt(hx+.046*dx,hz+.046*dz)
                if p and norm(p.x-self.x,p.z-self.z)>5 and not self:solid(p,r,0) then return p end
            end
        end
    end
end

local function grounded(a)
    local p,r=a.p,a.r
    local dx,dz=sin(a.yaw),cos(a.yaw)
    local rise=p.gx*dx+p.gz*dz
    local f,n=norm(1,rise),math.sqrt(1+p.gx^2+p.gz^2)
    local u=min(1,a.age/a.duration)
    local lift=r.lift+(r.api.animate(r,a.state,a.time,a.phase,a.speed or 0,u) or 0)
    local arc=a.state=="pounce" and 4*u*(1-u)*.44 or 0
    setDirection(r.root,dx/f,rise/f,dz/f,-p.gx/n,1/n,-p.gz/n)
    setTranslation(r.root,p.x-lift*p.gx/n,p.y+lift/n+arc,p.z-lift*p.gz/n)
    setVisibility(r.root,true)
end
function C:member(name,index,p,angle,r)
    local a={name=name,spec=species[name],p=p,yaw=angle,r=r,index=index,phase=self:rand(0,2*pi),
        time=self:rand(.1,9),probe=0,sense=0,speed=0,delay=self:rand(.04,.34)}
    action(a,p.perch and "perch" or "stand",p.perch and self:rand(6,14) or self:rand(.75,2.1))
    return a
end

function C:begin(name,x,z,angle,env,edge)
    local c=species[name]
    local r=self:rig(name,1)
    if not r then return end
    local perch
    if name=="yellowhammer" then perch=self:perch(x,z,r) end
    local count=c.group and math.floor(self:rand(2,c.group+1)) or 1
    if name=="pheasant" and self:rand(0,1)<.48 then count=2 end
    local g={name=name,animals={},age=0,duration=self:rand(15,28),edge=edge}
    for i=1,count do
        local key=name=="pheasant" and i==2 and "pheasantHen" or name
        local rig=i==1 and r or self:rig(key,i)
        local offset=(i-1)*(c.space or 1)*(i%2==0 and -1 or 1)*.68
        local x1,z1=x+offset*cos(angle),z-offset*sin(angle)
        local p=rig and (perch or self:foot(x1,z1,rig))
        if p and (p.perch or weight(name,self:cover(p.x,p.z),edge,self.owner.yard.home,env)>0)
            and not self:solid(p,rig,angle) then
            local m=self:member(key,i,p,angle,rig)
            g.animals[#g.animals+1]=m
        elseif i==1 then return end
    end
    if c.group and #g.animals<2 then return end
    if name=="skylark" and (env.currentSeason==Season.SPRING or env.currentSeason==Season.SUMMER) then
        g.display=self:rand(1,2.3)
    elseif name=="lapwing" and env.currentSeason==Season.SPRING then
        g.display=self:rand(3,6)
    end
    self.group=g
    for _,a in ipairs(g.animals) do grounded(a) end
    return g
end
function C:survey(env)
    local o=self.owner
    if not fair(o,env) or not self:inside(self.x,self.z) then return end
    local edge=DMFieldMargins.boundary(self,26)
    local options,total={},0
    local active={}
    for _,name in ipairs(choices) do
        if self:window(name,env) then active[#active+1]=name end
    end
    local start=self:rand(-pi,pi)
    for i=1,10 do
        local x,z,yaw,near
        if i<=4 and edge then
            local along=self:rand(-14,14)
            local inward=i%2==0 and 1.65 or -1.7
            x=edge.x+edge.nz*along+edge.nx*inward
            z=edge.z-edge.nx*along+edge.nz*inward
            yaw=math.atan2(edge.nz,-edge.nx)+(self:rand(0,1)<.5 and 0 or pi)
            near=true
        else
            local a=start+i*2.39996
            local d=self:rand(10,23)
            x,z,yaw=self.x+d*sin(a),self.z+d*cos(a),self:rand(-pi,pi)
        end
        local k=self:cover(x,z)
        local d=norm(self.x-x,self.z-z)
        if k and d<32 then
            for _,name in ipairs(active) do
                if d>species[name].alert+1 then
                    local w=weight(name,k,near,o.yard.home,env)
                    if w>0 then
                        if name==self.previous then w=w*.36 end
                        total=total+w
                        options[#options+1]={name=name,x=x,z=z,angle=yaw,edge=near and edge,limit=total}
                    end
                end
            end
        end
    end
    if total==0 then return end
    local pick=self:rand(0,total)
    for _,v in ipairs(options) do
        if pick<=v.limit then
            local chance=v.name=="redFox" and .31 or v.name=="hedgehog" and .47 or .74
            if v.name=="redFox" and not light(env) then chance=chance*.38 end
            if species[v.name].sensitive then chance=chance*DMFieldHealth.multiplier(v.x,v.z) end
            if self:rand(0,1)<chance then return self:begin(v.name,v.x,v.z,v.angle,env,v.edge) end
            return
        end
    end
end

-- A ground movement ends on whole strides. A disturbed group keeps the
-- same escape direction with a small angular fan and staggered take-offs.
function C:travel(a,state,strides,yaw)
    local c=a.spec
    local fleeing=state=="flee" or state=="run"
    local stride=fleeing and (c.bound or 1.5*(a.r.stride or c.stride)) or a.r.stride or c.stride
    local speed=fleeing and (c.run or c.walk*2.4) or c.walk
    if state=="trot" then stride,speed=.88,2.4 end
    if state=="pounce" then stride,speed=1.13,2.19 end
    a.goal=yaw
    a.speed=speed
    a.stride=stride
    a.probe=0
    a.phase=0
    action(a,state,strides*stride/speed)
end
function C:launch(a,mode)
    local p=a.p
    local duration=mode=="lark" and 21 or mode=="display" and 12 or mode=="circle" and 47
        or (a.name=="pheasant" or a.name=="pheasantHen") and 4.2 or 5.4
    a.air={kind=mode,origin=p,y=p.y+a.r.lift,yaw=a.escape or a.yaw,last=p,
        start=a.time,age=0,duration=duration,check=0}
    a.speed=a.spec.air
    a.phase=0
end
local function airbornePoint(v,t,speed)
    local u=t/v.duration
    if v.kind=="lark" then
        -- Steep ascent, holding above one patch, steeper return.
        local q=ease(t/6)*ease((v.duration-t)/4)
        return 2.6*sin(t*1.65)*q,2.8*sin(t*.88)*q,26*q+.65*sin(2*t)*q
    elseif v.kind=="display" then
        local phase=4*pi*u
        return 6.7*(1-cos(phase)),8.1*sin(phase),sin(pi*u)*(6.5+3.6*sin(phase*1.6))
    elseif v.kind=="circle" then
        local arc=.369*min(t,36)
        local out=max(0,t-36)*8.856
        return 24*(1-cos(arc))+out*sin(arc),24*sin(arc)+out*cos(arc),4.3*sin(t*.25)+out*.17
    end
    local d=speed*t*(.58+.42*ease(t/1.14))
    local rise=(speed*.53)*(1-math.exp(-t*.98))
    return 1.4*sin(t*.89)*ease(t),d,rise+u*2.5
end
function C:airStep(a,dt)
    local v=a.air
    local t=min(v.duration,v.age+dt)
    v.age=t
    local landing=v.kind=="display" or v.kind=="lark"
    local side,forward,rise=airbornePoint(v,t,a.speed)
    local c,s=cos(v.yaw),sin(v.yaw)
    local x,z=v.origin.x+c*side+s*forward,v.origin.z-s*side+c*forward
    if not self.owner:inside(x,z,1) then return false end
    local r=a.r
    local y=v.y+rise
    local terrain=ground(x,z)
    if y<terrain+r.lift*.72 then return false end
    if t>=v.check then
        -- Sweep ahead. Include the last rendered sample so a frame hitch
        -- cannot carry a small bird across a narrow obstruction unchecked.
        v.check=t+(v.kind=="circle" and .38 or .145)
        local right,ahead,up=airbornePoint(v,min(v.duration,v.check),a.speed)
        local ex,ez=v.origin.x+c*right+s*ahead,v.origin.z-s*right+c*ahead
        local loX,hiX=min(v.last.x,x,ex),max(v.last.x,x,ex)
        local loZ,hiZ=min(v.last.z,z,ez),max(v.last.z,z,ez)
        local w=max(r.span*.55,r.rear)
        local lower=max(min(y,v.last.y,v.y+up)-w*.72,terrain+.015)
        if v.kind~="circle" and (t<.6 or (landing and t>v.duration-.6)) then
            lower=max(lower,v.origin.y+.015)
        end
        local top=max(y,v.last.y,v.y+up)+w
        if top<=lower or self.owner.yard:occupied((loX+hiX)*.5,(lower+top)*.5,(loZ+hiZ)*.5,
            w+(hiX-loX)*.5,(top-lower)*.5,w+(hiZ-loZ)*.5,self.mask) then return false end
    end
    local dx,dz=x-v.last.x,z-v.last.z
    local dy=y-(v.lastY or v.y)
    local yaw=norm(dx,dz)>.0001 and math.atan2(dx,dz) or a.yaw
    local change=turn(yaw-a.yaw)
    local roll=-min(.62,max(-.62,change/dt*.39))
    if v.kind=="display" then roll=roll+.65*sin(t*2.6)*sin(pi*t/v.duration) end
    v.roll=(v.roll or 0)+(roll-(v.roll or 0))*min(1,dt*6)
    a.yaw=a.yaw+min(1,dt*9)*change
    local pitch=math.atan2(dy,max(dt*1.6,norm(dx,dz)))
    local launch=v.kind~="circle" and t<.48
    local land=landing and v.duration-t<.48
    local glide=v.kind=="circle" and t%13<11.1 or t>1.2 and v.kind~="lark" and sin(3.3*t)>.56
    local state=launch and "launch" or land and "land" or glide and "glide" or "fly"
    local progress=launch and t/.48 or land and 1-(v.duration-t)/.48 or t/v.duration
    a.phase=a.phase+dt*2*pi*a.spec.wing
    a.state=state
    r.api.animate(r,state,a.time,a.phase,a.speed,progress)
    local clearance=launch and ease(t/.48) or land and ease((v.duration-t)/.48) or 1
    local bank,p=v.roll*clearance,min(.72,max(-.84,pitch))*clearance
    local u,w=sin(a.yaw),cos(a.yaw)
    setTranslation(r.root,x,y,z)
    setDirection(r.root,u*cos(p),sin(p),w*cos(p),-u*sin(p)*cos(bank)-w*sin(bank),
        cos(p)*cos(bank),-w*sin(p)*cos(bank)+u*sin(bank))
    setVisibility(r.root,true)
    v.last,v.lastY=point(x,y,z),y
    if t>=v.duration then
        if not landing then return false end
        local q=self:foot(x,z,r)
        if not q or abs(q.y-v.origin.y)>.06 or self:solid(q,r,a.yaw) then return false end
        a.air,a.p,a.speed=nil,q,0
        action(a,"stand",1.2)
        grounded(a)
    end
    return true
end

function C:decision(a)
    local name=a.name
    a.speed=0
    if a.p.perch then
        self:launch(a,"away")
    elseif a.fleeing then
        if a.spec.mammal then
            if a.state=="flee" then return false end
            self:travel(a,"flee",name=="redFox" and 10 or name=="hedgehog" and 12 or 8,a.escape)
        elseif (name=="pheasant" or name=="pheasantHen") and a.state~="run" then
            self:travel(a,"run",3,a.escape)
        else self:launch(a,"away") end
    elseif a.state=="listen" and name=="redFox" and not a.pounced and self:rand(0,1)<.69 then
        a.pounced=true
        self:travel(a,"pounce",1,a.yaw)
    elseif a.state=="walk" or a.state=="trot" or a.state=="pounce" then
        local state="peck"
        if name=="redFox" then state=a.state=="pounce" and "sniff" or "listen"
        elseif name=="hedgehog" then state="sniff"
        elseif name=="europeanRabbit" then state=a.grazed and "upright" or "graze" a.grazed=not a.grazed end
        action(a,state,self:rand(1.24,2.75))
    else
        local state=name=="redFox" and self:rand(0,1)<.56 and "trot" or "walk"
        self:travel(a,state,math.floor(self:rand(3,8)),a.yaw+self:rand(-.52,.52))
    end
    return true
end
function C:step(a,dt)
    a.time=a.time+dt
    if a.air then return self:airStep(a,dt) end
    local p,r=a.p,a.r
    if a.escape and not a.fleeing and self.owner.time>=a.react then
        a.fleeing=true
        a.age=a.duration
    end
    if a.age>=a.duration then
        if not self:decision(a) then return false end
        if a.air then return self:airStep(a,dt) end
    end
    local step=min(dt,a.duration-a.age)
    a.age=a.age+step
    local moving=a.speed>0
    local x,z=p.x,p.z
    if moving then
        a.yaw=a.yaw+min(1,dt*(a.fleeing and 12 or 4))*turn(a.goal-a.yaw)
        a.phase=a.phase+2*pi*step*a.speed/a.stride
        x,z=x+sin(a.yaw)*step*a.speed,z+cos(a.yaw)*step*a.speed
    end
    if moving or a.time>=a.probe then
        local q
        if p.perch then
            q=self:perchAt(x,z)
            if q and abs(q.y-p.y)>.025 then return false end
        else
            local count=max(1,math.ceil(norm(x-p.x,z-p.z)/.1))
            q=p
            for i=1,count do
                q=self:foot(p.x+(x-p.x)*i/count,p.z+(z-p.z)*i/count,r,q)
                if not q then return false end
            end
        end
        if not q then return false end
        if a.time>=a.probe then
            local interval=moving and .15 or .36
            local reach=moving and min(interval,a.duration-a.age)*a.speed or 0
            local ahead=reach>0 and {x=x+sin(a.yaw)*reach,z=z+cos(a.yaw)*reach,
                gx=q.gx,gz=q.gz,y=q.y} or q
            if self:solid(ahead,r,a.yaw,p,a.state=="pounce" and .44 or 0) then
                if a.state=="run" then self:launch(a,"away") return self:airStep(a,dt) end
                return false
            end
            a.probe=a.time+interval
        end
        if moving and self.group and not a.fleeing then
            for _,b in ipairs(self.group.animals) do
                if a~=b and not b.air and norm(q.x-b.p.x,q.z-b.p.z)<1.45*(r.radius+b.r.radius) then
                    a.speed=0
                    action(a,"stand",self:rand(.75,1.4))
                    q=p
                    break
                end
            end
        end
        a.p=q
    end
    grounded(a)
    return true
end
-- A tractor can approach from the far side of the group. Use the nearest
-- reported collision node instead of treating the camera as the machine.
function C:threat(id)
    if id==0 or id==g_terrainNode or getHasTrigger(id) then return end
    local x,_,z=getWorldTranslation(id)
    local d=norm(x-self.watch.x,z-self.watch.z)
    if d<self.nearest then self.nearest,self.cause=d,{x=x,z=z} end
end
function C:disturbed(a)
    local p=a.p
    local d=a.spec.alert
    if norm(self.x-p.x,self.z-p.z)<d then return self end
    if a.time<a.sense then return false end
    a.sense=a.time+.38
    self.watch,self.nearest,self.cause=p,math.huge,nil
    overlapBox(p.x,p.y+.83,p.z,0,0,0,d*.67,1.34,d*.67,"threat",self,self.moving,true,true,true,true)
    self.watch=nil
    return self.cause
end
function C:scatter(g,cause)
    local lead=g.animals[1]
    local angle=math.atan2(lead.p.x-cause.x,lead.p.z-cause.z)
    g.leaving=true
    local dx,dz=cos(angle),-sin(angle)
    table.sort(g.animals,function(a,b)
        return a.p.x*dx+a.p.z*dz < b.p.x*dx+b.p.z*dz
    end)
    for i,a in ipairs(g.animals) do
        if not a.air then
            a.escape=angle+(i-(#g.animals+1)*.5)*.136
            a.react=self.owner.time+a.delay
        end
    end
end
function C:groupStep(g,dt,env)
    g.age=g.age+dt
    local valid=self:window(g.name,env)
    if not g.leaving and valid then
        for _,a in ipairs(g.animals) do
            local cause=not a.air and (g.age>g.duration and self or self:disturbed(a))
            if cause then
                self:scatter(g,cause)
                g.display=nil
                break
            end
        end
        if g.display and g.age>=g.display then
            local a=g.animals[1]
            self:launch(a,g.name=="skylark" and "lark" or "display")
            g.duration=max(g.duration,g.age+a.air.duration+4)
            g.display=nil
        end
    end
    for i=#g.animals,1,-1 do
        local a=g.animals[i]
        local tooFar=norm(a.p.x-self.x,a.p.z-self.z)>56
        if not valid or tooFar or not self:step(a,dt) then
            setVisibility(a.r.root,false)
            table.remove(g.animals,i)
        end
    end
    if #g.animals==0 then
        self.previous=g.name
        self.nextGroup=self.owner.time+self:rand(145,275)
        self.group=nil
    end
end

-- Called only when the normal daylight raptor clock is due and free.
function C:tryBuzzard()
    local o=self.owner
    local anchor
    for i=1,10 do
        local t=self:rand(0,2*pi)
        local d=self:rand(19,35)
        local x,z=o.px+d*sin(t),o.pz+d*cos(t)
        if o:inside(x,z,45) and o:habitat(x,z)>0 then anchor=point(x,ground(x,z),z) break end
    end
    if not anchor then return false end
    local r=self:rig("commonBuzzard",1)
    if not r then return false end
    local p=self:perch(anchor.x,anchor.z,r)
    local angle=math.atan2(o.px-anchor.x,o.pz-anchor.z)+pi*.5
    if p and norm(p.x-o.px,p.z-o.pz)>r.span*13 then
        local a=self:member("commonBuzzard",1,p,angle,r)
        action(a,"perch",self:rand(17,39))
        self.buzzard=a
        grounded(a)
    else
        local a=self:member("commonBuzzard",1,anchor,angle,r)
        anchor.y=anchor.y+self:rand(23,39)
        self:launch(a,"circle")
        self.buzzard=a
    end
    return true
end
function C:update(dt,env)
    local o=self.owner
    self.x,self.z=o.px,o.pz
    if self.group then self:groupStep(self.group,dt,env)
    elseif o.time>=self.nextGroup then
        self.nextGroup=o.time+self:rand(31,58)
        self:survey(env)
    end
    local a=self.buzzard
    if a then
        local cause=not a.air and self:disturbed(a)
        if cause then
            a.escape=math.atan2(a.p.x-cause.x,a.p.z-cause.z)
            self:launch(a,"away")
        end
        if not o.day or norm(self.x-a.p.x,self.z-a.p.z)>99 or not self:step(a,dt) then
            setVisibility(a.r.root,false)
            self.buzzard=nil
            o.nextVisit=o.time+o:range(300,900)
            if o.margins then o.margins.nextOwl=max(o.margins.nextOwl,o.time+300) end
        end
    end
end
