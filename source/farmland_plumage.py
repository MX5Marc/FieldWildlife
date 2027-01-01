"""Original feather tract and flight vane atlas for UK farmland birds."""
import numpy as np
from PIL import Image
from models import BUILD,compress

atlas='farmlandBirds_diffuse'
birds=['pheasant','pheasantHen','lapwing','skylark','yellowhammer','starling','greyPartridge']
inks=dict(eye='0f0d0c',glint='f6f6eb',rim='483a2b',iris='d09742',bone='d6bda0',horn='55483e',
          leg='846e55',rose='b77462',coal='232127',tip='343133',gape='dda637',bill='e5b636',steel='817974',
          red='c6281d',wine='8b1c19',rust='a46037',ash='a09385',paper='f0eee4',buff='d4b080',copper='b36235',
          dark='172023',blue='0e3443',green='125443',purple='423044',silver='898d91',cream='ddcdad',
          bark='493728',moss='6a6034',lemon='e9c335',straw='dcad4d',fawn='aa865e',mist='989792')
def uv(name,part=None):
    if part is None:
        i=list(inks).index(name)
        return lambda u,v: ((128*(i%16)+20+88*u)/2048,1-(1792+128*(i//16)+20+88*v)/2048)
    i=birds.index(name)
    j,w={'body':(0,2),'face':(2,2),'wing':(4,1),'cover':(5,1),'tail':(6,1),'neck':(7,1)}[part]
    return lambda u,v: ((256*j+6+(w*256-12)*u)/2048,1-(256*i+6+244*v)/2048)

def paint():
    rng=np.random.default_rng(9792)
    arr=np.zeros((2048,2048,3),dtype=np.uint8)
    def rgb(v):
        return np.array(list(bytes.fromhex(v)),dtype='f') if isinstance(v,str) else v
    def mix(a,b,w):return rgb(a)+(rgb(b)-rgb(a))*np.clip(w,0,1)[...,None]
    def step(t,p=0,w=.024):return np.clip((t-p)/w+.5,0,1)
    for k,species in enumerate(birds):
        for part,j,W in [('body',0,512),('face',2,512),('wing',4,256),('cover',5,256),('tail',6,256),('neck',7,256)]:
            def noise(w,h):return np.asarray(Image.fromarray(rng.standard_normal((h,w)).astype('f')).resize((W,256),Image.Resampling.BICUBIC))
            yy,xx=np.indices((256,W),dtype='f')
            fine=noise(W,256)
            small=noise(W//8,32)
            swirl=noise(13,10)
            x=(xx-6)/(W-12)+small*.004+swirl*.005
            y=(yy-6)/244+small*.005+swirl*.011
            def band(a,b,r=.02):return step(y,a,r)*(1-step(y,b,r))
            def mark(cx,cy,w,h,blur=.16):return 1-step(((x-cx)/w)**2+((y-cy)/h)**2,1,blur)
            def cap(z,c):return mix(c,'222322',step(y,z,.025))
            # Overlapping offset rows and softer feather tracts. Roots run towards the bill.
            def scales(n,m):
                gy=y*m
                u=(x*n+.5*(np.floor(gy)%2)+.07*swirl)%1
                v=2*(gy%1)-1
                arch=u-.2*v*v
                return v,arch
            v,q=scales(13 if part=='body' else 9,16 if part=='body' else 11)
            spot=step(q,.02,.04)*(1-step(q,.30-.28*np.abs(v),.05))
            streak=(1-step(abs(v),.16,.15))*step(q,.02,.05)*(1-step(q,.78,.1))
            rim=(1-step(np.abs(q-.12),.085,.11))*step(.93-np.abs(v),0,.12)
            grain=4.4*fine+4.6*small+3.8*swirl+4*noise(63,245)+2.5*np.sin(365*y+4*swirl+6*x)
            if part=='body':
                if k==0:
                    c=mix('986839','b26531',step(y,.35,.34))
                    c=mix(c,'552928',step(y,.65,.24))
                    c=mix(c,'13191d',step(y,.83,.15))
                    c=mix(c,'26201e',.93*spot+.33*rim)
                    c=mix(c,'f0c688',.45*streak+.36*step(q,.7)*band(.2,.64))
                    c=mix(c,'557068',.67*mark(.14,.14,.16,.14,.75))
                elif k in (1,3):
                    c=mix('85613e' if k==1 else '795535','c09b67',step(y,.39,.3))
                    c=mix(c,'e3c694' if k==1 else 'e6d8b9',step(y,.62,.28))
                    c=mix(c,'392824',(.85*streak+.64*spot+.35*rim)*(1-step(y,.76,.35)))
                    c=mix(c,'442f21',.72*streak*mark(.78,.81,.2,.23))
                    c=mix(c,'e7c993',.36*step(q,.69,.14)*(1-step(y,.53,.14)))
                elif k==2:
                    c=mix('234e45','101e25',step(y,.29,.2))
                    c=mix(c,'f2f1e9',step(y,.42-.12*x,.055))
                    c=mix(c,'14232a',step(x,.63+.065*np.cos(5*y),.04))
                    c=mix(c,'c57546',mark(.05,.81,.185,.33))
                elif k==4:
                    c=mix('845832','da9243',step(y,.28,.2))
                    c=mix(c,'f1ca38',step(y,.5,.2))
                    c=mix(c,'c16c2c',.8*mark(.71,.82,.135,.42,.6))
                    c=mix(c,'4f331e',(.8*streak+.54*spot)*(1-step(y,.61,.19)))
                elif k==5:
                    c=mix('173133','39233a',step(y,.53,.4))
                    c=mix(c,'142020',step(y,.76,.17))
                    c=mix(c,'3f7564',.5*step(.18*swirl+q,.52,.29))
                    c=mix(c,'e5d2a4',.92*spot*step(.18-.08*swirl,q,.101))
                else:
                    c=mix('71523c','96938a',step(y,.33,.18))
                    c=mix(c,'ddd2b7',step(y,.71,.17))
                    narrow=step(np.sin(37*x+4*y+swirl*.31),.11,.2)*band(.41,.67,.07)*(1-step(x,.61,.14))
                    c=mix(c,'843b25',narrow)
                    c=mix(c,'542a20',mark(.545,1,.145,.205))
                    c=mix(c,'47301c',.59*streak*(1-step(y,.39,.12)))
                    grain+=np.sin(353*x+2.3*small)*band(.57,1)*11
                grain+=6*rim
            elif part=='face':
                if k==0:
                    c=mix('24483c','122234',step(y,.4,.35))
                    c=mix(c,'2c725f',.54*band(.13,.27,.09))
                    c=mix(c,'eee3be',.56*band(.29+.04*x,.33+.033*x)*mark(.5,.3,.33,.16))
                    mask=np.maximum(mark(.652,.477,.291,.145),mark(.47,.554,.195,.137))
                    c=mix(c,'c4281c',mask)
                    grain+=mask*(13*noise(113,55)+5*np.sin(277*x+small))
                elif k in (1,3,4):
                    ys=.43-.075*x
                    c=mix('8b663d' if k!=4 else 'b99326','dab277' if k!=4 else 'f1ce20',step(y,.24,.2))
                    c=mix(c,'5c3b25' if k!=4 else '6e4b23',(.64*streak+.3*spot)*(1-step(y,.24,.14)))
                    c=mix(c,'edd8ac' if k!=4 else 'ffdb30',band(ys-.108,ys+.016,.046)*mark(.57,.28,.45,.23))
                    c=mix(c,'4f3521' if k!=4 else '8c6426',.88*band(ys+.036,ys+.141,.04)*mark(.568,.46,.395,.132))
                    c=mix(c,'65452d' if k!=4 else 'a47529',.68*band(.657-.066*x,.692-.057*x)*mark(.52,.61,.25,.28))
                    c=mix(c,'eddcc2' if k!=4 else 'efc319',step(y,.703,.21))
                elif k==2:
                    c=mix('122227','ebeae4',step(y,.198+.164*x,.036))
                    c=mix(c,'151e23',step(y,.825-.10*x,.055))
                    c=mix(c,'142025',band(.365+.052*x,.505+.042*x)*step(x,.66,.10))
                    c=mix(c,'131e23',.9*band(.671-.339*x,.744-.351*x,.031)*mark(.45,.52,.32,.3))
                elif k==5:
                    c=mix('283e39','141b24',step(y,.36,.33))
                    c=mix(c,'503654',.66*step(y,.53,.3))
                    c=mix(c,'44786c',.42*step(q+.18*swirl,.52,.33))
                    c=mix(c,'e8dbb9',.47*spot)
                else:
                    c=mix('724d2d','c37432',step(.53*x+.29*y,.29,.17))
                    c=mix(c,'b86831',step(y,.54,.15))
                    c=mix(c,'e8ae64',.57*mark(.52,.46,.32,.32,.47))
                    c=mix(c,'7a3321',.78*band(.42,.56)*mark(.54,.47,.25,.16))
            elif part=='neck':
                if k==0:
                    c=mix('a55b2a','102f35',step(x,.55,.044))
                    c=mix(c,'253e5f',.72*step(x,.52)*step(y,.48,.42))
                    c=mix(c,'f5ede1',band(-1,2)*step(x,.485,.014)*(1-step(x,.574,.019)))
                    c=mix(c,'351a16',.82*spot*(1-step(x,.475)))
                elif k==2:
                    c=mix('14232a','faf9ed',step(x,.47,.06)*band(.24,.85,.06))
                elif k==5:c=mix(mix('173633','48273b',step(y,.37,.21)),'d1ba90',.68*spot)
                elif k==6:
                    c=mix('918c7d','ba7333',step(x,.79,.09))
                    grain+=11*np.sin(241*x+small*2.7)
                else:
                    c=mix('906431' if k!=4 else 'b28224','dab779' if k!=4 else 'fcd624',step(y,.34,.22))
                    c=mix(c,'543c22',.52*streak+.34*spot)
            else:
                # Vanes, split rachis, overlapping covert tips and pigment bars.
                h=np.abs(y*2-1)
                a=x-.078*h
                main,edge=[('765039','bb915d'),('78563d','d8b77c'),('121c26','33404a'),('453224','c89f6e'),
                           ('4b3727','d9a848'),('231f25','9a7049'),('724f39','c4986e')][k]
                c=mix(main,edge,step(h,.794,.208))
                if k in (0,1,6):
                    c=mix(c,'342620',.58*step(np.sin(a*46),.44,.33))
                if part=='cover':
                    if k==0:
                        c=mix('94522c','e8aa57',step(h,.53,.29))
                        c=mix(c,'251f1d',step(a,.694,.077))
                        c=mix(c,'c27a3a',step(a,.837,.04))
                        c=mix(c,'43221c',.6*(1-step(h,.19,.09)))
                    if k in (1,3,4,6):
                        c=mix(c,'35251d',step(a,.188,.21)*(1-step(h,.42+.12*np.cos(11*a),.18)))
                        c=mix(c,'bc8a52' if k!=4 else 'b27332',step(a,.696,.047))
                        c=mix(c,'f1d5a5',step(a,.825,.052))
                    if k==2:
                        c=mix('114e42','473247',step(a,.48,.28))
                        c=mix(c,'283a36',step(h,.73,.16))
                        c=mix(c,'1a2229',step(a,.79,.071))
                    if k==5:
                        c=mix('173430','422940',step(a,.5,.29))
                        c=mix(c,'dabf90',step(a,.865,.045)*(1-step(h,.78,.19)))
                if part=='tail' and k in (0,1):
                    c=mix('996b3d','d6a56d',step(h,.58,.33))
                    c=mix(c,'32251e',step(np.sin(106*x-2*h),.612,.15))
                if part=='tail' and k==2:
                    c=mix('edece0','151c24',step(a,.541,.06))
                    c=mix(c,'edece0',step(a,.904,.03))
                if part=='tail' and k==6:c=mix('873b20','ad663a',step(h,.84,.14))
                if part=='wing' and k==3:c=mix(c,'e9dfc9',step(a,.844,.06))
                c=mix(c,'e7c597',(.142 if k in (2,5) else .239)*(1-step(h,.022,.026)))
                if part=='cover':
                    c=mix(c,'322821',.36*step(h,.887,.08))
                    c=mix(c,'dcc597',.34*step(a,.855,.056)*(1-step(h,.786,.16)))
                    if k==5:c=mix(c,'cfb384',.78*step(a,.713,.08)*(1-step(h,.49,.256)))
                    if k==0:c=mix(c,'201d24',.71*step(a,.638,.115)*(1-step(a,.766,.087)))
                    if k in (3,4):c=mix(c,'e3b379',.54*step(a,.713,.133))
                grain=grain*.49+5.2*np.sin(337*(x-.137*h)+.57*small)
            arr[k*256:(k+1)*256,j*256:j*256+W]=np.clip(c+grain[...,None],0,255)
    for i,col in enumerate(inks.values()):
        y=1792+128*(i//16)
        x=128*(i%16)
        arr[y:y+128,x:x+128]=np.clip(rgb(col)+rng.normal(0,2,(128,128,1)),0,255)
    Image.fromarray(arr).save(BUILD/(atlas+'.png'))
    compress(atlas)

if __name__=='__main__':
    paint()
