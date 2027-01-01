"""Apply the packaged Lua poses to the authored margin geometry. Optional JSON for studio previews."""
import math,sys,json
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from lupa.lua51 import LuaRuntime
import numpy as np
from margin_models import wood_mouse,owl

root=Path(__file__).resolve().parents[1]
lua=LuaRuntime()
g=lua.globals()
def node(n):return lua.table_from({q.get('name'):node(q) for q in n})
lua.execute((root/'source/world.lua').read_text())
with ZipFile(root/'FS25/FS25_DM_FieldWildlife.zip') as archive:
    for scene in (s for s in archive.namelist() if s.endswith('.i3d')):
        g.scenes[scene]=node(ET.fromstring(archive.read(scene)).find('Scene'))
    for script in ET.fromstring(archive.read('modDesc.xml')).findall('extraSourceFiles/sourceFile'):
        lua.execute(archive.read(script.get('filename')))
lua.execute("""
setup('patch',87645)
px=8 slope=0
local e=g_currentMission.environment
e.dayTime=70200000 e.daylight={logicalNightStartMinutes=1200,logicalNightEndMinutes=360}
listener:update(20)
m=assert(listener.margins)
m.nextMouse=0 m.nextOwl=0
""")
def rot(angles):
    a,b,c=map(math.cos,angles)
    i,j,k=map(math.sin,angles)
    return np.array([[b,0,j],[0,1,0],[-j,0,b]])@np.array([[1,0,0],[0,a,-i],[0,i,a]])@np.array([[c,-k,0],[k,c,0],[0,0,1]])
def compile_mesh(parts):
    for p in parts:
        p.path=(p.parent.path+'/' if p.parent else '')+p.name
        p.coords=np.array([v for v,n,t in p.v])
    return parts
mouse,bird=compile_mesh(wood_mouse()),compile_mesh(owl())
def inspect(parts,rig):
    n=g.entities[rig.root]
    right_y=n.dz*n.ux-n.dx*n.uz
    rotation=np.eye(3)
    rotation[1]=[right_y,n.uy,n.dy]
    transforms={None:(rotation,np.zeros(3),n)}
    record={}
    low={}
    for p in parts:
        matrix,offset,parent=transforms[p.parent]
        n=g.entities[parent.children[p.name]]
        translation=[n.x,n.y,n.z] if n.x is not None else list(p.pos)
        angles=[n.pitch or 0,n.yaw or 0,n.roll or 0]
        scale=[n.scaleX or 1,n.scaleY or 1,n.scaleZ or 1]
        record[p.path]=dict(tr=translation,rot=angles,scale=scale)
        offset=offset+matrix@translation
        matrix=matrix@rot(angles)@np.diag(scale)
        transforms[p]=(matrix,offset,n)
        low[p.name]=float((p.coords@matrix[1]).min()+offset[1])
    return record,low
seen={}
def save(name,data):
    if name in seen:return
    seen[name]=True
    if len(sys.argv)>1:Path(sys.argv[1],name+'.json').write_text(json.dumps(data,indent=2))
count=frames=0
paw_low=owl_low=100
for i in range(60*42):
    g.listener.update(g.listener,1000/60)
    m=g.m
    a=m.mouse
    if g.entities[a.r.root].visible:
        count+=1
        data,low=inspect(mouse,a.r)
        assert min(low.values())>=-.021001,low
        gap=min(low[k]+.021 for k in ('frontL','frontR','legL','legR'))
        paw_low=min(paw_low,gap)
        assert gap<.0009,(gap,low)
        if a.mode=='idle':
            if abs(data['body/head']['rot'][1])<.13:save('side',data)
            if data['body/head']['rot'][0]>.08:save('sniff',data)
            save('listen',data)
        elif abs(data['body/frontL']['tr'][2]-.015)>.003:save('run',data)
    o=m.owl
    if g.entities[o.root].visible:
        frames+=1
        data,low=inspect(bird,o)
        # World vertical projection already includes the actual flight pitch.
        n=g.entities[o.root]
        assert n.y>34.9
        owl_low=min(owl_low,n.y-34+min(low.values()))
        roll=data['body']['rot'][2]
        wing=data['body/armR']['rot'][2]
        yaw=data['body/head']['rot'][1]
        if abs(roll)<.165 and abs(wing-.09)<.05:save('glide',data)
        if abs(roll)<.21 and wing>.43:save('hunt',data)
        if abs(roll)>.37:save('bank',data)
        if abs(yaw)<.03 and abs(roll)<.15:save('face',data)
        if abs(roll)<.13 and wing<-.19:save('pale',data)
assert count>120 and frames>1200,(count,frames)
assert owl_low>.6,owl_low
assert len(seen)==9,seen
print('PASS margin poses',count,'mouse frames',frames,'owl frames','paw min mm',round(paw_low*1000,4),'min owl vertex height m',round(owl_low,3),sorted(seen))
lua.execute('finish()')
