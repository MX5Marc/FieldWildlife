"""Use actual Lua poses and all authored vertices to verify planar contact."""
from pathlib import Path
from zipfile import ZipFile
import math,json,sys
from xml.etree import ElementTree as ET
from lupa.lua51 import LuaRuntime
import numpy as np
from mammals import fox,rabbit,hog
base=Path(__file__).resolve().parents[1]
lua=LuaRuntime()
g=lua.globals()
lua.execute((base/'source/world.lua').read_text())
def node(n):return lua.table_from({q.get('name'):node(q) for q in n})
models={'redFox':fox,'europeanRabbit':rabbit,'hedgehog':hog}
if (base/'MammalPose.lua').exists():
    lua.execute((base/'MammalPose.lua').read_text())
    for name in models:g.scenes[name+'.i3d']=node(ET.parse(base/(name+'.i3d')).find('Scene'))
else:
    with ZipFile(base/'FS25/FS25_DM_FieldWildlife.zip') as z:
        lua.execute(z.read('scripts/MammalPose.lua'))
        for name in models:g.scenes[name+'.i3d']=node(ET.fromstring(z.read(name+'.i3d')).find('Scene'))
lua.execute("limit=1024 entities[root].children={}")
def rot(angles):
    a,b,c=map(math.cos,angles)
    i,j,k=map(math.sin,angles)
    return np.array([[b,0,j],[0,1,0],[-j,0,b]])@np.array([[1,0,0],[0,a,-i],[0,i,a]])@np.array([[c,-k,0],[k,c,0],[0,0,1]])
def pose(parts,baseNode,lift):
    maps={None:(np.eye(3),np.array([0.,lift,0.]),g.entities[baseNode])}
    record={}
    low,high={},{}
    for m in parts:
        M,o,parent=maps[m.parent]
        n=g.entities[parent.children[m.name]]
        pos=[n.x,n.y,n.z] if n.x is not None else m.pos.tolist()
        angles=[n.pitch or 0,n.yaw or 0,n.roll or 0]
        record[m.path]={'tr':pos,'rot':angles}
        o=o+M@pos
        M=M@rot(angles)
        maps[m]=(M,o,n)
        y=m.pts@M[1]+o[1]
        low[m.path]=float(y.min())
        high[m.path]=float(y.max())
    return record,low,high
total=0
for name,fn in models.items():
    root=lua.execute('local holder=g_i3DManager:loadI3DFile("unit/'+name+'.i3d",false,false) return getChild(holder,"'+name+'")')
    rig=g.DMMammalPose.bind(root,name)
    assert rig and rig.lift==0
    parts=fn()
    for m in parts:
        m.pts=np.array([p for p,n,t in m.v])
        m.path=(m.parent.path+'/' if m.parent else '')+m.name
    lows=[]
    for state in ['stand','sniff','walk','trot','flee','listen','graze']+(['upright'] if name=='europeanRabbit' else ['pounce'] if name=='redFox' else []):
        bottom,top,highPaw=1.,0.,0.
        part=''
        for k in range(101):
            fraction=k/100
            lift=g.DMMammalPose.animate(rig,state,fraction*4,fraction*math.tau,1,fraction)
            data,ly,hy=pose(parts,root,lift)
            # A level support should be tangent to every planted paw. All
            # other vertices must remain above this plane even during grazing.
            assert min(ly.values())>=-1e-6,(name,state,k,min(ly.values()))
            paws=[y for path,y in ly.items() if path.endswith("/foot")]
            assert len(paws)==4
            if state in ("stand","sniff","graze","listen"):
                assert max(paws)<1e-6,(name,state,k,paws)
            if state=="upright":
                assert max(y for path,y in ly.items() if '/hip' in path and path.endswith('/foot'))<1e-6
            if state=="sniff" and k==44:
                chin=ly['body/neck/head']
                assert chin<(.045 if name=='redFox' else .019)
                print(name,"sniff chin",chin)
            total+=1
            if len(sys.argv)>1 and k=={'walk':24,'trot':22,'pounce':40,'flee':54}.get(state,44):
                Path(sys.argv[1],name+'-'+state+'.json').write_text(json.dumps(data))
            key=min(ly,key=ly.get)
            if ly[key]<bottom:
                bottom,part=ly[key],key
            top=max(top,max(hy.values()))
            highPaw=max(highPaw,min(y for path,y in ly.items() if path.endswith('/foot')))
        print(name,state,'min mm',round(1000*bottom,3),part,'height',round(top,4),'peak foot',round(highPaw,4))
        lows.append(bottom)
        if state=='upright':assert top>.36
        if state=='pounce':assert highPaw>.02
        if state=='flee' and name=='europeanRabbit':assert highPaw>.1
    print(name,'lowest',min(lows))
print("PASS",total,"mammal poses, planar floor and paw checks")
