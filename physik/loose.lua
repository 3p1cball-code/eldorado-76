-- Release hood or lid from all fasteners and watch where its nodes come to rest.
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
engine:setDynamicCollisionEnabled(1)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local path="vehicles/eld76_cadillac/"
local data=require("jbeam/loader").loadVehicleStage1(1,path,nil)
local packed=lpack.encode({vdata=data.vdata,config=data.config})
local function step(n) for i=1,n do engine:update(.01001,.01001); assert(not engine:instabilityDetected(),"unstable") end end
for _,part in ipairs({"hood","lid"}) do
  for _,kick in ipairs({0,3}) do
    engine:deleteAllObjects()
    local car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.39)))
    step(500)
    car:queueLuaCommand([[
obj:setSleepingEnabled(false)
local part="]]..part..[["
local function mine(i) local n=v.data.nodes[i].name or ""; return n:find("^"..part.."_")~=nil or n:find("^"..part.."rib_")~=nil end
for id,b in pairs(v.data.beams) do if mine(b.id1)~=mine(b.id2) then obj:breakBeam(id) end end
start={}
for i,n in pairs(v.data.nodes) do if mine(i) then start[i]=obj:getNodePosition(i) end end
if ]]..kick..[[>0 then for i in pairs(start) do obj:applyForceVector(i,vec3(0,0,]]..kick..[[*2000)) end end
function rest(tag)
  local worst,wn,sum,count=0,"",0,0
  local o=obj:getNodePosition(beamstate.nodeNameMap.origin)
  for i,p0 in pairs(start) do
    local dz=(obj:getNodePosition(i).z-p0.z)
    sum=sum+dz;count=count+1
    if dz<worst then worst=dz;wn=v.data.nodes[i].name end
  end
  print(string.format("LOOSE %s %s mean=%.0f worst=%.0f mm at %s",part,tag,1000*sum/count,1000*worst,wn))
end
]])
    step(5)
    car:queueLuaCommand("rest('kick"..kick.." 0.05s')")
    step(150);car:queueLuaCommand("rest('kick"..kick.." 1.5s')")
    step(300);car:queueLuaCommand("rest('kick"..kick.." 4.5s')")
    step(3)
  end
end
print("L67 FINISHED")
