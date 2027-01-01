-- Isolated fake world. Ground-map values intentionally differ from enumeration IDs.
scenes, entities, root = {}, {}, 1
entities[root]={}
lastId=1
g_currentModDirectory="unit/"
function addModEventListener(instance) assert(listener==nil) listener=instance end
function getRootNode() return root end
function link(parent,id)
    local e=assert(entities[id])
    if e.parent then entities[e.parent].children[e.name]=nil end
    e.parent=parent
    entities[parent].children[e.name]=id
end
local function build(parent,name,children)
    lastId=lastId+1
    local id=lastId
    entities[id]={name=name,children={}}
    link(parent,id)
    for key,values in pairs(children) do build(id,key,values) end
    return id
end
function delete(id)
    local e=assert(entities[id])
    for _,child in pairs(e.children) do delete(child) end
    entities[e.parent].children[e.name]=nil
    entities[id]=nil
end
function getChild(id,name) return assert(entities[id]).children[name] or 0 end
function setName(id,value)
    local e=entities[id]
    local children=entities[e.parent].children
    children[e.name],children[value],e.name=nil,id,value
end
function entityExists(id) return id==90001 or entities[id]~=nil end
function setVisibility(id,on) assert(entities[id]).visible=on end
function setTranslation(id,x,y,z)
    local e=assert(entities[id])
    assert(math.abs(x)<limit and math.abs(z)<limit and y==y)
    e.x,e.y,e.z=x,y,z
end
function setDirection(id,x,y,z,ux,uy,uz)
    assert(math.abs(x*x+y*y+z*z-1)<.0001 and uy>0)
    assert(math.abs(ux*ux+uy*uy+uz*uz-1)<.0001 and math.abs(ux*x+uy*y+uz*z)<.0001)
    entities[id].dy,entities[id].ux,entities[id].uy,entities[id].uz=y,ux,uy,uz
    entities[id].dx,entities[id].dz=x,z
end
function setRotation(id,x,y,z)
    assert(x==x and y==y and z==z)
    local e=assert(entities[id])
    e.pitch,e.yaw,e.roll=x,y,z
end
function setScale(id,x,y,z)
    local n=assert(entities[id])
    assert(x>0 and y>0 and z>0)
    n.scaleX,n.scaleY,n.scaleZ=x,y,z
end
g_i3DManager={}
function g_i3DManager:loadI3DFile(path,a,b)
    assert(a==false and b==false)
    if broken and path=="unit/kestrel.i3d" then return 0 end
    local scene=assert(scenes[path:sub(6)],path)
    return build(root,path,scene)
end

g_terrainNode=42
function getTerrainHeightAtWorldPos(id,x,y,z)
    assert(id==42 and y==0 and math.abs(x)<limit and math.abs(z)<limit)
    return 34 + slope*(7*math.sin(x/32)+5*math.cos(z/29))
end
Season={SPRING=1,SUMMER=2,AUTUMN=3,WINTER=4}
SeasonPeriod={EARLY_SPRING=1,MID_SPRING=2,LATE_SPRING=3,EARLY_SUMMER=4,MID_SUMMER=5,LATE_SUMMER=6,
              EARLY_AUTUMN=7,MID_AUTUMN=8,LATE_AUTUMN=9,EARLY_WINTER=10,MID_WINTER=11,LATE_WINTER=12}
FieldDensityMap={GROUND_TYPE=1,WATER_LEVEL=9}
FieldGroundType={NONE=1,STUBBLE_TILLAGE=2,CULTIVATED=3,SEEDBED=4,PLOWED=5,
    HARVEST_READY=13,HARVEST_READY_OTHER=14,GRASS=15,GRASS_CUT=16}
function FieldGroundType.getTypeByValue(value) return value+1 end
local fields={}
function fields:getValueAtWorldPos(layer,x,y,z)
    assert(math.abs(x)<limit and math.abs(z)<limit and y==0)
    if layer==9 then return surface=="water" and 1 or 0 end
    assert(layer==1)
    samples=samples+1
    if surface=="yard" or surface=="road" or (surface=="patch" and (x<12 or x>76 or math.abs(z)>42)) then return 0 end
    if surface=="mixed" then return x%8<2 and 12 or 15 end
    if surface=="crop" then return 12 end
    return surface=="mown" and 15 or 4
end
FSDensityMapUtil={}
function FSDensityMapUtil.getFruitTypeIndexAtWorldPos(x,z)
    if surface=="mixed" then return 7,x%8<2 and 4 or 11 end
    if surface=="crop" then return 7,4 end
    if surface=="mown" then return 7,11 end
end
g_fruitTypeManager={}
function g_fruitTypeManager:getFruitTypeByIndex(i)
    assert(i==7)
    return {getIsCut=function(self,state) return state==11 end}
end
CollisionFlag={TERRAIN=256,ROAD=8192,WATER=2147483648,STATIC_OBJECT=2,TREE=2048,BUILDING=4096,VEHICLE=65536,DYNAMIC_OBJECT=262144,
    TRAFFIC_VEHICLE=524288,PLAYER=1048576,ANIMAL=2097152}
function getHasTrigger(node) return node==16 end
function getWorldTranslation(id)
    local b=boxes[id]
    if b then return b[1],b[2],b[3] end
    assert(id==59 and obstacle)
    return px,35,pz
end
bit32={band=function(a,b) return math.floor(a/b)%2==1 and b or 0 end}
function getCollisionFilterMask(id) return boxes[id].filter or 1 end
function CollisionFlag.getHasGroupFlagSet(id,group) return boxes[id].group==group end
RaycastUtil={}
function RaycastUtil.raycastClosest(x,y,z,dx,dy,dz,length,mask)
    local best,node=length,nil
    if dy==-1 and bit32.band(mask,256)>0 then
        local d=y-getTerrainHeightAtWorldPos(42,x,0,z)
        if d>=0 and d<=length then best,node=d,42 end
    end
    for id,box in pairs(boxes) do
        if bit32.band(mask,box.group)>0 then
            local lo,hi=0,best
            for i,d in ipairs({dx,dy,dz}) do
                local origin=({x,y,z})[i]
                local low,high=box[i]-box[i+3]-origin,box[i]+box[i+3]-origin
                if math.abs(d)<1e-7 then
                    if low>0 or high<0 then hi=-1 end
                else
                    lo=math.max(lo,math.min(low/d,high/d))
                    hi=math.min(hi,math.max(low/d,high/d))
                end
            end
            if hi>=lo then best,node=lo,id end
        end
    end
    if node then return node,x+dx*best,y+dy*best,z+dz*best,best end
end
function overlapBox(x,y,z,a,b,c,rx,ry,rz,name,target,mask,dyn,kin,stat,exact)
    assert(mask>0 and dyn and kin and stat and exact and rx>0 and ry>0 and rz>0)
    overlaps=overlaps+1
    assert(target[name](target,16,1)==nil,"trigger must not prevent later hits")
    assert(target[name](target,g_terrainNode,1)==nil,"terrain must not prevent later hits")
    if obstacle then target[name](target,59,1) end
    for id,box in pairs(boxes) do
        if bit32.band(mask,box.group)>0 and math.abs(x-box[1])<=rx+box[4]
          and math.abs(y-box[2])<=ry+box[5] and math.abs(z-box[3])<=rz+box[6] then
            target[name](target,id,1)
        end
    end
end

g_localPlayer={getPosition=function() return px,35,pz end}
local weather={getRainFallScale=function() return rain end,getSnowFallScale=function() return snow end,
    getIsHailing=function() return hail end,windUpdater={getCurrentValues=function() return wx,wz,wind,1 end}}
g_currentMission={getIsClient=function() return client end,fieldGroundSystem=fields,
    environment={isSunOn=true,dayTime=33000000,weather=weather}}
function weather:getCurrentTemperature() return temperature end
function weather:getIsRaining() return rain>.05 end
function setup(kind,seed)
    g_currentMission.beehiveSystem=nil
    boxes={}
    g_currentMission.placeableSystem={placeables={}}
    entities[root].children={}
    px,pz,limit,slope=0,0,1024,1
    client,broken,obstacle=true,false,false
    rain,snow,hail,wx,wz,wind=0,0,false,.8,.6,5
    g_currentMission.terrainSize=limit*2
    g_currentMission.environment.isSunOn=true
    g_currentMission.environment.currentSeason=Season.SUMMER
    g_currentMission.environment.currentPeriod=SeasonPeriod.MID_SUMMER
    temperature=19
    g_currentMission.environment.dayTime=seed or 40000000
    surface,samples,overlaps=kind,0,0
    listener:loadMap("fixture")
end
function finish()
    listener:deleteMap()
    for id,_ in pairs(entities) do assert(id==root,"lifecycle leak") end
end
