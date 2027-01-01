-- Read-only, client-local adjustment to an already eligible wild visit.
-- Never open a PF screen, request a stream or create a farmland score record.
DMFieldHealth={}
local H=DMFieldHealth

local function between(n,lo,hi)
    return type(n)=="number" and n>=lo and n<=hi
end

local function operators(mission,lands,score,remote)
    local manager=mission.realisticFarmFinance
    if not manager then return lands.farmlandMapping end
    -- Use the same effective occupants as Realistic Farm Administration's
    -- Precision Farming integration, without replacing the legal mapping.
    local env=FS25_DM_RealisticFarmFinance
    local bridge=type(env)=="table" and env.RFF_PrecisionFarmingIntegration
    if type(bridge)~="table" or bridge.scoreModule~=score
        or type(bridge.getScoreFarmlandMapping)~="function"
        or type(manager)~="table" or type(manager.repository)~="table"
        or not manager.repository.loaded then return end
    if remote and (type(manager.multiplayer)~="table" or not manager.multiplayer.ready) then return end
    return bridge:getScoreFarmlandMapping(lands.farmlandMapping)
end

-- PF's getFarmlandData allocates missing records even on a read. Use the
-- existing component getters only for present data. Unworked server entries
-- have the same 0.5 contribution as PF's own five initial states.
local function component(value,id,remote)
    local object=value.object
    local row=object.farmlandDatas[id]
    if row==nil and not remote then return .5 end
    if type(row)~="table" then return end
    if remote or row.clientScore~=nil then return row.clientScore end
    return object:getScore(id)
end

local known={NITROGEN=true,LIME=true,HERBICIDE=true,SOIL_SAMPLING=true,TILLAGE=true}
local function supported(values)
    if type(values)~="table" or #values~=5 then return false end
    local total,used=0,{}
    for i=1,#values do
        local value=values[i]
        if type(value)~="table" or not known[value.id] or used[value.id]
            or not between(value.maxScore,0,100) or type(value.object)~="table"
            or type(value.object.farmlandDatas)~="table"
            or type(value.object.getScore)~="function" then return false end
        used[value.id]=true
        total=total+value.maxScore
    end
    return total==100
end

function H.multiplier(x,z)
    local env=FS25_precisionFarming
    local provider=type(env)=="table" and env.g_precisionFarming or g_precisionFarming
    local score=type(provider)=="table" and provider.environmentalScore
    if type(score)~="table" or type(score.getTotalScore)~="function" then return 1 end
    local mission,lands=g_currentMission,g_farmlandManager
    if not mission or type(mission.getFarmId)~="function" or type(mission.getIsServer)~="function"
        or not lands or type(lands.farmlandMapping)~="table"
        or type(lands.getFarmlandIdAtWorldPosition)~="function"
        or type(lands.getFarmlandById)~="function" then return 1 end
    local farm=mission:getFarmId()
    if not between(farm,1,FarmManager.MAX_FARM_ID) then return 1 end
    local anchor=lands:getFarmlandIdAtWorldPosition(x,z)
    if type(anchor)~="number" or anchor<=0 or not lands:getFarmlandById(anchor) then return 1 end
    local remote=not mission:getIsServer()
    local mapping=operators(mission,lands,score,remote)
    local values=score.scoreValues
    if type(mapping)~="table" or mapping[anchor]~=farm or not supported(values) then return 1 end

    -- Match EnvironmentalScore:getTotalScore's area threshold and weighting.
    -- Check the selected vegetation patch, never apply our score across a boundary.
    local area,weighted=0,0
    for id,owner in pairs(mapping) do
        if owner==farm then
            local parcel=lands:getFarmlandById(id)
            local size=parcel and parcel.totalFieldArea
            if type(size)=="number" and size>.01 and size<math.huge then
                local points=0
                for i=1,#values do
                    local fraction=component(values[i],id,remote)
                    if not between(fraction,0,1) then return 1 end
                    points=points+fraction*values[i].maxScore
                end
                area=area+size
                weighted=weighted+size*points
            end
        end
    end
    if area==0 or not (weighted<math.huge) then return 1 end
    local points=weighted/area
    return math.max(.8,math.min(1.2,1+(points-50)*.004))
end
