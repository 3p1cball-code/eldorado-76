require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
engine:setDynamicCollisionEnabled(1)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local path="vehicles/eld76_cadillac/"
local data=require("jbeam/loader").loadVehicleStage1(1,path,nil)
-- The console skips this stage of the game loader.
require("jbeam/sections/camera").process(1,data.vdata)
local cam=assert(data.vdata.cameras.driver)
local eye=data.vdata.nodes[cam.camNodeID].pos
print("DRIVER "..dumps(eye).." "..tostring(cam.seatSide))
local onboard
for _,c in pairs(data.vdata.cameras.onboard) do if c.name=="driver" then onboard=c end end
assert(cam.seatSide=="left" and onboard.isInside and onboard.camNodeID==cam.camNodeID)
-- Capture the exact commands addressed to the renderer in the console VM.
-- There is no graphics object in this VM, so this only checks switching.
local alpha={}
local target={setMeshAlpha=function(_,a,mesh) alpha[mesh]=a end}
if not be then
  be={getObjectByID=function(_,id) assert(id==1);return target end}
end
local car=assert(engine:spawnObject2(1,path,lpack.encode({vdata=data.vdata,config=data.config}),Vector3(0,0,.39)))
local function step(n)
  for i=1,n do
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
step(400)
local function switches(tag)
  print("COVER "..tag.." "..tostring(alpha.eld76_top_well_cover).." "..tostring(alpha.eld76_convertible_top).." "..tostring(alpha.eld76_gusset_3))
end
switches("start")
car:queueLuaCommand([[
obj:setSleepingEnabled(false)
function frame(tag)
  local function at(k) return obj:getNodePosition(beamstate.nodeNameMap[k]) end
  local o=at("origin")
  local x=(at("left")-at("right")):normalized()
  local z=x:cross(at("back")-o):normalized()
  local y=z:cross(x)
  local function coord(p) return string.format("%.5f %.5f %.5f",p:dot(x),p:dot(y),p:dot(z)+.35) end
  local br=0
  for i,b in pairs(v.data.beams) do if obj:beamIsBroken(i) then br=br+1 end end
  local groups={}
  for g in pairs(beamstate.deformGroupsTriggerBeam) do groups[#groups+1]=g end
  print("FRAME "..tag.." broken="..br.." roof="..string.format("%.5f",controller.getControllerSafe("eld76Motion").position("roof")).." groups="..table.concat(groups,",").." eye="..coord(obj:getNodePosition(]]..cam.camNodeID..[[)-o))
  for i,n in pairs(v.data.nodes) do
    if n.name and (n.name:find("^bow") or n.name:find("^door[LR]") or n.name:find("^window[LR]") or n.name:find("^quarterWindow[LR]")) then
      print("PT "..tag.." "..n.name.." "..coord(obj:getNodePosition(i)-o))
    end
  end
end
function act(k) controller.getControllerSafe("eld76Motion").toggle(k) end
frame("start")
act("roof")
]])
for i=0,20 do
  step(i==0 and 200 or 40)
  if i==10 then switches("moving") end
  if i==15 then switches("late") end
  car:queueLuaCommand("frame('up"..i.."')")
end
step(80)
switches("down")
car:queueLuaCommand("frame('down');act('doorL');act('doorR')")
step(180)
car:queueLuaCommand("frame('open');act('doorL');act('doorR')")
step(180)
car:queueLuaCommand("act('roof')")
step(1100)
car:queueLuaCommand("frame('end')")
step(3)
switches("end")
print("L67 FINISHED")
