-- Local articulation only. The shared wildlife controller owns world motion,
-- perches, surface selection, approach/escape paths, season and visibility.
DMFarmlandBirdPose={}
local B=DMFarmlandBirdPose
local sin,cos,sqrt,min,max=math.sin,math.cos,math.sqrt,math.min,math.max
local function ease(u)
    u=min(1,max(0,u))
    return u*u*(3-2*u)
end

-- Millimetres. Modelled shoulder clearance, total height, trunk collision
-- radius, full span, trunk depth, length, head centre Y/Z, bill reach,
-- ankle radius and walking stride. Source geometry in farmland_birds.py.
local forms={
    pheasant={165,361,172,820,83,312,151,142,73,5,260},
    pheasantHen={143,303,155,740,71,285,126,131,66,4.4,260},
    lapwing={116,250,92,840,45,168,77,72,55,2.2,180},
    skylark={58,113,56,330,24,103,33,40,30,1.12,70},
    yellowhammer={52,103,53,260,23,95,33,36,28,1.03,70},
    starling={77,142,77,400,33,139,43,55,47,1.51,85},
    greyPartridge={103,212,117,460,64,218,77,80,55,3.56,150}
}
local function child(parent,key)
    if not parent or parent==0 then return end
    local id=getChild(parent,key)
    if id and id~=0 then return id end
end
function B.bind(root,name)
    local f=forms[name]
    if not f then return end
    local body=child(root,"body")
    local neck=child(body,"neck")
    local head=child(neck,"head")
    local tail=child(body,"tail")
    if not head or not tail then return end
    local r={name=name,root=root,body=body,neck=neck,head=head,tail=tail,
        lift=f[1]*.001,height=f[2]*.001,radius=f[3]*.001,span=f[4]*.001,
        stride=f[11]*.001,hip=-f[5]*.51,sole=1.23*f[10]-f[1],depth=f[5],sides={}}
    -- Solve the head drop at maximum peck. Aim the tip just above the
    -- support plane. The neck and head rotate around two separate pivots.
    local ny,nz=.15*f[5],.275*f[6]
    local dy,dz=f[7]-ny,f[8]-nz
    local target=-f[1]+sin(1.36)*f[9]+max(.89,f[10]*.35)
    local drop=target-ny*cos(.42)+nz*sin(.42)
    r.peck=math.atan2(dy,dz)-math.asin(max(-1,min(1,drop/sqrt(dy*dy+dz*dz))))
    for i,side in ipairs({"L","R"}) do
        local arm=child(body,"arm"..side)
        local fold=child(body,"fold"..side)
        local leg=child(body,"leg"..side)
        local foot=child(leg,"foot")
        local hand=child(arm,"hand")
        if not hand or not foot or not fold then return end
        r.sides[i]={s=i==1 and -1 or 1,arm=arm,hand=hand,fold=fold,leg=leg,foot=foot}
    end
    return r
end

local function placeFoot(r,j,pitch,bob,along,lift,air)
    -- Invert the body transform at the hip. The metatarsus can flex while
    -- the supporting foot remains level and on the collision plane.
    local dy=r.hip*cos(pitch)+bob-r.sole-lift
    local dz=r.hip*sin(pitch)-along
    local length=sqrt(dy*dy+dz*dz)
    local k=length/(r.hip-r.sole)
    local flex=math.atan2(dz,dy)
    local tuck=r.name=="lapwing" and 1.43 or 1.26
    flex=flex*(1-air)+tuck*air
    k=k*(1-air)+(.63+.14*tuck)*air
    setRotation(j.leg,flex-pitch,0,0)
    setScale(j.leg,k,k,k)
    -- Lift the tarsus before curling the toes, to keep the hind claw
    -- clear on the first and last frames of ground contact.
    setRotation(j.foot,-flex-2.41*ease((air-.343)/.657),0,0)
    setScale(j.foot,1/k,1/k,1/k)
end

function B.animate(r,state,time,phase,speed,progress)
    local moving=state=="walk" or state=="run"
    local running=state=="run"
    local airborne=state=="fly" or state=="glide"
    local launch,land=state=="launch",state=="land"
    local u=min(1,max(0,progress or 0))
    local unfold=airborne and 1 or (launch and ease(u/.53) or (land and ease((1-u)/.47) or 0))
    local air=airborne and 1 or (launch and ease((u-.17)/.66) or (land and ease((.79-u)/.62) or 0))
    local peck=state=="peck" and ease(min(u/.436,(1-u)/.50)) or 0
    local stride=moving and r.stride*1000*(running and 1.45 or 1)*min(1,(speed or 0)/.12) or 0
    local bob=moving and r.depth*.043*(.5+.5*cos(phase*2)) or 0
    local pitch=peck*.42+(moving and (running and .121 or .046)+.023*sin(phase*2) or 0)+.117*air
    setTranslation(r.body,0,bob*.001,0)
    setRotation(r.body,pitch,0,0)
    local scan=(.29*sin(2.07*time)+.223*sin(4.13*time+.41)+.131*sin(7.37*time))*(1-peck)*(1-air)
    if moving then scan=scan*.36 end
    local reach=(moving and .057*sin(phase+.29) or .018*sin(1.57*time))*(1-peck)
    local bend=(r.peck-.42)*peck+reach+air*.54
    setRotation(r.neck,bend,scan*.23,0)
    setRotation(r.head,1.36*peck-pitch-bend+.037*sin(time*3.22)*(1-peck),scan*.77,-scan*.17)
    local sweep=moving and .064*sin(phase) or .033*sin(1.69*time)
    setRotation(r.tail,-pitch*.68+.023*sin(2.48*time),sweep,0)
    local fan=1+unfold*(land and .61 or .33)
    setScale(r.tail,fan,1,1)
    local flap=state=="glide" and .081+.057*sin(2.38*time) or .175+.83*sin(phase)
    -- Raise both shoulders during take-off and just before contact.
    local free=airborne and 1 or (launch and ease((u-.43)/.49) or (land and ease((.57-u)/.49) or 0))
    local angle=.82*(1-free)+flap*free
    local wrist=(state=="glide" and .045 or -.187*cos(phase)-.091)*air
    for i=1,2 do
        local j=r.sides[i]
        local s=j.s
        local along=0
        local lift=0
        if moving then
            local part=(phase/(2*math.pi)+(i-1)*.5)%1
            -- A support stroke spans half the gait period, followed by
            -- a faster lifted recovery. Opposite feet alternate.
            if part<.5 then
                along=stride*(.25-part)
            else
                along=stride*(ease(2*part-1)*.5-.25)
                lift=(running and .18 or .12)*r.depth*sin(2*math.pi*(part-.5))^2
            end
        end
        placeFoot(r,j,pitch,bob,along,lift,air)
        if r.lastUnfold~=unfold then
            local open=max(.001,unfold)
            local shut=max(.001,1-ease(unfold))
            setScale(j.arm,open,open,open)
            setScale(j.fold,shut,shut,shut)
            setVisibility(j.arm,unfold>0)
            setVisibility(j.fold,unfold<1)
        end
        setRotation(j.arm,0,s*.087*(1-air),s*angle)
        setRotation(j.hand,0,s*(.44*(1-unfold)+.043*cos(phase)),s*wrist)
    end
    r.lastUnfold=unfold
    return 0
end
