"""Seven original farmland bird rigs. mm, beak along Z, Y upwards."""
import math,sys
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from models import Mesh,export,unit
from yard_detail import Rig,surface,stations,loft,ellipsoid,cord,feather
from farmland_plumage import uv,atlas,paint,birds

@dataclass
class Form:
    length:int
    span:int
    trunk:int
    w:float
    h:float
    lift:int
    cy:int
    cz:int
    crown:float
    snout:float
    eye:float
    ankle:float
    toe:float

forms={
    'pheasant':Form(810,820,312,74,83,165,151,142,35.7,73,6.9,5,46),
    'pheasantHen':Form(598,740,285,65,71,143,126,131,32.6,66,6.1,4.4,40),
    'lapwing':Form(300,840,168,40,45,116,77,72,26.5,55,5.4,2.2,29),
    'skylark':Form(180,330,103,24,24,58,33,40,17,30,3.21,1.12,15),
    'yellowhammer':Form(160,260,95,22,23,52,33,36,16.5,28,3.15,1.03,14),
    'starling':Form(220,400,139,29.5,33,77,43,55,20.6,47,3.6,1.51,20),
    'greyPartridge':Form(310,460,218,59,64,103,77,80,30.7,55,5.52,3.56,32)
}

def child(r,parent,name,position):
    m=Mesh(name,parent,np.array(position)-parent.origin)
    r.parts.append(m)
    return m

def trunk(b,f,k,name):
    t,w,h=f.trunk,f.w,f.h
    if k in (0,1):
        profile=[(-.57,.12,.02,.03),(-.49,.12,.41,.32),(-.36,.09,.75,.67),
                 (-.23,.04,.92,.87),(-.07,.01,1,.97),(.06,0,.99,1),(.19,.03,.93,.98),
                 (.31,.12,.78,.86),(.39,.21,.58,.66),(.45,.30,.32,.42),(.475,.41,.01,.02)]
    elif k==6:
        profile=[(-.528,-.06,.02,.03),(-.47,-.05,.51,.44),(-.39,-.01,.78,.69),
                 (-.23,0,.94,.92),(-.061,0,1,1),(.107,.035,.96,.96),(.212,.08,.89,.93),
                 (.326,.12,.73,.79),(.41,.24,.52,.60),(.467,.31,.28,.34),(.48,.36,.01,.02)]
    else:
        profile=[(-.56,-.16,.01,.02),(-.47,-.14,.46,.39),(-.31,-.105,.76,.74),
                 (-.148,-.064,.93,.93),(-.014,0,1,.97),(.1,.07,.99,1),(.22,.17,.91,.97),
                 (.34,.28,.737,.802),(.42,.39,.48,.59),(.46,.42,.25,.35),(.47,.46,.015,.02)]
    loft(b,[(z*t,y*h,x*w,ht*h) for z,y,x,ht in profile],uv(name,'body'),36,4)

def neck_head(r,f,k,name):
    t,w,h=f.trunk,f.w,f.h
    y,z,c=f.cy,f.cz,f.crown
    pivot=(0,.15*h,.275*t)
    neck=r.part('neck',pivot)
    # Tapered, gently curved neck. Retain a broad base under the chest feathers.
    rings=[]
    a=np.linspace(0,math.pi*2,33)
    # The three short-necked passerines have a smooth nape and narrow throat.
    compact=k in (3,4,5)
    for u,radius,sag in stations([(-.36,max(w*.52,c*.70),0),(-.15,w*.71,-.017),(.12,w*.706,-.02),
                                  (.36,w*(.504 if compact else .601),-.018),
                                  (.56,c*(.692 if compact else .933),-.012),(.72,c*.786,-.01),
                                  (.88,c*.732,0),(.985,c*.60,-.007),(1.125,c*.15,-.017)],4):
        mid=pivot[2]+u*(z-pivot[2])+sag*t
        yc=pivot[1]+u*(y-pivot[1])
        rings.append(np.column_stack((radius*np.sin(a),np.full_like(a,yc),mid-radius*np.cos(a)*1.135)))
    surface(neck,rings,uv(name,'neck'),[0,0,1])
    head=child(r,neck,'head',(0,y,z))
    # Low crown and a visibly angled relief across the forehead.
    profile=[(-1.246,-.12,.035,.028),(-1.086,-.047,.49,.59),(-.81,-.018,.789,.847),
             (-.43,.013,.93,.969),(-.03,.04,.988,1),(.34,.066,.926,.924),
             (.63,.08,.77,.762),(.81,.086,.60,.596),(.98,.085,.35,.387),(1.086,.077,.025,.022)]
    loft(head,[(z+q*c,y+dy*c,rw*c,rh*c) for q,dy,rw,rh in profile],uv(name,'face'),32,4)
    # Beaks have independent maxilla and mandible with differently shaded keratin.
    q=f.snout/c
    depth=[.246,.251,.127,.156,.239,.136,.28][k]
    upper=['bone','bone','coal','horn','steel','bill','horn'][k]
    lower=['steel','steel','tip','bone','horn','gape','steel'][k]
    def bill(keys,key):
        loft(head,[(z+(.754+u*(q-.754))*c,y+(dy*depth+.044)*c,rw*depth*c,ht*depth*c)
                   for u,dy,rw,ht in keys],uv(key),14)
    hook=.49 if k in (0,1,6) else .13
    bill([(0,.51,1.06,.84),(.23,.51,.89,.745),(.51,.446,.62,.56),(.78,.26,.43,.355),
          (.936,.102-.44*hook,.251,.226),(1,-hook,.033,.03)],upper)
    bill([(0,-.364,1,.546),(.27,-.42,.872,.465),(.56,-.371,.54,.38),
          (.78,-.31,.347,.216),(.95,-.135-.48*hook,.044,.048)],lower)
    def mark(s,x,dy,dz,rx,ry,rz,key,n=8):
        ellipsoid(head,(s*x*c,y+dy*c,z+dz*c),(rx*c,ry*c,rz*c),uv(key),n,n*2)
    for s in (-1,1):
        if k==0:
            # Lobed red skin, stippled wattles and swept iridescent ear tufts.
            mark(s,.847,.057,.15,.164,.391,.674,'red',14)
            mark(s,.781,-.137,-.145,.208,.446,.345,'red',11)
            mark(s,.788,.261,.307,.195,.304,.451,'red',11)
            rng=np.random.default_rng(135)
            for j in range(56):
                dy,dz=rng.uniform(-1,1,2)
                if dy*dy+dz*dz>.92: continue
                dx=.79+.201*math.sqrt(1-dy*dy-dz*dz)
                mark(s,dx,-.137+dy*.446,-.145+dz*.345,.039,.031,.032,'wine' if j%4==0 else 'red',3)
            for j in range(5):
                feather(head,(s*.58*c,y+.49*c,z-.18*c),(s*(.8+.038*j)*c,y+(1.23-.057*j)*c,z-(1.17+.07*j)*c),
                        c*.099,(.16*s,1,-.28),uv('green' if j%2 else 'dark'),(s*.062*c,.09*c,0),.78)
        if k==2:
            # Pale cheek, dark ocular line and curved feathered crest.
            for j in range(4):
                ix=s*(.05+j*.076)*c
                cord(head,[(ix,y+.765*c,z-.533*c,1.8),(ix*1.15,y+1.13*c,z-1.004*c,1.39),
                         (ix*1.09,y+(1.47-.08*j)*c,z-(2.07-.1*j)*c,1.21-.109*j),
                         (ix*.9,y+(2.14-.224*j)*c,z-(3.11-.244*j)*c,.12)],uv('dark'),7,3,.71)
        if k==3:
            for j in range(6):
                u=j/5
                feather(head,(s*u*.42*c,y+.831*c,z+.211*c),(s*(.044+u*.56)*c,
                        y+(1.27-.421*u+.038*math.sin(8*j))*c,z-(.847+.16*u)*c),.123*c,(1,-.32*s,0),
                        uv(name,'cover'),(0,.072*c,0),.349)
        # Iris, cornea, orbital ring, single tiny reflection, nares.
        r0=f.eye
        cx=.927*c if k!=0 else .974*c
        for inset,scale,key in [(.0,1.21,'rim'),(.14,1.0,'iris' if k==0 else 'bark'),(.304,.68 if k==0 else .82,'eye')]:
            ellipsoid(head,(s*(cx+r0*inset),y+.183*c,z+.286*c),(r0*.565,r0*scale,r0*scale),uv(key),9,14)
        ellipsoid(head,(s*(cx+.812*r0),y+.183*c+.306*r0,z+.286*c+.215*r0),(.089*r0,)*3,uv('glint'),5,7)
        mark(s,depth*.722,.042+depth*.77,.754+.345*(q-.754),depth*.137,depth*.159,depth*.37,'tip',5)
    return neck,head

def rump(r,f,k,name):
    t,h,w=f.trunk,f.h,f.w
    y0=h*(.13 if k<2 else -.031)
    end=f.cz+f.snout-f.length
    rise=(.9 if k<2 else -.355 if k==6 else -.305)*h
    tail=r.part('tail',(0,y0,-.401*t))
    for j in range(12):
        u=(j-5.5)/5.5
        v=abs(u)
        dz=(abs(end)-.45*t)*([.629,.452,.047,.061,.053,.026,.16][k])
        key=uv('paper') if k in (3,4) and v>.832 else uv(name,'tail')
        tip=end+dz*v**1.72
        if k<2:
            extension=(tip+.363*t)/(end+.363*t)
            yTip=y0+(rise-y0)*extension-h*v*.173
        else:yTip=rise-h*v*.205
        feather(tail,(u*.39*w,y0-.13*h*v,-.363*t),
                (u*[.72,.87,1.19,.70,.69,.675,.742][k]*w,yTip,tip),
                w*(.265 if k<2 else .285),(1,-.26*u,0),key,(0,h*(.057 if k<2 else .09),0),h*.021)
    for s in (-1,1):
        for j in range(4):
            u=j/3
            feather(tail,(w*s*.21,y0+h*.342,-.336*t),(s*u*w*.58,y0+h*(.09-.17*u),-.658*t+.112*t*u),
                    w*.185,(1,-.23*s,0),uv(name,'cover'),(0,.13*h,0),h*.026)

def folded(r,f,k,name,s,side):
    t,w,h=f.trunk,f.w,f.h
    wing=r.part('fold'+side,(s*.735*w,.45*h,.15*t))
    def pt(x,y,z):return (s*x*w,y*h,z*t)
    mantle=[(-.623,-.121,.01,.02,.402),(-.48,-.018,.089,.231,.621),
            (-.297,.09,.224,.434,.812),(-.137,.181,.253,.532,.884),(.03,.242,.201,.496,.906),
            (.141,.326,.201,.388,.818),(.212,.412,.15,.261,.69),(.264,.46,.01,.02,.652)]
    loft(wing,[(z*t,y*h,ww*w,hh*h,s*x*w) for z,y,ww,hh,x in mantle],uv(name,'body'),20,2)
    def plume(a,b,width,colour,bow,tilt=-.23):
        feather(wing,pt(*a),pt(*b),width*h,(.05*s,1,tilt),colour,pt(*bow),.026*h)
    # Ten primaries, seven secondaries and three stepped layers of coverts.
    for j in range(10):
        u=j/9
        plume((.93,.54-.632*u,.008),(.275+.564*u,-.147-.183*u,-.671+.328*u*u),
              .187,uv(name,'wing'),(.27,.063,0))
    for j in range(7):
        u=j/6
        plume((.86,.74-.667*u,.114),(.76+.263*u,.087-.437*u,-.438+.216*u*u),
              .156,uv(name,'wing'),(.257,.072,.0))
    for j in range(10):
        u=j/9
        plume((.827,.735-.808*u,.152),(.764+.317*math.sin(u*2.153),.426-.798*u,-.404+.25*u*u),
              .129,uv(name,'cover'),(.287,.073,0))
    for j in range(9):
        u=j/8
        key=uv(name,'cover')
        if k==0 and j in (3,4,5,6,7):key=uv(name,'wing')
        if k==2 and j in (1,2):key=uv(name,'wing')
        plume((.762,.764-.627*u,.203),(.909+.235*math.sin(u*2.71),.565-.809*u,-.255+.209*u*u),
              .145,key,(.221,.062,0))
    for j in range(8):
        u=j/7
        plume((.669,.81-.598*u,.237),(.92+.227*math.sin(u*2.61),.677-.758*u,-.133+.173*u*u+.011*math.sin(7*j)),
              .142,uv(name,'cover'),(.246,.063,0))
    for j in range(7):
        u=j/6
        feather(wing,pt(.14+.542*u,.95-.22*u,.152),pt(.26+.67*u,.619-.224*u,-.452+.152*u),
                .153*w,(1,-s*.624,0),uv(name,'cover'),pt(.104,.089,.0),.026*h)

def opened(r,f,k,name,s,side):
    t,w,h,B=f.trunk,f.w,f.h,f.span/2
    arm=r.part('arm'+side,(s*w*.62,.39*h,.115*t))
    joint=.48*B
    hand=child(r,arm,'hand',(s*joint,.57*h,.164*t))
    root=.66*w
    # Broad rounded wings in the lapwing and gamebirds. The starling is pointed.
    leading=.275*t
    rear=-.355*t if k!=2 else -.481*t
    a=np.linspace(0,math.pi*2,17)
    rows=[]
    for u in np.linspace(0,1,11):
        x=root+(joint-root+.015*B)*u
        y=(.349+.201*u)*h
        z=leading*(1+.145*u)-.092*t*math.sin(math.pi*u)
        chord=z+(.203-.079*u)*t
        rows.append(np.column_stack((np.full_like(a,x*s),y+h*(.25-.154*u)*np.cos(a),
                                     z-.5*chord+.5*chord*np.sin(a))))
    surface(arm,rows,uv(name,'body'),[0,-1,0])
    for j in range(12):
        u=j/11
        x=root+u*(joint-root)
        y=h*(.329+.21*u)
        z=leading*(1+.145*u)-.092*t*math.sin(math.pi*u)
        for n,(key,start,finish) in enumerate([('wing',.54,1),('cover',.985,.61),('cover',1,.147)]):
            feather(arm,(s*x,y+n*.102*h,z*start),(s*(x+.058*B*u),y-.234*h+n*.19*h,rear*finish-.05*t*math.sin(3*u)),
                    .039*B,(1,0,.265*s),uv(name,key),(s*.008*B,.12*h,0),.032*h)
    if k in (0,1,6):
        tips=[(.531,-.407),(.615,-.389),(.712,-.364),(.817,-.301),(.91,-.219),(.971,-.114),(1,.021),
              (.981,.117),(.954,.207),(.898,.264),(.806,.291),(.723,.309)]
    elif k==2:
        tips=[(.529,-.5),(.643,-.512),(.732,-.489),(.83,-.443),(.91,-.335),(.972,-.211),(1,-.051),
              (.993,.105),(.954,.261),(.89,.357),(.821,.425),(.743,.447)]
    else:
        tips=[(.54,-.429),(.605,-.432),(.686,-.396),(.762,-.36),(.821,-.302),(.88,-.228),
              (.948,-.142),(.983,-.062),(1,.051),(.951,.113),(.86,.198),(.72,.258)]
        if k==5:tips=[(x*(1-.21*abs(i-8)/8),z-.12) for i,(x,z) in enumerate(tips)]
    for j,(ux,uz) in enumerate(tips):
        u=j/(len(tips)-1)
        x=joint+(.05*u-.057)*B
        z=t*(-.123+.391*u)
        y=h*(.495+.067*u)
        dx=ux*B-x
        dz=uz*t-z
        for n,scale in enumerate((1,.627,.342)):
            feather(hand,(s*x,y+n*.108*h,z),(s*(x+scale*dx),y+h*((.013 if k==2 else -.112)+.163*n),z+dz*scale),
                    B*(.049 if k==2 else .046),(s*(.65-u),0,1),
                    uv(name,'wing' if n==0 else 'cover'),(s*B*.024,h*.058,-t*.059),h*.027)
        if k==2:
            feather(hand,(s*x,y-.115*h,z),(s*(x+.42*dx),y-.245*h,z+dz*.42),
                    B*.051,(s*(.65-u),0,1),uv('paper'),(s*B*.021,-h*.064,-t*.048),h*.028)
    if k==2:
        for j in range(10):
            u=j/9
            x=root+u*(joint-root)
            feather(arm,(s*x,h*(.133+.19*u),leading-.052*t),(s*(x+.024*B*u),h*(.02+.157*u),-.262*t),
                    .049*B,(1,0,.19*s),uv('paper'),(0,-h*.087,0),h*.026)
    for j in range(5):
        u=j/4
        feather(hand,(s*joint,.623*h,.203*t),(s*B*(.665-.067*u),h*(.539+.139*u),t*((.217 if k==5 else .308)-.092*u)),
                t*.039,(0,0,1),uv(name,'wing'),(0,.041*h,.024*t),.031*h)

def limbs(r,f,k,name,s,side):
    t,w,h,L=f.trunk,f.w,f.h,f.lift
    d=f.ankle
    x=s*.444*w
    hip=-.51*h
    leg=r.part('leg'+side,(x,hip,0))
    sole=-L+1.23*d
    ankle=child(r,leg,'foot',(x,sole,0))
    joint=hip+.506*(sole-hip)
    skin=uv(['leg','leg','rose','rose','leg','rose','ash'][k])
    ellipsoid(leg,(x,hip-.154*h,-.025*t),(.219*w,.467*h,.249*w),
              uv(['bark','fawn','paper','cream','lemon','dark','mist'][k]),9,14)
    cord(leg,[(x,hip,0,d*1.46),(x,hip+.27*(sole-hip),-.037*t,d*1.115),
              (x,joint,-.064*t,d),(x,joint-.64*d,-.066*t,d*1.29),
              (x,joint-2*d,-.059*t,d*.927),(x,sole+3*d,-1.07*d,d*.814),(x,sole,0,d*.92)],skin,9,3)
    if k==0:
        cord(leg,[(x,sole+6*d,-3*d,3.27),(x+.75*s,sole+6.38*d,-5*d,2.63),
                  (x+2*s,sole+7.07*d,-6.8*d,.132)],uv('bone'),8,3)
    for i in (-1,0,1,2):
        back=i==2
        dx=(i*.492 if not back else -.191)*f.toe*s
        z=(1-abs(i)*.205 if not back else -.577)*f.toe
        if back and k==2:z*=.431
        if back and k==3:z*=1.44
        cord(ankle,[(x,sole,0,.924*d),(x+.39*dx,sole-.177*d,z*.397,.719*d),
                    (x+.74*dx,sole-.371*d,z*.734,.586*d),(x+dx,sole-.491*d,z,.507*d)],skin,7,2)
        direction=-1 if back else 1
        clawLength=(4.6 if k==3 and back else 2.6)*d*direction
        cord(ankle,[(x+dx,sole-.491*d,z,.49*d),
                    (x+dx*1.13,sole-.441*d,z+clawLength*.55,.36*d),
                    (x+dx*1.23,sole-1.2*d,z+clawLength,.076*d)],uv('horn'),7,3)
    # Align the lowest authored claw to the support in model coordinates.
    low=min(v[0][1]+ankle.origin[1] for v in ankle.v)
    ankle.v=[(p+np.array((0,-L-low,0)),n,t0) for p,n,t0 in ankle.v]

def bird(name):
    k=birds.index(name)
    f=forms[name]
    r=Rig()
    trunk(r.body,f,k,name)
    neck_head(r,f,k,name)
    rump(r,f,k,name)
    for s,side in ((-1,'L'),(1,'R')):
        folded(r,f,k,name,s,side)
        opened(r,f,k,name,s,side)
        limbs(r,f,k,name,s,side)
    return r.metres()

if __name__=='__main__':
    if len(sys.argv)==1:paint()
    for name in sys.argv[1:] or birds:
        export(bird(name),name,atlas)
