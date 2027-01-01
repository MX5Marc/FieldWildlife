"""Original field insect models. Author in mm, convert to metres at export."""
import math
import numpy as np
from PIL import Image
from models import BUILD,export,compress,unit
from yard_detail import Rig,surface,ellipsoid,cord,loft,stations

tiles=['fore','back','beeFore','foreUnder','backUnder','beeBack']
colours={'cuticle':'271f18','eye':'120f0d','glint':'c3b797','joint':'413227',
         'hair':'774f2d','felt':'432f21','light':'b89869','cream':'dab786',
         'black':'181416','charcoal':'2d2521','gold':'b97716','honey':'efb747',
         'pale':'e5c787','warm':'c79955','mouth':'553c22','yellow':'dda12b'}
def tile(name):
    if name in tiles:
        k=tiles.index(name)
        return lambda u,v:((k%3*680+16+648*u)/2048,1-(k//3*768+16+736*v)/2048)
    k=list(colours).index(name)
    return lambda u,v: ((k%8*256+56+144*u)/2048,1-(1536+k//8*256+56+144*v)/2048)

def paint():
    rng=np.random.default_rng(253)
    def rgb(code):return np.array(list(bytes.fromhex(code)),dtype='f')
    def mix(a,b,t):return a+(b-a)*np.clip(t,0,1)[...,None]
    def smooth(x,w):return np.clip(.5+x/w,0,1)
    def noise(w,h,sz=(680,768)):
        return np.asarray(Image.fromarray(rng.standard_normal((h,w)).astype('f')).resize(sz,Image.Resampling.BICUBIC))
    tex=np.full((2048,2048,4),255,dtype=np.uint8)
    yy,xx=np.indices((768,680),dtype='f')
    u,v=(xx-16)/648,(yy-16)/736
    for k,name in enumerate(tiles):
        front='fore' in name
        lower='Under' in name
        fine=noise(575,701)
        streak=noise(41,608)
        cloud=noise(18,22)
        cells=u+.006*cloud+.012*np.cos(2*math.pi*(8 if front else 10)*v)
        alpha=np.ones_like(u)*255
        if name.startswith('bee'):
            # Smoke-tinted transparent membrane with radial and cross veins.
            a=10*u+6*v+1.6*cloud*.12
            c=mix(rgb('948e80'),rgb('c3cbd6'),.41+.33*np.cos(a)+.23*streak)
            c=mix(c,rgb('e2c1a5'),.25+.23*np.sin(a*.67))
            alpha=65+19*np.sin(2*a)+7*streak
            links=[[(0,.12),(.61,.095),(.92,.13),(1,.16)],[(0,.37),(.48,.31),(.79,.24),(.97,.35)],
                   [(.48,.31),(.7,.47),(.99,.60)],[(.0,.67),(.37,.64),(.62,.71),(.97,.79)],
                   [(.37,.64),(.50,.84),(.95,.98)],[(.0,.88),(.50,.84)],[(.61,.095),(.55,.29)],
                   [(.37,.64),(.48,.31)],[(.72,.48),(.79,.24)],[(.62,.71),(.70,.47)],
                   [(.84,.54),(.89,.315)],[(.55,.36),(.71,.14)]]
            if name=='beeBack':links=links[:5]+links[7:9]
            d=np.minimum(np.minimum(v*.47,(1-v)*.6),np.minimum(1-u,u))
            for path in links:
                for (x,y),(a,b) in zip(path,path[1:]):
                    dx,dy=a-x,(b-y)*.49
                    t=np.clip(((u-x)*dx+(v-y)*dy*.49)/(dx*dx+dy*dy),0,1)
                    d=np.minimum(d,np.hypot(u-x-t*dx,(v-y)*.49-t*dy))
            vein=1-smooth(d-(.0028+.004*(1-u)),.0025)
            c=mix(c,rgb('473421'),vein)
            alpha=np.maximum(alpha,230*vein)
            grain=fine*2
        else:
            # Rows of overlapping scales, a darker submarginal band and a pale fringe.
            c=mix(rgb('432b20'),rgb('795137'),.29+.54*u+cloud*.076)
            if lower:
                c=mix(rgb('84603e'),rgb('ba915d'),.45+.14*cloud+.12*streak)
                if not front:
                    c=mix(c,rgb('59422c'),(1-smooth(cells-.57+.033*np.sin(v*16),.035))*.58)
                    c=mix(c,rgb('c3af84'),np.exp(-((cells-.648+.033*np.sin(v*16))/.075)**2)*.71)
            if front:
                patch=((cells-.67-.046*np.cos(v*10))/(.228 if not lower else .34))**2+((v-.413)/.429)**2
                c=mix(c,rgb('c17832' if not lower else 'd9934c'),(1-smooth(patch-1,.49))*(.92+.1*cloud))
                c=mix(c,rgb('452d1f' if not lower else '946d46'),(1-smooth(u-.28,.35))*.85)
            else:
                c=mix(c,rgb('593727'),.35*np.exp(-((cells-.83)/.034)**2))
            n=8 if front else 10
            p=v*n+.1*np.sin(u*6+v*3)
            veins=np.exp(-(np.sin(math.pi*p)/.083)**2)*smooth(u-.24,.23)
            c=mix(c,rgb('352419'),veins*(.33 if lower else .61))
            c=mix(c,rgb('412e22'),.55*np.exp(-((u-.95)/.021)**2))
            c=mix(c,rgb('d4b283'),smooth(u-.979,.01)*(.76+.12*np.sin(p*3)))
            if front:
                d=np.hypot((u-.797)*23,(v-.215)*19)
                c=mix(c,rgb('cf8c45'),1-smooth(d-2.52,.86))
                c=mix(c,rgb('221a18'),1-smooth(d-1.91,.17))
                c=mix(c,rgb('0d0c0f'),1-smooth(d-1.53,.28))
                c=mix(c,rgb('fff7df'),1-smooth(np.hypot((u-.81)*23,(v-.214)*19)-.42,.1))
            grain=9*fine+streak*7+noise(86,180)*5+3*np.sin(u*660+np.sin(v*772))
            if lower:grain+=noise(144,289)*6
        x,y=(k%3)*680,(k//3)*768
        tex[y:y+768,x:x+680,:3]=np.clip(c+grain[...,None],0,255)
        tex[y:y+768,x:x+680,3]=np.clip(alpha,0,255)
    for k,code in enumerate(colours.values()):
        x,y=k%8*256,1536+k//8*256
        grain=noise(44,232,(256,256))*6+noise(220,220,(256,256))*5
        tex[y:y+256,x:x+256,:3]=np.clip(rgb(code)+grain[...,None],0,255)
    Image.fromarray(tex).save(BUILD/'insectWings_diffuse.png')
    compress('insectWings_diffuse')

def shell(m,center,radii,colour,n=10):
    ellipsoid(m,center,radii,tile(colour),n,n*2)

def pile(m,center,radii,palette,count,seed,length):
    rng=np.random.default_rng(seed)
    for _ in range(count):
        vec=unit(rng.normal(size=3))
        pt=center+vec*radii
        normal=unit(vec/radii)
        strand=unit(normal*.76+[0,.11,-.57]+rng.normal(0,.25,3))
        w=unit(np.cross(strand,rng.normal(size=3)))*rng.uniform(.013,.047)
        base=pt-normal*.11-m.origin
        end=base+strand*length*rng.uniform(.65,1.65)
        k=len(m.v)
        uv=tile(rng.choice(palette))
        for v,a,b in [(base-w,.32,.1),(base+w,.68,.1),(end,.5,.9)]:
            m.v.append((v,normal,uv(a,b)))
        m.t.append((k,k+1,k+2))
        m.t.append((k+2,k+1,k))

def wing(m,s,bee,front):
    # Radial coordinates originate at the wing hinge. Offset the rear panel below the forewing.
    if bee:
        outline=[(14.8,2.1),(16.4,1.62),(16.8,.27),(16.2,-1.18),(15,-2.41),(13.5,-3.2),(10.6,-3.85)] if front else [
            (11.98,-1),(12.8,-2.1),(12.2,-3.72),(10.5,-4.85),(8.25,-5.81),(6.2,-5.9),(4.2,-5.3)]
    else:
        outline=[(22.7,13.52),(24.55,12.77),(24.8,10.08),(24.38,7.46),(23.45,4.7),
                 (22.23,2.2),(20.7,.2),(18.4,-1.72),(16,-3.38),(13.6,-4.85)] if front else [
                 (18.4,3.2),(20.7,.15),(20.84,-3.6),(19.7,-7.47),(17.1,-10.95),
                 (13.83,-13.28),(10.34,-14.61),(7.48,-14.82),(5.5,-14.14),(3.8,-12.43)]
    edge=np.array(list(stations(outline,3 if bee else 4)))
    v=np.linspace(0,1,len(edge))
    if not bee:edge[:,0]+=.108*np.sin(math.pi*v*(16 if front else 20))
    base=2.28 if bee else 1.04
    rings=[]
    for u in np.linspace(0,1,10 if bee else 14):
        x=(1-u)*base+u*edge[:,0]
        z0=(2-v*2.35 if front else .35-v*2.65) if bee else (4.18-v*3.9 if front else 1.1-v*4.86)
        z=(1-u)*z0+u*edge[:,1]+(1-v)*math.sin(math.pi*u)*(.68 if bee else 2.14)
        y=(2.74 if bee else .38)+(.12 if front else -.23)+.24*np.sin(v*3.14)+.41*u*u-.395*u
        y+=.019*np.sin(v*math.pi*16)*u
        rings.append(np.column_stack((s*x,y,z)))
    name=('beeFore' if front else 'beeBack') if bee else ('fore' if front else 'back')
    for sign in [1,-1]:
        panel=np.array(rings)+[0,sign*.008,0]
        surface(m,panel,tile(name if bee or sign==1 else name+'Under'),[0,sign,0],False)
    if not bee:
        for j in range(85):
            t=j/85
            p=(len(edge)-1)*t
            i=int(p)
            a,b=[row[i]+(row[i+1]-row[i])*(p-i) for row in rings[-2:]]
            n=np.array([0.,1.,0.])
            d=unit(b-a)
            w=np.cross(n,d)*.068
            k=len(m.v)
            for point,uv in [(b-w,.16),(b+w,.31),(b+d*(.19+.12*math.sin(72*t)),.82)]:
                m.v.append((point-m.origin,n,tile('light')(uv,uv)))
            m.t.extend([(k,k+1,k+2),(k,k+2,k+1)])

def insect(bee):
    r=Rig()
    body=r.body
    if bee:
        # Continuous abdominal contour, with buff pile at the tip and a gold band.
        shell(body,(0,.2,-5.14),(4.04,3.79,5.46),'black',14)
        rng=np.random.default_rng(1593)
        # Duplicate vertices on colour changes so UV interpolation never
        # crosses unrelated swatches in the shared atlas.
        vertices,faces=body.v,body.t
        body.v,body.t=[],[]
        for tri in faces:
            cx,cy,cz=np.mean([vertices[index][0] for index in tri],axis=0)
            key='warm' if cz<-8.04 else ('gold' if -6.13<cz<-4.09 and cy>-1.4 else 'black')
            offset=len(body.v)
            for index in tri:
                p,n,_=vertices[index]
                body.v.append((p,n,tile(key)(.5+p[0]*.064,.5+p[2]*.04)))
            body.t.append((offset,offset+1,offset+2))
        for i in range(6300):
            v=unit(rng.normal(size=3))
            p=np.array([0,.2,-5.14])+v*[4.04,3.79,5.46]
            n=unit(v/[4.04,3.79,5.46])
            edge=p[2]+rng.normal(0,.12)
            col=rng.choice(['pale','cream','warm','pale']) if edge<-8.04 else (
                rng.choice(['honey','gold','yellow','gold']) if -6.13<edge<-4.09 and v[1]>-.45 else rng.choice(['black','charcoal','black']))
            strand=unit(n*.58+[0,.1,-.68]+rng.normal(0,.18,3))
            w=unit(np.cross(strand,rng.normal(size=3)))*rng.uniform(.021,.059)
            k=len(body.v)
            start=p-n*.078
            for q,u,vv in ((start-w,.32,.15),(start+w,.68,.15),(start+strand*rng.uniform(.42,.95),.5,.88)):
                body.v.append((q,n,tile(col)(u,vv)))
            body.t.extend([(k,k+1,k+2),(k+2,k+1,k)])
        shell(body,(0,.78,2.21),(4,4.03,4.24),'black',14)
        pile(body,(0,.78,2.21),(4,4.03,4.24),['black','charcoal','black'],3180,89,.73)
        shell(body,(0,.77,4.22),(3.59,3.72,1.67),'gold',11)
        pile(body,(0,.77,4.22),(3.61,3.75,1.67),['honey','gold','yellow','warm'],2670,934,.62)
        shell(body,(0,-.26,6.86),(3.23,3.19,2.78),'black',14)
        pile(body,(0,-.26,6.86),(3.23,3.19,2.78),['black','charcoal'],590,116,.51)
        cord(body,[(0,-1.2,8,.73),(0,-2.83,9.1,.53),(0,-4.3,8.95,.23),(0,-4.8,8.56,.065)],tile('mouth'),8)
    else:
        loft(body,[(-10,-.47,.13,.13),(-8.1,-.28,.68,.68),(-4,-.2,.94,.92),
                   (0,0,1.05,1.07),(3,.16,1.16,1.19),(4.5,0,.73,.7)],tile('felt'),15)
        shell(body,(0,.15,2),(1.39,1.52,2.76),'felt')
        pile(body,(0,.15,2),(1.44,1.53,2.78),['felt','hair','joint','light'],1020,34,.54)
        pile(body,(0,-.15,-3.3),(.95,.98,4.56),['hair','light','felt'],560,93,.32)
        shell(body,(0,.11,5.18),(1.32,1.3,1.17),'hair')
        spiral=[(0,-1.01+.54*math.sin(t),6.29+.54*math.cos(t),.102) for t in np.linspace(0,6,12)]
        cord(body,[(0,0,5.85,.2)]+spiral,tile('joint'),6,2)
    for s,side in [(-1,'L'),(1,'R')]:
        wingNode=r.part('wing'+side,(s*2.28,2.74,1.72) if bee else (s*1.04,.38,2.57))
        for front in (True,False):wing(wingNode,s,bee,front)
        if bee:
            shell(body,(s*2.54,-.32,7.83),(.995,2.15,1.38),'eye',11)
            shell(body,(s*2.8,.5,9.04),(.115,.15,.113),'light',5)
            antenna=[(s*.88,.03,9.32,.23),(s*1.3,.84,10.77,.196),(s*2.2,1.65,11.84,.201),
                     (s*3.6,1.1,12.34,.18),(s*4.72,-.14,12.48,.115)]
        else:
            shell(body,(s*1.06,.05,5.48),(.67,.814,.695),'eye')
            shell(body,(s*1.4,.32,6.01),(.07,.085,.06),'glint',4)
            antenna=[(s*.56,.86,5.56,.105),(s*1.36,1.82,8,.08),(s*3.24,2.91,11,.071),
                     (s*4.74,3.13,14,.10),(s*5.3,3,15.87,.232),(s*5.4,2.98,16.46,.06)]
        cord(body,antenna,tile('cuticle'),7)
        for i in range(3):
            if bee:
                z=4.17-2.15*i
                j=1-i
                chain=[(s*2.12,-1.07,z,.38),(s*3.31,-2.59,z+.84*j,.44),
                       (s*3.88,-3.42,z+1.87*j,.27),(s*4.18,-4.14,z+2.8*j-.32,.33 if i<2 else .6),
                       (s*4.39,-4.98,z+4.2*j-.62,.31 if i<2 else .66),
                       (s*4.42,-5.12,z+4.41*j-.71,.19),(s*4.26,-5.47,z+4.91*j-1.08,.21),
                       (s*4.29,-5.69,z+5.28*j-1.33,.125),(s*4.15,-5.91,z+5.6*j-1.74,.093)]
                for t in [-1,1]:
                    cord(body,[chain[-1],(s*4.15+t*.07,-6.08,z+5.67*j-1.77,.079),
                               (s*4.07+t*.1,-6.06,z+5.68*j-1.9,.025)],tile('cuticle'),5,2)
            else:
                z=3.52-1.39*i
                j=1-i
                chain=[(s*.65,-.43,z,.149),(s*1.37,-1.77,z+.62*j,.156),
                       (s*1.67,-2.54,z+2*j,.106),(s*1.72,-3.89,z+2.41*j-1.47,.088),
                       (s*2.32,-4.18,z+2.57*j-2.36,.042)]
                if i==0:chain=[(x*.79,y*.65,z+.37,w) for x,y,z,w in chain]
            cord(body,chain,tile('joint' if bee else 'felt'),7,3)
    return r.metres()

def worker():
    # Apis mellifera. Shorter pile and a much narrower waist than Bombus.
    r=Rig()
    body=r.body
    # Abdominal contours from the tip forward. Slightly overlapping tergites
    # with warm basal plates, narrow dark rims and pale fringes.
    tail=[(-7.12,-.69,.04),(-6.43,-.6,.89),(-5.46,-.38,1.51),
          (-4.3,-.16,1.91),(-3.09,.03,2.02),(-1.88,.16,1.84),(-.36,.09,.64)]
    rng=np.random.default_rng(5911)
    for j,(rear,fore) in enumerate(zip(tail,tail[1:])):
        def ring(t,extra=0):
            z,y,w=(1-t)*np.array(rear)+t*np.array(fore)
            w=max(.025,w+extra+.078*math.sin(math.pi*t))
            return z,y,w,.87*w
        for start,end,col in [(-.018,.34,'cuticle'),(.34,1.017,['black','joint','hair','gold','gold','hair'][j])]:
            loft(body,[ring(start),ring(.5*(start+end),.039),ring(end)],tile(col),28,2)
        if j>0:
            loft(body,[ring(0,.017),ring(.085,.065),ring(.128,.04)],tile('light'),28,2)
            for a in rng.uniform(0,math.pi*2,152):
                z,y,w,h=ring(rng.uniform(.08,.22),.067)
                n=np.array([math.sin(a),math.cos(a),0])
                pt=np.array([n[0]*w,y+n[1]*h,z])
                side=np.array([n[1],-n[0],0])*.023
                idx=len(body.v)
                uv=tile(rng.choice(['light','cream','warm','hair']))
                for q in (pt-side,pt+side,pt+n*.061-[0,0,rng.uniform(.13,.31)]):
                    body.v.append((q,n,uv(.5,.6)))
                body.t.extend([(idx,idx+1,idx+2),(idx+2,idx+1,idx)])
    shell(body,(0,.4,1.42),(2.03,2.04,2.47),'felt',13)
    pile(body,(0,.4,1.42),(2.04,2.04,2.47),['hair','light','warm','felt','hair'],2900,274,.484)
    shell(body,(0,-.07,4.35),(1.78,1.95,1.42),'cuticle',12)
    pile(body,(0,-.07,4.35),(1.78,1.95,1.42),['joint','hair','light','black'],650,323,.33)
    cord(body,[(0,-1,5,.45),(0,-1.76,5.51,.31),(0,-2.13,5,.16),(0,-2.23,4.21,.06)],tile('joint'),7)
    for s,side in [(-1,'L'),(1,'R')]:
        node=r.part('wing'+side,(s*2.28,2.74,1.72))
        for front in (True,False):wing(node,s,True,front)
        node.origin=node.origin*.65
        node.pos=node.pos*.65
        node.v=[(p*.65,n,t) for p,n,t in node.v]
        shell(body,(s*1.42,.12,4.84),(.63,1.46,.85),'eye',12)
        shell(body,(s*1.69,.74,5.51),(.056,.073,.064),'light',5)
        cord(body,[(s*.47,.15,5.64,.122),(s*.85,1.01,6.37,.11),(s*1.09,1.37,6.74,.1),
                   (s*1.94,1.2,7.19,.112),(s*2.65,.29,7.57,.09),(s*2.82,-.38,7.67,.066)],tile('cuticle'),7)
        for i in range(3):
            z,j=2.63-i*1.24,1-i
            chain=[(s*1.04,-.71,z,.22),(s*1.85,-1.42,z+j*.96,.219),
                   (s*2.16,-1.99,z+j*1.55,.132),(s*2.36,-2.57,z+j*2.04-.38,.23 if i<2 else .4),
                   (s*2.54,-2.83,z+j*2.5-1.18,.14 if i<2 else .34),
                   (s*2.49,-3.27,z+j*2.82-1.66,.11),(s*2.38,-3.39,z+j*3.02-2.1,.084),
                   (s*2.31,-3.4,z+j*3.21-2.55,.046)]
            cord(body,chain,tile('joint'),7,3)
            if i==2:
                shell(body,(s*2.71,-2.64,-2.78),(.42,.54,.68),'yellow',9)
                pile(body,(s*2.71,-2.64,-2.78),(.42,.54,.68),['honey','gold','yellow'],208,131,.17)
    return r.metres()

if __name__=='__main__':
    paint()
    export(insect(False),'meadowBrown','insectWings_diffuse')
    export(insect(True),'buffTailedBumblebee','insectWings_diffuse',('wingL','wingR'))
    export(worker(),'honeybeeWorker','insectWings_diffuse',('wingL','wingR'))
