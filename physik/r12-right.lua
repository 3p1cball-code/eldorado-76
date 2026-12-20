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
  return assert(engine:spawnObject2(id,path,lpack.encode({vdata=d.vdata,config=d.config}),Vector3(id==2 and -1.64 or 0,0,z)))
end
local function step(n)
  for i=1,n do
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
local ramp=spawn(2,"ramp",-1.3)
local car=spawn(1,"cadillac",.4)
step(350)
ramp:queueLuaCommand([[
for _,k in ipairs({"k0","k3","q0_0","q6_3","q6_2","q12_3"}) do
  local p=obj:getPosition()+obj:getNodePosition(beamstate.nodeNameMap[k])
  if k=="q6_3" then assert(math.abs(p.z)<.0001) end
  if k=="q6_2" then assert(math.abs(p.z-.16)<.0001) end
  print("ROAD "..k.." "..tostring(p))
end
]])
car:queueLuaCommand([[
obj:setSleepingEnabled(false)
controller.mainController.setGearboxMode('realistic')
controller.mainController.shiftToGearIndex(0)
input.event('parkingbrake',0,1)
local function p(k) return obj:getNodePosition(beamstate.nodeNameMap[k]) end
local function hub(k) return (p(k.."i")+p(k.."o"))*.5 end
local function rail(i,s) return (p("r"..i..s.."1")+p("r"..i..s.."0"))*.5 end
local function mid(i) return (rail(i,"L")+rail(i,"R"))*.5 end
local base={}
local function delta(key,q)
  base[key]=base[key] or q
  return 1000*(q-base[key])
end
function sample(tag)
  local d={}
  for _,ax in ipairs({"F","R"}) do
    local i=ax=="F" and 2 or 10
    local x=rail(i,"L")-rail(i,"R")
    local z=x:cross(mid(i+1)-mid(i-1)):normalized()
    for _,side in ipairs({"L","R"}) do
      local w=ax..side
      local a,b=ax=="F" and "tower" or "rst",ax=="F" and "lower" or "rs"
      d[w]=delta(w,(hub(w)-mid(i)):dot(z))
      d[w.."s"]=delta(w.."s",-(p(a..side)-p(b..side)):length())
      d[w.."h"]=delta(w.."h",(obj:getPosition()+hub(w)).z)
    end
  end
  local broken=0
  for i in pairs(v.data.beams) do if obj:beamIsBroken(i) then broken=broken+1 end end
  local f,r=d.FR-d.FL,d.RL-d.RR
  print(string.format("POSE x=%.3f y=%.3f v=%.3f dx=%.3f railF=%.3f railR=%.3f",
    obj:getPosition().x,obj:getPosition().y,obj:getVelocity():length(),(obj:getPosition()+hub("FR")).x,
    (rail(2,"L")-rail(2,"R")).z,(rail(10,"L")-rail(10,"R")).z))
  local forces={}
  for _,w in pairs(wheels.wheels) do forces[w.name]=w.downForce or 0 end
  print(string.format("RAMP %s y=%.2f hubZ=%.1f/%.1f/%.1f/%.1f travel=%.1f/%.1f/%.1f/%.1f spring=%.1f/%.1f/%.1f/%.1f F=%.1f R=%.1f front=%.1f%% load=%.0f/%.0f/%.0f/%.0f broken=%d",
    tag,(obj:getPosition()+hub("FR")).y,d.FLh,d.FRh,d.RLh,d.RRh,d.FL,d.FR,d.RL,d.RR,d.FLs,d.FRs,d.RLs,d.RRs,
    f,r,100*f/math.max(1,f+r),forces.FL,forces.FR,forces.RL,forces.RR,broken))
end
function drive(target)
  local y=(obj:getPosition()+hub("FR")).y
  local v=math.min(.65,math.max(-.15,2*(y-target)))
  thrusters.applyAccel(vec3(0,(-v-obj:getVelocity().y)/.10,0),.10)
end
sample("flat")
]])
step(2)
for _,target in ipairs({-3.52,-5.1}) do
  for i=1,60 do car:queueLuaCommand("drive("..target..")");step(10) end
  car:queueLuaCommand("input.event('brake',1,1)")
  step(180)
  car:queueLuaCommand("sample('"..(target< -4 and "top" or "half").."');input.event('brake',0,1)")
  step(2)
end
print("L67 FINISHED")
