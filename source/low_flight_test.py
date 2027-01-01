"""Evaluate the authored raptor mesh vertices in sampled low passes, using the packaged controller."""
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import numpy as np
from lupa.lua51 import LuaRuntime
from bird_detail import raptor

root=Path(__file__).resolve().parents[1]
lua=LuaRuntime()
g=lua.globals()
lua.execute((root/'source/world.lua').read_text())
def node(n):
    return lua.table_from({child.get('name'):node(child) for child in n})
with ZipFile(root/'FS25/FS25_DM_FieldWildlife.zip') as z:
    for file in z.namelist():
        if file.endswith('.i3d'):
            g.scenes[file]=node(ET.fromstring(z.read(file)).find('Scene'))
    for f in ET.fromstring(z.read('modDesc.xml')).findall('extraSourceFiles/sourceFile'):
        lua.execute(z.read(f.get('filename')))
parts={i:raptor(i==1) for i in (1,2)}
vertices={m:np.array([v for v,n,uv in m.v]) for group in parts.values() for m in group}
counts={1:0,2:0}
minima={1:{},2:{}}
def frame(index,rig):
    def entity(key):
        return g.entities[rig[key]]
    counts[index]+=1
    e=entity('root')
    origin=np.array([e.x,e.y,e.z])
    rot=np.array([[e.dz,0,e.dx],[0,1,0],[-e.dx,0,e.dz]])
    world={None:(rot,origin)}
    for m in parts[index]:
        name={'armL':'left','armR':'right'}.get(m.name,m.name)
        if name=='hand':name='ltip' if m.parent.name=='armL' else 'rtip'
        n=entity(name)
        c,d,f=np.cos([n.pitch,n.yaw,n.roll])
        s,t,u=np.sin([n.pitch,n.yaw,n.roll])
        M,x=world[m.parent]
        x=x+M@m.pos
        M=M@np.array([[d,0,t],[0,1,0],[-t,0,d]])@np.array([[1,0,0],[0,c,-s],[0,s,c]])@np.array([[f,-u,0],[u,f,0],[0,0,1]])
        if n.scaleX is not None:M=M@np.diag([n.scaleX,n.scaleY,n.scaleZ])
        world[m]=(M,x)
        p=vertices[m]@M.T+x
        # Use the synthetic relief in world.lua with its default unit amplitude.
        height=34+7*np.sin(p[:,0]/32)+5*np.cos(p[:,2]/29)
        gap=float(np.min(p[:,1]-height))
        minima[index][name]=min(minima[index].get(name,999),gap)
g.measure=frame
lua.execute("""
for _,fps in ipairs({15,30,60}) do
    setup("mown",37991218+fps*1024)
    for j=1,3800*fps do
        listener:update(1000/fps)
        for i,b in ipairs(listener.birds) do
            local n=entities[b.rig.root]
            if n.visible and n.y-getTerrainHeightAtWorldPos(42,n.x,0,n.z)<1.4 then
                measure(i,b.rig)
            end
        end
    end
    finish()
end
""")
for i,name in enumerate(('redKite','kestrel'),1):
    assert counts[i]>0
    print(name,counts[i],'low frames. Minimum clearance in m', {k:round(v,4) for k,v in minima[i].items()})
    assert min(minima[i].values())>0
print('PASS sampled flight geometry in simulated relief. Local rotations composed Y X Z.')
