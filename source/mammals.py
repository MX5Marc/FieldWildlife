"""Field mammals, modelled in mm, metres at export. Local +Z forward."""
import sys,math
import numpy as np
from PIL import Image
from models import BUILD,compress,export,unit
from field_species import part
from yard_detail import Rig,loft,cord,ellipsoid,surface,stations

names=['saddle','vixen','brush','stocking','bib','ear','rabbit','bunHead',
       'agouti','earInside','earOutside','spines','mask','hedge','ruff','chips']
inks=dict(black='171515',nose='252223',mouth='372022',cream='e3d4bd',bone='f2e9d9',
          fur='b79a77',rust='ac582c',bracken='87462b',ash='524439',glint='ffeecc',
          tan='b57441',umber='40312c',iris='a96c27',claw='6c6055',pupil='0d0d0e',
          lip='6a443e',hair='927a62',chest='dad2c6',fawn='bfa68a',coal='302924',
          silver='a79680',quill='dbbc85',white='fffbf2',oak='75553c',nut='6f4b27')
atlas='mammalFur_diffuse'
def T(name):
    k=names.index(name) if name in names else 15
    def uv(u,v):
        if k==15:
            i=list(inks).index(name)
            u,v=(i%5+.2+.6*u)/5,(i//5+.2+.6*v)/5
        return ((k%4+.022+.956*u)/4,1-(k//4+.022+.956*v)/4)
    return uv

def paint():
    pixels=np.empty((2048,2048,3),dtype='uint8')
    rng=np.random.default_rng(25719)
    def rgb(s):return np.array(list(bytes.fromhex(s)),dtype='f')
    def blend(a,b,t):
        if isinstance(a,str):a=rgb(a)
        if isinstance(b,str):b=rgb(b)
        return a+(b-a)*np.clip(t,0,1)[...,None]
    def curve(x,c,w=.07):
        t=np.clip((x-c)/w+.5,0,1)
        return t*t*(3-2*t)
    def noise(nx,ny):
        return np.asarray(Image.fromarray(rng.standard_normal((ny,nx)).astype('f')).resize((512,512),Image.Resampling.BICUBIC))
    j,i=np.indices((512,512),dtype='f')
    x=(i/512-.022)/.956
    y=(j/512-.022)/.956
    for k,key in enumerate(names):
        flow=(j+noise(9,9)*3+5*np.sin(8*x+12*y)+.19*i).astype(int)%512
        coarse=noise(23,177)[flow,np.arange(512)]
        hair=noise(57,512)[flow,np.arange(512)]
        short=noise(108,512)[flow,np.arange(512)]
        u=x+.014*short+.009*hair
        v=y+.013*hair+.012*coarse
        shade=coarse*10+hair*14+short*10+noise(14,17)*4+noise(512,512)*4
        def spot(x0,y0,w,h):
            return 1-curve(((u-x0)/w)**2+((v-y0)/h)**2,1,.83)
        if key in ('saddle','vixen','bib','ruff'):
            c=blend('813e23','b35b2c',curve(v,.24,.57))
            c=blend(c,'c77b43',curve(v,.53,.42))
            if key=='saddle':
                c=blend(c,'684634',spot(.45,.012,.45,.29)*.65)
                c=blend(c,'522f20',spot(.69,.25,.055,.34)*.62)
                c=blend(c,'ead5b4',curve(v,.72,.2))
            if key=='vixen':
                c=blend(c,'e39955',spot(.48,.25,.14,.14))
                c=blend(c,'f6e7d4',curve(v+.18*spot(.32,.65,.26,.22),.64,.068))
                c=blend(c,'553229',spot(.52,.425,.14,.061))
                c=blend(c,'392921',spot(.69,.512,.16,.046))
                c=blend(c,'efdec6',curve(v,.52,.13)*curve(u,.72,.22))
                c=blend(c,'91604b',spot(.96,.21,.11,.35))
            if key=='bib':
                c=blend(c,'f1e8d7',curve(v,.54+.071*np.sin(5*u),.116))
            if key=='ruff':
                c=blend(c,'43271f',curve(u,.61,.39))
        if key=='brush':
            c=blend('b36939','794831',curve(v,.47,.66))
            c=blend(c,'52362e',curve(hair*.4+coarse*.63,.23,.9)*.75)
            c=blend(c,'30201b',spot(.22,.23,.18,.56)*.69)
            c=blend(c,'ede3cd',1-curve(u+.025*coarse,.202,.111))
        if key=='stocking':
            c=blend('9c4f2b','271e1b',curve(u,.42,.47))
            shade*=.52
        if key in ('ear','earInside'):
            edge=np.abs(2*v-1)
            c=blend('693c32','bd806e',curve(u,.38,.65))
            if key=='ear':
                c=blend(c,'d1c0a8',curve(edge,.38,.49))
                c=blend(c,'2c211c',curve(u+.23*edge**2,.95,.09))
            else:
                c=blend(c,'d8ad94',curve(edge,.45,.47))
                c=blend(c,'e7dbc1',curve(edge,.85,.14))
                c=blend(c,'745544',curve(u+.08*edge**2,1,.08))
            shade*=.52
        if key in ('rabbit','bunHead','agouti','earOutside'):
            c=blend('685d50','9b8772',curve(v,.34,.63))
            c=blend(c,'b79976',curve(v,.61,.33))
            if key=='bunHead':
                c=blend(c,'dccab4',spot(.49,.432,.165,.115))
                c=blend(c,'543d33',spot(.53,.47,.118,.071))
                c=blend(c,'ddc7b2',spot(.91,.56,.27,.19))
            if key=='earOutside':
                c=blend(c,'ddcfaf',curve(np.abs(2*v-1),.74,.38))
            elif key!='agouti':c=blend(c,'ece3d2',curve(v,.74,.143))
            if key=='agouti':c=blend(c,'c6ad8b',curve(v,.73,.4))
            c=blend(c,'42372c',curve(hair*.56+short*.41+coarse*.52,.58,.51)*.72)
            c=blend(c,'d7c0a1',curve(-hair*.64-short*.4,-.02+1,.62)*.69)
            shade*=.82
        if key=='spines':
            c=blend('80654c','e7cf9f',curve(u,.23,.17))
            c=blend(c,'433327',curve(u,.42,.068))
            c=blend(c,'d3b586',curve(u,.81,.08))
            c=blend(c,'f1ddb4',curve(u,.93,.08))
            shade*=.28
        if key in ('hedge','mask'):
            c=blend('423429','79614b',curve(v,.61,.43))
            if key=='mask':
                c=blend(c,'b89e82',1-curve(u,.396,.22))
                c=blend(c,'463329',spot(.47,.427,.19,.122))
                c=blend(c,'292120',curve(u,.72,.38))
                c=blend(c,'c2ad92',curve(v,.77,.24))
            shade*=.84
        if key=='chips':
            c=np.array([rgb(s) for s in inks.values()])[(np.clip(y*5,0,4).astype(int)*5+np.clip(x*5,0,4).astype(int))]
            shade*=.17
        a,b=k%4*512,k//4*512
        pixels[b:b+512,a:a+512]=np.clip(c+shade[...,None],0,255)
    Image.fromarray(pixels).save(BUILD/(atlas+'.png'))
    compress(atlas)

def tuft(m,n,seed,flow,length,width,palette=None):
    rng=np.random.default_rng(seed)
    triangles=len(m.t)
    for _ in range(n):
        tri=m.t[rng.integers(triangles)]
        pt=rng.dirichlet([1,1,1])@np.asarray([m.v[i][0] for i in tri])
        normal=unit(sum(m.v[i][1] for i in tri))
        if normal[1]<-.51:continue
        if m.name=='head' and abs(normal[0])>.52 and abs(pt[2])<length*13:continue
        d=unit(flow+normal*.59+rng.normal(0,.15,3))
        w=unit(np.cross(d,normal))*rng.uniform(.4,1.1)*width
        base=pt-.54*normal
        end=pt+d*rng.uniform(.46,1.4)*length
        k=len(m.v)
        uv=T(rng.choice(palette)) if palette is not None else None
        for j,q in enumerate((base-w,base+w,end)):
            tex=uv((.24,.44,.35)[j],(.24,.24,.52)[j]) if uv else m.v[tri[j]][2]
            m.v.append((q,normal,tex))
        m.t.extend([(k,k+1,k+2),(k+2,k+1,k)])

def orb(m,s,x,y,z,rx,ry,rz,k):
    ellipsoid(m,(s*x,y,z),(rx,ry,rz),T(k),8,16)

def eye(m,s,center,sz,turn,kind):
    # Local ellipsoids oriented partly forwards. Cornea and catchlight follow
    # the axis of each eye rather than lying parallel to the body sides.
    c=np.array([s*center[0],*center[1:]])
    nx,nz=math.cos(turn),math.sin(turn)
    M=np.array([[nx,0,-s*nz],[0,1,0],[s*nz,0,nx]])
    layers=[(.0,.58,1.13,1.19,'mouth'),(.14,.55,1,1.09,'black'),
            (.23,.51,.84,.89,'iris' if kind=='fox' else 'nut'),
            (.325,.47,.731,.261 if kind=='fox' else .71,'pupil')]
    if kind=='hog':layers=[(.02,.82,1,1.04,'nose'),(.17,.71,.86,.83,'pupil')]
    for delta,dx,dy,dz,key in layers+[(.748 if kind!='hog' else .828,.083,.095,.094,'glint')]:
        i=len(m.v)
        hit=key=='glint'
        ellipsoid(m,c+sz*np.array((s*delta,.258 if hit else 0,.16 if hit else 0)),
                  np.asarray((dx,dy,dz))*sz,T(key),8,16)
        for j in range(i,len(m.v)):
            p,n,t=m.v[j]
            m.v[j]=((p+m.origin-c)@M.T+c-m.origin,n@M.T,t)

def whiskers(h,s,x,y,z,size):
    rng=np.random.default_rng(int(z))
    for j in range(10):
        posy=y+rng.uniform(-.11,.11)*size
        posz=z+rng.uniform(-.18,.06)*size
        b=rng.uniform(.16,.81)*size
        d=rng.uniform(-.31,.36)*size
        r=rng.uniform(.52,1.06)*size
        p=[(s*(x+r*u),posy+d*u,posz-b*u*u,size*w) for u,w in [(0,.0052),(.32,.0034),(.69,.002),(1,.0004)]]
        cord(h,p,T('fur' if j%3 else 'chest'),4,2)

def ear(m,s,fox):
    contour=([(0,0,0,22,11),(14,3,0,31,10),(33,9,-1,33,8),(59,16,-2,23,6),
              (83,19,-3,10,4),(95,21,-4,3,2),(97,21,-4,.32,.33)] if fox else
             [(0,0,0,8,6),(12,4,-5,11,7),(32,10,-15,15,6),
              (56,15,-29,16,5),(71,18,-39,12,3),(80,19,-44,6,2),(82,19,-45,.32,.39)])
    rows=[]
    for dy,dx,dz,w,h in stations(contour,3):
        row=[]
        for a in np.linspace(0,2*math.pi,33):
            x=-math.cos(a)
            z=h*math.sin(a)+w*(.46*x*x-.14)
            row.append(m.origin+[s*(dx+.8*x*w+.6*z),dy+.18*z,dz-.6*x*w+.8*z])
        rows.append(row)
    rows=np.asarray(rows)
    surface(m,rows[:,:17],T('ear' if fox else 'earInside'),[s*.6,.2,.8],False)
    surface(m,rows[:,16:],T('coal' if fox else 'earOutside'),[-s*.6,-.2,-.8],False)
    tuft(m,220,194,[0,1,-.44],4.4,.61)


def paw(m,x,z,y,l,w,kind):
    colour={'fox':'coal','rabbit':'agouti','hog':'umber'}[kind]
    loft(m,[(z-y*.58,y,.26*w,.19*y,x),(z,y,w,.98*y,x),
            (z+l*.46,y*.77,w,.765*y,x),(z+l*.78,y*.68,w*.96,.67*y,x),
            (z+l*.92,y*.51,w*.6,.46*y,x),(z+l*.94,y*.5,.5,.5,x)],T(colour),18,2)
    toes=5 if kind=='hog' else 4
    for i in range(toes):
        o=i-(toes-1)*.5
        x1=x+o*w*1.92/toes
        tip=z+l*(1-.052*abs(o))
        rr=w*1.04/toes
        ellipsoid(m,(x1,y*.42,tip-y*.26),(rr*1.23,y*.418,y*.67),T(colour),6,10)
        cord(m,[(x1,y*.49,tip,y*.132),(x1,y*.41,tip+y*.46,y*.107),
                (x1,y*.11,tip+y*.68,y*.018)],T('claw'),5)
    # Flatten just the sole. Every foot has at least one exact contact vertex.
    for p,n,t in m.v:
        p[1]=max(-y,p[1]-.004*y)

def fox():
    r=Rig()
    body=r.body
    loft(body,[(-250,291,2,2),(-238,292,47,45),(-214,290,68,77),(-177,290,83,93),
               (-119,291,81,86),(-60,292,74,82),(3,284,81,95),(57,278,88,107),
               (108,280,85,109),(155,291,76,104),(191,297,68,92),(218,306,51,71),
               (233,310,23,42),(239,310,1,1)],T('saddle'),36)
    tuft(body,2760,376,[0,-.33,-1],13,1.28)
    tail=r.part('tail',(0,300,-205))
    loft(tail,[(-636,87,1,1),(-619,89,21,18),(-594,93,33,32),(-556,101,46,46),
               (-497,117,54,55),(-435,139,58,61),(-377,172,58,63),
               (-317,220,54,66),(-266,264,44,56),(-222,292,31,42),(-201,310,11,14)],T('brush'),30)
    tuft(tail,2950,257,[0,-.52,-1],19,1.8)
    neck=r.part('neck',(0,298,139))
    curve=[]
    for z,y,w,h in stations([(96,271,12,13),(113,286,56,84),(150,301,84,106),(194,325,81,100),
                             (238,348,76,88),(268,364,65,68),(287,376,28,41)],4):
        phi=np.linspace(0,2*math.pi,33)
        curve.append(np.column_stack([w*np.sin(phi),y+.829*h*np.cos(phi),z-.56*h*np.cos(phi)]))
    surface(neck,curve,T('bib'),[0,-1,1])
    tuft(neck,1370,581,[0,-.85,-.42],14,1.52)
    h=part(r,neck,'head',(0,369,260))
    loft(h,[(197,379,1,1),(215,380,45,42),(235,381,64,61),(258,380,73,68),
            (279,378,74,69),(299,376,69,65),(319,371,62,58),(337,365,49,49),
            (348,359,40,39),(363,355,33,33),(382,351,29,28),(403,348,22,23),
            (415,348,16,14),(418,350,2,2)],T('vixen'),36,3)
    tuft(h,925,115,[0,-.22,-1],6.1,.88)
    loft(h,[(271,326,9,9),(302,319,43,25),(332,317,37,20),
            (351,317,27,17),(377,317,22,13),(394,316,16,11),(406,317,2,2)],T('cream'),20)
    loft(h,[(397,355,15,15),(411,355,21,15),(421,354,16,12),(425,354,1,1)],T('nose'),24)
    cord(h,[(0,354,424,1.53),(0,339,416,1.25),(0,326,403,.84)],T('black'))
    for s,side in [(-1,'L'),(1,'R')]:
        ear(part(r,h,'ear'+side,(s*41,415,251)),s,True)
        # Long cheek ruffs below dark ear backs.
        cheek=[(201,337,.5,.5,s*63),(219,342,16,15,s*64),(259,350,18,24,s*63),
               (293,352,15,22,s*56),(325,350,11,16,s*46),(343,351,1,1,s*37)]
        start=len(h.v)
        loft(h,cheek,T('bib'),18)
        for j in range(start,len(h.v)):
            p,n,t=h.v[j]
            h.v[j]=(p,n,T('bib')((p[2]+59)/143,.67-.16*n[1]))
        eye(h,s,(49,383,329),11.9,.74,'fox')
        cord(h,[(s*60,388,312,2),(s*56,391,324,3.5),(s*49,392,335,3),
                (s*42,386,341,2),(s*35,375,350,.45)],T('black'),8,3)
        cord(h,[(s*44,376,342,2.2),(s*39,369,350,2.5),(s*34,364,358,2),(s*30,356,379,.4)],T('umber'),7)
        cord(h,[(s*50,399,307,1),(s*47,400,323,4),(s*43,394,335,3),(s*39,390,337,.16)],T('tan'),8)
        cord(h,[(s*1,325,403,1),(s*16,325,398,2),(s*23,325,380,2.6),
                (s*29,327,362,2),(s*36,331,345,1.5),(s*43,336,331,.7)],T('mouth'))
        cord(h,[(s*4,358,424,1),(s*11,356,424,2.5),(s*17,352,418,2.2),(s*20,350,412,.24)],T('pupil'),7)
        whiskers(h,s,21,339,389,81)
        # Rear thigh, calf, hock and digitigrade foot.
        hip=r.part('hip'+side,(s*47,277,-163))
        loft(hip,[(-237,259,1,2,s*45),(-224,251,29,62,s*43),(-197,246,44,90,s*47),
                  (-157,239,47,98,s*49),(-118,226,43,96,s*51),(-86,203,34,76,s*52),
               (-60,184,19,48,s*49),(-51,177,2,3,s*50)],lambda u,v:T('saddle')(u,.78*v),26)
        tuft(hip,520,165+s,[0,-.8,-.6],11,1)
        calf=part(r,hip,'shin',(s*50,165,-96))
        cord(calf,[(s*49,193,-81,9),(s*50,166,-100,32),(s*50,149,-125,29),
                   (s*49,119,-173,22),(s*49,110,-201,19),(s*49,107,-214,3)],T('ruff'),16,3)
        hock=part(r,calf,'hock',(s*49,110,-201))
        cord(hock,[(s*49,124,-201,5),(s*49,110,-201,16.8),(s*49,83,-195,14.2),
                   (s*48,54,-190,13),(s*48,27,-178,14.8),(s*48,19,-176,4)],T('stocking'),16,3)
        paw(part(r,hock,'foot',(s*48,23,-178)),s*48,-178,23,47,20,'fox')
        # Near-vertical foreleg with a rear-facing elbow.
        upper=r.part('arm'+side,(s*46,295,152))
        cord(upper,[(s*42,354,162,9),(s*45,300,151,43),(s*49,257,124,46),
                    (s*47,207,107,34),(s*48,172,93,25),(s*48,154,96,6)],lambda u,v:T('saddle')(.5+.36*u,.24+.39*v),22,4,1.13)
        tuft(upper,490,383+s,[0,-.84,-.27],8,.85)
        lower=part(r,upper,'fore',(s*48,171,93))
        cord(lower,[(s*48,194,89,5),(s*48,171,93,24),(s*46,146,117,23),
                    (s*45,97,143,17),(s*45,66,149,14),(s*45,41,150,15),
                    (s*45,24,158,16),(s*45,15,160,4)],T('stocking'),16,3)
        paw(part(r,lower,'foot',(s*45,24,158)),s*45,158,24,51,21,'fox')
    return r.metres()

def build(name,fn):
    parts=fn()
    verts=np.array([p+m.origin for m in parts for p,n,t in m.v])
    print(name,verts.min(0),verts.max(0),flush=True)
    export(parts,name,atlas)

def rabbit():
    r=Rig()
    b=r.body
    loft(b,[(-174,90,1,1),(-165,95,31,46),(-143,98,52,70),(-105,99,62,78),
            (-69,99,64,79),(-29,96,59,73),(16,98,55,66),(54,101,51,59),
            (86,107,46,51),(110,110,34,37),(122,114,7,11)],T('rabbit'),32)
    tuft(b,1980,451,[0,-.27,-1],7,.76)
    tail=r.part('tail',(0,92,-151))
    loft(tail,[(-212,92,.5,.5),(-204,89,15,14),(-190,87,22,20),(-171,89,21,22),
               (-153,95,16,13),(-145,98,.5,.5)],T('cream'),22)
    tuft(tail,598,199,[0,-.41,-1],6,.69,['chest','bone','cream','fawn'])
    neck=r.part('neck',(0,111,55))
    curve=[]
    for z,y,w,h in stations([(21,93,8,9),(46,99,43,58),(73,117,51,57),
                             (100,140,46,50),(129,158,39,43),(145,165,16,17)],4):
        phi=np.linspace(0,2*math.pi,31)
        curve.append(np.column_stack((w*np.sin(phi),y+.766*h*np.cos(phi),z-.654*h*np.cos(phi))))
    surface(neck,curve,T('rabbit'),[0,-1,1])
    tuft(neck,690,113,[0,-.73,-.63],6.6,.77)
    h=part(r,neck,'head',(0,154,119))
    loft(h,[(79,154,.7,.7),(88,156,29,32),(111,158,40,43),(132,157,43,46),
            (153,155,43,43),(172,151,40,37),(190,143,30,30),(206,135,24,24),
            (216,134,16,16),(219,134,.5,.5)],T('bunHead'),30)
    tuft(h,740,251,[0,-.17,-1],4.6,.54)
    loft(h,[(151,124,10,10),(166,121,22,10),(185,117,21,10),(204,117,14,8),
            (212,118,1,1)],T('cream'),18)
    loft(h,[(209,139,11,6),(217,138,12,6.3),(222,137,8,4),(224,137,.3,.33)],T('lip'),16)
    cord(h,[(0,137,224,1.11),(0,129,220,.91),(0,121,213,.74)],T('mouth'))
    for s,side in [(-1,'L'),(1,'R')]:
        ear(part(r,h,'ear'+side,(s*18,182,115)),s,False)
        eye(h,s,(38,160,165),10.8,.38,'bun')
        cord(h,[(s*42,159,152,1),(s*44,167,162,1.28),(s*40,168,169,.99),
                (s*35,161,177,.72)],T('black'),7)
        cord(h,[(s*3,140,222,1.1),(s*8,141,220,1.19),(s*12,138,217,.45)],T('black'))
        cord(h,[(s*1,121,213,.85),(s*11,121,209,.81),(s*19,120,203,.45)],T('mouth'))
        whiskers(h,s,16,132,210,72)
        hip=r.part('hip'+side,(s*44,108,-92))
        loft(hip,[(-166,80,1,1,s*38),(-158,82,22,42,s*39),(-136,83,31,63,s*41),
                  (-107,82,33,68,s*43),(-73,80,32,65,s*45),(-44,69,28,50,s*47),
                  (-22,55,20,31,s*48),(-15,50,3,3,s*48)],T('agouti'),24)
        tuft(hip,715,271+s,[0,-.91,-.52],5,.61)
        leg=part(r,hip,'shin',(s*48,62,-36))
        cord(leg,[(s*48,74,-27,4),(s*48,61,-40,18),(s*49,44,-63,16),
                  (s*49,27,-89,14),(s*49,16,-107,12),(s*49,16,-118,3)],T('agouti'),14,3)
        paw(part(r,leg,'foot',(s*49,16,-107)),s*49,-107,16,91,14,'rabbit')
        arm=r.part('arm'+side,(s*32,104,63))
        cord(arm,[(s*29,131,74,7),(s*32,105,64,20),(s*35,79,51,18),
                   (s*35,63,43,14),(s*35,54,43,5)],lambda u,v:T('agouti')(u,.25+.42*v),15,3)
        fore=part(r,arm,'fore',(s*35,63,43))
        cord(fore,[(s*35,72,40,5),(s*35,61,44,13),(s*36,38,61,9),
                   (s*35,14,78,8.5),(s*35,8,80,4)],T('agouti'),14,3)
        paw(part(r,fore,'foot',(s*35,13,78)),s*35,78,13,45,11,'rabbit')
    return r.metres()

def spiny_mantle(m):
    # A rearward layer of banded triangular quills growing from an ellipsoid.
    # Limit very steep lower rows so the short legs remain visible.
    rng=np.random.default_rng(38342)
    points=[]
    for z,y,w,h in stations([(-114,49,1,1),(-108,53,23,26),(-89,59,45,45),
                              (-58,63,55,52),(-23,63,58,52),(7,61,54,48),
                              (39,60,43,38),(56,57,33,28),(67,55,19,23),(73,50,2,3)],9):
        row=[]
        for a in np.linspace(0,2*math.pi,145):
            row.append([w*math.sin(a),y+h*math.cos(a),z])
        points.append(row)
    q=np.asarray(points)
    normal=np.cross(np.gradient(q,axis=0),np.gradient(q,axis=1))
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    eligible=[]
    for i,row in enumerate(q[:-1]):
        for j,pos in enumerate(row[:-1]):
            if pos[1]<29+max(0,pos[2]+24)*.46:continue
            if pos[2]>43 and abs(pos[0])<4:continue
            if max(abs(pos[2]+19),abs(pos[0]))>90 and rng.random()<.72:continue
            eligible.append((i,j))
    for i,j in rng.choice(eligible,3020,replace=False):
        n=normal[i,j]
        pt=q[i,j]+rng.normal(0,.59,3)-n*.8
        d=unit(n*.75+np.array([n[0]*.06,.36,-.95])+rng.normal(0,.205,3))
        lateral=unit(np.cross(d,n))
        u=unit(np.cross(d,lateral))
        length=rng.uniform(12.2,23.4)
        width=rng.uniform(.62,1.11)
        k=len(m.v)
        for t,mul in [(0,1),(.58,.93),(1,.03)]:
            for l,s in [(0,-.5),(-.94,.72),(.94,.72)]:
                norm=unit(n*.62+u*s+lateral*l)
                m.v.append((pt+d*length*t+(lateral*l+u*s)*mul*width,norm,T('spines')(t,.51+l*.36)))
        for k0 in (k,k+3):
            for l in range(3):
                a,b=k0+l,k0+(l+1)%3
                m.t.extend([(a,a+3,b),(b,a+3,b+3)])

def hog():
    r=Rig()
    b=r.body
    loft(b,[(-114,49,1,1),(-108,53,23,26),(-89,59,45,45),
            (-58,63,55,52),(-23,63,58,52),(7,61,54,48),
            (39,60,43,38),(56,57,33,28),(67,55,19,23),(73,50,2,3)],T('hedge'),28)
    tuft(b,670,831,[0,-.44,-1],5.5,.68)
    spiny_mantle(b)
    tail=r.part('tail',(0,37,-97))
    loft(tail,[(-116,29,1,1),(-111,32,4,3),(-102,35,7,6),(-94,35,8,7)],T('hedge'),10)
    neck=r.part('neck',(0,55,30))
    loft(neck,[(4,52,8,13),(26,55,36,33),(53,55,33,30),(71,53,29,26),
               (78,48,15,14)],T('hedge'),20)
    h=part(r,neck,'head',(0,53,64))
    loft(h,[(31,54,2,2),(47,57,29,26),(61,56,33,28),(76,55,31,26),
            (90,50,26,22),(101,44,19,17),(114,39,13,13),(127,35,9,9),
            (131,35,1,1)],T('mask'),28)
    tuft(h,850,202,[0,.16,-1],4.71,.46)
    loft(h,[(76,37,12,8),(97,32,16,9),(110,29,11,6),(124,29,4,4)],
         T('umber'),12)
    loft(h,[(122,37,7,5),(128,37,9,7),(134,37,7,5),(136,36,2,1)],T('nose'),18)
    for s,side in [(-1,'L'),(1,'R')]:
        eye(h,s,(24,55,94),5.8,.63,'hog')
        earNode=part(r,h,'ear'+side,(s*28,64,68))
        rows=[]
        for a in np.linspace(0,2*math.pi,21):
            row=[]
            for phi in np.linspace(0,math.pi*2,21):
                radial=math.cos(a)*1.43+8.4
                t=radial*math.sin(phi)
                row.append((s*(31-.58*t+1.13*math.sin(a)),66+radial*math.cos(phi),
                            68+.82*t+.88*math.sin(a)))
            rows.append(row)
        surface(earNode,rows,T('oak'),[-s*.58,0,.82],False)
        start=len(earNode.v)
        orb(earNode,s,30.7,66,67.7,3.55,9.15,9.17,'lip')
        M=np.array([[.82,0,-s*.58],[0,1,0],[s*.58,0,.82]])
        c=np.array([s*30.7,66,67.7])-earNode.origin
        for k in range(start,len(earNode.v)):
            pt,n,t=earNode.v[k]
            earNode.v[k]=((pt-c)@M.T+c,unit(n@M.T),t)
        tuft(earNode,95,410+s,[0,.3,-.72],2.32,.23)
        cord(h,[(s*2,39,135,1),(s*6,39,134,1.32),(s*8,37,131,.27)],T('pupil'),6)
        cord(h,[(s*4,29,126,.49),(s*12,28,113,.64),(s*17,31,103,.24)],T('mouth'))
        whiskers(h,s,11,36,117,27)
        hip=r.part('hip'+side,(s*31,47,-60))
        cord(hip,[(s*30,59,-61,9),(s*31,47,-60,16),(s*32,37,-51,15),
                  (s*33,28,-44,10),(s*33,24,-45,3)],T('hedge'),14,3)
        shin=part(r,hip,'shin',(s*33,28,-44))
        cord(shin,[(s*33,32,-43,4),(s*33,28,-44,9),(s*34,18,-56,7),
                   (s*34,7,-69,6),(s*34,5,-69,2)],T('hedge'),12,3)
        paw(part(r,shin,'foot',(s*34,6,-69)),s*34,-69,6,23,8,'hog')
        arm=r.part('arm'+side,(s*25,46,31))
        cord(arm,[(s*25,53,33,9),(s*25,46,31,14),(s*26,34,24,11),
                  (s*27,26,21,8),(s*27,22,21,3)],T('hedge'),14,3)
        fore=part(r,arm,'fore',(s*27,26,21))
        cord(fore,[(s*27,31,19,6),(s*27,26,21,9),(s*28,15,32,6),
                   (s*28,6,43,5),(s*28,4,43,2)],T('hedge'),12,3)
        paw(part(r,fore,'foot',(s*28,6,43)),s*28,43,6,18,7,'hog')
    return r.metres()

if __name__=='__main__':
    paint()
    for name,fn in [('redFox',fox),('europeanRabbit',rabbit),('hedgehog',hog)]:
        build(name,fn)
