"""Offline test of actual authored vertex positions under the local bird poses."""
import math,json,sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from lupa.lua51 import LuaRuntime
from farmland_birds import bird,forms
root=Path(__file__).resolve().parents[1]
L=LuaRuntime()
g=L.globals()
L.execute((root/'source'/'world.lua').read_text())
g.limit=4096
g.entities[1].children=L.table()
package=root/'FS25'/'FS25_DM_FieldWildlife.zip'
def file(key):
    if package.is_file():
        with ZipFile(package) as z:return z.read(key)
    return (root/Path(key).name).read_bytes()
L.execute(file("scripts/FarmlandBirdPose.lua"))
def nodes(n):return L.table_from({c.get('name'):nodes(c) for c in n})
def rotation(angles):
    a,b,c=map(math.cos,angles)
    i,j,k=map(math.sin,angles)
    return np.array([[b,0,j],[0,1,0],[-j,0,b]])@np.array([[1,0,0],[0,a,-i],[0,i,a]])@np.array([[c,-k,0],[k,c,0],[0,0,1]])
for name in forms:
    key=name+'.i3d'
    scene=ET.fromstring(file(key)).find("Scene")
    g.scenes[key]=nodes(scene)
    holder=g.g_i3DManager.loadI3DFile(g.g_i3DManager,"unit/"+key,False,False)
    node=g.getChild(holder,name)
    r=g.DMFarmlandBirdPose.bind(node,name)
    parts=bird(name)
    for m in parts:
        m.path=(m.parent.path+'/' if m.parent else '')+m.name
        m.coords=np.array([p for p,n,t in m.v])
        nodePath='./TransformGroup/'+"/".join("Shape[@name='"+part+"']" for part in m.path.split('/'))
        pivot=np.fromstring(scene.find(nodePath).get('translation','0 0 0'),sep=' ')
        assert np.max(abs(pivot-m.pos))<1e-6,(name,m.path,"pivot mismatch")
    neutral=np.vstack([m.coords+m.origin for m in parts])
    assert abs(neutral[:,1].min()+r.lift)<1e-6
    assert abs(np.ptp(neutral[:,0])-r.span)<.0015
    assert abs(np.ptp(neutral[:,1])-r.height)<.0015
    def inspect(state,t,phase,speed,u,key=None):
        offset=g.DMFarmlandBirdPose.animate(r,state,t,phase,speed,u) or 0
        data={}
        transforms={None:(np.eye(3),np.array([0,r.lift+offset,0]),node)}
        lows={}
        for m in parts:
            P,D,par=transforms[m.parent]
            sub=g.getChild(par,m.name)
            e=g.entities[sub]
            angles=[e.pitch or 0,e.yaw or 0,e.roll or 0]
            scale=[e.scaleX or 1,e.scaleY or 1,e.scaleZ or 1]
            tr=list(m.pos) if e.x is None else [e.x,e.y,e.z]
            M=P@rotation(angles)@np.diag(scale)
            d=D+P@tr
            transforms[m]=(M,d,sub)
            lows[m.path]=float(np.min(m.coords@M[1])+d[1])
            data[m.path]=dict(rot=angles,scale=scale,tr=tr)
        if key and len(sys.argv)>1:Path(sys.argv[1],name+'-'+key+'.json').write_text(json.dumps(data))
        return lows
    mins={}
    toes=0
    for state,speed in [('stand',0),('walk',.33),('run',1.6),('peck',0),('perch',0),('launch',3),('fly',7),('glide',9),('land',4)]:
        for i in range(61):
            u=i/60
            floors=inspect(state,2.89+u,.11+u*math.tau*2,speed,u)
            low=min(floors.values())
            if state in ('stand','walk','run','peck','perch'):
                toes=max(toes,abs(min(floors['body/leg'+side+'/foot'] for side in ('L','R'))))
                assert low>=-1e-6,(name,state,u,low)
            if state=='launch' and u<=.5 or state=='land' and u>=.5:
                assert low>=-1e-6,(name,state,u,low)
            mins[state]=min(low,mins.get(state,9))
    assert toes<1e-6
    print(name,"toes um",round(toes*1e6,3),"lowest mm",dict((k,round(v*1000,3)) for k,v in mins.items()),flush=True)
    for state,cap,phase in [('stand','stand',.0),('peck','peck',.07),('walk','walk',.242),('fly','air',.3),('glide','glide',1.1)]:
        low=inspect(state,2.88,phase,.35,.459,cap)
        if state=='peck':
            assert 0<=low['body/neck/head']<.003
            print('   Peck head low mm',round(low['body/neck/head']*1000,2))
    g.delete(holder)
print('PASS seven farmland bird rigs, feet, pivots, beak and ground-contact transitions')
