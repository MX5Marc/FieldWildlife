"""Author the field rigs in mm. Positive Z is the direction of travel."""
import math
import numpy as np
from models import Mesh, export, unit
from yard_detail import Rig, cord, loft, ellipsoid, surface, stations
from field_coats import tile as T, paint

def part(r,parent,name,at):
    m=Mesh(name,parent,np.asarray(at)-parent.origin)
    r.parts.append(m)
    return m

def ear(m,s):
    # A channel, raised pale margins, reverse and dark apex.
    contour=[(0,0,0,10,8),(10,1,-3,13,9),(28,3,-10,16,8),(65,8,-22,21,6),
             (93,12,-29,21.8,5),(119,15,-35,18.4,4),(140,16,-38,10,3),
             (148,16,-38,4,1.7),(150,16,-38,.45,.44)]
    rings=[]
    for dy,dx,dz,w,thick in stations(contour,3):
        ring=[]
        for phi in np.linspace(0,2*math.pi,33):
            u=-math.cos(phi)
            a=math.sin(phi)
            v=thick*a+(.47*u*u-.18)*w
            ring.append(m.origin+[s*(dx+.79*w*u+.613*v),dy+.18*v,dz-.613*w*u+.79*v])
        rings.append(ring)
    rings=np.asarray(rings)
    surface(m,rings[:,:17],T('inner'),[s*.6,.2,.79],False)
    surface(m,rings[:,16:],T('outer'),[-s*.6,-.2,-.79],False)
    cord(m,[(*row,rad) for row,rad in zip(rings[::4,1],(1.4,1.55,1.68,1.15,.08))],T('fur'),6,2)

def guard_hairs(m,count,seed,flow):
    # Place tapered tufts on the actual loft to break up the silhouette.
    rng=np.random.default_rng(seed)
    source=m.v.copy()
    faces=len(m.t)
    for _ in range(count):
        tri=m.t[rng.integers(0,faces)]
        pts=np.array([source[i][0] for i in tri])
        n=unit(sum(source[i][1] for i in tri))
        pt=rng.dirichlet([1,1,1])@pts
        if n[1]<-.37: continue
        d=unit(np.array(flow)+n*.52+rng.normal(0,.12,3))
        q=unit(np.cross(d,n))*rng.uniform(.18,.65)
        tip=pt+d*rng.uniform(4,9)
        base=pt-.45*n
        k=len(m.v)
        tex=T(('fur','shade','limb','haunch')[rng.integers(4)])
        for p,u,v in [(base-q,.24,.4),(base+q,.24,.48),(tip,.42,.43)]:
            m.v.append((p,n,tex(u,v)))
        m.t.append((k,k+1,k+2))

def hare():
    r=Rig()
    b=r.body
    # Crouched adult with raised saddle and a tapered ribcage.
    loft(b,[(-228,120,.7,1),(-220,124,35,48),(-196,132,64,78),(-153,138,78,95),
            (-108,139,75,97),(-48,136,68,90),(12,134,63,83),(66,134,60,76),
            (108,148,57,74),(135,149,51,62),(154,155,41,49),(165,160,18,31),(170,163,1,1)],T('coat'),36)
    guard_hairs(b,1730,845,[0,-.24,-1])
    tail=r.part('tail',(0,116,-204))
    loft(tail,[(-291,100,.8,1),(-280,104,13,11),(-263,107,20,18),(-240,111,23,24),
               (-217,116,18,19),(-202,119,6,9)],T('scut'),20)
    neck=r.part('neck',(0,154,80))
    # Sections turn up through the nape. The lower overlap stays inside the shoulder.
    curve=[]
    for z,y,w,h in stations([(49,120,4,7),(66,139,39,41),(86,153,49,48),(111,181,53,56),
                            (136,211,48,53),(156,234,40,42),(180,246,13,14)],4):
        phi=np.linspace(0,2*math.pi,31)
        curve.append(np.column_stack([w*np.sin(phi),y+.64*h*np.cos(phi),z-.77*h*np.cos(phi)]))
    surface(neck,curve,T('coat'),[0,-1,1])
    guard_hairs(neck,630,580,[0,-.76,-.68])
    head=part(r,neck,'head',(0,232,161))
    loft(head,[(109,241,2,2),(120,244,32,34),(141,244,45,50),(162,245,50.5,56),
               (185,244,53,54),(204,240,51,53),(220,236,44,50),(237,231,36,44),
               (255,222,30.5,37),(275,213,29,31),(290,209,23,23),(298,209,15,13),
               (300,210,1,1)],T('mask'),36)
    guard_hairs(head,550,341,[0,-.24,-1])
    loft(head,[(214,199,11,9),(229,194,26,12),(254,190,26,11),(277,190,19,9),
               (287,192,11,6),(290,193,1,1)],T('pale'),18)
    # Soft triangular nose, split upper lip and swept whiskers.
    loft(head,[(290,216,12,8),(297,216,15,8),(303,215,11,6),(305,215,.4,.45)],T('nose'),16)
    cord(head,[(0,213,303,1.1),(0,207,301,.96),(0,197,295,.72)],T('lip'))
    rng=np.random.default_rng(945)
    for s,side in ((-1,'L'),(1,'R')):
        ear(part(r,head,'ear'+side,(s*21,273,156)),s)
        # Pale orbital ring framing the amber iris and a horizontal pupil.
        for x,rx,ry,rz,tex in ((46,7.3,12.9,15.1,'shade'),(47.1,7,11.65,14,'dark'),
                              (48.1,6.94,10.55,12.58,'iris')):
            start=len(head.v)
            ellipsoid(head,(s*x,252,207),(rx,ry,rz),T(tex),12,24)
            for k,(pos,n,uv) in enumerate(head.v[start:],start):
                dz=pos[2]+head.origin[2]-207
                pos[0]-=s*.25*dz
                if tex=='iris':
                    uv=T(tex)(.5+.5*dz/rz,.5-.5*(pos[1]+head.origin[1]-252)/ry)
                head.v[k]=(pos,unit(n+[0,0,.25*s*n[0]]),uv)
        ellipsoid(head,(s*53.95,254.9,210),(.73,.71,.95),T('light'),5,8)
        cord(head,[(s*50.8,250,192,1.1),(s*52.4,261.2,203,1.25),(s*51.8,261,211,1.15),
                   (s*47,252,222,.62)],T('dark'),7,3)
        cord(head,[(s*5,216,303,1.3),(s*11,219,300,1.5),(s*15,216,298,.4)],T('dark'))
        cord(head,[(s*1,197,295,.8),(s*12,195,292,.96),(s*20,194,284,.72),
                   (s*26,194,271,.4)],T('lip'))
        for j in range(12):
            z=rng.uniform(267,284)
            y=rng.uniform(201,215)
            back=rng.uniform(22,90)
            rise=rng.uniform(-27,18)
            reach=rng.uniform(77,115)
            cord(head,[(s*19,y,z,.46),(s*43,y+rise*.28,z-2,.35),
                       (s*reach*.75,y+rise*.7,z-.41*back,.215),(s*reach,y+rise,z-back,.045)],
                 T('whisker' if j%3 else 'pale'),4,2)
        for j in range(3):
            cord(head,[(s*41,270,205+j*3,.47),(s*58,284,195+j*5,.29),
                       (s*(72+j*4),293+j*6,165+j*10,.06)],T('whisker'),4,2)
        # Hip, knee, hock and the long hind foot form the thrust chain.
        hip=r.part('hip'+side,(s*51,136,-137))
        loft(hip,[(-220,110,1,1,s*48),(-211,112,21,44,s*48),(-180,113,33,72,s*51),
                  (-137,111,39,82,s*53),(-96,102,37,77,s*56),(-61,87,31,62,s*59),
                  (-37,72,22,43,s*59),(-25,70,9,21,s*59),(-23,70,1,1,s*59)],T('haunch'),26)
        guard_hairs(hip,790,117+int(s),[0,-.84,-.61])
        shin=part(r,hip,'shin',(s*59,70,-54))
        loft(shin,[(-179,24,3,4,s*63),(-171,23,15,16,s*63),(-148,28,17,18,s*63),
                   (-107,43,20,23,s*64),(-65,62,26,30,s*60),(-48,70,23,26,s*59),
                   (-36,70,4,5,s*59)],T('limb'),18)
        foot=part(r,shin,'foot',(s*63,22,-163))
        paw(foot,s,63,-163,146,18)
        arm=r.part('arm'+side,(s*41,144,91))
        cord(arm,[(s*30,178,97,6),(s*37,146,92,20),(s*43,113,74,22),
                  (s*43,90,60,16),(s*43,77,60,4)],T('limb'),16,3)
        fore=part(r,arm,'fore',(s*43,91,60))
        cord(fore,[(s*43,99,58,9),(s*43,88,62,16.5),(s*44,68,73,14),
                   (s*44,38,92,10.5),(s*45,19,103,10),(s*45,10,104,4)],T('limb'),14,3)
        front=part(r,fore,'foot',(s*45,17,103))
        paw(front,s,45,103,67,13)
    return r.metres()

def paw(m,s,x,z,length,width):
    loft(m,[(z-13,17,1,1,s*x),(z-7,17,width*.82,13,s*x),(z+5,16,width,15.7,s*x),
            (z+length*.55,12,width*.82,11.55,s*x),(z+length*.86,10,width,9.5,s*x),
            (z+length,8,1,1,s*x)],T('limb'),16)
    for j in range(4):
        u=x+width*(j-1.5)*.46
        tip=z+length-(abs(j-1.5)-.5)*4
        ellipsoid(m,(s*u,7.25,tip-6),(width*.356,6.85,12.2),T('limb'),6,9)
        cord(m,[(s*u,7,tip+3,1.95),(s*u,6,tip+6,1.5),(s*u,2.5,tip+10,.2)],T('claw'),5,2)

def quill(m,start,end,width,tex='flight',under='lining',camber=1,sweep=0,sharp=False):
    # Cambered primaries with rolled edges and a separate underwing.
    d=np.array(end)-start
    across=unit(np.cross(d,[0,1,0]))
    up=unit(np.cross(across,d))
    rows=[]
    for t,w in ((0,.22),(.23,.88),(.46,1),(.72,.88 if sharp else .99),
                (.9,.47 if sharp else .91),(.973,.23 if sharp else .57),(1,.043)):
        c=start+d*t+4*t*(1-t)*(up*camber+across*sweep)
        rows.append([c+across*width*w*math.cos(phi)+up*width*w*(.13*math.sin(phi)-.14*math.cos(phi)**2)
                     for phi in np.linspace(0,math.tau,9)])
    p=np.array(rows)
    surface(m,p[:,:5],T(tex),up,False)
    surface(m,p[:,4:],T(under),-up,False)

def swallow():
    r=Rig()
    b=r.body
    loft(b,[(-62,0,1,1),(-53,.5,6,4.4),(-39,.8,9.1,7),(-22,0,12.4,10.3),
            (-5,0,15,14.1),(9,-.3,15.7,15),(19,1,14.6,14),(26,2.3,12,12),
            (31,3.5,9.4,9.9),(34,4,3,3)],T('throat'),28)
    head=r.part('head',(0,4,24))
    loft(head,[(16,6,4,5),(22,5.7,11.4,11),(28,5.5,13.3,12),(34,5,13.1,11.8),
               (40,4.9,11.8,10.5),(44,4.5,9.4,8.3),(46,3.9,6.1,5.4),(47,4,2,2)],T('cap'),28)
    loft(head,[(39,3,9.8,2.22),(44,3,8.9,2.89),(49,2.4,5.8,2.3),
               (54,1.7,1.2,.94),(55,1,.28,.26)],T('beak'),14,2)
    tail=r.part('tail',(0,1,-40))
    for s,side in ((-1,'L'),(1,'R')):
        ellipsoid(head,(s*11.45,6.4,37.5),(2.45,3,3.13),T('beak'),8,14)
        ellipsoid(head,(s*11.97,6.4,37.5),(2.39,2.77,2.84),T('pupil'),8,14)
        ellipsoid(head,(s*14,7.46,38.25),(.36,.36,.38),T('light'),4,7)
        cord(head,[(s*9.3,2.2,41.6,.61),(s*8.6,2,44,.42),(s*5,1.76,49,.14)],T('gape'))
        # Five shorter rectrices on either side, then a long outer streamer.
        for j,(x,z) in enumerate([(2,-80),(7,-83),(12,-87),(17,-93),(22,-101),(31,-129)]):
            quill(tail,(s*(.9+j*.72),-.3+j*.48,-35),(s*x,-2+j*.44,z),3.8 if j<5 else 3.0,
                  'streamer' if j in (1,2,3,4) else 'flight','streamer' if j in (1,2,3,4) else 'lining',
                  camber=1.6,sweep=s*2.2,sharp=j==5)
        for j in range(5):
            quill(b,(s*j*2.8,10-1.1*j,-8),(s*(1+j*2),4-1*j,-62+2*j),4.65,
                  'mantle','mantle',camber=2.6)
        # Tucked toes against the abdomen.
        cord(b,[(s*6,-10,-9,1.12),(s*5,-13,-16,.73),(s*4.2,-11,-23,.72)],T('foot'),6)
        for j in range(3):
            cord(b,[(s*4,-11,-22,.49),(s*(4+j),-9.7,-27,.33),(s*(5+j),-8.8,-29,.11)],T('foot'),5)
        arm=r.part('arm'+side,(s*11,6,10))
        hand=part(r,arm,'hand',(s*80,12,30))
        # Continuous bowed leading edge. The outer wing tapers to a scythe point.
        for j in range(12):
            f=j/11
            quill(arm,(s*(11+71*f),6+6*f,15+20*f),(s*(14+84*f),2+7*f,-37+26*f+4*f*f),
                  6.0,camber=2.4,sweep=s*2.1)
        tips=[(91,-9),(104,-8),(116,-6),(128,-4),(139,0),(150,3),(161,6),(170,9),(163,14),(149,21)]
        for j,(x,z) in enumerate(tips):
            f=j/9
            quill(hand,(s*(61+22*f),11+1*f,10+25*f),(s*x,7+4*f,z),6.35 if j<8 else 4.85,
                  camber=2,sweep=-s*(1+1.25*f),sharp=j>=4)
        for sign in (-1,1):
            coat='mantle' if sign>0 else 'lining'
            for j in range(15):
                f=j/14
                quill(arm,(s*(7+73*f),7+6*f,16+21*f),(s*(17+77*f),6+6*f+sign*1.3,-16+20*f),
                      5.8,coat,coat,camber=sign*4)
            for j in range(12):
                f=j/11
                quill(arm,(s*(8+72*f),7+6*f,20+21*f),(s*(13+76*f),6+6*f+sign*3,1+21*f),
                      5.5,coat,coat,camber=sign*3.5)
            for j in range(12):
                f=j/11
                quill(hand,(s*(67+15*f),12,18+20*f),(s*(83+58*f),11+sign*1.5,1+23*f),
                      5,coat,coat,camber=sign*3.5,sharp=True)
        for j in range(16):
            f=j/15
            quill(arm,(s*(8+71*f),8+6*f,20+21*f),(s*(19+69*f),9+6*f,7+24*f),
                  4.7,'mantle','mantle',camber=2.6)
        cord(arm,[(s*6,6,13,4.9),(s*23,8,21,5),(s*50,10,30,4.5),(s*71,12,36,4),
                  (s*83,12,36,3)],T('mantle'),12,3)
        cord(hand,[(s*74,12,36,3.7),(s*87,12,37,3.2),(s*106,13,35,2),
                   (s*132,13,28,1.2),(s*151,12,20,.31)],T('mantle'),10,3)
    return r.metres()

def generate():
    for name,fn in [('brownHare',hare),('barnSwallow',swallow)]:
        export(fn(),name,'fieldCoats_diffuse')

if __name__=='__main__':
    paint()
    generate()
