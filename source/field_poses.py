"""Exercise the Lua joint transforms on authored vertices and optionally export pose records for Blender."""
import math,json,sys
from pathlib import Path
import numpy as np
from lupa.lua51 import LuaRuntime
from field_species import hare, swallow

root=Path(__file__).resolve().parents[1]
lua=LuaRuntime()
g=lua.globals()
lua.execute((root/'source/world.lua').read_text())
lua.execute((root/'scripts/FieldVisitors.lua').read_text())
animals={'brownHare':hare(),'barnSwallow':swallow()}
for name,parts in animals.items():
    parent_path={None:''}
    scene={None:lua.table()}
    for m in parts:
        m.path=parent_path[m.parent]+m.name
        parent_path[m]=m.path+'/'
        scene[m]=lua.table()
        scene[m.parent][m.name]=scene[m]
        m.points=np.array([p for p,n,uv in m.v])
    g.scenes[name+'.i3d']=lua.table_from({name:scene[None]})
lua.execute('entities[root].children={} f=assert(DMFieldVisitors.new({directory="unit/", seed=12345}))')
def rotation(n):
    x,y,z=n
    a,b,c=math.cos(x),math.cos(y),math.cos(z)
    i,j,k=math.sin(x),math.sin(y),math.sin(z)
    return np.array([[b,0,j],[0,1,0],[-j,0,b]])@np.array([[1,0,0],[0,a,-i],[0,i,a]])@np.array([[c,-k,0],[k,c,0],[0,0,1]])

def posed(name,t,x,y=0,save=None):
    if name=='brownHare':
        g.f.poseHare(g.f,t,x,y)
        rig=g.f.hare
    else:
        g.f.poseSwallow(g.f,t,x)
        rig=g.f.swallow
    transforms={None:(np.eye(3),np.zeros(3),g.entities[rig.root])}
    record={}
    heights={}
    for m in animals[name]:
        matrix,origin,parent=transforms[m.parent]
        n=g.entities[parent.children[m.name]]
        rot=[n.pitch or 0,n.yaw or 0,n.roll or 0]
        scale=[n.scaleX or 1,n.scaleY or 1,n.scaleZ or 1]
        record[m.path]=dict(rot=rot,scale=scale)
        origin=origin+matrix@m.pos
        matrix=matrix@rotation(rot)@np.diag(scale)
        transforms[m]=(matrix,origin,n)
        heights[m.path]=float((m.points@matrix[1]).min()+origin[1])
    if save:
        Path(sys.argv[1],save+'.json').write_text(json.dumps(record,indent=1))
    return heights
if len(sys.argv)>1:
    for v,t,feed,leap in [('alert',1.2,0,0),('quarter',1.55,0,0),('portrait',1.85,0,0),('feed',1.1,1,0),('bound',1.8,0,1)]:
        lo=posed('brownHare',t,feed,leap,v)
        print(v,'minimum heights mm',[(k,round(lo[k]*1000,2)) for k in sorted(lo,key=lo.get)[:4]])
    for v,t,b in [('glide',1.92,-.27),('bank',.72,.47),('sweep',1.96,-.18),('soar',2.11,.21),('turn',1.93,-.45)]:
        posed('barnSwallow',t,b,save=v)
for trial in ('feed','bound'):
    minimum={}
    for j in range(101):
        y=j/100
        air=y if trial=='bound' else 0
        values=posed('brownHare',j*.05,y-air,air)
        if not air:
            feet=[value for key,value in values.items() if key.endswith('/foot')]
            assert len(feet)==4 and max(map(abs,feet))<.0002
        for key,value in values.items():
            minimum[key]=min(minimum.get(key,1),value+.24*air)
    print(trial,'low values',[(k,round(minimum[k]*1000,2)) for k in sorted(minimum,key=minimum.get)[:6]])
    assert min(minimum.values())>=0, (trial,minimum)
g.f.delete(g.f)
lua.execute('for id in pairs(entities) do assert(id==root) end')
