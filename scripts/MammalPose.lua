-- Local mammal articulation. Model space is +Y up and +Z towards the nose.
-- The caller owns root orientation, collision contact and the fox's pounce arc.
DMMammalPose={}
local P=DMMammalPose
local sin,cos,pi,atan2,acos,sqrt,min,max=math.sin,math.cos,math.pi,math.atan2,math.acos,math.sqrt,math.min,math.max
local tau=2*pi
-- Neutral vectors (down, forward) in millimetres. The hock is fox-only.
local specs={
    redFox={height=.53,radius=.17,front=.44,rear=.67,arm={124,-59,147,65},hip={112,67,55,-105,87,23}},
    europeanRabbit={height=.405,radius=.095,front=.23,rear=.23,arm={41,-20,50,35},hip={46,56,46,-71}},
    hedgehog={height=.135,radius=.077,front=.14,rear=.14,arm={20,-10,20,22},hip={19,16,22,-25}}
}

local function bindLeg(b,side,front,spec)
    local upper=getChild(b,(front and "arm" or "hip")..side)
    if not upper or upper==0 then return end
    local lower=getChild(upper,front and "fore" or "shin")
    if not lower or lower==0 then return end
    local hock
    if spec[5] then
        hock=getChild(lower,"hock")
        if not hock or hock==0 then return end
    end
    local foot=getChild(hock or lower,"foot")
    if not foot or foot==0 then return end
    local a,b1,c,d=spec[1],spec[2],spec[3],spec[4]
    local l1,l2=sqrt(a*a+b1*b1),sqrt(c*c+d*d)
    return {upper=upper,lower=lower,hock=hock,foot=foot,front=front,left=side=="L",
        a=l1,b=l2,dy=a+c,dz=b1+d,baseA=atan2(b1,a),baseB=atan2(d,c)}
end

function P.bind(root,name)
    local spec=specs[name]
    if not spec or not root or root==0 then return end
    local b=getChild(root,"body")
    if not b or b==0 then return end
    local neck=getChild(b,"neck")
    if not neck or neck==0 then return end
    local h=getChild(neck,"head")
    if not h or h==0 then return end
    local r={root=root,name=name,lift=0,radius=spec.radius,height=spec.height,
        front=spec.front,rear=spec.rear,body=b,neck=neck,head=h,
        left=getChild(h,"earL"),right=getChild(h,"earR"),tail=getChild(b,"tail"),legs={}}
    if not r.left or r.left==0 or not r.right or r.right==0 or not r.tail or r.tail==0 then return end
    for _,s in ipairs({"L","R"}) do
        for j=1,2 do
            local leg=bindLeg(b,s,j==1,j==1 and spec.arm or spec.hip)
            if not leg then return end
            r.legs[#r.legs+1]=leg
        end
    end
    return r
end

local function clamp(v,a,b) return max(a,min(b,v)) end
local function ramp(t)
    local x=clamp(t,0,1)
    return x*x*(3-2*x)
end

-- Two-segment planar inverse kinematics with opposing elbow and knee
-- bends. Keep the paw parallel to the collision plane during stance.
local function plant(l,reach,lift,bodyRotation)
    local a,b=l.a,l.b
    local dy=l.dy-lift
    local lim=sqrt(max(0,(a+b-.04)^2-dy*dy))
    local dz=clamp(l.dz+reach,-lim,lim)
    local d=sqrt(dy*dy+dz*dz)
    local axis=atan2(dz,dy)
    local sign=l.front and -1 or 1
    local theta=l.baseA-axis-sign*acos(clamp((d*d+a*a-b*b)/(2*d*a),-1,1))
    local phi=l.baseB-axis+sign*acos(clamp((d*d+b*b-a*a)/(2*d*b),-1,1))
    setRotation(l.upper,theta-bodyRotation,0,0)
    setRotation(l.lower,phi-theta,0,0)
    if l.hock then
        setRotation(l.hock,-phi,0,0)
        setRotation(l.foot,0,0,0)
    else
        setRotation(l.foot,-phi,0,0)
    end
end

local function step(t,span,rise,stance)
    t=t%1
    if t<stance then return (1-2*t/stance)*span,0 end
    local q=(t-stance)/(1-stance)
    return (2*ramp(q)-1)*span,rise*sin(q*pi)^2
end

function P.animate(r,state,time,phase,speed,progress)
    local fox=r.name=="redFox"
    local rabbit=r.name=="europeanRabbit"
    local move=state=="walk" or state=="trot" or state=="flee"
    local run=state=="flee"
    local trot=state=="trot"
    local sniff=state=="sniff" or state=="graze"
    local t=time
    local p=clamp(progress or .5,0,1)
    local ease=ramp(p*5)*ramp((1-p)*5)
    local rise=rabbit and state=="upright" and ease or 0
    local jump=fox and state=="pounce" and sin(p*pi) or 0
    local upright=-.81*rise
    -- Rotate about the hip when sitting up, leaving both hind feet planted.
    setRotation(r.body,upright,0,0)
    setTranslation(r.body,0,.108*(1-cos(upright))-.092*sin(upright),
        -.092*(1-cos(upright))-.108*sin(upright))
    local look=sin(t*1.72)*.14+sin(t*.61)*.16
    local tilt=sin(t*3.3)*.026
    local beat=move and sin(phase) or 0
    local down=sniff and ease or 0
    if state=="listen" then
        look=look+ease*.44*sin(t*2.8)
        tilt=tilt-.11*ease
    end
    if fox then
        setRotation(r.neck,1.43*down+.12*jump+.035*beat,look*.23*(1-down),0)
        setRotation(r.head,-.32*down+tilt+.14*jump,look*.77,.059*sin(t*1.7))
        setRotation(r.tail,(move and .23 or .015)+.071*sin(t*2.1)+.17*jump,
            .14*sin(t*1.81)+.061*beat,0)
    elseif rabbit then
        setRotation(r.neck,.715*down+.29*rise+.041*beat,look*.29*(1-down),0)
        setRotation(r.head,.045*down+tilt+.39*rise,look*.71,.037*sin(t*2.2))
        setRotation(r.tail,(move and .44 or .11)+.16*beat,0,0)
    else
        setRotation(r.neck,.17*down+tilt+.04*beat,.13*sin(t*4.6),0)
        setRotation(r.head,.078*down+.047*sin(t*6.7),look*.65,.027*beat)
        setRotation(r.tail,0,.13*sin(t*2.3),0)
    end
    local back=(run and (rabbit and .86 or .39) or 0)+.13*down
    for i=1,2 do
        local s=i==1 and -1 or 1
        local flick=max(0,sin(t*3.13+i*2.1))^14
        local strength=(fox or rabbit) and 1 or .2
        setRotation(i==1 and r.left or r.right,strength*(-back-.21*flick+.078*sin(t*2.42+i)),
            strength*(s*.15*flick-look*.31),s*strength*(.075*sin(t*2.1+i)-.13*flick))
    end

    local bound=rabbit and move and (run or trot)
    local u=(phase/tau)%1
    local flight=bound and sin(pi*clamp((u-.13)/.74,0,1))^2 or 0
    for _,l in ipairs(r.legs) do
        local reach,lift=0,0
        if jump>0 then
            reach=(l.front and 94 or -83)*jump
            lift=(l.front and 32 or 48)*jump
        elseif bound then
            reach=flight*(l.front and 47 or -78)*(-cos(tau*u))
            lift=flight*(l.front and 12 or 18)
            if l.front then reach=reach+flight*11*sin(phase) end
        elseif move then
            local offset=l.left and 0 or .5
            if not l.front then offset=offset+(trot and .5 or .27) end
            local span=fox and 107 or rabbit and 28 or 21
            local height=fox and 59 or rabbit and 19 or 11
            if fox and run then
                offset=(l.left and 0 or .1)+(l.front and 0 or .50)
                span,height=139,78
            end
            reach,lift=step(u+offset,span,height,trot and .5 or run and .43 or .62)
        end
        if rise>0 and l.front then
            -- Tuck the forepaws while sitting on the hindquarters.
            setRotation(l.upper,.38*rise,0,0)
            setRotation(l.lower,-.19*rise,0,0)
            setRotation(l.foot,1.33*rise,0,0)
        else
            plant(l,reach,lift,upright)
        end
    end
    return flight*(run and .12 or .053)
end
