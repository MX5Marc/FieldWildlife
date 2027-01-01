"""Orthographic software preview and mod tile from the original meshes."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from models import BUILD, bird, atlas, compress, unit

tex=np.asarray(atlas())
def rotation(pitch,yaw,bank):
    x,y,z=np.radians([pitch,yaw,bank])
    cx,cy,cz=np.cos([x,y,z])
    sx,sy,sz=np.sin([x,y,z])
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])

def render(kite,angles,size,pose=0):
    parts=bird(kite)
    view=rotation(*angles)
    cloud=[]
    transforms={None:(view,np.zeros(3))}
    for mesh in parts:
        par,pos=transforms[mesh.parent]
        local=rotation(0,0,0)
        if mesh.name.startswith('arm'):
            s=-1 if mesh.name=='armL' else 1
            local=rotation(0,0,pose*s*38)
        if mesh.name=='hand':
            local=rotation(0,pose*s*13,-pose*s*22)
        if mesh.name=='head' and pose:
            local=rotation(40,0,0)
        if mesh.name=='tail' and pose:
            local=rotation(-16,0,0)@np.diag([1.15,1,1])
        mat,org=par@local,pos+par@mesh.pos
        transforms[mesh]=(mat,org)
        p,n,uv=map(np.array,zip(*mesh.v))
        p=p@mat.T+org
        p[:,1]*=-1
        n=n@mat.T
        light=(.76+.36*np.clip(n@unit(np.array([-.4,.65,.66])),0,1)).reshape(-1,1)
        data=np.column_stack([p,uv,light])
        cloud.append(data[np.array(mesh.t)])
    triangles=np.concatenate(cloud)
    p=triangles[:,:,:2]
    p-=p.min(axis=(0,1))
    p*=size/max(p.max(axis=(0,1)))
    p+=2
    w,h=np.ceil(p.max(axis=(0,1))+3).astype(int)
    zbuf=np.full((h,w),-1e5)
    out=np.zeros((h,w,4),dtype=np.uint8)
    for t in triangles:
        a,b,c=t[:,:2]
        r,u=b-a
        s,v=c-a
        det=r*v-s*u
        if det>=-1e-6:continue
        x0,y0=t[:,:2].min(axis=0).astype(int)
        x1,y1=t[:,:2].max(axis=0).astype(int)+1
        y,x=np.mgrid[y0:y1,x0:x1]
        dx=x-a[0];dy=y-a[1]
        B=(dx*v-dy*s)/det
        C=(dy*r-dx*u)/det
        A=1-B-C
        z=A*t[0,2]+B*t[1,2]+C*t[2,2]
        ok=(A>=0)&(B>=0)&(C>=0)&(z>zbuf[y,x])
        if not np.any(ok):continue
        X,Y=x[ok],y[ok]
        zbuf[Y,X]=z[ok]
        U,V,L=(np.stack([A[ok],B[ok],C[ok]],axis=1)@t[:,3:]).T
        out[Y,X,:3]=(tex[((1-V)*512).astype(int),(U*1024).astype(int)]*L[:,None]).clip(0,255)
        out[Y,X,3]=255
    return Image.fromarray(out)

if __name__=='__main__':
    sheet=Image.new('RGB',(1400,880),'#dce7e8')
    for i,kite in enumerate([True,False]):
        for j,angles in enumerate([(90,0,0),(-90,0,0),(-32,42,23)]):
            f=render(kite,angles,1200,int(j==2 and not kite))
            f.thumbnail((660,280),Image.Resampling.LANCZOS)
            sheet.paste(f,(i*700+(700-f.width)//2,295*j+(290-f.height)//2),f)
    sheet.save(BUILD/'study.png')
    size=1024
    t=np.linspace(0,1,size)[:,None,None]
    pixels=np.zeros((size,size,3))+np.array([73,142,168])*(1-t)+np.array([249,237,190])*t
    icon=Image.fromarray(pixels.astype('uint8'))
    draw=ImageDraw.Draw(icon)
    draw.ellipse((119,148,659,688),'#ffe5a6')
    for i,color in enumerate(['#829d8b','#587d69','#375e50','#1b3d37']):
        points=[(x,655+i*56+int(29*math.sin(x*.009+1.4*i)+49*math.sin(x*.005+i))) for x in range(0,size+17,16)]
        draw.polygon(points+[(1024,1024),(0,1024)],color)
    for kite,angle,span,xy in [(True,(63,-41,-12),916,(42,58)),(False,(27,48,12),426,(515,430))]:
        f=render(kite,angle,span*2,int(not kite))
        f=f.resize((f.width//2,f.height//2),Image.Resampling.LANCZOS)
        icon.paste(f,xy,f)
    draw.rectangle((0,834,1024,1024),'#193730')
    draw.text((512,889),'FIELD WILDLIFE',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',102),fill='#fffae6',anchor='mm')
    draw.text((512,981),'D E R W E N   M O D D I N G',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',32),fill='#ffc967',anchor='mm')
    icon.resize((512,512),Image.Resampling.LANCZOS).save(BUILD/'icon_fieldWildlife.png')
    compress('icon_fieldWildlife',True)
