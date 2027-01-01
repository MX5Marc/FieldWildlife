"""Original Buteo buteo, intermediate brown morph. Millimetres, +Z forward."""
import math
import numpy as np
from PIL import Image
from models import BUILD, Mesh, export, compress, unit
from yard_detail import Rig, cord, loft, ellipsoid, surface, feather

tiles='mantle hood cover cinnamon primary secondary hand under bib bars tail pants gold horn iris pupil'.split()
def uv(name):
    i=tiles.index(name)
    return lambda u,v:((i%4+.024+.952*u)/4,1-(i//4+.024+.952*v)/4)

def paint():
    rng=np.random.default_rng(6845)
    v,u=np.mgrid[-.025:1.025:512j,-.025:1.025:512j].astype('f')
    out=np.empty((2048,2048,3),dtype='uint8')
    def rgb(h):return np.array(list(bytes.fromhex(h)),dtype='f')
    def blend(a,b,f):return a+(b-a)*np.clip(f,0,1)[...,None]
    def noise(w,h):return np.asarray(Image.fromarray(rng.normal(0,1,(h,w)).astype('f')).resize((512,512),Image.Resampling.BICUBIC))
    for i,name in enumerate(tiles):
        fine=noise(512,512)
        clouds=noise(23,31)
        wav=noise(7,10)
        q=u+.006*wav
        x=abs(2*v-1)
        grain=3*fine+4*clouds+3*wav
        if name in ('mantle','hood','pants','bib'):
            t=v+(q-.5)*.05+.009*clouds
            rows=(t*14)%1-.5
            arc=q*14+2.3*rows**2+.32*wav
            barb=np.cos(arc*6.28)**3
            white=np.clip(1-abs(q-.59)*6,0,1)*np.clip(1-abs(v-1)*3.6,0,1) if name=='mantle' else 0
            fleck=np.clip((barb-.1)*1.25+(.13*clouds),0,1)
            if name=='hood':
                c=blend(rgb('36291f'),rgb('846348'),(.2+.15*clouds+.39*fleck))
                c=blend(c,rgb('cdb58e'),np.clip((v-.75)*5,0,1)*np.clip((q-.34)*2,0,1)*.74)
            elif name=='bib':
                c=blend(rgb('e0cca5'),rgb('573729'),fleck+.25*clouds)
            else:
                c=blend(rgb('422e21'),rgb('896246'),.16+.55*fleck+.18*clouds)
                if name=='mantle':
                    c=blend(c,rgb('e9d8b8'),white*1.6+np.clip(v-.45,0,1)*fleck*.76)
                else:c=blend(c,rgb('dbb996'),.62*fleck)
            grain+=noise(48,354)*6
        elif i<12:
            stripes=.5+.5*np.cos((q*7.35-.16*x+.055*wav)*math.tau)
            edge=np.clip((q-.91)*21,0,1)
            if name in ('primary','hand','secondary','tail','bars'):
                c=blend(rgb('735c4a'),rgb('aa9681'),u*.8)
                if name in ('hand','bars'):c=blend(rgb('f0e8d8'),rgb('d4c8b4'),u)
                if name=='tail':c=blend(rgb('aa8c6c'),rgb('d3c4ab'),x*.4)
                c=blend(c,rgb('3a302b'),stripes**5*(.72 if name in ('tail','bars') else .49))
                c=blend(c,rgb('251f21'),np.clip((q-(.68 if name in ('primary','hand') else .825))*16,0,1))
                c=blend(c,rgb('c5b6a1'),np.clip((q-.964)*62,0,1)*.64)
            else:
                c=blend(rgb('35271f') if name!='cinnamon' else rgb('4c3423'),rgb('906c4d'),q*.56+.08*clouds)
                if name=='under':
                    c=blend(rgb('6c4b36'),rgb('e0ccb0'),stripes**3+.19*clouds)
                c=blend(c,rgb('b69267'),edge*.49+np.maximum(0,x-.84)*1.52)
            c=blend(c,rgb('d8c59e'),np.clip(1-abs(x)*57,0,1)*.39)
            grain+=np.sin(360*q-67*x+wav*3)*5+noise(144,84)*4
        else:
            c=rgb(['dda535','313031','b68032','120e0e'][i-12])
            grain*=.45
        j,k=i%4*512,i//4*512
        out[k:k+512,j:j+512]=np.clip(c+grain[...,None],0,255)
    Image.fromarray(out).save(BUILD/'buzzardPlumage_diffuse.png')
    compress('buzzardPlumage_diffuse')

def quill(m,start,end,w,upper,lower,arch=6,finger=False):
    d=np.array(end)-start
    transverse=unit(np.cross(d,[0,1,0]))
    up=unit(np.cross(transverse,d))
    grid=[]
    for f,width in ((0,.27),(.22,.87),(.48,1),(.68,.85 if finger else .98),
                    (.816,.59 if finger else .95),(.924,.5 if finger else .78),(.982,.3),(1,.032)):
        mid=start+d*f+4*f*(1-f)*arch*up
        grid.append([mid-w*width*math.cos(a)*transverse+
                     w*.093*width*math.sin(a)*up for a in np.linspace(0,math.tau,9)])
    q=np.array(grid)
    surface(m,q[:,:5],uv(upper),up,False)
    surface(m,q[:,4:],uv(lower),-up,False)

def buzzard():
    r=Rig()
    b=r.body
    loft(b,[(-190,2,1,1),(-146,4,39,38),(-78,1,64,58),(-12,0,73,77),
            (52,3,74,80),(104,12,59,60),(142,17,39,42),(158,14,2,2)],uv('mantle'),34,4)
    h=r.part('head',(0,18,106))
    loft(h,[(71,16,2,2),(95,24,42,48),(120,26,53,55),(153,27,52,55),
            (178,25,43,43),(194,17,31,28),(202,14,2,2)],uv('hood'),32,4)
    loft(h,[(180,17,17,14),(194,17,18,15),(211,14,13,11),(217,11,6,6),(218,9,1,1)],uv('gold'),19)
    loft(h,[(185,6,14,9),(199,6,14,9),(218,6,8,5),(224,5,1,1)],uv('horn'),16)
    cord(h,[(0,18,206,12),(0,18,218,11),(0,11,226,7),(0,2,227,4),(0,-8,221,.55)],uv('horn'),14,3)
    legs=r.part('talons',(0,-42,-21))
    tail=r.part('tail',(0,-1,-127))
    for i in range(12):
        f=(i-5.5)/5.5
        quill(tail,(f*28,0,-114),(f*120,7+f*f*16,-302+48*f*f),17,'tail','bars',-8)
    for s,k in [(-1,'L'),(1,'R')]:
        for offset,rad,key in [(0,10.5,'horn'),(2,8.8,'iris'),(3,5.7,'pupil')]:
            ellipsoid(h,(s*(40+offset),34,174),(5.6,rad,rad),uv(key),8,14)
        ellipsoid(h,(s*48,36.5,176),(1,1,1),uv('hand'),5,8)
        cord(h,[(s*48,45,151,3.8),(s*45,44,168,4),(s*39,44,180,2.6),(s*31,41,190,1)],uv('cinnamon'))
        ellipsoid(h,(s*15,21,202),(1.8,2.6,4.4),uv('horn'))
        # Pale chest band broken up by brown streaks.
        for j in range(8):
            t=j/7
            feather(b,(s*(5+t*55),-32+16*t*t,104),(s*(4+t*67),-79+52*t*t,27+7*math.sin(9*t)),
                    8.5,(1,.29*s,0),uv('bib'),(0,-14,4),2)
        x=s*29
        cord(legs,[(x,-39,-22,25),(x*1.1,-70,-20,25),(x*1.18,-103,-19,18),
                   (x*1.14,-114,-20,11)],uv('pants'),14,3)
        cord(legs,[(x*1.15,-108,-20,7.8),(x*1.18,-124,-30,7),
                   (x,-154,-13,7),(x,-168,-9,8)],uv('gold'),10,3)
        for toe in (-1,0,1,2):
            dx=toe*19 if toe!=2 else -s*6
            z=32-abs(toe)*8 if toe!=2 else -45
            cord(legs,[(x,-164,-9,6),(x+dx*.54,-166,(z-9)*.5,5.3),
                       (x+dx,-168,z,4.3)],uv('gold'),7)
            d=1 if toe!=2 else -1
            cord(legs,[(x+dx,-167,z,4),(x+dx,-166,z+7*d,3.5),(x+dx,-171,z+d*12,2.3),
                       (x+dx,-176,z+d*10,.45)],uv('pupil'),7)
        # Rounded folded mantle. Long feathers lie along the tail on a perch.
        folded=r.part('fold'+k,(s*46,12,74))
        loft(folded,[(-211,13,1,2,s*44),(-144,17,16,34,s*55),(-75,16,24,52,s*62),
                     (14,17,26,60,s*62),(81,23,21,44,s*56),(110,23,1,1,s*46)],uv('mantle'),20,3)
        for i in range(10):
            t=i/9
            feather(folded,(s*67,-24+91*t,23),(s*(45+17*t),-11+43*t,-242+47*t),
                    10,(0,1,0),uv('secondary'),(s*16,0,0),3.5)
            for j in range(3):
                feather(folded,(s*(64+9*t),-31+t*92,78-j*48),
                        (s*(71+12*t),-39+95*t,-9-j*62+9*math.cos(i)),
                        11,(0,1,.18),uv('cinnamon' if j==1 else 'cover'),(s*13,0,2),3)
        arm=r.part('arm'+k,(s*43,21,42))
        hand=Mesh('hand',arm,(s*242,9,19))
        r.parts.append(hand)
        theta=np.linspace(0,math.tau,19)
        rows=[]
        for t in np.linspace(0,1,16):
            x=34+270*t
            rows.append(np.column_stack([np.full_like(theta,s*x),18+14*t+(31-18*t)*np.cos(theta),
                         12+4*t+(91+14*t)*np.sin(theta)]))
        surface(arm,rows,uv('cover'),[0,-1,0])
        for j in range(15):
            f=j/14
            x=47+f*229
            back=-145-33*math.sin(math.pi*f)-18*f
            quill(arm,(s*x,19+10*f,52),(s*(x+19*f),3+8*f,back),20,'secondary','bars')
            for face in (-1,1):
                for q in range(3):
                    z=87-q*41
                    end=12-56*q+8*math.sin(j)
                    quill(arm,(s*x,20+face*12+13*f,z),(s*(x+20*f-6),13+11*f+face*(37-10*q),end),
                          18,'cover' if (j+q)%4 else 'cinnamon','under' if f<.82 else 'cover',face*13)
        tips=[(322,-177),(370,-184),(423,-190),(482,-190),(544,-175),(590,-144),(622,-95),
              (629,-35),(602,25),(563,76),(509,109),(452,121)]
        for i,(x,z) in enumerate(tips):
            t=i/11
            quill(hand,(s*(247+65*t),27+t*16,-50+151*t),(s*x,10+13*t,z),
                  36 if i>=4 else 34,'primary' if i>4 else 'secondary','hand' if i>4 else 'bars',10,i>4)
        for j in range(13):
            t=j/12
            for side in (-1,1):
                quill(hand,(s*(246+53*t),34+side*12,106*t),(s*(303+170*t+32*math.sin(t*3.1)),
                      23+side*15,-110+200*t),24,'cinnamon' if j%4==0 else 'cover','cover' if t<.4 else 'under',side*13)
            quill(hand,(s*243,35,99-9*j),(s*(414-j*9),45,125-j*16),23,'cover','bib',13)
    return r.metres()

if __name__=='__main__':
    paint()
    export(buzzard(),'commonBuzzard','buzzardPlumage_diffuse')
