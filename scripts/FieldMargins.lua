-- Independent visits along a measured field boundary. Use the yard mouse's
-- collision, route and paw logic without attaching this animal to a building.
DMFieldMargins=setmetatable({}, {__index=DMFieldYard})
local M=DMFieldMargins
local sin,cos,pi,abs,min,max=math.sin,math.cos,math.pi,math.abs,math.min,math.max
local function length(x,z) return math.sqrt(x*x+z*z) end
local function ground(x,z) return getTerrainHeightAtWorldPos(g_terrainNode,x,0,z) end
local function ease(t) t=min(1,max(0,t)) return t*t*(3-2*t) end

function M.new(o)
    local yard=o.yard
    local self=setmetatable({owner=o,seed=1+(o.seed+128639)%2147483646,animals={},
        floors=yard.floors,mask=o.mask+CollisionFlag.ROAD,moving=yard.moving,maxRange=22}, {__index=M})
    self.mouse=DMFieldYard.newWoodMouse(o.directory)
    self.owl=DMFieldVisitors.loadOwl(o.directory)
    if not self.mouse or not self.owl then
        self:delete()
        print("[FieldWildlife] Missing field margin model or joint")
        return nil
    end
    self.animals[1]=self.mouse
    self.nextMouse=self:rand(15,76)
    self.nextOwl=self:rand(60,190)
    return self
end
function M:delete()
    if self.mouse then delete(self.mouse.r.root) self.mouse=nil end
    if self.owl then delete(self.owl.root) self.owl=nil end
end

-- A dry field cell and a dry non-field cell must bracket the margin.
-- Never infer a boundary from a missing sample or the edge of the world.
function M:field(x,z)
    if not self:inside(x,z) then return end
    local sys=g_currentMission.fieldGroundSystem
    local v=sys:getValueAtWorldPos(FieldDensityMap.GROUND_TYPE,x,0,z)
    if v==nil or (sys:getValueAtWorldPos(FieldDensityMap.WATER_LEVEL,x,0,z) or 0)>0 then return end
    return v~=0 and FieldGroundType.getTypeByValue(v)~=FieldGroundType.NONE
end
function M:boundary(radius)
    local x,z=self.x,self.z
    local here=self:field(x,z)
    if here==nil then return end
    local theta=self:rand(0,2*pi)
    for j=0,7 do
        local a=theta+j*pi/4
        local dx,dz=radius*sin(a),radius*cos(a)
        local there=self:field(x+dx,z+dz)
        if there~=nil and there~=here then
            local lo,hi=0,1
            for k=1,7 do
                local mid=(lo+hi)*.5
                local f=self:field(x+dx*mid,z+dz*mid)
                if f==nil then return end
                if f==here then lo=mid else hi=mid end
            end
            local u,v=x+dx*hi,z+dz*hi
            local nx,nz=0,0
            for k=0,15 do
                local sx,sz=sin(k*pi/8),cos(k*pi/8)
                if self:field(u+sx*2,v+sz*2) then nx,nz=nx+sx,nz+sz end
            end
            local d=length(nx,nz)
            if d>2 then return {x=u,z=v,nx=nx/d,nz=nz/d} end
        end
    end
end
local function at(p,along,inward)
    return p.x+along*p.nz+inward*p.nx,p.z-along*p.nx+inward*p.nz
end
function M:floor(x,z)
    local p=DMFieldYard.floor(self,x,z)
    if not p then return end
    if p.surface~=g_terrainNode and (CollisionFlag.getHasGroupFlagSet(p.surface,CollisionFlag.ROAD)
        or CollisionFlag.getHasGroupFlagSet(p.surface,CollisionFlag.BUILDING)) then return end
    return p
end
function M:walk(a,retreat)
    local p=a.p
    local side=self:rand(0,1)<.5 and -1 or 1
    for i=1,4 do
        local x,z
        if retreat and i==1 then
            x,z=a.cover.x,a.cover.z
        else
            local along=side*self:rand(.46,1.55)
            local away=retreat and self:rand(.65,1.45) or self:rand(-.45,.42)
            x=p.x+along*self.home.nz-away*self.home.nx
            z=p.z-along*self.home.nx-away*self.home.nz
            side=-side
        end
        local q=self:floor(x,z)
        if q and length(q.x-a.cover.x,q.z-a.cover.z)<3.4 and self:path(a,p,q,"run") then return true end
    end
    return false
end
function M:findMouse()
    self.home=self:boundary(12)
    if not self.home then return end
    local a=self.mouse
    for i=1,6 do
        local x,z=at(self.home,(i%2==0 and 1 or -1)*self:rand(2.6,7),-self:rand(.7,1.9))
        local p=self:floor(x,z)
        if p and length(x-self.x,z-self.z)>4 and self:clear(a,p)
            and not self:occupied(x,p.y+.53,z,2,1,2,self.moving) then
            a.cover,a.p,a.retreat,a.probe,a.check=p,p,false,nil,nil
            a.untilTime=self.t+self:rand(5,12)
            if self:walk(a,false) then return end
            self:hide(a)
        end
    end
end

-- Keep the face nearly level through a bank, scan each side of the track
-- and alternate slow wingbeats with glides. Wrists trail the shoulder.
function M:poseOwl(t,bank,dip)
    local r=self.owl
    local active=ease((sin(t*1.48)+.22*sin(t*3.08)+.4)*1.9)
    local beat=2*pi*3.25*t
    setRotation(r.body,0,0,bank)
    setRotation(r.head,.15+.085*sin(2.8*t)+.16*dip,.33*sin(1.45*t),-.86*bank)
    setRotation(r.tail,.08*sin(2*t)+.17*dip,.19*bank,0)
    setScale(r.tail,1+.28*abs(bank)+.19*dip,1,1)
    setRotation(r.feet,-.23*dip,0,0)
    for i=1,2 do
        local s=i==1 and -1 or 1
        setRotation(r[i].arm,0,s*(.025+.05*active),s*(.087+.53*active*sin(beat)))
        setRotation(r[i].hand,0,s*(.035+.16*active*max(0,cos(beat))),
                    s*(-.095+.41*active*sin(beat-1.12)))
    end
end
local function circuit(p,t)
    local u=p.radius*sin(t)
    local v=8+6.1*cos(t)+1.18*sin(2*t)
    local x,z=at(p,u,v)
    local du,dv=p.radius*cos(t),-6.1*sin(t)+2.36*cos(2*t)
    return x,z,length(du,dv),math.atan2(du*p.nz+dv*p.nx,-du*p.nx+dv*p.nz)
end
function M:findOwl()
    local p=self:boundary(38)
    if not p then return end
    p.radius=self:rand(18,26)
    p.phase=self:rand(0,2*pi)
    p.age,p.duration,p.bank,p.pitch=0,self:rand(25,38),0,0
    p.dip=self:rand(10,17)
    local count=0
    for j=0,19 do
        local x,z=circuit(p,j*pi/10)
        local f=self:field(x,z)
        if f==nil then return end
        if f then count=count+1 end
        if self:occupied(x,ground(x,z)+2.9,z,1.65,2.4,1.65,self.mask+CollisionFlag.WATER) then return end
    end
    if count>=13 then self.flight=p end
end
function M:fly(p,dt)
    p.age=p.age+dt
    if p.age>=p.duration then return false end
    local _,_,speed=circuit(p,p.phase)
    p.phase=p.phase+dt*(5.7+.48*cos(p.age))/max(speed,9)
    local x,z,_,yaw=circuit(p,p.phase)
    if not self:inside(x,z) or length(x-self.x,z-self.z)>84 then return false end
    local dip=1-ease(abs(p.age-p.dip)/1.9)
    local approach=1-ease(min(p.age,p.duration-p.age)/4.8)
    local y=ground(x,z)+2.75+.38*sin(p.age*1.54)-1.04*dip+8*approach
    local a,b,c=p.x0 or x,p.y0 or y,p.z0 or z
    local rise=(y-b)/max(.001,length(x-a,z-c))
    if abs(rise)>1.25 or self:occupied((x+a)*.5,(y+b)*.5,(z+c)*.5,
        .57+abs(x-a)*.5,.55+abs(y-b)*.5,.57+abs(z-c)*.5,self.mask+CollisionFlag.WATER) then return false end
    local delta=yaw-(p.yaw or yaw)
    local bank=-math.atan2(.54*math.atan2(sin(delta),cos(delta)),dt)
    p.bank=p.bank+(bank-p.bank)*min(1,dt*6)
    p.pitch=p.pitch+(rise-p.pitch)*min(1,dt*9)
    p.x0,p.y0,p.z0,p.yaw=x,y,z,yaw
    local f,dx,dz=length(1,p.pitch),sin(yaw),cos(yaw)
    setTranslation(self.owl.root,x,y,z)
    setDirection(self.owl.root,dx/f,p.pitch/f,dz/f,-dx*p.pitch/f,1/f,-dz*p.pitch/f)
    self:poseOwl(self.t,p.bank,dip)
    setVisibility(self.owl.root,true)
    return true
end

function M:update(dt,env)
    local o=self.owner
    self.t,self.x,self.z,self.edge=o.time,o.px,o.pz,o.edge-1
    local daylight=env.daylight
    local twilight=false
    if env.dayTime and daylight and daylight.logicalNightStartMinutes and daylight.logicalNightEndMinutes then
        local now=env.dayTime/60000
        twilight=min(abs(now-daylight.logicalNightStartMinutes),abs(now-daylight.logicalNightEndMinutes))<=50
    end
    local active=twilight or not env.isSunOn
    local w=env.weather
    local fair=active and w:getRainFallScale()<.21 and w:getSnowFallScale()<.15 and not w:getIsHailing()
    local a=self.mouse
    if fair and not a.p and self.t>=self.nextMouse then
        self:findMouse()
        self.nextMouse=self.t+self:rand(12,30)
    end
    if a.p then
        if fair then self:tick(a,false,false) else self:hide(a) end
        if not a.p then self.nextMouse=self.t+self:rand(90,200) end
    end
    local fly=fair and o.windSpeed<10 and not o.visitor and not (o.country and o.country.buzzard)
    if fly and not self.flight and self.t>=self.nextOwl then
        if twilight or self:rand(0,1)<.38 then self:findOwl() end
        self.nextOwl=self.t+self:rand(40,90)
    end
    if self.flight and (not fly or not self:fly(self.flight,dt)) then
        self.flight=nil
        setVisibility(self.owl.root,false)
        self.nextOwl=self.t+self:rand(300,580)
        o.nextVisit=max(o.nextVisit,self.t+300)
    end
end
