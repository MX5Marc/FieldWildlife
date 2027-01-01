"""Original procedural raptor meshes. X is span, Y up, Z towards the bill. Metres."""
from pathlib import Path
import math
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / 'mod' if (ROOT / 'mod').is_dir() else ROOT
BUILD = ROOT / 'build'
BUILD.mkdir(exist_ok=True)
GAME = Path(os.getenv('FS25_GAME', 'C:/Program Files (x86)/Farming Simulator 2025'))
CONVERTER = Path(os.getenv('I3D_CONVERTER', Path.home() / 'AppData/Roaming/Blender Foundation/Blender/5.3/scripts/addons/io_export_i3d_10_0_2/util/i3dConverter.exe'))
TEXTURE = Path(os.getenv('TEXTURE_TOOL', 'C:/Program Files/GIANTS Software/GIANTS_Editor_10.0.14/tools/textureTool.exe'))
COLORS = {
    'umber':'533831','slate':'676f7b','grey':'b0ada2','russet':'ae552d','cream':'edd6ad',
    'dark':'32292a','light':'e9e6d8','chestnut':'c46736','black':'171419','gold':'e6ad33',
    'horn':'373338','eye':'181212','shine':'eee2bc','crown':'b5b6b4','throat':'eee0c9',
    'kiteRemex':'453b38','kiteArm':'844326','kiteHand':'f4efdf','kiteTail':'b96032',
    'kiteBreast':'bb6839','kiteMantle':'8f462b','kiteScapular':'ad5c33',
    'falconArm':'c6753c','falconBreast':'f2d6a1','falconTail':'9095a4','falconRemex':'474043',
    'falconHand':'e8d6b2','falconUnder':'edcba2','kiteUnder':'b26a40','mask':'382b2a'
}

def compress(name, icon=False):
    subprocess.run([str(TEXTURE),'-sourceFiles',str(BUILD/(name+'.png')),'-targetFile',str(MOD/(name+'.dds')),
                    '-arch','dds','-format','bc1' if icon else 'bc7','-colorSpace','srgb','-numMipmaps','0' if icon else 'max',
                    '-quality','standard','-disableCacheServer','-ignoreTimestamp','-overwriteNonGenerated','-silent'],check=True)

def atlas():
    # A padded tile for each feather tract. UV runs from quill to tip, top to bottom.
    rng = np.random.default_rng(85)
    image = Image.new('RGB',(1024,512))
    for idx,(name,hexcode) in enumerate(COLORS.items()):
        feather = Image.new('RGB',(128,128),'#'+hexcode)
        d = ImageDraw.Draw(feather,'RGBA')
        if name.endswith(('Remex','Hand','Tail','Under','Arm','Scapular')):
            for x in range(128):
                d.line((x,0,x,127),(32,19,22,int(65*abs(x/64-1)**2)))
            if name.startswith('falcon') and name not in ('falconTail','falconArm'):
                for j in range(18,120,15):
                    d.polygon([(0,j-6),(65,j),(128,j-10),(128,j-5),(65,j+5),(0,j-1)],(44,32,30,135))
            if name=='falconTail':
                d.rectangle((0,90,128,112),'#27252a')
                d.rectangle((0,113,128,127),'#e7dfc7')
            if name=='kiteTail':
                for j in (46,72,96,114):
                    d.line((0,j-6,62,j,128,j-8),(63,34,24,75),2)
            if name=='kiteHand':
                d.polygon([(0,82),(52,96),(128,78),(128,128),(0,128)],'#342e2b')
            if name=='falconHand':
                d.polygon([(0,83),(52,97),(128,84),(128,128),(0,128)],'#372f32')
            if name=='falconArm':
                for j in range(14,128,24):
                    for x in range(10,128,20):
                        d.polygon([(x-3,j-7),(x+5,j),(x,j+3),(x-4,j)],'#412728')
            for y in range(6,140,2):
                for sign in (-1,1):
                    d.line((63,y,63+sign*66,y-30),(245,215,186,int(rng.uniform(2,36))))
            d.line((63,0,64,122),(28,21,18,116),3)
            d.line((64,0,64,122),(248,228,195,91),1)
            d.line((0,120,63,124,127,120),(255,224,184,130),3)
        elif name.endswith(('Breast','Mantle')) or name=='crown':
            for row in range(9):
                for x in range(-8+(row%2)*8,140,16):
                    y=row*16
                    d.arc((x-8,y-14,x+8,y+10),0,180,(246,209,162,85),2)
                    d.polygon([(x-1,y-8),(x+3,y+5),(x,y+8),(x-2,y+5)],(45,27,20,70 if name=='crown' else 178))
        raw = np.asarray(feather).astype(float)+rng.normal(0,3,(128,128,1))
        image.paste(Image.fromarray(raw.clip(0,255).astype('uint8')),((idx%8)*128,idx//8*128))
    image.save(BUILD/'plumage_diffuse.png')
    return image

def unit(a):
    return a/np.linalg.norm(a)

def nums(p):
    return ' '.join(f'{v:.7g}' for v in p)

class Mesh:
    def __init__(self, name, parent, pos=(0,0,0)):
        self.name,self.parent,self.pos = name,parent,np.array(pos,dtype=float)
        self.origin = self.pos if parent is None else parent.origin+self.pos
        self.v,self.t = [],[]

    def grid(self,rows,cols,point,side,tile,wrap=False):
        # side denotes a direction towards the outside. Winding is checked for both halves.
        p=np.array([[point(i/rows,j/cols) for j in range(cols+1)] for i in range(rows+1)])
        tangent=np.gradient(p,axis=0)
        cross=np.gradient(p,axis=1)
        if wrap:
            cross[:,0]=cross[:,-1]=(p[:,1]-p[:,-2])*.5
        n=np.cross(tangent,cross)
        sign=1 if n[rows//2,cols//2]@side>0 else -1
        n*=sign/np.linalg.norm(n,axis=2)[:,:,None]
        off=len(self.v)
        for i in range(rows+1):
            for j in range(cols+1):
                idx=list(COLORS).index(tile)
                uv=((idx%8+.043+.914*j/cols)/8,1-(idx//8+.043+.914*i/rows)/4)
                self.v.append((p[i,j]-self.origin,n[i,j],uv))
                if i<rows and j<cols:
                    a=off+i*(cols+1)+j
                    b=a+cols+1
                    for tri in [(a,b,a+1),(b,b+1,a+1)]:
                        self.t.append(tri if sign>0 else tri[::-1])

    def spindle(self, profile, top, bottom=None, segments=12):
        # Cross sections specified bill to tail as Z, Y, width and depth radii.
        def point(t,u):
            z,y,w,h=profile[round(t*(len(profile)-1))]
            a=(u-.5)*math.pi
            return w*math.sin(a),y+face*h*math.cos(a),z
        for face,mat in [(1,top),(-1,bottom or top)]:
            self.grid(len(profile)-1,segments//2,point,[0,face,0],mat)

    def tube(self,start,end,r1,r2,mat,segments=6):
        a,b=np.array(start),np.array(end)
        axis=unit(b-a)
        side=unit(np.cross(axis,[0,1,0] if abs(axis[1])<.93 else [0,0,1]))
        up=np.cross(side,axis)
        def point(t,u):
            angle=math.tau*u
            return a+(b-a)*t+(side*math.cos(angle)+up*math.sin(angle))*(r1+(r2-r1)*t)
        self.grid(1,segments,point,-side,mat,True)

    def ball(self,centre,radii,mat):
        def point(t,u):
            a,b=math.pi*(.002+.996*t),math.tau*u
            return np.array(centre)+np.array(radii)*[math.sin(a)*math.cos(b),math.cos(a),math.sin(a)*math.sin(b)]
        self.grid(6,10,point,[-1,0,0],mat,True)

    def plume(self,base,tip,width,top,below,arch=.006,sharp=False):
        a,b=np.array(base),np.array(tip)
        side=unit(np.cross(b-a,[0,1,0]))
        for face,mat in [(1,top),(-1,below)]:
            def point(t,u):
                v=u*2-1
                span=np.interp(t,[0,.3,.7,.88,1],[.55,1,1,.66 if sharp else .97,.065 if sharp else .45])
                p=a+(b-a)*t+side*(v*span*width*.5)
                p[1]+=arch*math.sin(t*math.pi)+.003*(1-v*v)+.0013*face
                return p
            self.grid(5,2,point,[0,face,0],mat)

def bird(kite):
    # The original illustration geometry remains available for the mod icon.
    # Runtime raptors are generated by bird_detail.raptor instead.
    # Design space is the red kite. The falcon has a relatively larger head, deeper
    # chest, narrower hand, shorter arm and a round-ended tail.
    k='kite' if kite else 'falcon'
    parts=[]
    def part(*args):
        mesh=Mesh(*args)
        parts.append(mesh)
        return mesh
    body=part('body',None)
    bulk=1 if kite else 1.13
    body.spindle([(z,y,w*bulk,h*bulk) for z,y,w,h in [
        (.19,.023,.014,.015),(.15,.012,.051,.055),(.086,0,.075,.078),
        (.015,-.005,.081,.088),(-.085,-.008,.069,.074),(-.15,-.005,.046,.045),(-.214,.005,.009,.012)]],
        'kiteMantle' if kite else 'falconArm',k+'Breast',20)
    head=part('head',body,(0,.024,.132))
    head.spindle([(.246,.024,.008,.011),(.225,.031,.045,.04),(.191,.029,.058,.056),
                  (.158,.026,.055,.054),(.115,.022,.04,.038),(.103,.01,.01,.011)],
                  'crown' if kite else 'slate','throat',16)
    head.tube((0,.027,.222),(0,.022,.26),.024,.014,'gold',10)
    head.tube((0,.022,.257),(0,.013,.28),.015,.008,'horn',9)
    head.tube((0,.014,.278),(0,-.004,.274),.009,.001,'black',8)
    feet=part('feet',body,(0,-.043,-.061))
    for s in [-1,1]:
        if not kite:
            head.tube((s*.047,.028,.218),(s*.04,-.012,.192),.013,.006,'mask')
        head.ball((s*.05,.039,.214),(.008,.012,.012),'gold')
        head.ball((s*.055,.039,.215),(.006,.008,.008),'eye')
        head.ball((s*.060,.042,.218),(.0017,.0017,.0017),'shine')
        # Retracted legs point aft. Positive X rotation of the hinge is upwards.
        feet.tube((s*.033,-.054,-.063),(s*.034,-.069,-.122),.016,.009,'umber')
        feet.tube((s*.034,-.069,-.121),(s*.03,-.073,-.16),.0075,.0045,'gold')
        for j in [-1,0,1]:
            p=(s*.03+j*.011,-.074,-.18+abs(j)*.003)
            feet.tube((s*.03,-.073,-.157),p,.004,.0028,'gold',5)
            feet.tube(p,(p[0],-.066,p[2]-.006),.003,.0006,'black',5)
        elbow=.425 if kite else .39
        arm=part('armL' if s<0 else 'armR',body,(s*.042,.021,.042))
        hand=part('hand',arm,(s*(elbow-.042),.029,.03))
        # Closed, cambered leading edge and overlapping banks of secondaries.
        def profile(t,u):
            x=.038+(elbow-.02)*t
            fore=.125+.055*t-.035*math.sin(math.pi*t)
            rear=-.091+.07*t
            a=math.tau*u
            return s*x,.022+.028*t+(.04-.019*t)*math.cos(a),(fore+rear)/2+(fore-rear)*.5*math.sin(a)
        arm.grid(7,12,profile,[0,-1,0],'kiteMantle' if kite else 'falconArm',True)
        for i in range(13):
            t=i/12
            x=.071+(elbow-.079)*t
            z=-.174-.041*math.sin(math.pi*t)+.018*t
            y=.024+.023*t
            arm.plume((s*x,y,.104),(s*(x+.055*t-.019),y-.021-i*.00055,z),.052,k+'Remex',k+'Remex')
            arm.plume((s*x,y+.01,.115),(s*(x+.038*t),y-.003,-.073+.02*t),.054,
                      'kiteScapular' if kite else 'falconArm',k+'Under',.032)
            arm.plume((s*x,y-.006,.113),(s*(x+.048*t),y-.025,-.075+.014*t),.050,k+'Arm',k+'Under',-.014)
        if kite:
            tips=[(.485,-.155),(.552,-.164),(.623,-.169),(.694,-.168),(.776,-.164),
                  (.856,-.148),(.913,-.1),(.925,-.031),(.894,.04),(.838,.098),(.752,.145)]
        else:
            tips=[(.488,-.156),(.536,-.137),(.587,-.122),(.657,-.104),(.732,-.089),
                  (.815,-.062),(.879,-.047),(.925,-.032),(.838,.018),(.755,.064),(.66,.101)]
        for i,(x,z) in enumerate(tips):
            t=i/10
            y=.048+.008*math.sin(math.pi*t)
            hand.plume((s*(elbow-.049+.074*t),y,.026+.105*t),(s*x,.009+.074*t*t,z),
                       .092 if kite else .083,k+'Remex',k+'Hand',.008-.042*t,True)
        for i in range(8):
            t=i/7
            x=elbow-.005+.124*t
            for f in [-1,1]:
                hand.plume((s*(elbow-.045),.048+f*.008,.056+.086*t),
                           (s*(x+.155*t),.036+f*.007,-.067+.184*t),.081,k+'Arm',k+'Under' if not kite else 'light',f*.013,True)
    tail=part('tail',body,(0,.003,-.139))
    for i in range(12):
        f=(i-5.5)/5.5
        tip=-.344-.108*abs(f)**1.8 if kite else -.464+.06*f*f
        tail.plume((.039*f,.005,-.132),(.14*f,.011+.024*f*f,tip),.046,k+'Tail',k+'Tail',-.016+.006*abs(f))
    factor=1 if kite else .75/1.85
    for mesh in parts:
        mesh.pos*=factor
        mesh.origin*=factor
        mesh.v=[(p*factor,n,uv) for p,n,uv in mesh.v]
    return parts

def export(parts,name,texture='plumage_diffuse',membranes=()):
    def add(parent,tag,**attrs):
        return ET.SubElement(parent,tag,{k:str(v) for k,v in attrs.items()})
    doc=ET.Element('i3D',name=name,version='1.6')
    add(add(doc,'Files'),'File',fileId=1,filename=texture+'.png')
    mat=add(add(doc,'Materials'),'Material',name='plumage_mat',materialId=1,specularColor='0.09 0.2 0.1')
    add(mat,'Texture',fileId=1)
    if membranes:
        wing=add(doc.find('Materials'),'Material',name='membrane_mat',materialId=2,
                 alphaBlending='true',specularColor='0.22 0.32 0.16')
        add(wing,'Texture',fileId=1)
    shapes=add(doc,'Shapes')
    scene=add(doc,'Scene')
    nodes={None:add(scene,'TransformGroup',name=name,nodeId=1)}
    for index,m in enumerate(parts,1):
        translucent=m.name in membranes
        nodes[m]=add(nodes[m.parent],'Shape',name=m.name,shapeId=index,nodeId=index+1,
                     materialIds=2 if translucent else 1,translation=nums(m.pos),
                     castsShadows='false' if translucent else 'true',receiveShadows='true',clipDistance=320)
        sh=add(shapes,'IndexedTriangleSet',name=f'{m.name}{index}',shapeId=index)
        vertices=add(sh,'Vertices',count=len(m.v),normal='true',uv0='true',tangent='true')
        for p,n,uv in m.v:
            assert np.isfinite(n).all() and abs(np.linalg.norm(n)-1)<1e-5
            add(vertices,'v',p=nums(p),n=nums(n),t0=nums(uv))
        triangles=add(sh,'Triangles',count=len(m.t))
        for t in m.t:
            add(triangles,'t',vi=nums(t))
        def edges(column):
            values=np.array([v[column] for v in m.v])[m.t]
            return np.linalg.norm(values-np.roll(values,1,axis=1),axis=2)
        metrics={'uvDensity0':float(np.percentile(np.mean(edges(2)/edges(0),axis=1),10).clip(.01,1))}
        add(add(sh,'Subsets',count=1),'Subset',firstVertex=0,firstIndex=0,numVertices=len(m.v),
            numIndices=len(m.t)*3,materialSlotName='membrane_mat' if translucent else 'plumage_mat',**metrics)
    ET.indent(doc)
    raw=BUILD/(name+'.i3d')
    ET.ElementTree(doc).write(raw,encoding='utf-8',xml_declaration=True)
    # Convert alongside the DDS so the converter writes a relative texture path.
    sceneFile=MOD/raw.name
    sceneFile.write_bytes(raw.read_bytes())
    p=subprocess.run([str(CONVERTER),'-in',str(sceneFile),'-out',str(sceneFile),'-gamePath',GAME.as_posix()+'/'],
                     stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
    print(name,sum(len(m.t) for m in parts),'triangles',p.stdout)
    p.check_returncode()
    assert sceneFile.with_suffix('.i3d.shapes').is_file()

if __name__=='__main__':
    from bird_detail import raptor
    from bird_plumage import paint
    paint()
    for kite,name in [(True,'redKite'),(False,'kestrel')]:
        export(raptor(kite),name,'birdFeathers_diffuse')
