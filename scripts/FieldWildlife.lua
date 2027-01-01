-- Derwen Modding | Field Wildlife
-- Local visual simulation. All distances in metres, flight time in real seconds.
local Wildlife = {directory = g_currentModDirectory}
local sin, cos, pi = math.sin, math.cos, math.pi
local abs, max, min = math.abs, math.max, math.min

local function clamp(a, low, high)
    return min(high, max(low, a))
end

local function lerp(a, b, u)
    return a + (b - a) * u
end

local function ease(u)
    u = clamp(u, 0, 1)
    return u * u * (3 - 2 * u)
end

local function distance(x, z, xx, zz)
    return math.sqrt((x - xx)^2 + (z - zz)^2)
end

local function turn(a, b)
    return (b - a + pi) % (2 * pi) - pi
end

-- Keep local sightings independent of gameplay's random sequence.
function Wildlife:range(low, high)
    self.seed = (self.seed * 16807) % 2147483647
    return lerp(low, high, self.seed / 2147483647)
end

local function height(x, z)
    return getTerrainHeightAtWorldPos(g_terrainNode, x, 0, z)
end

function Wildlife:inside(x, z, margin)
    local limit = self.edge - margin
    return abs(x) < limit and abs(z) < limit
end

-- Rank the actual field surface. A standing crop is fine for soaring, never for a strike.
function Wildlife:habitat(x, z)
    if not self:inside(x, z, 2) then return 0 end
    local system = g_currentMission.fieldGroundSystem
    local value = system:getValueAtWorldPos(FieldDensityMap.GROUND_TYPE, x, 0, z)
    if value == nil or value == 0 then return 0 end
    local t = FieldGroundType.getTypeByValue(value)
    if t == FieldGroundType.NONE then return 0 end
    if (system:getValueAtWorldPos(FieldDensityMap.WATER_LEVEL, x, 0, z) or 0) > 0 then return 0 end
    local index, growth = FSDensityMapUtil.getFruitTypeIndexAtWorldPos(x, z)
    if index ~= nil then
        local fruit = g_fruitTypeManager:getFruitTypeByIndex(index)
        if fruit ~= nil and growth ~= nil and fruit:getIsCut(growth) then return 5 end
        if growth == nil or growth > 0 then return 1 end
    end
    if t == FieldGroundType.GRASS_CUT then return 5 end
    if t == FieldGroundType.PLOWED or t == FieldGroundType.CULTIVATED
        or t == FieldGroundType.STUBBLE_TILLAGE or t == FieldGroundType.SEEDBED then return 4 end
    if t == FieldGroundType.GRASS then return 2 end
    if t == FieldGroundType.HARVEST_READY or t == FieldGroundType.HARVEST_READY_OTHER then return 1 end
    return 3
end

function Wildlife:onObstacle(node)
    if node ~= 0 and node ~= g_terrainNode and not getHasTrigger(node) then
        self.blocked = true
    end
end

function Wildlife:clear(x, z, radius)
    if distance(x, z, self.px, self.pz) < radius + 6 then return false end
    self.blocked = false
    overlapBox(x, height(x, z) + 6, z, 0, 0, 0, radius, 8, radius,
        "onObstacle", self, self.mask, true, true, true, true)
    return not self.blocked
end

-- Bounded searches, only on arrival or at a change of lookout. No fleet or map scans.
function Wildlife:findPatch(b, moving)
    local x0, z0 = self.px, self.pz
    if moving then x0, z0 = b.x, b.z end
    local best, bx, bz = 0
    local offset = self:range(0, 2*pi)
    for i = 1, moving and 18 or 36 do
        local r = moving and self:range(14, 42) or self:range(19, 84)
        local angle = offset + i * 2.39996
        local x, z = x0 + r * sin(angle), z0 + r * cos(angle)
        local d = distance(x, z, self.px, self.pz)
        local other = b.kite and self.falcon or self.kite
        if d > 15 and d < 102 and self:inside(x, z, b.kite and 43 or 14)
            and (other.state == "rest" or distance(x, z, other.cx, other.cz) > 18) then
            local rank = self:habitat(x, z)
            if rank > 0 then
                local score = rank + self:range(0, .49) - d * .006
                if score > best and self:clear(x, z, 5) then
                    best, bx, bz = score, x, z
                end
            end
        end
    end
    return bx, bz
end

local function model(path, name)
    local file = g_i3DManager:loadI3DFile(path .. name .. ".i3d", false, false)
    if file == nil or file == 0 then return nil end
    local root = getChild(file, name)
    local function child(node, key)
        if node == 0 then return 0 end
        return getChild(node, key)
    end
    local body = child(root, "body")
    local left, right = child(body, "armL"), child(body, "armR")
    local rig = {root=root, body=body, head=child(body,"head"), tail=child(body,"tail"),
        feet=child(body,"feet"), left=left, right=right,
        ltip=child(left,"hand"), rtip=child(right,"hand")}
    for _, id in pairs(rig) do
        if id == 0 then
            delete(file)
            return nil
        end
    end
    link(getRootNode(), root)
    setVisibility(root, false)
    delete(file)
    return rig
end

function Wildlife:loadMap()
    if self.birds then self:deleteMap() end
    self.active = g_dedicatedServer == nil
    self.birds = {}
    self.visitor = nil
    self.time, self.nextStrike, self.nextWeather = 0, 0, 0
    self.wind, self.windSpeed = nil, 0
end

function Wildlife:deleteMap()
    if self.country then self.country:delete() self.country=nil end
    if self.pollinators then self.pollinators:delete() self.pollinators=nil end
    if self.margins then self.margins:delete() self.margins=nil end
    if self.fields then self.fields:delete() self.fields=nil end
    if self.yard then self.yard:delete() self.yard=nil end
    if self.mission and self.mission.dmFieldWildlife == self then self.mission.dmFieldWildlife=nil end
    self.mission, self.visitor = nil, nil
    for _, b in ipairs(self.birds or {}) do
        delete(b.rig.root)
    end
    self.birds, self.kite, self.falcon = {}, nil, nil
    self.active = false
end

function Wildlife:start()
    local mission = g_currentMission
    if mission.dmFieldWildlife and mission.dmFieldWildlife ~= self then
        self.active = false
        print("[FieldWildlife] Prevented a duplicate controller on this mission")
        return
    end
    mission.dmFieldWildlife, self.mission = self, mission
    self.edge = g_currentMission.terrainSize * .5
    self.mask = CollisionFlag.STATIC_OBJECT + CollisionFlag.TREE + CollisionFlag.BUILDING
        + CollisionFlag.VEHICLE + CollisionFlag.TRAFFIC_VEHICLE + CollisionFlag.PLAYER
        + CollisionFlag.DYNAMIC_OBJECT + CollisionFlag.ANIMAL
    local env = g_currentMission.environment
    self.seed = 1 + math.floor(abs(self.px * 217 + self.pz * 541 + (env.dayTime or 0))) % 2147483646
    for i, name in ipairs({"redKite", "kestrel"}) do
        local rig = model(self.directory, name)
        if rig == nil then
            print("[FieldWildlife] Unable to load " .. name .. ". Check the installed package.")
            self:deleteMap()
            return
        end
        self.birds[i] = {rig=rig, name=name, kite=i==1, state="rest", timer=0}
    end
    self.kite, self.falcon = self.birds[1], self.birds[2]
    self.nextVisit = self:range(120,480)
    self.yard = DMFieldYard.new(self.directory,self.seed,self.mask)
    if self.yard then self.fields = DMFieldVisitors.new(self) end
    if self.yard then self.margins = DMFieldMargins.new(self) end
    if self.yard then self.pollinators = DMFieldPollinators.new(self) end
    if self.fields and self.margins then self.country=DMCountryside.new(self) end
    print(string.format("[FieldWildlife] 1.6.0.0 | kite=%d kestrel=%d shared limit=1 yard=%s fieldVisitors=%s margins=%s pollinators=%s countryside=%s",
        self.kite.rig.root,self.falcon.rig.root,tostring(self.yard~=nil),tostring(self.fields~=nil),
        tostring(self.margins~=nil),tostring(self.pollinators~=nil),tostring(self.country~=nil)))
end

function Wildlife:weather()
    local env = g_currentMission.environment
    local w = env.weather
    self.day = env.isSunOn and w:getRainFallScale() < .48 and w:getSnowFallScale() < .35 and not w:getIsHailing()
    local dx, dz, speed = w.windUpdater:getCurrentValues()
    self.windSpeed = speed or 0
    if self.windSpeed > .65 and dx*dx + dz*dz > .01 then
        self.wind = math.atan2(-dx, -dz)
    end
    if self.windSpeed > 17 then self.day = false end
    self.nextWeather = self.time + .5
end

local function rest(b, delay)
    setVisibility(b.rig.root, false)
    b.state, b.timer = "rest", delay
end

local function state(b, mode, duration)
    b.state, b.timer, b.duration = mode, duration, duration
    b.x0, b.y0, b.z0 = b.x, b.y, b.z
end

-- A tangent entry at cruising speed lets the kite bank directly onto its circuit.
function Wildlife:arrive(b)
    local x, z = self:findPatch(b, false)
    if x == nil then return end
    local rank = self:habitat(x,z)
    local chance = b.kite and {.10,.26,.39,.82,.88} or {.13,.46,.43,.62,.91}
    if self:range(0,1) > chance[rank] then return end
    b.cx, b.cz = x, z
    b.angle = self:range(-pi, pi)
    b.sign = self:range(0, 1) < .5 and -1 or 1
    b.radius = self:range(24, 34)
    b.speed = b.kite and self:range(9, 11) or self:range(7, 9)
    b.level = height(x,z) + (b.kite and self:range(22, 32) or self:range(12, 18))
    b.leave = self.time + self:range(60,180)
    b.hunt = self.time + (b.kite and self:range(34,91) or self:range(27,68))
    b.bank, b.pitch, b.fold, b.power, b.reach, b.watch = 0, 0, 0, 0, 0, 0
    b.phase, b.probe = self:range(0, 2*pi), 0
    for attempt = 1, 10 do
        local tx, tz = x, z
        if b.kite then
            tx, tz = x + b.radius*sin(b.angle), z + b.radius*cos(b.angle)
        end
        b.yaw = b.kite and (b.angle + b.sign*pi*.5) or b.angle
        b.x, b.z = tx - 107*sin(b.yaw), tz - 107*cos(b.yaw)
        if self:inside(b.x, b.z, 4) and distance(b.x, b.z, self.px, self.pz) > 72 then
            b.y = max(height(b.x, b.z) + 31, b.level + 12)
            b.tx, b.tz = tx, tz
            state(b, "arrive", 107/b.speed)
            return
        end
        b.angle = b.angle + 2.39996
    end
    rest(b, 5)
end

function Wildlife:depart(b)
    state(b, "away", 22)
    b.departYaw = b.yaw
end

function Wildlife:escape(b)
    -- Abort towards clear air. No more ground approaches on this visit.
    state(b, "escape", 3)
    b.departYaw = b.yaw
end

-- Sample the same curved approach used in flight, including the pull-out.
-- Straight chords between checkpoints can cut across unharvested rows.
local ARC = 1.68
local function sweepPoint(b, u)
    local a = b.startAngle + b.sign * 2 * ARC * u
    local dip = sin(pi*u)^2
    return b.cx + b.radius*sin(a) + b.ox*dip, b.cz + b.radius*cos(a) + b.oz*dip, dip
end

function Wildlife:openArc(b)
    -- Under 1 m between samples at maximum radius and lateral excursion.
    for i = -33, 33 do
        local x, z = sweepPoint(b, .5 + i/180)
        if self:habitat(x,z) < 2 then return false end
    end
    return true
end

-- At the lowest point the derivative of the offset vanishes, leaving the full
-- forward speed of the orbit.
function Wildlife:planSweep(b)
    b.startAngle = b.angle
    local a = b.angle + b.sign * ARC
    local sx, sz = sin(a), cos(a)
    for i = 0, 3 do
        local offset = b.radius * .19 * i
        local x, z = b.cx + (b.radius-offset)*sx, b.cz + (b.radius-offset)*sz
        b.ox, b.oz = -offset*sx, -offset*sz
        if self:habitat(x, z) >= 2 and self:clear(x, z, 12) and self:openArc(b) then
            b.sx, b.sz = x, z
            state(b, "sweep", 2 * ARC * b.radius / b.speed)
            self.nextStrike = self.time + b.duration + 5
            b.hunt = self.time + self:range(85,150)
            return
        end
    end
    b.hunt = self.time + self:range(1.2, 3)
end

function Wildlife:kiteFlight(b, dt, u)
    if b.state == "sweep" then
        b.angle = b.startAngle + b.sign * 2 * ARC * u
    else
        b.angle = b.angle + b.sign * b.speed / b.radius * dt
    end
    local a = b.angle
    local x, z = b.cx + b.radius*sin(a), b.cz + b.radius*cos(a)
    local level = b.level + 2.3*sin(.57*a) + 1.1*sin(.24*a)
    if b.state == "sweep" then
        local dip
        x, z, dip = sweepPoint(b, u)
        local ground = height(x, z)
        b.y = lerp(level, ground + .42, dip)
        if u >= 1 then state(b, "circle", 0) end
    else
        -- Slow vertical variation and a changing centre keep the search from
        -- tracing identical circles. The centre stays fixed throughout a dive.
        local drift = .35*dt
        local dx, dz = drift*sin(.33*a), drift*cos(.42*a)
        if self:inside(b.cx+dx,b.cz+dz,39) and self.time < b.hunt then
            b.cx, b.cz = b.cx+dx, b.cz+dz
        end
        b.y = level
        if self.time > max(b.hunt, self.nextStrike) then self:planSweep(b) end
    end
    b.x, b.z = x, z
end

function Wildlife:hover(b)
    local factor = clamp(1 - abs(self.windSpeed - 6) * .055, .56, 1)
    state(b, "hover", self:range(13, 25) * factor)
end

function Wildlife:relocate(b, rising)
    local x, z = self:findPatch(b, true)
    if x == nil then self:escape(b) return end
    b.cx, b.cz = x, z
    b.level = height(x, z) + self:range(11, 18)
    local d = distance(x, z, b.x, b.z)
    state(b, rising and "climb" or "move", max(rising and 4.2 or 2.6, d/7.1))
end

function Wildlife:openDrop(b, x, z)
    for i = 0, 6 do
        if self:habitat(lerp(b.x,x,i/6), lerp(b.z,z,i/6)) < 2 then return false end
    end
    -- Leave room to flare with the wings spread and climb straight up.
    for i = 1, 8 do
        if self:habitat(x + sin(i*pi/4), z + cos(i*pi/4)) < 2 then return false end
    end
    return self:clear(x,z,8)
end

function Wildlife:kestrelFlight(b, u)
    if b.state == "hover" then
        if b.timer <= 0 then
            local x, z = b.x + 3.2*sin(b.yaw), b.z + 3.2*cos(b.yaw)
            if self.time > max(b.hunt, self.nextStrike) and self:openDrop(b,x,z) then
                b.sx, b.sz = x, z
                state(b, "stoop", clamp((b.y-height(x,z))/9, 1.4, 2.2))
                self.nextStrike = self.time + 9
                b.hunt = self.time + self:range(80,135)
            else
                self:relocate(b, false)
            end
        end
    elseif b.state == "stoop" then
        local p = ease(u)
        b.x, b.z = lerp(b.x0, b.sx, p), lerp(b.z0, b.sz, p)
        b.y = lerp(b.y0, height(b.x,b.z)+.19, p)
        if u >= 1 then state(b, "flare", self:range(.18, .45)) end
    elseif b.state == "flare" then
        if u >= 1 then self:relocate(b, true) end
    else
        local p = b.state == "climb" and ease((u-.16)/.84) or ease(u)
        b.x, b.z = lerp(b.x0, b.cx, p), lerp(b.z0, b.cz, p)
        if b.state == "climb" then
            b.y = lerp(b.y0, b.level, 1-(1-u)^2)
        else
            b.y = lerp(b.y0, b.level, p) - 1.1*sin(pi*u)^2
        end
        if u >= 1 then self:hover(b) end
    end
end

local function pose(b, dt, time, dx, dy, dz, altitude, wind, windSpeed)
    local rig = b.rig
    local speed = math.sqrt(dx*dx+dz*dz)
    local hover = b.state == "hover"
    local dive = b.state == "stoop" or b.state == "sweep"
    local low = 1 - ease((altitude-.5)/3)
    local target = b.yaw
    if hover then
        target = wind or b.yaw
    elseif speed > .0001 then
        target = math.atan2(dx, dz)
    end
    local delta = turn(b.yaw,target)
    local yawStep = clamp(delta, -dt*2.9, dt*2.9)
    b.yaw = b.yaw + yawStep
    local slope = math.atan2(dy, max(.001,speed))
    local pitch = hover and -.32 or clamp(-slope, -.62, b.kite and .69 or 1.25)
    local bank = hover and 0 or clamp(-yawStep/dt * .87, -.58, .58)
    local gain = 1 - math.exp(-dt*7)
    b.pitch = lerp(b.pitch, lerp(pitch, -.22, low), gain)
    b.bank = lerp(b.bank, bank*(1-low), gain)
    b.watch = lerp(b.watch, hover and 1 or 0, gain)
    b.fold = lerp(b.fold, dive and dy<0 and (1-low)*(b.kite and .31 or 1) or 0, gain)
    b.reach = lerp(b.reach, low, 1-math.exp(-dt*15))
    local beating
    if b.kite then
        beating = (dy/dt > 1.8 or sin(time*1.03+.66*sin(time*.31)) > .86) and .68 or .035
    elseif hover then
        beating = clamp(1.02-.057*windSpeed, .28, 1)
    else
        beating = b.state=="climb" and 1 or (sin(time*3.4)>.21 and .12 or .84)
    end
    if dive and dy<0 then beating = .02 end
    b.power = lerp(b.power, beating, gain)
    local hz = b.kite and 2.65 or (hover and 5.6 or 4.9)
    b.phase = (b.phase+2*pi*dt*hz) % (2*pi)
    local stroke = sin(b.phase)
    local amp = b.power*(1-b.fold)*(1-low*.91)
    local arm = .075 + amp*(.16+.64*stroke) + low*.22
    local wrist = -.095 + amp*(.31*sin(b.phase-.94)-.17) + low*.12
    local sweep = .04 + .30*b.fold
    setTranslation(rig.root, b.x, b.y, b.z)
    setDirection(rig.root, sin(b.yaw), 0, cos(b.yaw), 0, 1, 0)
    setRotation(rig.body, b.pitch, 0, b.bank)
    setRotation(rig.left, 0, -sweep, -arm)
    setRotation(rig.right, 0, sweep, arm)
    local fold = .09*amp*(1+cos(b.phase)) + .97*b.fold
    setRotation(rig.ltip, 0, -fold, -wrist)
    setRotation(rig.rtip, 0, fold, wrist)
    local scan = sin(time*1.81)*.21*(1-b.watch)*(1-b.fold)
    setRotation(rig.head, .18+.82*b.watch-.35*b.pitch, scan, -b.bank*.72)
    setRotation(rig.feet, -1.54*b.reach, 0, 0)
    local fan = (b.kite and .93 or .64) + .50*b.watch + .28*low - .21*b.fold
    setScale(rig.tail, fan, 1, 1)
    setRotation(rig.tail, -.36*b.watch-.23*low, -.29*b.bank+.075*sin(time*1.7), .39*b.bank)
end

function Wildlife:step(b, dt)
    b.timer = b.timer - dt
    local x, y, z = b.x, b.y, b.z
    local far = distance(x, z, self.px, self.pz)
    if far > 255 then rest(b, 4) return end
    if b.state ~= "away" and b.state ~= "escape" then
        if not self.day or self.time > b.leave or distance(b.cx,b.cz,self.px,self.pz) > 144 then
            if y-height(x,z) < 8 then self:escape(b) else self:depart(b) end
        end
    end
    local u = b.duration > 0 and clamp(1-b.timer/b.duration,0,1) or 0
    if b.state == "arrive" then
        local p = b.kite and u or u+u*u*(1-u)
        b.x, b.z = lerp(b.x0,b.tx,p), lerp(b.z0,b.tz,p)
        b.y = lerp(b.y0,b.level,ease(u))
        if u >= 1 then
            if b.kite then
                b.level = b.level - 2.3*sin(.57*b.angle) - 1.1*sin(.24*b.angle)
                state(b, "circle", 0)
            else
                self:hover(b)
            end
        end
    elseif b.state == "away" or b.state == "escape" then
        local escape = b.state == "escape"
        local speed = escape and 2.3 or 11
        b.x, b.z = x+speed*dt*sin(b.departYaw), z+speed*dt*cos(b.departYaw)
        b.y = y+dt*(escape and 7 or 2)
        if u >= 1 or far > 222 then
            if escape then self:depart(b) else rest(b, self:range(28, 72)) return end
        end
    elseif b.kite then
        self:kiteFlight(b, dt, u)
    else
        self:kestrelFlight(b, u)
    end
    if not self:inside(b.x, b.z, 1) then rest(b, 6) return end
    local ground = height(b.x,b.z)
    local approach = b.state=="sweep" or b.state=="stoop" or b.state=="flare"
    local ascending = b.state=="escape" or b.state=="climb"
    local floor = approach and (b.kite and .42 or .19) or 8
    if ascending then floor = min(8,.19+(b.duration-b.timer)*4) end
    b.y = max(ground+floor,b.y)
    if self.time >= b.probe and (approach or b.y-ground < 16) and not ascending then
        b.probe = self.time + (approach and .13 or .45)
        local unsafe = approach and (self:habitat(b.sx,b.sz)<2 or not self:clear(b.sx,b.sz,7))
        if b.state == "sweep" and u > .27 and u < .65 then
            local aheadX, aheadZ = sweepPoint(b,u+.036)
            unsafe = unsafe or self:habitat(aheadX,aheadZ) < 2
        end
        if unsafe or (b.y-ground < 12 and not self:clear(b.x,b.z,5)) then
            self:escape(b)
        end
    end
    pose(b,dt,self.time,b.x-x,b.y-y,b.z-z,b.y-ground,self.wind,self.windSpeed)
    setVisibility(b.rig.root, true)
end

function Wildlife:update(dt)
    if not self.active or dt <= 0 or g_localPlayer == nil or g_terrainNode == nil then return end
    local mission = g_currentMission
    if mission == nil or not mission:getIsClient() or mission.fieldGroundSystem == nil
        or mission.environment == nil or mission.environment.weather == nil or mission.terrainSize <= 1 then return end
    local px, _, pz = g_localPlayer:getPosition()
    self.px, self.pz = px, pz
    if self.px == nil or self.pz == nil then return end
    if self.kite == nil then
        self:start()
        if not self.active then return end
    end
    local seconds = min(dt * .001, .12)
    self.time = self.time + seconds
    if self.time >= self.nextWeather then self:weather() end
    if self.yard then self.yard:update(self,seconds,mission.environment) end
    if self.fields then self.fields:update(seconds,mission.environment) end
    if self.margins then self.margins:update(seconds,mission.environment) end
    if self.pollinators then self.pollinators:update(seconds,mission.environment) end
    if self.country then self.country:update(seconds,mission.environment) end
    -- Reserve the slot through the entire departure. Even teleporting to the
    -- next field cannot bring forward the next opportunity.
    if not self.visitor and not (self.margins and self.margins.flight) and self.time >= self.nextVisit and self.day then
        if self.country and (self.country.buzzard or
            (self.country:rand(0,1)<.29 and self.country:tryBuzzard())) then return end
        local b = self.birds[self:range(0,1)<.5 and 1 or 2]
        self:arrive(b)
        if b.state ~= "rest" then
            self.visitor = b
            print(string.format("[FieldWildlife] arrival %s node=%d t=%.1f",b.name,b.rig.root,self.time))
        else
            self.nextVisit = self.time + self:range(45,105)
        end
    end
    if self.visitor then
        local b = self.visitor
        self:step(b,seconds)
        if b.state == "rest" then
            self.nextVisit = self.time + self:range(300,900)
            if self.margins then self.margins.nextOwl=max(self.margins.nextOwl,self.time+300) end
            self.visitor = nil
            print(string.format("[FieldWildlife] exit %s node=%d t=%.1f",b.name,b.rig.root,self.time))
        end
    end
end

addModEventListener(Wildlife)
