-- Buteo buteo. The head counter-rotates as the body rises to a perched posture.
DMBuzzardPose={}
local B=DMBuzzardPose
local sin,cos=math.sin,math.cos
function B.bind(root,name)
    local r={root=root,name=name,lift=.1795,span=1.26,height=.41,radius=.13,front=.23,rear=.31}
    r.body=getChild(root,"body")
    if not r.body or r.body==0 then return end
    for _,n in ipairs({"talons","tail","head","armL","armR","foldL","foldR"}) do
        r[n]=getChild(r.body,n)
        if not r[n] or r[n]==0 then return end
    end
    r.left=getChild(r.armL,"hand")
    r.right=getChild(r.armR,"hand")
    if not r.left or r.left==0 or not r.right or r.right==0 then return end
    return r
end
function B.animate(r,state,t,phase,speed,progress)
    local unfold=state=="perch" and 0 or (state=="launch" and math.min(1,progress*2.5) or 1)
    local sit=1-unfold
    local wing=math.max(.001,unfold)
    local closed=math.max(.001,sit)
    local beat=state=="glide" and .038*sin(t*1.52) or .56*sin(phase)
    local up=.123+beat
    local twist=.04+.19*math.min(0,beat)
    setRotation(r.body,-.755*sit-.044*unfold,0,0)
    setRotation(r.head,.62*sit+unfold*(.14+.115*sin(t*.8))+.075*cos(t*1.05),
        (.49*sin(.91*t)+.18*sin(2*t))*(.48+.52*sit),.038*cos(.89*t))
    setRotation(r.talons,.755*sit+1.53*unfold,0,0)
    setRotation(r.tail,.27*sit+.032*cos(t*1.61),.062*sin(.84*t),0)
    setScale(r.tail,.44*sit+unfold*(.92+.07*sin(t*.49)),1,1)
    setScale(r.armL,wing,wing,wing)
    setScale(r.armR,wing,wing,wing)
    setScale(r.foldL,closed,closed,closed)
    setScale(r.foldR,closed,closed,closed)
    setRotation(r.armL,0,-twist,-up)
    setRotation(r.armR,0,twist,up)
    local flex=state=="glide" and -.072 or -.07-.2*cos(phase)
    setRotation(r.left,0,-.05,-flex)
    setRotation(r.right,0,.05,flex)
    return 0
end
