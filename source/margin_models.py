"""Field-margin species. Dimensions in millimetres before final export."""
import math
import numpy as np
from PIL import Image
from models import BUILD,compress,export,unit,Mesh
from yard_detail import Rig,loft,ellipsoid,cord,surface,mouse
from yard_coats import paint as base_atlas,uv

def paint():
    # Keep the mouse rig's paw, whisker and eye UVs. The avian panels are unique to this pair.
    atlas=base_atlas(return_pixels=True)
    rng=np.random.default_rng(74116)
    y,x=np.indices((512,512),dtype='f')
    x=(x/512-.022)/.956
    y=(y/512-.022)/.956
    def noise(w,h):
        return np.asarray(Image.fromarray(rng.normal(size=(h,w)).astype('f')).resize((512,512),Image.Resampling.BICUBIC))
    def rgb(s):return np.array(list(bytes.fromhex(s)),dtype='f')
    def mix(a,b,t):return a+(b-a)*np.clip(t,0,1)[...,None]
    def step(x,c,w):return np.clip(.5+(x-c)/w,0,1)
    for i in range(14):
        fine=noise(512,512)
        n=noise(29,435)
        z=noise(30,32)
        v=y+.013*n+.008*z
        u=x+.013*z+.005*fine
        grain=6*fine+6*n+3*z
        if i<2:
            c=mix(rgb('4d3826'),rgb('996334'),step(v,.28,.49))
            c=mix(c,rgb('d7a360'),step(v,.51,.33))
            border=.612+.044*np.sin(5*x) if not i else .61-.123*x
            c=mix(c,rgb('efe8d5'),step(v,border,.062))
            if i==1:
                c=mix(c,rgb('64442d'),.77*np.exp(-((x-.636)/.137)**2-((v-.425)/.104)**2))
                c=mix(c,rgb('d5aa95'),step(x,.84,.25)*step(y,.36,.15))
            grain=10*n+9*fine+7*noise(88,246)+8*noise(18,492)+6*z
        elif i==2:
            c=mix(rgb('754840'),rgb('ce917c'),step(x,.35,.65))
            c=mix(c,rgb('765138'),step(x,.92,.135))
            grain=4*fine+4*z+np.sin(60*y+5*z)*3
        elif i==3:
            c=mix(rgb('80503a'),rgb('d5aa8b'),step(v,.55,.2))
            grain=3*fine+np.sin(2*math.pi*138*x)*7
        elif i in (4,5):
            # Rufous mantle grading into the white breast.
            c=mix(rgb('a5794e'),rgb('deb77b'),.5+.2*z+.21*noise(9,8))
            c=mix(c,rgb('918985'),step(noise(24,19)+z*.35,.23,1.12))
            c=mix(c,rgb('523f32'),step(noise(92,39),1.9,.46))
            c=mix(c,rgb('faf5e9'),step(v,.31 if i==4 else .41,.21))
            c=mix(c,rgb('5e4a39'),step(noise(100,110),2.13,.4)*.64)
        elif i in (6,7):
            c=mix(rgb('eedecd'),rgb('fffcf0'),step(x,.28,.79))
            c=mix(c,rgb('cd9661'),step(u,.83,.21))
            c=mix(c,rgb('62402d'),step(u,.932,.047))
            c=mix(c,rgb('c4a387'),step(u,.99,.021))
            if i==7:c=mix(rgb('efe3cf'),rgb('fffdf8'),x)
            else:
                angle=np.pi*y
                dx=59*x*np.sin(angle)*(1+.21*np.cos(angle))
                dy=57*x*np.cos(angle)
                ring=np.hypot((dx-22)/14,(dy-7)/16)
                c=mix(c,rgb('75543a'),.68*np.exp(-ring**2*.61)*(.88+.12*n))
                c=mix(c,rgb('392a23'),.94*np.exp(-ring**2*1.8))
                c=mix(c,rgb('ba9274'),.6*np.exp(-((dx-6)/4.6)**2-((dy+4)/17)**2))
            grain=fine*4+n*6
        elif i in (8,9,10,11):
            edge=abs(2*y-1)
            if i==9:
                c=mix(rgb('fdfaf1'),rgb('d9cdba'),x*.45+edge*.23)
                c=mix(c,rgb('af9680'),.28*step(np.sin(u*30+edge*1.9),.82,.24)*step(x,.48,.25))
            elif i==8:
                c=mix(rgb('b98e65'),rgb('efcea1'),.55+.17*z+.29*edge)
                c=mix(c,rgb('766456'),.75*step(np.sin(x*28+edge*1.53+.22*z),.68,.32)*step(x,.36,.18))
            else:
                c=mix(rgb('c38b4d'),rgb('ecc78c'),.59+.13*z)
                c=mix(c,rgb('8f8a83'),step(u-.12*z,.43 if i==10 else .52,.21))
                c=mix(c,rgb('594631'),.68*step(noise(38,15),1.42,.32))
                d=np.hypot((x-.72)*1.57,y-.5)
                c=mix(c,rgb('48372b'),1-step(d,.088,.017))
                c=mix(c,rgb('faf4e8'),1-step(np.hypot((x-.737)*1.7,y-.5),.049,.018))
            c=mix(c,rgb('e6d0a9'),1-step(edge,.035,.017))
            grain=3*fine+2*z+4*np.sin(320*(x-.094*edge))
        elif i==12:
            c=mix(rgb('e4c6a6'),rgb('a77952'),y)
        else:
            c=mix(rgb('806044'),rgb('4b3626'),x)
        atlas[i//4*512:i//4*512+512,i%4*512:i%4*512+512]=np.clip(c+grain[...,None],0,255)
    Image.fromarray(atlas).save(BUILD/'marginCoats_diffuse.png')
    compress('marginCoats_diffuse')

def fuzz(m,count,length,seed):
    rng=np.random.default_rng(seed)
    faces=len(m.t)
    for _ in range(count):
        tri=m.t[rng.integers(0,faces)]
        pts=[m.v[j] for j in tri]
        n=unit(sum(p[1] for p in pts))
        if n[1]<-.32:continue
        p=rng.dirichlet([1,1,1])@np.array([q[0] for q in pts])
        size=rng.uniform(.43,1.1)*length
        direction=unit(np.array([0,-.27,-1])+n*.61+rng.normal(0,.13,3))
        side=unit(np.cross(direction,n))*size*.052
        start=len(m.v)
        tex=pts[0][2]
        for a,b in ((p-side-n*.04*size,0),(p+side-n*.04*size,.002),(p+direction*size,.004)):
            m.v.append((a,n,(tex[0]+b,tex[1]+b*.15)))
        m.t.extend([(start,start+1,start+2),(start,start+2,start+1)])

def wood_mouse():
    parts=mouse(wood=True)
    fuzz(parts[0],1860,.0021,712)
    for leg in parts[2:6]:
        for i,(p,n,(x,y)) in enumerate(leg.v):
            if x<.25 and y>.75:
                leg.v[i]=(p,n,(x,.753+.074*(y-.75)/.25))
    # Finer tapering whiskers above the eye.
    h=parts[1]
    for s in [-1,1]:
        for j in range(3):
            cord(h,[(s*.007,.011,.032,.000085),(s*.012,.014+j*.001,.035,.000056),
                    (s*.019,.017+j*.001,.038-j*.004,.000019)],'whisker',4,2)
    return parts

def feather(m,start,end,width,colour,under='quill',camber=4):
    d=np.array(end)-start
    a=unit(np.cross(d,[0,1,0]))
    b=unit(np.cross(a,d))
    panels=[]
    phi=np.linspace(0,math.tau,9)
    for t,w in ((0,.29),(.23,.81),(.52,1),(.78,.98),(.92,.83),(.98,.51),(1,.07)):
        c=start+d*t+4*t*(1-t)*b*camber
        panels.append([c+a*math.cos(p)*w*width+b*w*width*(.087*math.sin(p)-.094*math.cos(p)**2) for p in phi])
    shell=np.array(panels)
    surface(m,shell[:,:5],colour,b,False)
    surface(m,shell[:,4:],under,-b,False)

def owl():
    r=Rig()
    body=r.body
    loft(body,[(-134,-4,3,4),(-108,-1,30,25),(-68,1,43,40),(-24,-1,54,51),
               (33,0,59,60),(68,4,55,53),(101,11,39,43),(123,11,12,16)],'cock',32)
    fuzz(body,1180,7.1,545)
    tail=r.part('tail',(0,3,-101))
    for i in range(12):
        f=2*i/11-1
        feather(tail,(f*22,2,-80),(f*63,7-3*abs(f),-193+15*f*f),14,'wing')
    h=r.part('head',(0,16,104))
    loft(h,[(44,15,14,21),(66,19,44,43),(96,18,60,59),(119,17,62,61),
            (137,15,55,54),(148,13,40,44),(152,14,3,5)],'cap',36)
    # Heart-shaped facial disc, tapered chin and ochre ruff.
    rings=[]
    for f in np.linspace(.002,1,27):
        ring=[]
        for a in np.linspace(0,math.tau,85):
            s,c=math.sin(a),math.cos(a)
            x=f*59*s*(1+.21*c)
            y=14+f*(57*c-19*max(0,c)*math.exp(-(s/.235)**2))
            z=166-26*f**3+6*math.exp(-(x/9)**2)-4*math.exp(-((abs(x)-23)/13)**2-((y-22)/15)**2)
            ring.append((x,y,z))
        rings.append(ring)
    surface(h,rings,'hen',[0,0,1])
    for s in (-1,1):
        # Small deep-set eyes, shaded socket and highlight.
        for key,x,y,z,rx,ry,rz in [('rim',23,22,160,9.6,10.35,4.15),
            ('iris',23,21.7,161,8.82,9.8,5.14),('pupil',23,21.7,162.4,7.94,9.05,4.63),
            ('glint',21.12,25.23,166.45,.77,.84,.71)]:
            ellipsoid(h,(s*x,y,z),(rx,ry,rz),key,10,18)
        for j in range(12):
            f=j/11
            feather(h,(s*3,18-6*f,169.1),(s*(6+6*f),4-11*f,169-2*f),1.3,'brow','brow',.6)
    cord(h,[(0,9,168,4.8),(0,3,172,5.65),(0,-4,174.2,4.32),(0,-12,174,2.2),
            (0,-17,170,.33)],'beak',14,3,.79)
    feet=r.part('feet',(0,-24,-53))
    for s,side in [(-1,'L'),(1,'R')]:
        cord(feet,[(s*23,-20,-29,13),(s*24,-32,-64,13),(s*21,-33,-90,9),(s*22,-24,-118,6)],'brow',10)
        for i in [-1,0,1]:
            x=s*(22+i*4)
            cord(feet,[(s*22,-24,-113,3.8),(x,-24,-125,2.5),(x,-28,-133,1.8)],'beak',7)
            cord(feet,[(x,-27,-131,2.05),(x,-32,-135,1.6),(x,-36,-132,.35)],'feet',6)
        arm=r.part('arm'+side,(s*40,18,44))
        hand=Mesh('hand',arm,np.array([s*224,25,66])-arm.origin)
        r.parts.append(hand)
        # A broad rounded wing, with a series of barred flight feathers.
        for i in range(16):
            t=i/15
            feather(arm,(s*(33+186*t),20+6*t,56+13*t),
                    (s*(42+217*t),5+13*t,-115+7*t-21*math.sin(t*math.pi)),17.5,'wing',camber=7)
        for i,(x,z) in enumerate([(263,-104),(292,-97),(321,-87),(353,-75),(384,-59),
                              (413,-38),(434,-13),(447,12),(445,33),(422,56),(385,73),(344,81)]):
            feather(hand,(s*(202+i*4),23+i*.66,41+i*3.7),(s*x,11+i, z),19.5,'wing',camber=6)
        # Small overlapping coverts break up the saddle and leading edge.
        for row in range(3):
            for i in range(20-row*2):
                t=i/(19-2*row)
                x=30+197*t
                y=22+t*7+(8+row*3)+1.7*math.sin(i*1.7)
                feather(arm,(s*x,y,68+16*t),(s*(x+11+18*t),y-6,-58+row*44+11*t+5*math.sin(i*2.1)),
                        12.7,'bar' if row==0 else 'flank','quill',5)
            for i in range(14):
                t=i/13
                y=28+(7+row*2.3)
                feather(hand,(s*(215+81*t),y,47+39*t),
                        (s*(234+(140-29*row)*t),y-6,-36+37*row+(93-35*row)*t+4*math.sin(i*2)),
                        13,'bar' if row==0 else 'flank','quill',5)
        cord(arm,[(s*21,21,51,16),(s*85,23,69,19),(s*150,26,73,17),(s*210,30,80,14),
                  (s*238,29,77,10)],'cap',14,3)
        cord(hand,[(s*206,28,73,14),(s*252,32,82,12),(s*319,29,83,9),
                   (s*377,24,73,5),(s*407,23,61,.3)],'cap',12,3)
    return r.metres()

def generate():
    export(wood_mouse(),'woodMouse','marginCoats_diffuse')
    export(owl(),'barnOwl','marginCoats_diffuse')

if __name__=='__main__':
    paint()
    generate()
