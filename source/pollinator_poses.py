"""Measure authored insect wings through the packaged Lua poses. Optionally write preview JSON."""
import sys,json,math
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from lupa.lua51 import LuaRuntime
import numpy as np
from pollinators import insect,worker

root=Path(__file__).resolve().parents[1]
lua=LuaRuntime()
g=lua.globals()
lua.execute((root/'source/world.lua').read_text())
def node(n):return lua.table_from({q.get('name'):node(q) for q in n})
with ZipFile(root/'FS25/FS25_DM_FieldWildlife.zip') as z:
    for name in (s for s in z.namelist() if s.endswith('.i3d')):
        g.scenes[name]=node(ET.fromstring(z.read(name)).find('Scene'))
    for script in ET.fromstring(z.read('modDesc.xml')).findall('extraSourceFiles/sourceFile'):
        lua.execute(z.read(script.get('filename')))
    lua.execute("""
setup('yard',7654123)
listener:update(20)
p=listener.pollinators
local hive={spec_beehive={wx=5,wz=1,isFxActive=true},spec_beecare={state=2,bees=16000},spec_beehiveextended={hiveCount="1"},
    getHiveState=function() return 2 end,getBeePopulation=function() return 16000 end}
g_currentMission.beehiveSystem={isFxActive=true,beehivesSortedRadius={hive},getBeehives=function() return {hive} end,
    getBeehiveInfluenceHiveCountAt=function() error("unused") end}
p.nextHive=0
listener:update(20)
assert(p.worker)
""")
    for key,name,parts,views in [
        ('brown','meadowBrown',insect(False),{'flutter':.81,'drift':.32}),
        ('bee','buffTailedBumblebee',insect(True),{'queen':.18,'flight':.5}),
        ('worker','honeybeeWorker',worker(),{'worker':.31,'pollen':.52,'comb':.13})]:
        rig=g.p[key]
        v=lua.table_from(dict(rig=rig,bee=key!='brown',phase=.28))
        scene=ET.fromstring(z.read(name+'.i3d'))
        joints={}
        for mesh in parts[1:]:
            hinge=scene.find(".//Shape[@name='"+mesh.name+"']")
            actual=np.fromstring(hinge.get('translation'),sep=' ')
            assert np.max(np.abs(actual-mesh.pos))<.000001
            coords=np.array([vtx for vtx,n,uv in mesh.v])
            assert np.min(np.linalg.norm(coords,axis=1))<.0012
            joints[mesh.name]=(actual,coords)
        frames=[]
        for i in range(120):
            v.age=i/60
            g.p.pose(g.p,v,-.04)
            record={}
            heights=[]
            for prop,part in zip(('body','left','right'),parts):
                n=g.entities[rig[prop]]
                record['body' if prop=='body' else 'body/'+part.name]={'rot':[n.pitch,n.yaw,n.roll]}
                if prop=='body':continue
                pivot,xyz=joints[part.name]
                heights.append(pivot[1]+xyz[:,0]*math.sin(n.roll)+xyz[:,1]*math.cos(n.roll))
            # Mirroring reverses each fringe triangle's first two vertices.
            assert np.max(np.abs(np.sort(heights[0])-np.sort(heights[1])))<1e-6
            frames.append((g.entities[rig.right].roll,record))
        angles=[q[0] for q in frames]
        assert min(angles)<-.1 and max(angles)>.5
        for view,target in views.items():
            angle,pose=min(frames,key=lambda q:abs(q[0]-target))
            if len(sys.argv)>1:Path(sys.argv[1],view+'.json').write_text(json.dumps(pose,indent=2))
        print('PASS',name,len(frames),'symmetric strokes, hinge positions, sweep rad',round(min(angles),3),round(max(angles),3))
lua.execute("finish()")
