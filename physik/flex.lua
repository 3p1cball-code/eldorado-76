-- Compare elastic displacement against the settled car, removing rigid-body
-- translation and rotation with an 1.5 m reference chord across the cockpit.
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
engine:setDynamicCollisionEnabled(1)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local path="vehicles/eld76_cadillac/"
local data=require("jbeam/loader").loadVehicleStage1(1,path,nil)
local car=assert(engine:spawnObject2(1,path,lpack.encode({vdata=data.vdata,config=data.config}),Vector3(0,0,.39)))
car:queueLuaCommand([[
obj:setSleepingEnabled(false)
local function p(k) return obj:getNodePosition(beamstate.nodeNameMap[k]) end
local function mid(a,b) return (p(a)+p(b))*.5 end
local ref,peak={},{}
local prevVz,peakG=nil,0
function sample(tag)
  local vz=obj:getVelocity().z
  if prevVz then peakG=math.max(peakG,math.abs(vz-prevVz)/(.01001*9.81)) end
  prevVz=vz
  local o=mid("r6L1","r6R1")
  local x=(p("r6L1")-p("r6R1")):normalized()
  local z=x:cross(mid("r8L1","r8R1")-mid("r5L1","r5R1")):normalized()
  local y=z:cross(x)
  local function at(a) return vec3(a:dot(x),a:dot(y),a:dot(z)) end
  local function watch(key,q)
    if not ref[key] then ref[key]=q end
    peak[key]=math.max(peak[key] or 0,(q-ref[key]):length()*1000)
  end
  for _,k in ipairs({"r0L1","r13L1","bumperF_2_4","bumperR_1_4","hood_3_2","lid_2_2","header0","bow2_2","doorL_2_3","wingL_2_0","c8P3L","steer0","e1L1","FLi","RLi"}) do
    watch(k,at(p(k)-o))
  end
  watch("twist",vec3(0,0,(p("r2L1")-p("r2R1")):dot(z)/.804-(p("r10L1")-p("r10R1")):dot(z)/1.03))
  watch("hoodGap",at(p("hood_2_4")-p("wingL_3_3")))
  watch("doorGap",at(p("doorL_2_3")-p("c7P3L")))
  watch("lidGap",at(p("lid_2_4")-p("c15D0L")))
  watch("roofGap",at(p("bow0_3")-p("apillar1L")))
  if tag then
    local s={}
    for k,v in pairs(peak) do s[#s+1]=string.format("%s=%.2f",k,v) end
    table.sort(s)
    local broken=0
    for id in pairs(v.data.beams) do if obj:beamIsBroken(id) then broken=broken+1 end end
    print(string.format("FLEX %s v=%.1f broken=%d peakG=%.3f %s",tag,3.6*obj:getVelocity():length(),broken,peakG,table.concat(s," ")))
    peakG,prevVz=0,nil
    peak={}
  end
end
]])
local function run(n,tag)
  for i=1,n do
    if tag then car:queueLuaCommand(i==n and ("sample('"..tag.."')") or "sample()") end
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
run(1200)
run(100,"rest")
car:queueLuaCommand("thrusters.applyVelocity(vec3(0,0,1.4),.08)")
run(12,"kick")
run(88,"bounce")
run(100,"decay1")
run(100,"decay2")
run(200)
car:queueLuaCommand([[controller.mainController.setGearboxMode('realistic');controller.mainController.shiftToGearIndex(2);input.event("parkingbrake",0,1);input.event("throttle",1,1)]])
run(700,"launch")
car:queueLuaCommand("input.event('throttle',0,1);input.event('steering',.18,1)")
run(95,"turn")
car:queueLuaCommand("input.event('steering',-.18,1)")
run(110,"reverse")
car:queueLuaCommand("input.event('steering',0,1);input.event('brake',1,1)")
run(450,"brake")
run(100,"after")
run(3)
print("L67 FINISHED")
