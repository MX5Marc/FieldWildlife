"""Original longitudinal feather patterns. One 2048 square sheet, four columns and eight rows."""
import numpy as np
from PIL import Image
from models import BUILD,compress

names='robin robinHead wagtail wagtailHead umber buff black bar white boot slate ash kite silver hawk falcon rust dark rustTail hawkTail cocoa primaries bars pearl red gold buffSpot redSpot tip brown grey palette'.split()
colours=dict(eye='140f0c',ring='403022',light='f7f6e9',shadow='201e21',beak='383234',
             claw='211f1f',cere='db9d22',gape='916531',sole='b27822',iris='d8b952',
             shell='68523e',foot='58443b',cheek='ddd4c1',fleck='c6b091',talon='443d37',lip='887363')

def tile(name):
    solid=name in colours
    i=names.index('palette' if solid else name)
    if solid: j=list(colours).index(name)
    def uv(u,v):
        if solid:u,v=(j%4+.25+.5*u)*.25,(j//4+.25+.5*v)*.25
        return (i%4+.019+.962*u)/4,1-(i//4+.038+.924*v)/8
    return uv

def paint():
    rng=np.random.default_rng(2541)
    W,H=512,256
    image=np.empty((8*H,4*W,3),dtype='uint8')
    yy,xx=np.indices((H,W),dtype='f')
    X,Y=(xx/W-.019)/.962,(yy/H-.038)/.924
    def noise(w,h):
        return np.asarray(Image.fromarray(rng.normal(size=(h,w)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
    def rgb(code):return np.array(list(bytes.fromhex(code)),dtype='f')
    def step(x,c,w=.055):
        a=np.clip((x-c)/w+.5,0,1)
        return a*a*(3-2*a)
    def mix(a,b,t):
        if isinstance(a,str):a=rgb(a)
        if isinstance(b,str):b=rgb(b)
        return a+(b-a)*np.asarray(t)[...,None]
    def patch(cx,cy,rx,ry,w=.15):
        return 1-step(np.hypot((x-cx)/rx,(y-cy)/ry),1,w)
    def spots(nx,ny,length,width):
        # Broken staggered teardrops along the feather tract.
        row=np.floor(y*ny)
        a=(x*nx+.49*(row%2)+.06*np.sin(2.4*row))%1
        b=(y*ny)%1-.5
        return (1-step(np.hypot((a-.49)/length,b/(width*(.49+.87*a))),1,.26))
    for i,name in enumerate(names):
        curl=noise(18,20)*.006+noise(50,84)*.003
        x=X+.009*noise(80,155)+curl
        y=Y+curl+.008*noise(106,160)+.004*noise(288,210)
        fine=noise(25,248)*7+noise(76,212)*6+noise(12,100)*4
        grain=noise(310,220)*3+noise(9,7)*3+fine*.8
        if name=='robin':
            col=mix('67523c','a69377',step(y,.38,.3))
            col=mix(col,'e4dfcf',step(y,.66,.28))
            col=mix(col,'7a7a78',step(x,.505+.18*(1-y),.165))
            col=mix(col,'ba521e',step(x,.576+.21*(1-y)+.023*noise(13,10),.095))
            col=mix(col,'eb812d',.35*step(x,.76,.24))
        elif name=='robinHead':
            col=mix('6c583d','9a8768',step(y,.3,.4))
            line=.81-.46*step(y,.388,.54)+.074*step(y,.86,.22)
            col=mix(col,'766f68',step(x,line-.103,.16))
            col=mix(col,'bd4f19',step(x,line,.068))
            col=mix(col,'df7320',.67*patch(.7,.50,.42,.41,.8)*step(x,line,.06))
            col=mix(col,'743820',.6*patch(.68,.40,.126,.111,.9))
        elif name=='wagtail':
            col=mix('26272c','44474a',step(y,.24,.33))
            col=mix(col,'f0efe9',step(y,.53-.055*x,.095))
            col=mix(col,'17171a',step(x,.69+.13*(1-y)+.035*np.cos(6*y),.026))
        elif name=='wagtailHead':
            col=mix('141417','f4f2e8',step(y,.28+.033*np.sin(8*x)-.18*step(x,.73,.09),.036))
            col=mix(col,'141417',np.maximum(1-step(x,.285+.082*np.sin(y*7),.043),step(y,.6+.14*x,.04)))
            col=mix(col,'19191b',patch(.77,.43,.24,.043,.48))
        elif name in ('kite','hawk'):
            kite=name=='kite'
            col=mix('80442a' if kite else 'b06437','b4683b' if kite else 'e7c692',step(y,.4,.23))
            col=mix(col,'e5dbc2' if kite else 'efe1c9',step(x,.81,.18)*step(y,.43,.125))
            col=mix(col,'4d2d21' if kite else '34251e',.9*spots(6,16,.41 if kite else .275,.156 if kite else .23))
            if not kite: col=mix(col,'74808a',1-step(x,.13,.14))
        elif name=='silver':
            col=mix('aca592','e6dfcf',step(y,.31,.57))
            col=mix(col,'5e5142',.59*spots(3,23,.45,.138))
            col=mix(col,'5e5247',.74*patch(.72,.40,.176,.071,.88))
        elif name=='falcon':
            col=mix('707983','a2a6a6',step(y,.28,.45))
            col=mix(col,'ece3cc',step(y,.51,.12))
            col=mix(col,'302521',.4*spots(4,20,.39,.088))
            col=mix(col,'332b27',np.maximum(patch(.72,.415,.2,.079,.81),
                patch(.628-.75*(y-.50),.54,.067,.19,.42)))
        elif name=='palette':
            col=np.empty((H,W,3),dtype='f')
            for j,k in enumerate(colours.values()):
                col[j//4*64:j//4*64+64,j%4*128:j%4*128+128]=rgb(k)
            grain=0
        else:
            # The narrow pale edge broadens near the worn outer vane.
            base,edge={
            'umber':('493529','946c44'),'buff':('634d35','b89762'),'black':('17191d','474749'),
            'bar':('242326','acaba3'),'white':('d0cdbf','faf9f1'),'boot':('514736','766047'),
            'slate':('28282b','b3b3ac'),'ash':('616264','dad6ca'),'rust':('894329','c08050'),
            'dark':('282124','4c3a30'),'rustTail':('aa5333','cf8050'),'hawkTail':('737d89','adb1b6'),
            'cocoa':('452f25','95643f'),'primaries':('372c29','695750'),'bars':('79533c','b9916d'),
            'pearl':('d6c9af','fbf7ec'),'red':('803f23','c58250'),'gold':('b27922','f8ca4e'),
            'buffSpot':('d2ad79','f0d6a3'),'redSpot':('a75329','d8884c'),'tip':('1f1c1c','514938'),
            'brown':('533924','926944'),'grey':('515966','8c9096')}[name]
            h=abs(2*y-1)
            col=mix(base,edge,step(h,.69+.11*x,.32))
            if name=='bar':col=mix(col,'f1eee5',step(x,.64+.15*h,.094))
            if name=='hawkTail':
                col=mix(col,'211e22',step(x,.71+.025*h,.022))
                col=mix(col,'eeeae1',step(x,.918,.021))
            if name=='rustTail':
                col=mix(col,'5e382c',.45*step(np.sin(39*x-2*h),.69,.18))
                col=mix(col,'573124',step(x,.943,.068))
            if name=='pearl':
                col=mix(col,'2e2727',step(x,.615+.078*h,.09))
            if name in ('bars','ash'):
                col=mix(col,'352821',.68*step(np.sin(x*49-1.5*h),.36,.31))
                col=mix(col,'282224',step(x,.90,.095))
            if name in ('redSpot','buffSpot'):
                col=mix(col,'31241e',.81*np.maximum(patch(.67+.06*h,.46,.064,.153,.49),patch(.345+.06*h,.56,.048,.132,.48)))
            if name in ('rust','red','cocoa'):
                col=mix(col,'492b20',.7*step(x,.27,.12)*(1-step(h,.24*(1-x)+.05,.22)))
                col=mix(col,'e4b07e',.45*step(x,.925+.05*h,.07))
            if name!='gold':col=mix(col,'b19578',.32*(1-step(abs(Y-.5),.010,.013)))
            grain=grain*.56+5*np.cos(306*(X-.126*h)+curl*26)+2.5*noise(384,115)
        image[i//4*H:i//4*H+H,i%4*W:i%4*W+W]=np.clip(col+np.asarray(grain)[...,None],0,255)
    Image.fromarray(image).save(BUILD/'birdFeathers_diffuse.png')
    compress('birdFeathers_diffuse')
