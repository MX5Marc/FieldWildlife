"""Test packaged poses against the actual vertices of the authored meshes."""
from pathlib import Path
from zipfile import ZipFile
import math
import numpy as np
import xml.etree.ElementTree as ET
from lupa.lua51 import LuaRuntime
from yard_detail import mouse, sparrow
from bird_detail import songbird

root=Path(__file__).resolve().parents[1]
lua=LuaRuntime()
g=lua.globals()
lua.execute((root/'source/world.lua').read_text())
def node(n):
    return lua.table_from({c.get('name'):node(c) for c in n})
with ZipFile(root/'FS25/FS25_DM_FieldWildlife.zip') as z:
    for name in z.namelist():
        if name.endswith('.i3d'):
            g.scenes[name]=node(ET.fromstring(z.read(name)).find('Scene'))
        if name.endswith(('.i3d','.shapes','.lua')):
            assert (root/name).read_bytes()==z.read(name),name
    for f in ET.fromstring(z.read('modDesc.xml')).findall('extraSourceFiles/sourceFile'):
        lua.execute(z.read(f.get('filename')))

lua.execute("""
setup("yard",291837)
listener:update(33)
local yard=listener.yard
yard.home, yard.edge, yard.x, yard.z=true,1000,17,16
local sx,sz
function getTerrainHeightAtWorldPos(_,x,_,z) return 34+sx*x+sz*z end
local garage="data/placeables/mapUS/garage01/garage01.xml"
-- Emulate the original garage identifiers so restoring the old lift fails.
function g_currentMission:getNodeObject(id) return boxes[id] and boxes[id].owner end
function getName(id) return boxes[id].name end
function worldToLocal(id,x,y,z)
    return x,y-boxes[id].origin,z
end
function sample(slot,mode,t,ax,az,slab,angle,fixture)
    sx,sz=ax,az
    boxes={}
    if slab>0 then boxes[105]={0,34+slab/2,0,8,slab/2,8,group=CollisionFlag.STATIC_OBJECT} end
    if fixture then
        local b=boxes[105]
        b.group=CollisionFlag.BUILDING
        b.owner={configFileName=garage}
        b.name,b.origin="collision",34
        if fixture=="custom" then b.owner.configFileName="mods/test/"..garage end
        if fixture=="road" then b.group=CollisionFlag.ROAD end
        if fixture=="edge" or fixture=="tail" then
            local cut=fixture=="tail" and -.08 or -.02
            b[3],b[6]=4+cut,4
            boxes[106]={0,b[2],cut-4,8,b[5],4,group=b.group}
        end
    end
    -- Below the general obstacle box, sampled by the front support ray.
    if slab<0 then boxes[105]={0,34.003,.045,1,.003,.02,group=CollisionFlag.STATIC_OBJECT} end
    local a=yard.animals[slot]
    local function at(d)
        local x,z=math.sin(angle)*d,math.cos(angle)*d
        return {x=x,y=34+sx*x+sz*z+math.max(0,slab),z=z}
    end
    yard.t=t
    a.start,a.duration,a.phase,a.arc=0,1,0,0
    a.check,a.probe,a.untilTime,a.angle=nil,nil,2,angle
    a.p,a.from,a.dest=at(mode=="run" and t*2 or 0),at(0),at(2)
    a.mode,a.peck,a.flight=mode,true,false
    yard:tick(a,true,true)
    if a.p then assert(math.abs(a.p.y-at(mode=="run" and t*2 or 0).y)<1e-6,"path changed") end
    local result={}
    for key,id in pairs(a.r) do result[key]=entities[id] end
    return result
end

function routes()
    sx,sz=0,0
    for _,a in ipairs(yard.animals) do yard:hide(a) end
    local function near(actual,expected) assert(math.abs(actual-expected)<1e-6,actual.." vs "..expected) end
    local function reset(a)
        yard:hide(a)
        a.start,a.duration,a.check,a.probe,a.untilTime,a.retreat=0,2,nil,nil,20,false
        yard.t=0
    end
    for slot,a in ipairs(yard.animals) do
        reset(a)
        local rest=slot==1 and .021 or (slot==2 and .0495 or .0475)
        local function expect(x,y,z)
            local r=entities[a.r.root]
            assert(r.visible and a.p,"lost slot "..slot)
            near(r.x,x) near(r.y,y+rest) near(r.z,z)
        end
        -- A continuous flat road-to-building seam with two owners.
        boxes={
            [105]={0,34.05,-1,2,.05,1,group=CollisionFlag.ROAD},
            [106]={0,34.05,1,2,.05,1,group=CollisionFlag.BUILDING}
        }
        local mode=slot<=2 and "run" or "hop"
        assert(yard:path(a,yard:floor(0,-.2),yard:floor(0,.2),mode))
        local duration=a.duration
        for frame=0,20 do
            local t=frame/20
            yard.t=t*duration
            yard:tick(a,true,true)
            expect(0,34.1+(mode=="hop" and .192*t*(1-t) or 0),-.2+.4*t)
        end
        assert(a.mode=="idle")
        -- The resting animal must adopt a small change in support height.
        a.duration=2
        boxes[106][2]=34.058
        yard.t=yard.t+.17
        yard:tick(a,true,true)
        expect(0,34.108,.2)
        -- A real low step cuts through the footprint at the destination.
        boxes={[106]={0,34.003,.045,1,.003,.02,group=CollisionFlag.STATIC_OBJECT}}
        assert(not yard:path(a,yard:floor(0,-.3),yard:floor(0,0),mode),"step accepted")
        boxes={[106]={0,34.003,-.112,1,.003,.02,group=CollisionFlag.STATIC_OBJECT}}
        if a.mouse then
            assert(not yard:path(a,yard:floor(0,-.3),yard:floor(0,0),mode),"unsupported tail")
        end
        if mode=="run" then
            -- Real steps can lie between 26 cm route checks even when the
            -- start and finish are individually level under every foot.
            for _,step in ipairs({.006,.024,.032684}) do
                boxes={[109]={0,34+step/2,1.1,1,step/2,1,group=CollisionFlag.ROAD}}
                assert(not yard:path(a,yard:floor(0,0),yard:floor(0,.5),mode),"interior step accepted")
                assert(not yard:path(a,yard:floor(0,.5),yard:floor(0,0),mode),"interior drop accepted")
                boxes[109][3],boxes[109][6]=.125,.035
                assert(not yard:path(a,yard:floor(0,0),yard:floor(0,.5),mode),"raised strip accepted")
            end
            -- Inclines must still be traversable in both directions.
            boxes={}
            for _,grade in ipairs({-.17,.17}) do
                reset(a)
                sx,sz=.12,grade
                assert(yard:path(a,yard:floor(0,0),yard:floor(0,.5),mode),"smooth incline rejected")
                local d=a.duration
                for frame=0,15 do
                    yard.t=d*frame/15
                    yard:tick(a,true,true)
                    local r=entities[a.r.root]
                    local h=(r.y-34-sx*r.x-sz*r.z)/math.sqrt(1+sx*sx+sz*sz)
                    assert(r.visible and a.p,"lost on incline")
                    near(h,rest)
                end
            end
            sx,sz=0,0
        end
        if not a.mouse then
            reset(a)
            if mode=="hop" then
                -- Compare successive support heights, excluding the mid-hop arc.
                boxes={}
                sx,sz=-.2,.17
                local x,z=.35*math.sin(2.1),.35*math.cos(2.1)
                assert(yard:path(a,yard:floor(0,0),yard:floor(x,z),mode),"downhill hop rejected")
                duration=a.duration
                for frame=0,12 do
                    yard.t=duration*frame/12
                    yard:tick(a,true,true)
                    local r=entities[a.r.root]
                    assert(r.visible and a.p,"lost on downhill hop")
                    local h=(r.y-34-sx*r.x-sz*r.z)/math.sqrt(1+sx*sx+sz*sz)
                    assert(h>=rest-.000001,"sank into the slope")
                    if frame==12 then near(h,rest) end
                end
                sx,sz=0,0
                reset(a)
            end
            -- Flight remains clear of the ground. Landing adopts the live perch.
            boxes={[106]={0,35,0,1,1,1,group=CollisionFlag.BUILDING}}
            assert(yard:path(a,{x=0,y=39,z=-3},yard:support(0,0),"land"))
            duration=a.duration
            yard.t=duration*.5
            yard:tick(a,true,true)
            assert(a.flight and entities[a.r.root].y>37.5)
            boxes[106][2]=35.007
            yard.t=duration
            yard:tick(a,true,true)
            assert(a.mode=="idle" and a.p.perch)
            expect(0,36.007,0)
            a.duration=2
            boxes[106][2]=35.002
            yard.t=yard.t+.17
            yard:tick(a,true,true)
            expect(0,36.002,0)
        end
        yard:hide(a)
    end
end
""")

def rotation(n):
    x,y,z=n.pitch or 0,n.yaw or 0,n.roll or 0
    a,b,c=math.cos(x),math.cos(y),math.cos(z)
    i,j,k=math.sin(x),math.sin(y),math.sin(z)
    return np.array([[b,0,j],[0,1,0],[-j,0,b]])@np.array([[1,0,0],[0,a,-i],[0,i,a]])@np.array([[c,-k,0],[k,c,0],[0,0,1]])

def clearance(parts,slot,mode,gx=0,gz=0,slab=0,fixture=None):
    points={m.name:np.array([v for v,n,uv in m.v]) for m in parts}
    low={k:np.inf for k in points}
    support=[]
    normal=np.array([-gx,1.,-gz])
    normal/=np.linalg.norm(normal)
    for i in range(360):
        # Turn through all headings, with 40 samples per full mouse stride.
        e=g.sample(slot,mode,i/360,gx,gz,slab,i*math.tau/360,fixture)
        r=e.root
        assert r.visible,(slot,i,mode)
        front=np.array([r.dx,r.dy,r.dz])
        up=np.array([r.ux,r.uy,r.uz])
        basis=np.stack((np.cross(up,front),up,front),axis=1)
        root_pos=np.array([r.x,r.y-34-slab,r.z])
        pose={}
        feet=[]
        for m in parts:
            n=e[m.name]
            matrix,origin=pose[m.parent] if m.parent else (basis,root_pos)
            tr=np.array([n.x,n.y,n.z]) if n.x is not None else m.pos
            origin=origin+matrix@tr
            matrix=matrix@rotation(n)
            if n.scaleX is not None:
                matrix=matrix@np.diag([n.scaleX,n.scaleY,n.scaleZ])
            pose[m]=(matrix,origin)
            dist=(points[m.name]@(normal@matrix)).min()+normal@origin
            low[m.name]=min(low[m.name],dist*1000)
            if m.name.startswith(('leg','front')): feet.append(dist*1000)
        support.append(min(feet))
    print('slot',slot,mode,'slope',gx,gz,'pad',slab,'mm',
          {k:round(float(d),3) for k,d in low.items()},'worst stance gap',round(float(max(support)),3))
    assert min(low.values())>=0,'mesh below surface'
    assert max(support)<1,'feet lifted clear of stance'
    if slot==1:assert low['body']>5,'belly too low'

cases=0
for slot,parts in enumerate((mouse(),songbird(True),songbird(False),sparrow(),sparrow(True)),1):
    for gx,gz,pad,fixture in [(0,0,0,None),(0,0,.032684,'apron'),(0,0,.1,'road'),
                              (0,0,.032684,'custom'),(.12,-.085,0,None),(-.17,.2,0,None)]:
        for mode in (('idle','run') if slot<=2 else ('idle',)):
            clearance(parts,slot,mode,gx,gz,pad,fixture)
            cases+=360
assert not g.sample(1,'idle',.3,0,0,-1,0).root.visible,'straddled 6 mm step'
assert not g.sample(1,'idle',.3,.48,0,0,0).root.visible,'unsafe slope'
# Collision height alone controls placement, including the old garage level.
for fixture in ('edge','tail'):
    e=g.sample(1,'idle',.3,0,0,.032684,0,fixture)
    assert e.root.visible and abs(e.root.y-34-.032684-.021)<1e-6,fixture
g.routes()
lua.execute('finish()')
print('PASS',cases,'poses, all seven yard slots crossing seams, changing supports, steps and bird landings.')
