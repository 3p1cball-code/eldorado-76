-- Full throttle on level asphalt until the speed settles; resistance split.
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local path="vehicles/eld76_cadillac/"
local data=require("jbeam/loader").loadVehicleStage1(1,path,nil)
local car=assert(engine:spawnObject2(1,path,lpack.encode({vdata=data.vdata,config=data.config}),Vector3(0,0,.39)))
local function step(n)
  for i=1,n do
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
step(400)
car:queueLuaCommand([[
obj:setSleepingEnabled(false)
controller.mainController.setGearboxMode('realistic')
controller.mainController.shiftToGearIndex(2)
input.event('parkingbrake',0,1)
input.event('throttle',1,1)
function top(tag)
  local e=electrics.values
  local drive,av=0,0
  for _,w in pairs(wheels.wheels) do
    drive=drive+w.propulsionTorque*w.wheelDir
    if w.name=="FL" then av=w.angularVelocity*w.wheelDir end
  end
  local eng=powertrain.getDevice("mainEngine")
  local conv=powertrain.getDevice("torqueConverter")
  print(string.format("TOP %s v=%.1f km/h rpm=%.0f gear=%s engineTorque=%.0f wheelTorque=%.0f wheelForce=%.0f N slip=%.2f conv=%.2f",
    tag,3.6*obj:getVelocity():length(),e.rpm or 0,tostring(e.gear),eng and eng.outputTorque1 or -1,drive,drive/.365,
    av*.365/math.max(obj:getVelocity():length(),.1)-1,conv and (conv.outputAV1/math.max(conv.inputAV,1)) or -1))
end
]])
for i=1,16 do step(500);car:queueLuaCommand("top('t"..(i*5).."')") end
-- Coast-down in neutral from the reached speed: deceleration = resistance / mass.
car:queueLuaCommand("input.event('throttle',0,1);controller.mainController.shiftToGearIndex(1)")
car:queueLuaCommand("vPrev=obj:getVelocity():length()")
for i=1,30 do
  step(100)
  car:queueLuaCommand("local v=obj:getVelocity():length();print(string.format('COAST v=%.1f km/h decel=%.3f m/s2 force=%.0f N',3.6*v,(vPrev-v),(vPrev-v)*2351));vPrev=v")
end
-- Low-speed coast-down: mostly rolling and driveline drag.
engine:deleteAllObjects()
car=assert(engine:spawnObject2(1,path,lpack.encode({vdata=data.vdata,config=data.config}),Vector3(0,0,.39)))
step(300)
car:queueLuaCommand("obj:setSleepingEnabled(false);controller.mainController.setGearboxMode('realistic');controller.mainController.shiftToGearIndex(1);input.event('parkingbrake',0,1);input.event('brake',0,1)")
step(200)
car:queueLuaCommand("thrusters.applyVelocity(vec3(0,-14,0),.1)")
step(150)
car:queueLuaCommand("controller.mainController.setGearboxMode('realistic');controller.mainController.shiftToGearIndex(1);vPrev=obj:getVelocity():length()")
for i=1,4 do
  step(100)
  car:queueLuaCommand("local v=obj:getVelocity():length();print(string.format('COAST v=%.1f km/h decel=%.3f m/s2 force=%.0f N',3.6*v,(vPrev-v),(vPrev-v)*2351));vPrev=v")
end
step(2)
print("L67 FINISHED")
