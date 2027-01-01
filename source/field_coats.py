"""Original hare pelage and swallow plumage. UV unit square per patch."""
import numpy as np
from PIL import Image
from models import BUILD,compress

panels={'coat':(0,0,2),'mask':(2,0,2)}
for i,name in enumerate(('outer','inner','haunch','limb','throat','cap','flight','lining','scut','mantle','streamer','plain')):
    panels[name]=(i%4,1+i//4,1)
solids=dict(iris='a57a3e',dark='261f1c',pupil='100e0e',light='f8f3e2',lip='514034',
            nose='544037',fur='dec18e',claw='57412d',whisker='a49075',pale='f0e2c8',
            beak='1d1b21',foot='473835',blue='172338',rust='893b23',gape='b4906e',shade='665042')

def tile(k):
    x,y,w=panels.get(k,panels['plain'])
    flat=list(solids).index(k) if k in solids else None
    def fn(u,v):
        if flat is not None:
            u=(flat%4+.24+.52*u)/4
            v=(flat//4+.24+.52*v)/4
        return ((x+w*(.018+.964*u))/4,1-(y+.018+.964*v)/4)
    return fn

def paint():
    rng=np.random.default_rng(83367)
    def rgb(s):return np.array(list(bytes.fromhex(s)),dtype='f')
    def mix(a,b,t):return a+(b-a)*np.clip(t,0,1)[...,None]
    def step(v,c,w=.045):
        t=np.clip((v-c)/w+.5,0,1)
        return t*t*(3-2*t)
    atlas=np.empty((2048,2048,3),dtype=np.uint8)
    for key,(col,row,n) in panels.items():
        w,h=512*n,512
        yy,xx=np.indices((h,w),dtype='f')
        y=(yy/h-.018)/.964
        x=(xx/w-.018)/.964
        def noise(nx,ny):
            arr=rng.standard_normal((ny,nx)).astype('f')
            return np.asarray(Image.fromarray(arr).resize((w,h),Image.Resampling.BICUBIC))
        def patch(x0,y0,rx,ry,soft=.25):
            return 1-step(((x-x0)/rx)**2+((y-y0)/ry)**2,1,soft)
        fine=noise(w,h)
        cloud=noise(12*n,12)
        # Locally bend the direction of individual pale tips and dark guard hairs.
        flow=yy+3*noise(10*n,9)+8*np.sin(12*x+6*y)+(.16 if key=='limb' else .22)*xx
        flow=flow.astype(int)%h
        a=np.arange(w)
        hairs=noise(w//13,h)[flow,a]
        coarse=noise(w//32,h//3)[flow,a]
        fleck=noise(w//6,h)[flow,a]
        grain=fine*3+cloud*3
        u=x+coarse*.009+fine*.002
        v=y+.009*fleck+.018*coarse
        if key in ('coat','mask','haunch','limb'):
            tan=rgb('9a683c')
            c=mix(rgb('614f40'),tan,step(v,.39,.38))
            c=mix(c,rgb('bc854f'),step(v,.57,.32))
            c=mix(c,rgb('f0e4ce'),step(v,.74,.13))
            if key=='mask':
                c=mix(c,rgb('dfcda7'),patch(.452,.414,.162,.106,1.7))
                c=mix(c,rgb('573f2d'),patch(.46,.451,.118,.062,1.58))
                c=mix(c,rgb('efe4ce'),step(v+.55*step(u,.75,.45),.88,.14))
                c=mix(c,rgb('9d795a'),patch(.92,.34,.18,.25,.9))
            if key=='haunch':
                c=mix(rgb('655039'),rgb('9d6e44'),step(v,.38,.52))
                c=mix(c,rgb('bf884e'),step(v,.65,.31))
                c=mix(c,rgb('e6cfab'),step(v,.84,.16))
            if key=='limb':
                c=mix(rgb('965d34'),rgb('c0864e'),step(v,.48,.94))
                c=mix(c,rgb('dbc29a'),step(v,.93,.23)*.7)
            amp=(1-step(y,.42,.68))*(.5 if key=='mask' else 1)
            if key=='limb':amp=amp*.22
            c=mix(c,rgb('352e24'),step(coarse*.48+hairs*.64+fleck*.38,.52,.68)*(.25+.72*amp))
            c=mix(c,rgb('e7c287'),(1-step(hairs*.87+fleck*.5,-1.14,.38))*(.3+.6*amp))
            grain=grain+(coarse*14+hairs*15+fleck*15+noise(42*n,37)*10)*(.56+.45*amp)
        elif key in ('inner','outer'):
            edge=abs(2*y-1)
            if key=='inner':
                c=mix(rgb('67412d'),rgb('a67460'),step(u,.33,.62))
                c=mix(c,rgb('74462e'),step(edge,.42,.6))
                c=mix(c,rgb('e8d0a2'),step(edge+.03*coarse,.68,.21))
                c=mix(c,rgb('44342b'),step(edge,.94,.1))
                c+=4*np.sin((y+.034*np.sin(8*x+5*y))*95)[...,None]
            else:
                c=mix(rgb('907352'),rgb('b59161'),step(edge,.48,.68))
                c=mix(c,rgb('dcc6a0'),step(edge,.78,.26))
            c=mix(c,rgb('211f1c'),step(u+.105*edge**2,.606 if key=='inner' else .535,.13))
            grain=grain+9*hairs+4*coarse
        elif key=='scut':
            c=mix(rgb('302921'),rgb('fff3dd'),step(v,.42,.09))
            grain=grain+7*hairs
        elif key in ('cap','throat','mantle'):
            c=mix(rgb('162238'),rgb('2f5175'),1-step(v,.35,.52))
            c=mix(c,rgb('0d1623'),step(v,.38,.45))
            if key=='cap':
                c=mix(c,rgb('ac4928'),step(u,.62,.095)*(1-step(v,.31,.09)))
                c=mix(c,rgb('963a21'),step(v,.67-.12*u,.065))
            elif key=='throat':
                c=mix(c,rgb('f4e7d3'),step(v,.50,.105)*(1-step(u,.716+.066*y,.04)))
                c=mix(c,rgb('a34527'),step(u,.879,.055)*step(v,.62,.072))
            else:
                c=mix(c,rgb('365573'),.24+.18*np.sin(14*x+5*y))
            grain=grain*0.55+hairs*4+coarse*2+3*np.sin(91*x+3*np.cos(y*55))
        elif key in ('flight','lining','streamer'):
            edge=abs(2*y-1)
            light=key=='lining'
            c=mix(rgb('494952' if light else '192137'),rgb('a0978b' if light else '414858'),.14+.52*edge)
            c=mix(c,rgb('111522'),step(u,.85,.46)*.58)
            c=mix(c,rgb('b6aba0' if light else '697081'),step(edge,.92,.12)*.56)
            c=mix(c,rgb('929293'),(1-step(edge,.032,.017))*.61)
            if key=='streamer':
                c=mix(c,rgb('f8f3e8'),patch(.67,.54,.066,.206,.27))
            grain=grain*.36+3*np.sin((x-.12*edge)*339)
        else:
            c=rgb('222222')+np.zeros((h,w,3))
            for i,code in enumerate(solids.values()):
                c[(i//4)*128:(i//4+1)*128,(i%4)*128:(i%4+1)*128]=rgb(code)
            # Project this tile across the curved cornea. Keeping the pupil
            # and iris on one surface avoids a jagged intersection at the edge.
            ey,ex=(np.indices((128,128),dtype='f')+0.5-64)/(64*.964*.52)
            radius=np.hypot(ex,ey)
            angle=np.arctan2(ey,ex)
            fibre=.08*np.sin(59*angle+radius*6)+.07*np.sin(85*angle+radius*8)
            iris=mix(rgb('5b3620'),rgb('cf9952'),.64+.42*ey+fibre)
            iris=mix(iris,rgb('2c201d'),step(radius,.76,.42))
            iris=mix(iris,rgb('170f0f'),1-step(np.hypot(ex/.547,ey/.385),1,.12))
            c[:128,:128]=iris
            grain=0
        atlas[row*512:row*512+h,col*512:col*512+w]=np.clip(c+np.asarray(grain)[...,None],0,255)
    Image.fromarray(atlas).save(BUILD/'fieldCoats_diffuse.png')
    compress('fieldCoats_diffuse')
