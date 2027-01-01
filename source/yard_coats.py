"""Generate the shared UV atlas directly from original coat and feather patterns."""
import numpy as np
from PIL import Image
from models import BUILD, compress

tiles = ['fur','face','ear','tail','cock','cap','hen','brow',
         'wing','quill','bar','flank','beak','feet','pink','plain']
swatches = dict(iris='3d281b', pupil='120f0d', glint='ece4d4', rim='6c5544',
                whisker='877060', nose='a36459', nail='d7b1a1', lip='523936',
                toe='926d57', claw='554336', gape='bca177', dark='29221e',
                down='cbc2ae', buff='b68b5c', cheek='e2dcd0', skin='bd9082')
N=512

def uv(key,u,v):
    solid=key in swatches
    i=tiles.index('plain' if solid else key)
    if solid:
        j=list(swatches).index(key)
        u,v=(j%4+.25+.5*u)/4,(j//4+.25+.5*v)/4
    return ((i%4+.022+.956*u)/4,1-(i//4+.022+.956*v)/4)

def paint(return_pixels=False):
    rng=np.random.default_rng(1709)
    yy,xx=np.indices((N,N),dtype=np.float32)
    X,Y=(xx/N-.022)/.956,(yy/N-.022)/.956
    def noise(w,h):
        g=rng.normal(size=(h,w)).astype('f')
        return np.array(Image.fromarray(g).resize((N,N),Image.Resampling.BICUBIC))
    def rgb(s):
        return np.array(list(bytes.fromhex(s)),dtype='f')
    def ramp(x,c,w=.04):
        a=np.clip((x-c)/w+.5,0,1)
        return a*a*(3-2*a)
    def mix(a,b,t):
        return a+(b-a)*np.asarray(t)[...,None]
    def dot(cx,cy,rx,ry,soft=.2):
        return 1-ramp(np.hypot((x-cx)/rx,(y-cy)/ry),1,soft)
    atlas=np.empty((N*4,N*4,3),dtype='uint8')
    for i,k in enumerate(tiles):
        curl=noise(14,14)*.006+noise(45,60)*.003
        x=X+curl*.55
        y=Y+curl+.012*noise(90,120)+.005*noise(260,310)
        # Fine longitudinal guard hair and shorter feather barbs.
        strand=noise(36,445)*12+noise(100,360)*8+noise(17,125)*6
        shade=noise(10,11)*3+noise(232,256)*2.6
        grain=shade+.6*strand
        if k in ('fur','face'):
            chin=.62-.12*x if k=='face' else .655+.06*np.sin(4*x)
            c=mix(rgb('42362f'),rgb('796452'),ramp(y,.30,.52))
            c=mix(c,rgb('aea28f'),ramp(y,chin,.16))
            if k=='face':
                c=mix(c,rgb('d0b7a2'),ramp(x,.87,.23)*ramp(y,.37,.24))
                c=mix(c,rgb('483228'),.73*dot(.62,.377,.138,.115,1.3))
                c=mix(c,rgb('734d41'),ramp(x,.97,.032))
            grain=shade+strand*.79+8*noise(470,480)
        elif k=='ear':
            c=mix(rgb('774c43'),rgb('c18776'),ramp(x,.51,.84))
            c=mix(c,rgb('655044'),ramp(x,.94,.1))
            grain=shade+3*noise(110,136)+6*np.sin(85*y+noise(6,6))*ramp(x,.7,.5)
        elif k=='tail':
            c=mix(rgb('886656'),rgb('c39986'),ramp(y,.50,.59))
            grain=shade+5*np.cos(2*np.pi*125*x)+2*noise(250,64)
        elif k in ('cock','hen'):
            c=mix(rgb('795035' if k=='cock' else '897155'),rgb('b2a28a'),ramp(y,.36,.32))
            c=mix(c,rgb('d5d1c5' if k=='cock' else 'cfbfa7'),ramp(y,.56,.39))
            lines=np.cos(y*96+2*np.sin(x*4)+noise(3,14))
            c=mix(c,rgb('36291e'),.8*ramp(lines,.25,.63)*(1-ramp(y,.32,.09)))
            if k=='cock':
                c=mix(c,rgb('272321'),ramp(x,.79+.36*(1-y)+.03*noise(12,13),.08)*ramp(y,.54,.1))
        elif k in ('cap','brow'):
            if k=='cap':
                c=mix(rgb('783c23'),rgb('756f65'),1-ramp(y,.23+.066*x,.029))
                c=mix(c,rgb('e0dbcf'),ramp(y,.526-.14*x,.060))
                c=mix(c,rgb('201e1c'),ramp(y,.86-.35*ramp(x,.75,.52),.057))
                c=mix(c,rgb('e3ded2'),.87*dot(.549,.369,.087,.026,.6))
                c=mix(c,rgb('211e1b'),np.maximum(dot(.736,.399,.176,.082,.55),
                        ramp(x,.72,.12)*ramp(y,.31,.052)*(1-ramp(y,.61,.095))))
            else:
                c=mix(rgb('876e50'),rgb('cbb799'),ramp(y,.44,.35))
                c=mix(c,rgb('624931'),.92*dot(.55,.414,.392,.054,.82))
                c=mix(c,rgb('dfc49a'),dot(.534,.31+.058*(1-x),.405,.053,.72))
                c=mix(c,rgb('e0d1b8'),ramp(y,.69,.28))
                c=mix(c,rgb('5d442c'),.42*ramp(np.sin(y*99+np.cos(5*x)),.5,.6)*(1-ramp(y,.26,.06)))
            grain=shade+.53*strand
        elif k=='wing':
            c=mix(rgb('47392c'),rgb('9f693c'),ramp(x,.61,.35))
            c=mix(c,rgb('be9873'),ramp(y,.57,.17))
            c=mix(c,rgb('d7c7a7'),.84*dot(.56,.45,.042,.59,.7))
        elif k in ('bar','quill','flank'):
            # Each vane has a pale edge, dark rachis and oblique barbs.
            h=np.abs(Y-.5)*2
            c=mix(rgb('372a21' if k!='flank' else '412514'),rgb('946f52' if k!='flank' else 'a45b2e'),
                  ramp(h,.36+.28*x,.26))
            c=mix(c,rgb('ceb490'),.47*ramp(h,.91,.115))
            c=mix(c,rgb('8a6c4b'),.72*(1-ramp(h,.033,.03)))
            if k=='bar':
                c=mix(c,rgb('eee5d7'),ramp(x,.63+.11*h,.055))
            grain=shade+4*np.cos(228*(X-.12*h)+curl*40)+3*noise(320,60)
        elif k=='plain':
            c=np.empty_like(atlas[:N,:N],dtype='f')
            for j,col in enumerate(swatches.values()):
                c[j//4*128:j//4*128+128,j%4*128:j%4*128+128]=rgb(col)
            grain=0
        else:
            a,b={'beak':('473b32','141312'),'feet':('80594c','c69a7b'),'pink':('9e6255','dba495')}[k]
            c=mix(rgb(a),rgb(b),ramp(x,.5,1))
            grain=shade+(4*np.cos(120*x) if k=='feet' else 0)
        tile=np.clip(c+np.asarray(grain)[...,None],0,255).astype('uint8')
        atlas[i//4*N:i//4*N+N, i%4*N:i%4*N+N]=tile
    if return_pixels:
        return atlas
    Image.fromarray(atlas).save(BUILD/'yardCoats_diffuse.png')
    compress('yardCoats_diffuse')
