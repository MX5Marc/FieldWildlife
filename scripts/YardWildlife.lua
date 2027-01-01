-- Farmyard visitors are cosmetic, bounded and local to this client. Distances in metres.
DMFieldYard = {}
local Yard = DMFieldYard
local sin, cos, pi, abs, min, max = math.sin, math.cos, math.pi, math.abs, math.min, math.max
local function dist(x,z,u,v) return math.sqrt((u-x)^2+(v-z)^2) end
local function ground(x,z) return getTerrainHeightAtWorldPos(g_terrainNode,x,0,z) end
local function point(x,y,z) return {x=x,y=y,z=z} end
local function poseAt(a,b,t,arc)
    return point(a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t+4*t*(1-t)*arc,a.z+(b.z-a.z)*t)
end
function Yard:rand(a,b)
    self.seed = self.seed*16807 % 2147483647
    return a+(b-a)*self.seed/2147483647
end
local function rig(dir,name,key)
    local holder=g_i3DManager:loadI3DFile(dir..name..".i3d",false,false)
    if not holder or holder==0 then return end
    local root=getChild(holder,name)
    if root==0 then delete(holder) return end
    local body=getChild(root,"body")
    if body==0 then delete(holder) return end
    local r={root=root,body=body}
    local mouse=name=="houseMouse" or name=="woodMouse"
    for _,joint in ipairs({"head","tail","legL","legR",mouse and "frontL" or "armL",
                            mouse and "frontR" or "armR"}) do
        r[joint]=getChild(body,joint)
        if r[joint]==0 then delete(holder) return end
    end
    setName(root,key)
    setVisibility(root,false)
    link(getRootNode(),root)
    delete(holder)
    return r
end
function Yard.newWoodMouse(dir)
    local r=rig(dir,"woodMouse","woodMouse")
    if r then return {name="woodMouse",r=r,mouse=true,phase=0,legHeight=.021} end
end
function Yard:delete()
    for _,a in ipairs(self.animals) do delete(a.r.root) end
    self.animals={}
end
function Yard.new(dir,seed,mask)
    local y=setmetatable({seed=seed,t=0,scan=0,animals={},mask=mask,
        floors=CollisionFlag.TERRAIN+CollisionFlag.STATIC_OBJECT+CollisionFlag.ROAD+CollisionFlag.BUILDING+CollisionFlag.WATER,
        structures=CollisionFlag.STATIC_OBJECT+CollisionFlag.BUILDING,
        moving=CollisionFlag.VEHICLE+CollisionFlag.TRAFFIC_VEHICLE+CollisionFlag.PLAYER,
        maxRange=47}, {__index=Yard})
    for i,name in ipairs({"houseMouse","piedWagtail","robin","houseSparrow","houseSparrow","houseSparrow","houseSparrow"}) do
        local key=i>3 and (name..(i-3)) or name
        if i==5 or i==7 then name="houseSparrowHen" end
        local r=rig(dir,name,key)
        if not r then
            print("[FieldWildlife] Missing yard model or joint in "..name)
            y:delete()
            return nil
        end
        y.animals[i]={name=key,r=r,mouse=i==1,wag=i==2,robin=i==3,flock=i>3,
            phase=y:rand(0,6.28),legHeight=i==1 and .021 or (i==2 and .0495 or .0475)}
    end
    return y
end

local tags={"farmhouse","farm_house","barn","shed","stable","silo","grain","garage","cow","pigsty",
            "husbandry","chicken","sheep","poultry","paddock","animalpen","hayloft","machineryhall"}
local function building(v)
    local file=string.lower(v.configFileName or "")
    for _,tag in ipairs(tags) do
        if string.find(file,tag,1,true) then return true end
    end
    return false
end
function Yard:survey()
    self.scan=self.t+2.5
    local system=g_currentMission.placeableSystem
    local best,sites=58,{}
    local wasHere=self.home
    self.home=nil
    for _,v in pairs(system and system.placeables or {}) do
        if not v.markedForDeletion and v.rootNode and v.rootNode~=0 and entityExists(v.rootNode)
                and v.getPosition and building(v) then
            local x,_,z=v:getPosition()
            local d=dist(self.x,self.z,x,z)
            if d<58 then
                local pt={x=x,z=z}
                sites[#sites+1]=pt
                if d<best then self.home,best=pt,d end
            end
        end
    end
    self.sites=sites
    if self.home and not wasHere then
        self.nextFlock=self.t+self:rand(4,14)
        self.nextRobin=self.t+self:rand(16,37)
        self.nextWag=self.t+self:rand(8,25)
        self.nextMouse=self.t+self:rand(10,44)
    end
end
function Yard:hit(id)
    if id~=0 and id~=g_terrainNode and not getHasTrigger(id) then self.blocked=true end
end
function Yard:occupied(x,y,z,rx,ry,rz,mask)
    self.blocked=false
    overlapBox(x,y,z,0,0,0,rx,ry,rz,"hit",self,mask or self.mask,true,true,true,true)
    return self.blocked
end
function Yard:inside(x,z)
    return abs(x)<self.edge and abs(z)<self.edge
end
-- Cast from just above the expected ground to avoid selecting the roof of a barn.
function Yard:floor(x,z)
    if not self:inside(x,z) then return end
    local field=g_currentMission.fieldGroundSystem
    if (field:getValueAtWorldPos(FieldDensityMap.GROUND_TYPE,x,0,z) or 0)>0 or
       (field:getValueAtWorldPos(FieldDensityMap.WATER_LEVEL,x,0,z) or 0)>0 then return end
    local h=ground(x,z)
    local id,_,y=RaycastUtil.raycastClosest(x,h+.48,z,0,-1,0,.88,self.floors)
    if not id or id==0 or getHasTrigger(id) or abs(h-y)>.35 then return end
    if id~=g_terrainNode and CollisionFlag.getHasGroupFlagSet(id,CollisionFlag.WATER) then return end
    local water,_,level=RaycastUtil.raycastClosest(x,y+100,z,0,-1,0,100,CollisionFlag.WATER)
    if water and water~=0 and level and level>y then return end
    local p=point(x,y,z)
    p.surface=id
    return p
end
function Yard:support(x,z)
    if not self:inside(x,z) then return end
    local h=ground(x,z)
    local id,_,y=RaycastUtil.raycastClosest(x,h+9,z,0,-1,0,8.5,self.structures)
    if id and id~=0 and not getHasTrigger(id) and y>h+.55 and y<h+8.8 then
        local p=point(x,y,z)
        p.perch=true
        return p
    end
end
-- Probe the same solid layers as the centre hit. Adjacent colliders
-- with matching heights can support one animal across their seam.
local function contact(yard,expectedY,x,z)
    if not yard:inside(x,z) then return end
    local id,_,y=RaycastUtil.raycastClosest(x,expectedY+.06,z,0,-1,0,.12,yard.floors)
    if not id or id==0 or getHasTrigger(id) or not y or
       (id~=g_terrainNode and CollisionFlag.getHasGroupFlagSet(id,CollisionFlag.WATER)) then return end
    return y-expectedY
end

local function footing(yard,a,p,angle)
    local x,z=p.x,p.z
    local xp,xm=contact(yard,p.y,x+.033,z),contact(yard,p.y,x-.033,z)
    local zp,zm=contact(yard,p.y,x,z+.033),contact(yard,p.y,x,z-.033)
    if not xp or not xm or not zp or not zm or abs(xp+xm)>.0008 or abs(zp+zm)>.0008 then return false end
    local gx,gz=(xp-xm)/.066,(zp-zm)/.066
    if gx*gx+gz*gz>.09 then return false end
    if a.mouse then
        local dx,dz=sin(angle),cos(angle)
        local tail=contact(yard,p.y,x-.112*dx,z-.112*dz)
        if not tail or abs(tail+.112*(gx*dx+gz*dz))>.0015 then return false end
    end
    p.gx,p.gz=gx,gz
    return true
end

-- During planning, distinguish a continuous incline from a step between
-- two level patches. Also check for narrow raised strips between them.
local function continuousRun(yard,p,q)
    local dx,dy,dz=q.x-p.x,q.y-p.y,q.z-p.z
    local rise=((p.gx+q.gx)*dx+(p.gz+q.gz)*dz)*.5
    if abs(dy-rise)>.0015 then return false end
    local count=math.ceil(math.sqrt(dx*dx+dz*dz)/.05)
    for i=1,count-1 do
        local t=i/count
        local delta=contact(yard,p.y+dy*t,p.x+dx*t,p.z+dz*t)
        if not delta or abs(delta)>.0015 then return false end
    end
    return true
end

function Yard:clear(a,p,radius)
    local top=a.mouse and .073 or .139
    local r=radius or (a.mouse and .126 or .133)
    return not self:occupied(p.x,p.y+top*.5+.013,p.z,r,top*.5,r)
end
function Yard:separate(a,p)
    for _,other in ipairs(self.animals) do
        if other~=a and other.p then
            for _,q in ipairs({other.p,other.dest}) do
                if abs(p.y-q.y)<.28 and dist(p.x,p.z,q.x,q.z)<.38 then return false end
            end
        end
    end
    return true
end
-- Sample solid surfaces near a farm building. Aim at the building to find
-- shelter or a ledge rather than assuming the origin is a usable landing spot.
function Yard:site(a,perch,center)
    for j=1,10 do
        local site=self.sites[math.floor(self:rand(1,#self.sites+1))]
        local cx,cz=self.x,self.z
        local r=self:rand(5.5,17)
        if center then cx,cz,r=center.x,center.z,self:rand(.5,2.3)
        elseif perch and j%2==0 then cx,cz,r=site.x,site.z,self:rand(.5,7) end
        local theta=self:rand(-pi,pi)
        local x,z=cx+sin(theta)*r,cz+cos(theta)*r
        if self:inside(x,z) then
            local p
            if perch then
                p=self:support(x,z)
            elseif a.mouse then
                local d=dist(x,z,site.x,site.z)
                if d>.1 then
                    local dx,dz=(site.x-x)/d,(site.z-z)/d
                    local id,xx,_,zz=RaycastUtil.raycastClosest(x,ground(x,z)+.16,z,dx,0,dz,min(15,d),
                        self.structures+CollisionFlag.DYNAMIC_OBJECT)
                    if id and id~=0 and not getHasTrigger(id) then
                        p=self:floor(xx-dx*.22,zz-dz*.22)
                    end
                end
            else
                p=self:floor(x,z)
            end
            if p then
                local d=dist(p.x,p.z,self.x,self.z)
                if d>4.5 and d<29 and dist(p.x,p.z,self.home.x,self.home.z)<44 and
                   self:clear(a,p) and self:separate(a,p) then return p end
            end
        end
    end
end

-- Each box spans a complete short segment, not just its endpoints.
function Yard:segment(a,p,q,flight)
    local radius=flight and .154 or (a.mouse and .126 or .12)
    local top=flight and .19 or (a.mouse and .067 or .13)
    return not self:occupied((p.x+q.x)*.5,(p.y+q.y+top)*.5+.012,(p.z+q.z)*.5,
        abs(p.x-q.x)*.5+radius,abs(p.y-q.y)*.5+top*.5,abs(p.z-q.z)*.5+radius)
end
function Yard:path(a,from,to,mode)
    local flight=mode=="fly" or mode=="leave" or mode=="land"
    local length=dist(from.x,from.z,to.x,to.z)
    if length<.1 or not self:inside(to.x,to.z) or not self:separate(a,to) then return false end
    local angle=math.atan2(to.x-from.x,to.z-from.z)
    if mode~="leave" and mode~="run" and not footing(self,a,to,angle) then return false end
    if not flight and not footing(self,a,from,angle) then return false end
    local arc=flight and min(2.1,.48+length*.14) or (mode=="hop" and .048 or 0)
    local pieces=math.ceil(max(length,abs(to.y-from.y))/(flight and .8 or .26))
    local prev,prevFloor=from,from
    for i=1,pieces do
        local p=poseAt(from,to,i/pieces,arc)
        if flight then
            if p.y<ground(p.x,p.z)-.02 then return false end
        else
            local real=self:floor(p.x,p.z)
            if not real or abs(p.y-real.y)>.065 or abs(real.y-prevFloor.y)>.092 then return false end
            if mode=="run" then
                if not footing(self,a,real,angle) or not continuousRun(self,prevFloor,real) then return false end
                p=real
            end
            prevFloor=real
        end
        if not self:segment(a,prev,p,flight) then return false end
        prev=p
    end
    a.p,a.from,a.dest,a.mode,a.arc,a.flight=from,from,to,mode,arc,flight
    a.angle=angle
    a.start=self.t
    local speed=flight and self:rand(5,7.5) or (a.mouse and self:rand(1.6,2.4) or self:rand(1.05,1.65))
    a.duration=mode=="hop" and .21 or max(.19,math.sqrt(length^2+(to.y-from.y)^2)/speed)
    return true
end
function Yard:hide(a)
    a.p,a.dest,a.mode,a.flight,a.flee,a.pending=nil,nil,nil,nil,nil,nil
    setVisibility(a.r.root,false)
end
function Yard:sky(p,theta,r)
    local x,z=p.x+sin(theta)*r,p.z+cos(theta)*r
    if self:inside(x,z) then return point(x,max(ground(x,z),p.y)+self:rand(3,5.5),z) end
end
function Yard:arrive(a,p)
    if not p then return false end
    for i=1,4 do
        local start=self:sky(p,self:rand(-pi,pi),self:rand(6,11))
        if start and self:path(a,start,p,"land") then
            a.untilTime=self.t+self:rand(21,56)
            a.nextFlight=self.t+self:rand(5,10)
            return true
        end
    end
    return false
end
function Yard:leave(a)
    local bearing=math.atan2(a.p.x-self.x,a.p.z-self.z)
    for i=1,5 do
        local dest=self:sky(a.p,bearing+self:rand(-.4*i,.4*i),self:rand(9,17))
        if dest and self:path(a,a.p,dest,"leave") then return end
    end
    self:hide(a)
end
function Yard:walk(a,retreat)
    local p=a.p
    for j=1,5 do
        local theta=a.angle+self:rand(-.7*j,.7*j)
        local d=a.mouse and self:rand(.6,2.3) or (a.wag and self:rand(.65,2.1) or self:rand(.18,.44))
        local q
        if retreat then
            if j==1 then q=self:floor(a.cover.x,a.cover.z)
            else q=self:site(a,false,p) end
        else
            q=self:floor(p.x+sin(theta)*d,p.z+cos(theta)*d)
        end
        if q and (not a.mouse or dist(q.x,q.z,a.cover.x,a.cover.z)<3.8)
                and (not a.flock or dist(q.x,q.z,self.cluster.x,self.cluster.z)<3.5)
                and self:path(a,p,q,(a.wag or a.mouse) and "run" or "hop") then return true end
    end
    return false
end
function Yard:scatter(a)
    if a.flock then
        for i=4,7 do
            local b=self.animals[i]
            if b.p and not b.flee then b.flee=self.t+self:rand(.025,.22) end
            b.pending=nil
        end
    end
    if a.mouse then
        a.retreat=true
        if not self:walk(a,true) then self:hide(a) end
    else self:leave(a) end
end
function Yard:pause(a)
    a.mode,a.flight,a.dest="idle",false,nil
    a.start=self.t
    a.duration=a.mouse and self:rand(.22,.69) or (a.p.perch and self:rand(2,5) or self:rand(.46,2.4))
    a.peck=not a.p.perch and self:rand(0,1)<.67
end
function Yard:decide(a)
    if a.mouse then
        if a.retreat then self:hide(a)
        elseif self.t>a.untilTime then self:scatter(a)
        elseif not self:walk(a,false) then self:scatter(a) end
        return
    end
    if a.p.perch or (self.t>=a.nextFlight and (a.robin or a.flock)) then
        a.nextFlight=self.t+self:rand(7,14)
        local q=self:site(a,not a.p.perch)
        if q and self:path(a,a.p,q,"fly") then return end
        if a.p.perch then self:pause(a) return end
    end
    if not self:walk(a,false) then self:pause(a) end
end

local function paw(node,x,z,bob,reach,lift)
    -- Move the whole paw through the swing. Cancel body lift for stance.
    setTranslation(node,x,-.005-bob+max(0,lift)*.003,z+reach*.004)
    setRotation(node,0,.09*reach,0)
end

-- The root is directly over the sampled centre. Keep the rig's rest
-- height perpendicular to the contact plane even on a cross-slope.
local function placeRoot(a)
    local p=a.p
    local dx,dz=sin(a.angle),cos(a.angle)
    local gx,gz=p.gx or 0,p.gz or 0
    local rise=gx*dx+gz*dz
    local normal=math.sqrt(1+gx*gx+gz*gz)
    local forward=math.sqrt(1+rise*rise)
    setDirection(a.r.root,dx/forward,rise/forward,dz/forward,-gx/normal,1/normal,-gz/normal)
    setTranslation(a.r.root,p.x,p.y+a.legHeight*normal,p.z)
end

local function mousePose(a,f,u)
    local r=a.r
    local running=a.mode=="run"
    local phase=2*pi*9*f
    local reach=running and sin(phase) or 0
    local swing=running and cos(phase) or 0
    local bob=running and .0012*swing*swing or .00036*(1+sin(11*f))
    setTranslation(r.body,0,bob,0)
    paw(r.frontL,-.0084,.015,bob,reach,swing)
    paw(r.frontR,.0084,.015,bob,-reach,-swing)
    paw(r.legL,-.01025,-.018,bob,-reach,-swing)
    paw(r.legR,.01025,-.018,bob,reach,swing)
    local sniff=not running and a.peck and max(0,sin(2*pi*u))^4 or 0
    setRotation(r.head,.16*sniff+.044*sin(29*f),running and 0 or .32*sin(4*f)*cos(1.7*f),0)
    setRotation(r.tail,.008+.014*abs(reach),.13*sin(11*f)+.09*reach,0)
    setVisibility(r.root,true)
end

local function pose(a,t,u)
    local r=a.r
    local f=t+a.phase
    placeRoot(a)
    if a.mouse then
        mousePose(a,f,u)
        return
    end
    local stride=a.mode=="run" and sin(2*pi*f*6) or 0
    local watch=a.mode=="idle"
    local peck=watch and a.peck and max(0,sin(u*2*pi))^4 or 0
    local tuck=a.flight and min(1,4*u,4*(1-u)) or 0
    if a.mode=="land" then tuck=min(1,5*(1-u)) end
    if a.mode=="leave" then tuck=min(1,5*u) end
    local lift=a.mode=="hop" and sin(pi*u) or 0
    local dip=peck*(a.wag and .64 or .73)
    local scale=a.wag and .105 or .10
    -- Pivot at the upper leg while the toes stay planted.
    local down=-.123*scale
    local ahead=.015*scale
    setTranslation(r.body,0,down*(1-cos(dip))+ahead*sin(dip),ahead*(1-cos(dip))-down*sin(dip))
    setRotation(r.body,dip-.09*lift-.10*tuck,0,0)
    setRotation(r.head,.77*peck+.035*sin(8*f),
        watch and .57*sin(4*f)*cos(1.7*f)*(1-peck) or 0,0)
    -- Keep the wagtail's long toes level through the supporting half-stride.
    if a.wag then
        local swing=a.mode=="run" and cos(2*pi*f*6) or 0
        setTranslation(r.legL,-.009,down+.006*max(0,swing),ahead+.007*stride)
        setTranslation(r.legR,.009,down+.006*max(0,-swing),ahead-.007*stride)
    end
    setRotation(r.legL,tuck*1.22+.33*lift-dip,0,0)
    setRotation(r.legR,tuck*1.22+.33*lift-dip,0,0)
    local wag=a.wag and (.14+.17*sin(15*f))*(1-tuck) or (a.robin and .23 or .04)
    setRotation(r.tail,wag+.04*sin(7*f)-.56*dip,0,0)
    local beat=tuck*(.14+.79*sin(2*pi*f*(a.wag and 9 or 12)))
    for _,s in ipairs({-1,1}) do
        local wing=s==-1 and r.armL or r.armR
        setScale(wing,.045+.955*tuck,.10+.90*tuck,.07+.93*tuck)
        setRotation(wing,0,s*1.48*(1-tuck),s*(beat-.27*(1-tuck)))
    end
    setVisibility(r.root,true)
end

function Yard:tick(a,day,fair)
    if not a.p then return end
    local p=a.p
    local d=dist(self.x,self.z,p.x,p.z)
    if d>self.maxRange or not self.home then self:hide(a) return end
    if a.mode~="leave" and not a.retreat and (not a.probe or self.t>=a.probe) then
        a.probe=self.t+.12
        local radius=a.mouse and 3.1 or (a.robin and 2.5 or 4.2)
        if d<radius or (not a.mouse and (not day or not fair or self.t>a.untilTime)) or
           self:occupied(p.x,p.y+.7,p.z,2.1,1.1,2.1,self.moving) then
            a.flee=self.t
        end
    end
    if a.flee and self.t>=a.flee and a.mode~="leave" and not a.retreat then
        self:scatter(a)
        if not a.p then return end
    end
    local u=min(1,(self.t-a.start)/a.duration)
    if a.mode=="idle" then
        if not p.gx or not a.check or self.t>=a.check then
            a.check=self.t+.16
            local q
            if p.perch then q=self:support(p.x,p.z) else q=self:floor(p.x,p.z) end
            if not q or abs(p.y-q.y)>.025 or not self:clear(a,q) or not footing(self,a,q,a.angle) then
                if not a.mouse then self:leave(a) else self:hide(a) end
                return
            end
            a.p=q
        end
        if u>=1 then self:decide(a) u=0 end
    else
        local q=poseAt(a.from,a.dest,u,a.arc)
        if not self:segment(a,p,q,a.flight) then
            if not a.flight and not a.retreat and self:clear(a,p) then self:scatter(a)
            else self:hide(a) end
            return
        end
        if not a.flight or u>=1 and a.mode~="leave" then
            local floor
            if a.dest.perch then floor=self:support(q.x,q.z) else floor=self:floor(q.x,q.z) end
            if not floor or abs(floor.y-q.y)>.072 then self:hide(a) return end
            q=floor
            if a.mode=="hop" and u<1 then
                -- Keep the hop airborne between its two supported endpoints.
                q.y=q.y+4*u*(1-u)*a.arc
                q.gx=a.from.gx+(a.dest.gx-a.from.gx)*u
                q.gz=a.from.gz+(a.dest.gz-a.from.gz)*u
            elseif not footing(self,a,q,a.angle) then
                self:hide(a)
                return
            end
        end
        a.p=q
        if u>=1 then
            if a.mode=="leave" or a.retreat then self:hide(a) return end
            self:pause(a)
            u=0
        end
    end
    if a.p then pose(a,self.t,u) end
end

function Yard:visits(day,fair)
    local t=self.t
    local mouse,wag,robin=self.animals[1],self.animals[2],self.animals[3]
    if not mouse.p and t>=self.nextMouse then
        self.nextMouse=t+self:rand(14,31)
        if self:rand(0,1)<(day and .36 or .86) then
            local p=self:site(mouse,false)
            if p then
                mouse.cover,mouse.p,mouse.retreat,mouse.angle=p,p,false,self:rand(-pi,pi)
                mouse.untilTime=t+self:rand(1.3,3.4)
                if self:walk(mouse,false) then
                    self.nextMouse=t+(day and self:rand(65,148) or self:rand(24,67))
                else self:hide(mouse) end
            end
        end
    end
    if not day or not fair then
        for i=4,7 do self.animals[i].pending=nil end
        return
    end
    if t>=self.nextFlock then
        self.nextFlock=t+self:rand(8,17)
        local group={}
        for i=4,7 do
            if not self.animals[i].p then group[#group+1]=self.animals[i] end
        end
        if #group==4 then
            self.cluster=self:site(group[1],false)
            if self.cluster then
                self.nextFlock=t+self:rand(79,156)
                for i=1,math.floor(self:rand(2,5)) do
                    group[i].pending=t+(i-1)*self:rand(.36,.63)
                end
            end
        end
    end
    for i=4,7 do
        local a=self.animals[i]
        if a.pending and t>=a.pending then
            a.pending=nil
            self:arrive(a,self:site(a,false,self.cluster))
        end
    end
    if not wag.p and t>=self.nextWag then
        local ok=self:arrive(wag,self:site(wag,false))
        self.nextWag=t+(ok and self:rand(91,179) or self:rand(9,22))
    end
    if not robin.p and t>=self.nextRobin then
        local ok=self:arrive(robin,self:site(robin,true) or self:site(robin,false))
        self.nextRobin=t+(ok and self:rand(85,186) or self:rand(11,21))
    end
end
function Yard:update(owner,dt,env)
    self.t,self.x,self.z,self.edge=owner.time,owner.px,owner.pz,owner.edge-1
    if self.t>=self.scan then self:survey() end
    if not self.home then
        for _,a in ipairs(self.animals) do if a.p or a.pending then self:hide(a) end end
        return
    end
    self:visits(env.isSunOn,owner.day)
    for _,a in ipairs(self.animals) do self:tick(a,env.isSunOn,owner.day) end
end
