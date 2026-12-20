-- Steady turn at fixed speed: a small tangential correction only, no lateral force.
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
engine:setDynamicCollisionEnabled(1)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local function step(n)
  for i=1,n do
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
local cars={"eld76_cadillac"}
if FS:fileExists("/stockturn.flag") then cars={"bluebuck","barstow","moonhawk","eld76_cadillac"} end
for _,name in ipairs(cars) do
  local path="vehicles/"..name.."/"
  local pc=jsonReadFile("/"..path.."info.json").default_pc
  local data=require("jbeam/loader").loadVehicleStage1(1,path,assert(jsonReadFile("/"..path..pc..".pc")))
  local packed=lpack.encode({vdata=data.vdata,config=data.config})
  for _,test in ipairs({{10,1},{35,.25},{65,.10},{95,.05}}) do
    engine:deleteAllObjects()
    local car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.4)))
    step(280)
    car:queueLuaCommand([[
obj:setSleepingEnabled(false)
controller.mainController.setGearboxMode('realistic')
controller.mainController.shiftToGearIndex(0)
input.event('parkingbrake',0,1)
local speed=]]..test[1]..[[/3.6
thrusters.applyVelocity(vec3(0,-speed,0),.25)
local ref=v.data.refNodes[0]
local function yaw()
  local h=obj:getNodePosition(ref.back)-obj:getNodePosition(ref.ref)
  return math.atan2(h.x,h.y)
end
local function angle(a,b) return math.atan2(math.sin(a-b),math.cos(a-b)) end
local zero,prev,peak,dist,sum,count,inputSum
function turn(i)
  local vel=obj:getVelocity()
  vel.z=0
  local s=vel:length()
  if s>.1 then thrusters.applyAccel(vel*((speed-s)/s/.1),.1) end
  local a=yaw()
  if i==0 then
    zero,prev,peak,dist,sum,count,inputSum=a,a,0,0,0,0,0
    input.event('steering',]]..test[2]..[[,FILTER_DIRECT)
  elseif i==4 then early=math.abs(angle(a,zero))
  elseif i>15 then
    local side=(obj:getNodePosition(ref.left)-obj:getNodePosition(ref.ref)):normalized()
    peak=math.max(peak,math.abs(math.asin(side.z)))
    dist=dist+s*.1001
    sum=sum+angle(a,prev)
    count=count+1
    inputSum=inputSum+electrics.values.steering_input
  end
  prev=a
  if i==35 then
    local br=0
    for k in pairs(v.data.beams) do if obj:beamIsBroken(k) then br=br+1 end end
    print(string.format("TURN ]]..name.." "..pc..[[ target=%d v=%.1f in=%.3f D=%.2f yaw400=%.2f roll=%.2f br=%d",speed*3.6,dist*3.6/(count*.1001),inputSum/count,2*dist/math.abs(sum),math.deg(early),math.deg(peak),br))
  end
end
]])
    step(55)
    for i=-6,35 do car:queueLuaCommand("turn("..i..")");step(10) end
  end
end
print("L67 FINISHED")
