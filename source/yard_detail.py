"""Small articulated animals. Model in mm, convert to metres at export. +Y up, +Z forward."""
import math
import numpy as np
from models import Mesh, export, unit
from yard_coats import uv, paint

pi=math.pi
A=np.asarray

def surface(m,points,key,outside,mirror=True):
    p=A(points,dtype=float)
    r,c=p.shape[0]-1,p.shape[1]-1
    tangent=np.gradient(p,axis=0)
    around=np.gradient(p,axis=1)
    if mirror:
        around[:,0]=around[:,-1]=(p[:,1]-p[:,-2])*.5
    n=np.cross(tangent,around)
    side=n[r//2,c//2]@outside
    sign=1 if side>0 else -1
    n*=sign/np.linalg.norm(n,axis=2)[:,:,None]
    base=len(m.v)
    for i,row in enumerate(p):
        for j,point in enumerate(row):
            v=1-abs(2*j/c-1) if mirror else j/c
            texcoord=key(i/r,v) if callable(key) else uv(key,i/r,v)
            m.v.append((point-m.origin,n[i,j],texcoord))
            if i<r and j<c:
                a=base+i*(c+1)+j
                b=a+c+1
                for tri in ((a,b,a+1),(b,b+1,a+1)):
                    m.t.append(tri if sign>0 else tri[::-1])

def stations(keys,sub=3):
    # Cubic Hermite sections, bounded at local extrema.
    p=A(keys,dtype=float)
    d=np.diff(p,axis=0)
    t=np.gradient(p,axis=0)
    t[1:-1]=np.where(d[1:]*d[:-1]<=0,0,np.sign(d[1:])*np.minimum(
        abs(t[1:-1]),2*np.minimum(abs(d[1:]),abs(d[:-1]))))
    for i in range(len(p)-1):
        for u in np.arange(sub)/sub:
            yield p[i]+(p[i+1]-p[i])*u*u*(3-2*u)+u*(1-u)*((1-u)*t[i]-u*t[i+1])
    yield p[-1]

def loft(m,keys,key,rings=24,sub=3):
    a=np.linspace(0,2*pi,rings+1)
    p=[np.column_stack([dx+w*np.sin(a),cy+h*np.cos(a),np.full_like(a,z)])
       for z,cy,w,h,dx in stations([(*row,0) if len(row)==4 else row for row in keys],sub)]
    surface(m,p,key,[0,-1,0])

def ellipsoid(m,center,radii,key,r=6,c=10):
    p=[]
    a=np.linspace(0,2*pi,c+1)
    for t in np.linspace(-1.555,1.555,r+1):
        p.append(center+A(radii)*np.column_stack([np.sin(a)*np.cos(t),np.cos(a)*np.cos(t),np.full_like(a,np.sin(t))]))
    surface(m,p,key,[0,-1,0])

def cord(m,path,key,c=7,sub=2,flatten=1):
    # Parallel transport keeps the cross sections continuous along whiskers and toes.
    pts=A(list(stations(path,sub)))
    p=[]
    a=np.linspace(0,2*pi,c+1)[:,None]
    tangents=np.gradient(pts[:,:3],axis=0)
    up=A([0.,1.,0.]) if abs(unit(tangents[0])[1])<.89 else A([1.,0.,0.])
    for row,t in zip(pts,tangents):
        t=unit(t)
        side=unit(np.cross(up,t))
        up=np.cross(t,side)
        p.append(row[:3]+row[3]*(np.cos(a)*up*flatten+np.sin(a)*side))
    surface(m,p,key,p[len(p)//2][c//2]-pts[len(p)//2,:3])

def feather(m,start,end,w,across,key,curve=(0,0,0),thick=.52):
    # Cambered closed vanes with a rounded distal end.
    d=A(end)-start
    a=unit(A(across)-unit(d)*np.dot(unit(d),across))
    b=unit(np.cross(d,a))
    if b[1]<0:b=-b
    p=[]
    for t,width in ((0,.16),(.21,.83),(.59,1),(.88,.83),(.976,.49),(1,.055)):
        mid=A(start)+d*t+A(curve)*4*t*(1-t)
        row=[]
        for q in np.linspace(0,2*pi,9):
            x=-math.cos(q)
            row.append(mid+a*w*width*x+b*thick*width*(math.sin(q)-.55*x*x))
        p.append(row)
    surface(m,p,key,a)

def eye(m,s,x,y,z,r):
    # Thin orbital rim, dark iris, off-centre corneal catchlight.
    for dx,scale,k in ((0,1.10,'rim'),(.16,1,'iris'),(.32,.855,'pupil')):
        ellipsoid(m,(s*(x+r*dx),y,z),(r*.55,r*scale,r*scale*.99),k,7,12)
    ellipsoid(m,(s*(x+.802*r),y+.265*r,z+.225*r),(r*.073,)*3,'glint',4,6)

class Rig:
    def __init__(self):
        self.parts=[]
        self.body=self.part('body')
    def part(self,name,pos=(0,0,0)):
        m=Mesh(name,self.body if self.parts else None,pos)
        self.parts.append(m)
        return m
    def metres(self):
        for m in self.parts:
            m.pos=m.pos*.001
            m.origin=m.origin*.001
            m.v=[(p*.001,n,t) for p,n,t in m.v]
            assert np.isfinite(np.array([list(p)+list(n)+list(t) for p,n,t in m.v])).all()
        return self.parts

def mouse(wood=False):
    r=Rig()
    b=r.body
    loft(b,[(-41 if wood else -36,0,.35,.45),(-37 if wood else -34,-.6,7.5,8),(-28,.1,13.4,13.2),
            (-18,1,15.6,15.4),(-7,.8,15,14.7),(5,.8,13.3,13.4),
            (14,1.6,12.4,12.3),(21,2.9,10.1,9.8),(25,4,6.5,6.7),(27,3.9,.2,.3)],'fur',28)
    h=r.part('head',(0,3,16))
    loft(h,[(10,4,.2,.4),(14,3.1,9.3,10.5),(20,3.3,12.1,12.1),
            (27,3.6,12.3,11.8),(33,2.7,10.3,10.3),(38,1.3,8.4,7.5),
            (43,-.3,6.3,5.25),(48,-.7,4,3.6),(51,-.3,1.85,1.95),(52,-.1,.45,.52)],'face',28)
    ellipsoid(h,(0,-.28,51.1),(2.03,1.68,1.32),'nose',7,12)
    for s in (-1,1):
        start=len(h.v)
        eye(h,s,9.18 if wood else 9.16,5.45 if wood else 5.14,34.6,3.02 if wood else 2.28)
        if wood:
            # The large cornea follows the taper of the cheek towards the muzzle.
            for pos,n,_ in h.v[start:]:
                pos[0]-=s*(.425*(pos[2]+h.origin[2]-34.6)+.26*(pos[1]+h.origin[1]-5.45))
                n[:]=unit(n+[0,.26*s*n[0],.425*s*n[0]])
        # Cupped pinna, rolled lip and darker reverse. No paper-thin single-sided ears.
        a=np.linspace(0,2*pi,21)
        ring=[]
        for f,offset in ((.02,-2.2),(.42,-1.95),(.75,-.9),(.91,.35),(.977,1.02),(1,.96),
                         (1,.33),(.91,-.52),(.74,-1.6),(.45,-2.63),(.018,-2.96)):
            u=f*np.sin(a)*(1.25 if wood else 1)
            v=f*np.cos(a)*(1.24 if wood else 1)
            ring.append(np.column_stack([s*(11.3+6.1*u+1.58*v+.43*offset),
                                         13.45+7.95*v-1.0*u,21.75-3.95*u-2.17*v+offset]))
        surface(h,ring[:6],'ear',[s*.45,.2,1])
        surface(h,ring[5:],'fur',[-s*.45,-.2,-1])
        if wood:
            cord(h,[(s*9.4,9,23,.6),(s*12.1,11.4,20.57,.62),
                    (s*14.7,13.1,18.52,.39),(s*15.6,15,17.4,.12)],'pink',7)
        else:
            cord(h,[(s*8.2,8.4,24.2,.82),(s*11.1,11.6,21,.7),(s*13.2,14,20.2,.19)],'pink')
        for j in range(8 if wood else 6):
            cord(h,[(s*4.1,1-j*.65,45.6-j*.28,.106),(s*10,1-j*.52,48-j*1.72,.084),
                    (s*(18+j*.7),6.7-j*2.3,56-j*3.6,.04)],'whisker',4,2)
        cord(h,[(s*1.6,-3.4,49,.16),(s*4,-3.4,45,.19),(s*5.15,-3.2,43,.056)],'lip',5)
        for fore in (False,True):
            key=('front' if fore else 'leg')+('R' if s==1 else 'L')
            z=15 if fore else -18
            x=s*(8.4 if fore else 10.25)
            leg=r.part(key,(x,-5,z))
            # Upper limb remains inside the furry flank as the paws travel.
            loft(leg,[(z-6,-7,.15,.2,x),(z-4,-7,3.65,5.25,x),(z,-7,4.1,6.2,x),
                      (z+4,-6.5,3.4,5.4,x),(z+6,-6,.15,.3,x)],'fur',12,2)
            ankle=z-(2 if fore else 5)
            cord(leg,[(x,-8,z+1,2.36),(x*1.04,-13.5,ankle,1.65),
                      (x*1.07,-17.7,ankle,1.16),(x*1.12,-19.1,z+2,1.15)],'pink',9)
            ellipsoid(leg,(x*1.13,-19.25,z+2.2),(2.12,1.12,3.25 if fore else 4.35),'pink')
            for j in (-1.5,-.5,.5,1.5):
                tip=z+(8.5 if fore else (14 if wood else 11))-abs(j)*1.05
                tx=x*1.13+j*1.57
                cord(leg,[(x*1.13+j*.76,-19.35,z+3.4,.66),(tx,-19.87,tip-1.8,.515),
                          (tx+j*.12,-19.99,tip,.33)],'pink',6)
                cord(leg,[(tx+j*.12,-19.99,tip,.30),(tx+j*.14,-20.28,tip+.72,.074)],'nail',5,1)
    t=r.part('tail',(0,-4,-32))
    cord(t,[(0,-3.4,-30,2.14),(1.5,-8,-40,1.97),(6,-14.8,-53,1.63),
            (8,-18,-68,1.27),(6,-18.5,-84,1.05),(-1,-18.9,-101,.77),
            (-5.5,-19,-113,.47),(-5.7,-18.72,-118,.2)],'tail',12,5)
    return r.metres()

def sparrow(hen=False):
    r=Rig()
    b=r.body
    loft(b,[(-45,-5,.4,.35),(-40,-4.5,8,5.6),(-32,-4.2,13.5,10),
            (-22,-3.8,17.6,14.1),(-9,-1.6,20.2,18.2),(3,1,21.2,21.8),
            (13,4.3,20.6,24.6),(21,6.9,18.7,22.1),(28,10.2,14,16.7),
            (33,11.3,10,11.3),(36,12.6,6.1,7),(37,13.4,.3,.4)],
         'hen' if hen else 'cock',32,3)
    h=r.part('head',(0,16,21))
    loft(h,[(2,18,.4,.5),(6,18.5,8.5,9.5),(11,20,13.5,14.6),
            (19,21,16.5,18.7),(27,21.5,17.5,19),(35,21.5,17,17.3),
            (41,21.7,14.6,14.8),(46,22.3,11.3,10.9),(49.6,23,7.8,7),
            (51,23.7,2,2.5)],'brow' if hen else 'cap',32,3)
    # The two mandibles meet along the gape. Darker upper culmen.
    loft(h,[(43,24.6,6,4.3),(47,24.9,6.5,4.9),(52,24.1,5.2,3.96),
            (57,23,3.71,2.8),(61,21.7,2.16,1.72),(64,20.1,.40,.44)],
         'claw' if hen else 'beak',14,2)
    loft(h,[(43,19.2,5.9,3),(47,18.4,6.4,3.2),(54,18.8,4.24,2),
            (60,19,2.34,1.05),(63.5,19.6,.35,.33)],'gape' if hen else 'dark',12,2)
    t=r.part('tail',(0,0,-30))
    for j in range(10):
        f=(j-4.5)/4.5
        feather(t,(f*7,1,-25),(f*13,-9-abs(f)*1.9,-76.5-abs(f)*3.7),3.7,
                (1,0,0),'quill',(0,1.1,0))
    for s,key in ((-1,'L'),(1,'R')):
        eye(h,s,14.54,26.9,38.5,2.64)
        ellipsoid(h,(s*5.9,26.45,49.35),(.33,.52,1.1),'lip',4,8)
        cord(h,[(s*6.45,20.99,46,.38),(s*5.55,20.6,51,.25),(s*2,20.14,61,.09)],
             'gape' if hen else 'lip',5)
        # Closed wing with layered primaries, greater coverts and a pale wing bar.
        loft(b,[(-50,-6,.2,.3,s*9),(-38,-3.1,3,5.1,s*14),(-22,1,5.2,10.1,s*16.1),
                (-9,3,5.92,13.2,s*17.8),(1,5,5.3,12.2,s*18.2),
                (10,6.6,3.7,8.8,s*17.1),(15,9.1,.2,.3,s*15)],'wing',18,3)
        for j in range(9):
            f=j/8
            feather(b,(s*19.3,14-17*f,2-5*f),(s*(8+5*f),-5.6-6.2*f,-56+18*f*f),
                    3.15,(0,1,-.16),'quill',(s*(6.4+f),-1,0),.83)
        for j in range(8):
            f=j/7
            feather(b,(s*18,15-17*f,8),(s*(17.9+3.2*f),6.7-17*f,-37+9*f+1.45*math.sin(j*7.8)),
                    4.7,(0,1,-.16),'quill' if hen or j%3==2 else 'flank',(s*5.75,.9,0),1.07)
        for j in range(7):
            f=j/6
            feather(b,(s*16.65,15-15*f,12),(s*(23+2*f),9-17*f,-24+10*f*f+math.cos(j*7.9)),
                    3.94,(0,1,-.06),'bar' if j<5 else 'quill',(s*6.21,1.25,0),1.23)
        for j in range(6):
            f=j/5
            feather(b,(s*16,15-13*f,14),(s*(23.6+2.6*f),11-15*f,-11+5*f+math.sin(2*j)),
                    3.38,(0,1,-.1),'quill' if hen or j==3 else 'flank',(s*4.1,.85,0),1.06)
        for j in range(5):
            f=j/4
            feather(b,(s*(5+f*8),22-5*f,13),(s*(8+10*f),10-6*f,-24+6*f),
                    3.8,(1,-s*.65,0),'quill' if hen else 'flank',(s*2.65,1.65,0),.96)
        # Fully extended flight mesh stows inside the shoulder while grounded.
        wing=r.part('arm'+key,(s*13,8,5))
        span=.983 if hen else 1.
        for j in range(15):
            f=j/14
            feather(wing,(s*(13+33*f),10,-5+17*f),(s*(46+74*math.sin(f*1.78)*span),
                    4+7*f,-36+49*f*f),6.6,(.38*s,0,1),'quill',(0,2.3,0),.97)
        for j in range(11):
            f=j/10
            feather(wing,(s*13,12,13-19*f),(s*(85-46*f),14-f*6,14-35*f),5.71,
                    (0,0,1),'bar' if j>2 else 'quill',(0,2,0),.92)
        leg=r.part('leg'+key,(s*9,-12.3,1.5))
        ellipsoid(leg,(s*8.8,-15,-.8),(4.5,6.1,6.89),'down',6,10)
        cord(leg,[(s*9,-16,1,2.04),(s*9.9,-26,-6,1.25),(s*10,-29,-6.7,1.5),
                  (s*10.4,-42.9,1.2,.98),(s*10.7,-45.6,2.7,1.26)],'feet',9,2)
        for side in (-1,0,1,2):
            x=s*10.7
            dx=s*(5.4*side if side!=2 else 1.3)
            z=15-abs(side)*3.9 if side!=2 else -7
            cord(leg,[(x,-45.6,2.7,.94),(x+.5*dx,-46,.5*(2.7+z),.71),
                      (x+dx,-46,z,.62)],'feet',7)
            d=1 if side!=2 else -1
            cord(leg,[(x+dx,-46,z,.62),(x+dx*1.1,-46,z+d*1.63,.4),
                      (x+dx*1.23,-47.16,z+d*3.4,.089)],'claw',6)
    return r.metres()

def generate(repaint=True):
    if repaint: paint()
    for name,parts in [('houseMouse',mouse()),('houseSparrow',sparrow()),('houseSparrowHen',sparrow(True))]:
        export(parts,name,'yardCoats_diffuse')

if __name__=='__main__':
    generate()
