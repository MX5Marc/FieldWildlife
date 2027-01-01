"""Robin, pied wagtail, red kite and male kestrel. Design units mm, Y up, Z forward."""
import math
import numpy as np
from models import Mesh, export, unit
from yard_detail import Rig, cord, loft, ellipsoid, feather, surface
from bird_plumage import tile as T, paint

def eye(m,s,x,y,z,r,kind):
    kite=kind=='kite'
    palette=('cere' if kind in ('kite','falcon') else 'ring','iris' if kite else 'ring','eye')
    for offset,scale,key in zip((0,.15,.32),(1.16,1,.54 if kite else .91),palette):
        ellipsoid(m,(s*(x+offset*r),y,z),(r*.54,r*scale,r*scale),T(key),8,14)
    ellipsoid(m,(s*(x+.80*r),y+.29*r,z+.19*r),(r*.095,)*3,T('light'),5,8)

def songbird(wag):
    r=Rig()
    b=r.body
    if wag:
        # Low, long-backed silhouette, narrow shoulders and white flanks.
        loft(b,[(-49,-4,.3,.4),(-43,-4,6,4.5),(-31,-3,12,9.5),(-18,-2,15.2,13.2),
                (-6,0,16.9,15.1),(8,1.4,16.6,16.7),(19,4,15,16),(29,7.4,12.7,12.7),
                (36,10,8.7,9),(40,10,.4,.4)],T('wagtail'),28)
        h=r.part('head',(0,13.5,24))
        loft(h,[(11,13,.2,.3),(16,13.4,8.3,8.4),(22,15.2,12.45,13.2),
                (29,16.3,13.9,14.2),(36,16.8,13.2,13.6),(43,17.7,10.5,10.4),
                (49,18.4,6.9,6.4),(52,18.7,.4,.4)],T('wagtailHead'),28)
        tip=69
        bill=18.7
    else:
        # Rounded fluffed chest, upright head and short tail.
        loft(b,[(-40,-8,.2,.2),(-33,-7,9,7.8),(-25,-5,15.4,13.3),
                (-14,-2.3,19.6,18.35),(-2,.8,22.25,22.4),(9,4,22.6,24.9),
                (18,6.3,21,24.8),(26,10,18.5,21.8),(33,11,14,17.5),
                (38,12,9.4,11.2),(41,14,.24,.36)],T('robin'),32)
        h=r.part('head',(0,19,16))
        loft(h,[(-4,19,.3,.3),(0,20,10,10.2),(6,22.4,14,15.5),
                (14,24.2,17.6,19.3),(22,25.3,18.84,19.65),(30,25.2,17.8,18.8),
                (37,25.8,14.9,15.9),(43,26.1,11.6,12),(48,26.7,7.1,7.6),
                (51,26.8,.3,.4)],T('robinHead'),32)
        tip=64
        bill=26.8
    loft(h,[(44,bill+1,4.45,3.45),(49,bill+1.2,4,2.9),(tip-7,bill+.56,2.14,1.58),
            (tip-2,bill-.35,.95,.85),(tip,bill-1.15,.125,.16)],T('shadow'),14)
    loft(h,[(44,bill-1.6,4.6,2.32),(50,bill-1.72,3.47,1.45),(tip-7,bill-1.56,1.66,.77),
            (tip-.6,bill-1.2,.23,.25)],T('beak'),12)
    tail=r.part('tail',(0,-2,-31))
    for j in range(10):
        f=(j-4.5)/4.5
        z=-111+4*f*f if wag else -75+4.6*f*f
        color=('white' if abs(f)>.65 else 'black') if wag else ('umber' if j%3 else 'buff')
        feather(tail,(f*5,-.8,-26),(f*(10 if wag else 13),-5-2.6*abs(f),z),
                3.9,(1,0,0),T(color),(0,.7,0),.76)
    for s,side in ((-1,'L'),(1,'R')):
        if wag:eye(h,s,12,19.8,38.1,2.32,'wag')
        else:eye(h,s,16.4,29.9,33.6,3.02,'robin')
        # Closed wing. Chevron arrangement of the greater coverts.
        w=.82 if wag else 1
        high=.70 if wag else 1
        long=1.18 if wag else 1
        def wingpoint(x,y,z):return (s*x*w,y*high,z*long)
        mantle=[(-51,-6,.3,.42,8),(-36,-4,3.2,6.2,14.1),(-23,1,5,10.7,16.7),
                (-11,4,5.9,13.1,18.2),(0,6.1,5.5,12.35,18.8),(10,7.7,4,9,17.3),(16,11,.18,.28,14.3)]
        loft(b,[(z*long,y*high,width*w,height*high,s*x*w) for z,y,width,height,x in mantle],
             T('black' if wag else 'umber'),18)
        def folded(a,c,size,key,bow):
            feather(b,wingpoint(*a),wingpoint(*c),size*high,(0,1,-.24),T(key),wingpoint(*bow),.83)
        for j in range(10):
            f=j/9
            folded((18,14-20*f,4-5*f),(8+8*f,-4-8*f,-55+21*f*f),3.61,
                   'slate' if wag else 'umber',(6.2,1.5,0))
        for j in range(8):
            f=j/7
            folded((18,14.3-18*f,10),(17.2+4.8*f,8-19*f,-35+10*f+math.cos(j*4)),4.47,
                   'bar' if wag else ('buff' if j%3==1 else 'umber'),(5.7,1.35,0))
        for j in range(8):
            f=j/7
            folded((16,15-15*f,13),(21.4+3*math.sin(f*2.9),11-19*f,-22+14*f*f+1.4*math.sin(7*j)),4.25,
                   ('bar' if j<6 else 'black') if wag else ('buff' if j%2 else 'umber'),(6.2,2.2,0))
        for j in range(6):
            f=j/5
            folded((15.4,16-16*f,14),(22+4.3*math.sin(f*2.55),11-14*f,-14+13*f*f),3.62,
                   'black' if wag else 'buff',(4.4,1.28,0))
        for j in range(6):
            f=j/5
            feather(b,wingpoint(4+f*11,24-6*f,14),wingpoint(8+f*13,10-7*f,-26+7*f),
                    3.77*w,(1,-s*.77,0),T('black' if wag else 'umber'),(s*2,1.9,0),.87)
        wing=r.part('arm'+side,(s*11,7,4))
        span=140 if wag else 105
        for j in range(16):
            f=j/15
            feather(wing,(s*(12+31*f),9,-4+15*f),(s*(42+(span-42)*math.sin(f*1.82)),
                    5+8*f,-35+52*f*f),7.1,(.38*s,0,1),T('slate' if wag else 'umber'),(0,1.6,0),.84)
        for j in range(11):
            f=j/10
            feather(wing,(s*11,11,13-19*f),(s*(span*.72-42*f),13-f*6,14-35*f),5.7,
                    (0,0,1),T('bar' if wag else 'buff'),(0,2,0),.82)
        y=-48.97 if wag else -47.0
        leg=r.part('leg'+side,(s*9,-12.915 if wag else -12.3,1.575 if wag else 1.5))
        ellipsoid(leg,(s*8.6,-13 if wag else -16,-.8),(3.8,6,6),T('white' if wag else 'boot'))
        skin=T('shadow' if wag else 'foot')
        x=s*10
        cord(leg,[(s*9,-14,1,1.87),(s*9.3,-26,-6,1.07),(s*9.6,-28,-6.6,1.36),
                  (x,y+4.4,1,.83),(x,y+1.32,2,1.02)],skin,8,2)
        for toe in (-1,0,1,2):
            dx=s*(toe*5.5 if toe!=2 else 1.6)
            z=14-abs(toe)*3.2 if toe!=2 else -7
            cord(leg,[(x,y+1.32,2,.93),(x+.52*dx,y+.85,(z+2)/2,.64),(x+dx,y+.77,z,.48)],skin,6)
            d=1 if toe!=2 else -1
            cord(leg,[(x+dx,y+.77,z,.48),(x+dx*1.1,y+.88,z+1.7*d,.37),
                      (x+dx*1.25,y,z+3.47*d,.073)],T('claw'),6)
    return r.metres()

def vane(m,start,end,width,top,under=None,sweep=0,tip=False,arch=0):
    """Closed cambered flight feather with two distinct painted faces."""
    d=np.array(end)-start
    across=unit(np.cross(d,[0,1,0]))
    up=unit(np.cross(across,d))
    rows=[]
    for t,w in [(0,.29),(.18,.74),(.45,1),(.676,.95),(.8,.66 if tip else .956),
                (.921,.51 if tip else .894),(.978,.274 if tip else .617),(1,.065)]:
        mid=start+d*t+4*t*(1-t)*(across*sweep+up*arch)
        row=[]
        for theta in np.linspace(0,2*math.pi,9):
            u=-math.cos(theta)
            row.append(mid+across*(width*w*u)+up*width*w*(.105*math.sin(theta)-.14*u*u))
        rows.append(row)
    p=np.array(rows)
    # Preserve spacing along the shaft despite extra stations at the tip.
    def vane_map(name):
        tex=T(name)
        def mapped(u,v):
            return tex((0,.18,.45,.676,.8,.921,.978,1)[round(u*7)],v)
        return mapped
    surface(m,p[:,:5],vane_map(top),up,False)
    surface(m,p[:,4:],vane_map(under or top),-up,False)

def raptor(kite):
    # A common planform unit lets the two species use the same hierarchy.
    # Distinct lengths, head profiles, wrists, tail spreads and primaries.
    r=Rig()
    b=r.body
    if kite:
        body=[(-184,1,1,2),(-148,-1,33,31),(-102,-3,48,49),(-31,-5,60,67),
              (41,-1,62,68),(91,6,51,52),(126,15,40,37),(148,19,28,30),(161,18,2,2)]
        crown=[(84,18,2,3),(102,21,32,33),(130,23,40,43),(157,22,39,41),
               (178,23,31,31),(190,22,21,21),(198,20,2,2)]
        headPos=(0,19,117)
        length=221
        eyePos=(32,29,171,9.1)
    else:
        body=[(-234,0,2,3),(-180,-1,45,39),(-115,-8,65,60),(-39,-12,80,80),
              (41,-7,84,85),(105,5,74,70),(150,18,57,54),(191,21,40,37),(208,21,2,2)]
        crown=[(99,18,3,3),(131,22,52,54),(164,23,63,66),(193,23,66,65),
               (221,23,57,57),(243,18,43,41),(253,16,16,23),(260,15,2,3)]
        headPos=(0,19,153)
        length=294
        eyePos=(54,30,222,14.5)
    loft(b,body,T('kite' if kite else 'hawk'),32,4)
    h=r.part('head',headPos)
    loft(h,crown,T('silver' if kite else 'falcon'),32,4)
    # Raised cere and a curved, dark horn tip hooked over the lower mandible.
    z=length
    q=1 if kite else 1.41
    loft(h,[(z+q*dz,19+q*dy,q*rw,q*rh) for dz,dy,rw,rh in
            [(-46,1,15,13),(-35,3,16,14),(-23,2,12,11),(-17,-1,9,9),(-12,-4,.6,.6)]],T('gold'),16)
    loft(h,[(z+q*dz,19+q*dy,q*rw,q*rh) for dz,dy,rw,rh in
            [(-40,-8,12,7),(-27,-8,11,6),(-14,-8,7.1,5),(-5,-5,.6,.5)]],T('beak'),14)
    cord(h,[(0,19+q*2,z-24*q,10.7*q),(0,19+q*1.5,z-13*q,9.7*q),
            (0,19-q*5,z-6*q,6.7*q),(0,19-q*14,z-5*q,3.6*q),
            (0,19-q*21,z-10*q,.45*q)],T('shadow'),14,3,.9)
    feet=r.part('feet',(0,-41,-48))
    tail=r.part('tail',(0,1,-124 if kite else -149))
    for i in range(12):
        f=(i-5.5)/5.5
        # Longer outer rectrices on the kite, rounded fan on the falcon.
        tipZ=-301-111*abs(f)**1.59 if kite else -539+62*f*f
        vane(tail,(39*f,2,-116 if kite else -135),((131 if kite else 154)*f,
             6+16*f*f,tipZ),20 if kite else 25,'rustTail' if kite else 'hawkTail',arch=-8)
    wrist=435 if kite else 398
    for s,key in ((-1,'L'),(1,'R')):
        eye(h,s,*eyePos,'kite' if kite else 'falcon')
        ex,ey,ez,er=eyePos
        ellipsoid(h,(s*12.2*q,19+6*q,z-29*q),(q*.95,q*2.6,q*3.9),T('gape'),6,9)
        cord(h,[(s*(ex-5),ey+er*.85,ez-1.75*er,er*.28),
                (s*(ex+.5),ey+er*.94,ez-.15*er,er*.30),
                (s*(ex-6),ey+er*.81,ez+er*.81,er*.16)],T('cheek' if kite else 'grey'))
        # Legs tuck back in flight and rotate forward as the feet open.
        x=26*s
        cord(feet,[(x,-35,-52,22),(x,-54,-84,19),(x*1.07,-61,-103,11)],T('rust' if kite else 'buffSpot'),10,3)
        cord(feet,[(x,-62,-95,7.6),(x*1.07,-66,-123,6.9),(x,-65,-145,7.6)],T('gold'),10,2)
        for toe in (-1,0,1,2):
            dx=toe*10 if toe!=2 else -s*6
            zz=-169+abs(toe)*4 if toe!=2 else -126
            cord(feet,[(x,-65,-142,5.8),(x+.5*dx,-69,(zz-142)/2,4.4),
                       (x+dx,-69,zz,3.72)],T('gold'),7)
            dz=1 if toe==2 else -1
            cord(feet,[(x+dx,-69,zz,3.8),(x+dx,-66,zz+dz*7,2.76),
                       (x+dx,-60,zz+dz*9,1.45),(x+dx,-55,zz+dz*6,.31)],T('claw'),6)
        arm=r.part('arm'+key,(s*36,19,36))
        hand=Mesh('hand',arm,(s*(wrist-36),25,25))
        r.parts.append(hand)
        # The inner wing has a rounded leading edge with narrowing camber.
        theta=np.linspace(0,2*math.pi,21)
        rows=[]
        for t in np.linspace(0,1,18):
            fore=132+51*t-42*math.sin(t*math.pi)
            rear=-89+71*t
            y=16+28*t
            rows.append(np.column_stack([np.full_like(theta,s*(29+(wrist-18)*t)),
                y+(34-19*t)*np.cos(theta),(fore+rear)*.5+(fore-rear)*.5*np.sin(theta)]))
        surface(arm,rows,T('cocoa' if kite else 'redSpot'),[0,-1,0])
        for i in range(15):
            f=i/14
            x=50+f*(wrist-58)
            back=-137-51*math.sin(f*math.pi)-(8 if kite else -9)*f
            y=18+f*22
            vane(arm,(s*x,y,78),(s*(x+54*f-18),y-25,back),25,'primaries' if kite else 'bars',
                 'dark' if kite else 'ash',s*7,arch=9)
            for face in (-1,1):
                coat=('rust' if face==1 else 'red') if kite else ('redSpot' if face==1 else 'buffSpot')
                lead=111+62*f-38*math.sin(f*math.pi)
                vane(arm,(s*(x-12),y+face*11,lead-18),(s*(x+39*f-7),y-10+face*16,back*.61+11*math.sin(8*i)),
                     26,coat,sweep=s*9,arch=face*19)
                vane(arm,(s*(x-15),y+face*7,lead),(s*(x+35*f-18),y-2+face*(32-9*f),back*.218+13*math.sin(4*f+1)+12*math.cos(2*i)),
                     24,'cocoa' if kite and face==1 and i%4==1 else coat,arch=face*21)
                vane(arm,(s*(x-4),y+face*4,lead+6),(s*(x-15+30*f),y+face*(43-10*f),lead-101+14*math.sin(i*4)),
                     22,'brown' if kite and face==1 else coat,arch=face*14)
        # Asymmetrical tips leave open slots in the kite's outer hand.
        tips=([(480,-144),(541,-157),(609,-162),(679,-168),(774,-189),(858,-182),
               (916,-127),(925,-44),(886,39),(814,103),(720,147),(622,167)]
              if kite else [(443,-138),(516,-121),(580,-107),(650,-88),(720,-65),(781,-39),
               (830,-4),(878,36),(924,93),(809,115),(726,140),(620,165)])
        for j,(endX,endZ) in enumerate(tips):
            f=j/(len(tips)-1)
            start=(s*(wrist-53+54*f),42+7*f,9+116*f)
            end=(s*endX,11+46*f+10*math.sin(5*f),endZ)
            vane(hand,start,end,46 if kite else (45 if j<7 else 38),'primaries' if kite else ('tip' if j>=6 else 'bars'),
                 ('pearl' if j>=3 else 'dark') if kite else 'ash',s*(3+10*f),
                 tip=j>=4,arch=12)
        for j in range(11):
            f=j/10
            for face in (-1,1):
                color=('rust' if face>0 else 'white') if kite else ('redSpot' if face>0 else 'buffSpot')
                vane(hand,(s*(wrist-38+51*f),43+face*13,20+118*f),
                     (s*(wrist+48+219*f+19*math.sin(4*j)),34+face*14,-91+221*f+9*math.cos(j*3)),30,color,
                     sweep=s*8,arch=face*12)
        for j in range(8):
            f=j/7
            vane(hand,(s*(wrist-50),49,142-97*f),(s*(wrist+182-152*f),46,164-181*f),
                 24,'cocoa' if kite else 'redSpot','red' if kite else 'buffSpot',arch=18)
    parts=r.metres()
    if not kite:
        for m in parts:
            m.pos*=.75/1.85
            m.origin*=.75/1.85
            m.v=[(v*(.75/1.85),n,uv) for v,n,uv in m.v]
    return parts

def generate(repaint=True):
    if repaint:paint()
    for name,parts in [('robin',songbird(False)),('piedWagtail',songbird(True)),
                       ('redKite',raptor(True)),('kestrel',raptor(False))]:
        export(parts,name,'birdFeathers_diffuse')

if __name__=='__main__':generate()
