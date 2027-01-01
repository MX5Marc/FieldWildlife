-- Local field visitors. All distances are in metres. No economy or saved state.
DMFieldVisitors={}
local Field=DMFieldVisitors
local sin,cos,pi,abs,min,max=math.sin,math.cos,math.pi,math.abs,math.min,math.max
local function norm(x,z) return math.sqrt(x*x+z*z) end
local function terrain(x,z) return getTerrainHeightAtWorldPos(g_terrainNode,x,0,z) end
local function ease(t)
    t=max(0,min(1,t))
    return t*t*(3-2*t)
end
local function loadRig(dir,name,hare)
    local holder=g_i3DManager:loadI3DFile(dir..name..".i3d",false,false)
    if not holder or holder==0 then return end
    local valid=true
    local function child(p,k)
        if not valid then return end
        local n=getChild(p,k)
        if not n or n==0 then valid=false end
        return n
    end
    local r={root=child(holder,name)}
    r.body=child(r.root,"body")
    if hare then r.neck=child(r.body,"neck") end
    r.head=child(r.neck or r.body,"head")
    r.tail=child(r.body,"tail")
    for i,side in ipairs({"L","R"}) do
        local joint={arm=child(r.body,"arm"..side)}
        r[i]=joint
        if hare then
            joint.ear=child(r.head,"ear"..side)
            joint.hip=child(r.body,"hip"..side)
            joint.shin=child(joint.hip,"shin")
            joint.hind=child(joint.shin,"foot")
            joint.fore=child(joint.arm,"fore")
            joint.front=child(joint.fore,"foot")
        else joint.hand=child(joint.arm,"hand") end
    end
    if not valid then delete(holder) return end
    setVisibility(r.root,false)
    link(getRootNode(),r.root)
    delete(holder)
    return r
end

function Field.loadOwl(dir)
    local r=loadRig(dir,"barnOwl",false)
    if not r then return end
    r.feet=getChild(r.body,"feet")
    if not r.feet or r.feet==0 then delete(r.root) return end
    return r
end
function Field:rand(a,b)
    self.seed=self.seed*16807%2147483647
    return a+(b-a)*self.seed/2147483647
end
function Field.new(owner)
    local self=setmetatable({owner=owner,seed=1+(owner.seed+71983)%2147483646,
        solid=CollisionFlag.TERRAIN+CollisionFlag.STATIC_OBJECT+CollisionFlag.BUILDING+CollisionFlag.ROAD+CollisionFlag.WATER,
        mobile=CollisionFlag.VEHICLE+CollisionFlag.TRAFFIC_VEHICLE+CollisionFlag.PLAYER}, {__index=Field})
    self.hare=loadRig(owner.directory,"brownHare",true)
    self.swallow=loadRig(owner.directory,"barnSwallow",false)
    if not self.hare or not self.swallow then
        print("[FieldWildlife] Missing field visitor model or joint")
        self:delete()
        return nil
    end
    self.nextHare=self:rand(45,155)
    self.nextPass=self:rand(24,92)
    return self
end
function Field:delete()
    if self.hare then delete(self.hare.root) self.hare=nil end
    if self.swallow then delete(self.swallow.root) self.swallow=nil end
end

-- Shoulder, elbow, knee and hock rotations are relative to their parent.
-- The back feet unfold behind the animal while the front feet reach ahead.
function Field:poseHare(t,feed,stretch)
    local r=self.hare
    local rest=1-stretch
    setRotation(r.neck,1.38*feed+.09*stretch,0,0)
    setRotation(r.head,-1.055*feed+.028*sin(t*4.6)*rest*(1-feed),.19*sin(1.67*t)*rest*(1-feed),0)
    setRotation(r.tail,.18*stretch+.045*sin(t*3.1),0,0)
    for i=1,2 do
        local j=r[i]
        local s=i==1 and -1 or 1
        local twitch=sin(t*(2.4+i*.3)+i)
        setRotation(j.ear,-1.02*stretch+.04*feed+rest*(.13*twitch+.14*s)*(1-.7*feed),
                    s*(.24+.32*twitch*rest),-s*(.12+.09*twitch)*rest)
        local k=stretch*(1+s*.046)
        setRotation(j.hip,1.84*k,0,0)
        setRotation(j.shin,-1.59*k,0,0)
        setRotation(j.hind,2.57*stretch^2.4,0,0)
        setRotation(j.arm,-1.17*k,0,0)
        setRotation(j.fore,.26*stretch,0,0)
        setRotation(j.front,.74*stretch,0,0)
    end
end

function Field:poseSwallow(t,bank)
    local r=self.swallow
    local flap=ease((sin(2.31*t)+.21*sin(3.59*t)+.27)*2.5)
    local beat=2*pi*5.6*t
    setRotation(r.body,0,0,bank)
    setRotation(r.head,.065+.035*sin(t*3),-.14*bank,-.71*bank)
    setRotation(r.tail,.08*sin(t*2.9),.16*bank,0)
    setScale(r.tail,.75+abs(bank)*.52,1,1)
    for i=1,2 do
        local s=i==1 and -1 or 1
        setRotation(r[i].arm,0,s*(.13-.09*flap),s*(.11+.62*flap*sin(beat)))
        setRotation(r[i].hand,0,s*(.14+.22*flap*max(0,cos(beat))),
                    s*(-.09+.39*flap*sin(beat-1.1)))
    end
end

-- Collision support for a hare is wider than the yard animals' footprint.
-- A missed ray, standing crop, water, ledge or steep slope vetoes the point.
function Field:floor(x,z,y,depth)
    local id,_,hit=RaycastUtil.raycastClosest(x,y+depth,z,0,-1,0,2*depth,self.solid)
    if not id or id==0 or not hit or getHasTrigger(id) then return end
    if id~=g_terrainNode and CollisionFlag.getHasGroupFlagSet(id,CollisionFlag.WATER) then return end
    return hit
end
function Field:footing(x,z)
    if self.owner:habitat(x,z)<2 then return end
    local y=self:floor(x,z,terrain(x,z),.38)
    if not y then return end
    local water,_,level=RaycastUtil.raycastClosest(x,y+100,z,0,-1,0,100,CollisionFlag.WATER)
    if water and water~=0 and level and level>y then return end
    local a,b=self:floor(x+.18,z,y,.07),self:floor(x-.18,z,y,.07)
    local c,d=self:floor(x,z+.18,y,.07),self:floor(x,z-.18,y,.07)
    if not a or not b or not c or not d or abs(a+b-2*y)>.008 or abs(c+d-2*y)>.008 then return end
    local gx,gz=(a-b)/.36,(c-d)/.36
    if gx*gx+gz*gz>.09 then return end
    return {x=x,y=y,z=z,gx=gx,gz=gz}
end
local function showHare(self,p,yaw,feed,arc)
    local x,z=sin(yaw),cos(yaw)
    local rise=p.gx*x+p.gz*z
    local f,n=norm(1,rise),math.sqrt(1+p.gx*p.gx+p.gz*p.gz)
    local root=self.hare.root
    setTranslation(root,p.x,p.y+.24*arc,p.z)
    setDirection(root,x/f,rise/f,z/f,-p.gx/n,1/n,-p.gz/n)
    self:poseHare(self.owner.time,feed,arc)
    setVisibility(root,true)
end
function Field:findHare()
    local o=self.owner
    for i=1,8 do
        local yaw,r=self:rand(-pi,pi),self:rand(36,55)
        local x,z=o.px+sin(yaw)*r,o.pz+cos(yaw)*r
        local h=o:habitat(x,z)
        if h==2 or h==5 or (h==4 and i>=7) then
            local p=self:footing(x,z)
            if p and not o.yard:occupied(x,p.y+.36,z,.55,.32,.55,o.mask+CollisionFlag.ROAD) and
               not o.yard:occupied(x,p.y+.7,z,8,1.4,8,self.mobile) then
                self.visit={p=p,yaw=yaw+self:rand(-1.1,1.1),start=o.time,check=o.time+.2,
                    graze=h~=4,leave=o.time+self:rand(18,36),steps=math.floor(self:rand(8,13))}
                return
            end
        end
    end
    self.nextHare=o.time+self:rand(42,96)
end
-- Validate a short bound, including the space between the launch and landing.
function Field:plan(v)
    local o,p=self.owner,v.p
    local away=math.atan2(p.x-o.px,p.z-o.pz)
    local turn=math.atan2(sin(away-v.yaw),cos(away-v.yaw))
    local target=v.yaw+max(-.65,min(.65,turn))+(v.steps%4<2 and .26 or -.26)
    local length=self:rand(2.6,3.5)
    for _,angle in ipairs({target,target+.53,target-.53,v.yaw}) do
        local dx,dz=sin(angle)*length,cos(angle)*length
        local q=self:footing(p.x+dx,p.z+dz)
        -- Keep the obstacle probe clear of the supporting floor. The animal
        -- itself stays exactly on the ray hit at takeoff and touchdown.
        if q and abs(q.y-p.y)<.6 and not o.yard:occupied(p.x+dx*.5,(p.y+q.y)*.5+.43,p.z+dz*.5,
            abs(dx)*.5+.46,.4+abs(p.y-q.y)*.5,abs(dz)*.5+.46,o.mask+CollisionFlag.ROAD) then
            local ok=true
            for j=1,4 do
                local u=j*.2
                local m=self:footing(p.x+dx*u,p.z+dz*u)
                if not m or abs(m.y-p.y-(q.y-p.y)*u)>.05 then ok=false break end
            end
            if ok then
                v.q,v.target,v.duration=q,angle,self:rand(.30,.35)
                return true
            end
        end
    end
    return false
end
function Field:moveHare(v,dt)
    local o,p=self.owner,v.p
    if norm(p.x-o.px,p.z-o.pz)>96 then return false end
    if not v.run then
        local close=norm(p.x-o.px,p.z-o.pz)<18
        if o.time>=v.check then
            p=self:footing(p.x,p.z)
            if not p or o.yard:occupied(p.x,p.y+.26,p.z,.36,.23,.36,o.mask+CollisionFlag.ROAD) then return false end
            v.p,v.check=p,o.time+.24
            close=close or o.yard:occupied(p.x,p.y+.8,p.z,7,1.5,7,self.mobile)
        end
        local t=o.time-v.start
        if close or o.time>=v.leave then
            v.run,v.elapsed=o.time,0
            v.feed=v.feed or 0
        else
            v.feed=v.graze and ease((sin(t*1.24-1)+.3)*1.2) or 0
            showHare(self,p,v.yaw,v.feed,0)
            return true
        end
    end
    local ready=(o.time-v.run)/.29
    if ready<1 then
        showHare(self,p,v.yaw,v.feed*(1-ease(ready)),0)
        return true
    end
    if not v.q and not self:plan(v) then return false end
    v.elapsed=v.elapsed+dt
    if v.elapsed>=v.duration then
        v.p,v.yaw,v.q=v.q,v.target,nil
        v.elapsed,v.steps=v.elapsed-v.duration,v.steps-1
        if v.steps==0 or not self:plan(v) then return false end
        p=v.p
    end
    local u=v.elapsed/v.duration
    local x,z=p.x+(v.q.x-p.x)*u,p.z+(v.q.z-p.z)*u
    local foot=self:footing(x,z)
    if not foot or o.yard:occupied(x,foot.y+.41,z,.46,.38,.46,o.mask+CollisionFlag.ROAD) then return false end
    showHare(self,foot,v.yaw+(v.target-v.yaw)*ease(u*2),0,4*u*(1-u))
    return true
end

-- A banked circuit beside a barn or over an open field. The centre drifts
-- between passes. Arc-length stepping keeps the tight turns moving.
local function path(v,t)
    local u=v.phase+t
    local a,b=v.rx*sin(u),v.rz*cos(u)+2.2*sin(.57*t)
    local dx,dz=v.rx*cos(u),-v.rz*sin(u)+1.254*cos(.57*t)
    local speed=norm(dx,dz)
    local yaw=math.atan2(dx,dz)+v.angle
    return v.x+v.c*a+v.s*b,v.z-v.s*a+v.c*b,speed,yaw
end
local function blocked(o,v,x,y,z,a,b,c)
    -- Reuse the clear interior for at most 40 ms. Both ends of any skipped
    -- segment must still fit, including the extended wingtips and tail.
    if v.checked and v.age-v.checked<.04 and abs(x-v.cx)<.45 and abs(y-v.cy)<.25
        and abs(z-v.cz)<.45 then return false end
    v.checked,v.cx,v.cy,v.cz=v.age,x,y,z
    return o.yard:occupied((x+a)*.5,(y+b)*.5,(z+c)*.5,
        .76+abs(x-a)*.5,.56+abs(y-b)*.5,.76+abs(z-c)*.5,o.mask+CollisionFlag.WATER+CollisionFlag.ROAD)
end
function Field:findPass()
    local o=self.owner
    local home=o.yard.home
    for i=1,4 do
        local angle=self:rand(-pi,pi)
        local x,z=o.px,o.pz
        if home and i<=2 then
            angle=math.atan2(x-home.x,z-home.z)+self:rand(-.52,.52)
            x,z=home.x+sin(angle)*29,home.z+cos(angle)*29
        else
            x,z=x+sin(angle)*16,z+cos(angle)*16
        end
        if o:inside(x,z,35) and ((home and i<=2) or o:habitat(x,z)>=2) then
            local v={x=x,z=z,angle=angle,c=cos(angle),s=sin(angle),rx=self:rand(21,27),rz=self:rand(11,15),
                phase=self:rand(0,2*pi),t=0,age=0,duration=self:rand(18,27)}
            local clear=true
            local ax,ay,az
            for k=0,24 do
                local bx,bz=path(v,k*pi/12)
                local by=terrain(bx,bz)+2
                if ax and o.yard:occupied((ax+bx)*.5,(ay+by)*.5,(az+bz)*.5,.8+abs(ax-bx)*.5,
                   1.65+abs(ay-by)*.5,.8+abs(az-bz)*.5,o.mask+CollisionFlag.WATER+CollisionFlag.ROAD) then
                    clear=false break
                end
                ax,ay,az=bx,by,bz
            end
            if clear then self.pass=v return end
        end
    end
    self.nextPass=o.time+self:rand(28,77)
end
function Field:fly(v,dt)
    local o=self.owner
    v.age=v.age+dt
    if v.age>=v.duration then return false end
    local _,_,speed=path(v,v.t)
    v.t=v.t+dt*(10.4+.9*sin(v.age*1.4))/speed
    local x,z,_,yaw=path(v,v.t)
    if not o:inside(x,z,1) or norm(x-o.px,z-o.pz)>88 then return false end
    local approach=1-ease(min(v.age,v.duration-v.age)/4)
    local y=terrain(x,z)+1.85+.64*sin(v.age*1.74)+.24*sin(v.t*3)+approach*11
    local ax,ay,az=v.ax or x,v.ay or y,v.az or z
    if blocked(o,v,x,y,z,ax,ay,az) then return false end
    local slope=(y-ay)/max(.001,norm(x-ax,z-az))
    if abs(slope)>1 then return false end
    local delta=yaw-(v.lastYaw or yaw)
    local bank=-math.atan2(math.atan2(sin(delta),cos(delta)),dt)
    v.bank=(v.bank or 0)+(bank-(v.bank or 0))*min(1,dt*8)
    v.pitch=(v.pitch or 0)+(slope-(v.pitch or 0))*min(1,dt*12)
    v.ax,v.ay,v.az,v.lastYaw=x,y,z,yaw
    local f,dx,dz=norm(1,v.pitch),sin(yaw),cos(yaw)
    local root=self.swallow.root
    setTranslation(root,x,y,z)
    setDirection(root,dx/f,v.pitch/f,dz/f,-dx*v.pitch/f,1/f,-dz*v.pitch/f)
    self:poseSwallow(o.time,v.bank)
    setVisibility(root,true)
    return true
end
function Field:update(dt,env)
    local o=self.owner
    local season=env.currentSeason
    local fly=o.day and (season==Season.SPRING or season==Season.SUMMER) and o.windSpeed<12
    if not self.visit and o.day and o.time>=self.nextHare then self:findHare() end
    if self.visit and (not o.day or not self:moveHare(self.visit,dt)) then
        self.visit=nil
        setVisibility(self.hare.root,false)
        self.nextHare=o.time+self:rand(210,420)
    end
    if not self.pass and fly and o.time>=self.nextPass then self:findPass() end
    if self.pass and (not fly or not self:fly(self.pass,dt)) then
        self.pass=nil
        setVisibility(self.swallow.root,false)
        self.nextPass=o.time+self:rand(170,315)
    end
end
