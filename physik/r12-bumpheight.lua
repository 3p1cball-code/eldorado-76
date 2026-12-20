-- Low-speed articulation, relative to each local frame rail pair. The tyres
-- and the frame also deflect, so a 160 mm ramp need not give 160 mm travel.
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
engine:setDynamicCollisionEnabled(1)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local function spawn(id,name,z)
  local path="vehicles/eld76_"..name.."/"
  local d=require("jbeam/loader").loadVehicleStage1(id,path,nil)
  return assert(engine:spawnObject2(id,path,lpack.encode({vdata=d.vdata,config=d.config}),Vector3(0,0,z)))
end
local function step(n)
  for i=1,n do
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
local ramp=spawn(2,"bump",0)
local car=spawn(1,"cadillac",.4)
step(350)
ramp:queueLuaCommand([[
for _,k in ipairs({"k0","k3","q0_0","q6_3","q6_2","q12_3"}) do
  local p=obj:getPosition()+obj:getNodePosition(beamstate.nodeNameMap[k])
  print("ROAD "..k.." "..tostring(p))
end
]])
step(2)
