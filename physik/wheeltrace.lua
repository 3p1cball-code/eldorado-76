-- Full throttle in tight and fast corners: wheel shake, hub and stub loads.
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
engine:setDynamicCollisionEnabled(1)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local path="vehicles/eld76_cadillac/"
TRACE=true
local data=require("jbeam/loader").loadVehicleStage1(1,path,nil)
local packed=lpack.encode({vdata=data.vdata,config=data.config})
local function step(n)
  for i=1,n do
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
local probe=[[
obj:setSleepingEnabled(false)
local span={}
function shake(tag)
  local function p(k) return obj:getNodePosition(beamstate.nodeNameMap[k]) end
  local o=(p("r6L1")+p("r6R1"))*.5
  local x=(p("r6L1")-p("r6R1")):normalized()
  local z=x:cross((p("r8L1")+p("r8R1"))*.5-(p("r5L1")+p("r5R1"))*.5):normalized()
  local y=z:cross(x)
  for _,k in ipairs({"FLo","FRo","FLi","FRi","RLo","RRo","lowerL","lowerR","upperL","upperR","armL","armR"}) do
    local q=p(k)-o
    q=vec3(q:dot(x),q:dot(y),q:dot(z))
    local s=span[k] or {lo=vec3(q),hi=vec3(q)}
    s.lo=vec3(math.min(s.lo.x,q.x),math.min(s.lo.y,q.y),math.min(s.lo.z,q.z))
    s.hi=vec3(math.max(s.hi.x,q.x),math.max(s.hi.y,q.y),math.max(s.hi.z,q.z))
    span[k]=s
  end
  if tag=="trace" then
    local function L(a,b) return 1000*(p(a)-p(b)):length() end
    local ax=p("FRo")-p("FRi")
    ax=vec3(ax:dot(x),ax:dot(y),ax:dot(z))
    local w
    for _,ww in pairs(wheels.wheels) do if ww.name=="FR" then w=ww end end
    local e=electrics.values
    local ys={}
    for _,k in ipairs({"upperR","lowerR","armR","rackR","lowerforeR","loweraftR","upperforeR","towerR","FRo","FRi"}) do
      local q=p(k)-o
      ys[#ys+1]=string.format("%s=%.0f/%.0f",k,1000*q:dot(x),1000*q:dot(y))
    end
    print("POS "..table.concat(ys," "))
    print(string.format("TRACE in=%.3f st=%.1f yaw=%.1f pitch=%.1f rack=%.1f upFo=%.1f loFo=%.1f armFo=%.1f armFi=%.1f FoFi=%.1f av=%.0f drive=%.0f",
      e.steering_input or -9,e.steering or -9,math.deg(math.atan2(ax.y,-ax.x)),math.deg(math.atan2(ax.z,-ax.x)),L("rackR","armR"),L("upperR","FRo"),L("lowerR","FRo"),L("armR","FRo"),L("armR","FRi"),L("FRo","FRi"),
      w.angularVelocity*w.wheelDir,w.propulsionTorque*w.wheelDir))
    return
  end
  if not tag then return end
  local out={}
  for _,k in ipairs({"FLo","FRo","FLi","FRi","RLo","armL","armR"}) do
    local d=span[k].hi-span[k].lo
    out[#out+1]=string.format("%s=%.0f/%.0f/%.0f",k,d.x*1000,d.y*1000,d.z*1000)
  end
  span={}
  local av={}
  for _,w in pairs(wheels.wheels) do av[#av+1]=string.format("%s=%.0f",w.name,w.angularVelocity*w.wheelDir) end
  table.sort(av)
  local broken,first=0,""
  for id,b in pairs(v.data.beams) do
    if obj:beamIsBroken(id) then
      broken=broken+1
      if broken<=4 then first=first.." "..tostring(v.data.nodes[b.id1].name).."/"..tostring(v.data.nodes[b.id2].name) end
    end
  end
  print(string.format("WHEEL %s v=%.0f km/h steer=%.2f %s rad/s span(x/y/z mm) %s broken=%d%s",tag,3.6*obj:getVelocity():length(),
    electrics.values.steering_input or 0,table.concat(av," "),table.concat(out," "),broken,first))
end
]]
local function window(tag,n)
  for i=1,n do
    if i%2==0 then car:queueLuaCommand(i==n and ("shake('"..tag.."')") or "shake()") end
    step(1)
  end
end
for _,run in ipairs(TRACE and {{"lock",1,0}} or {{"lock",1,0},{"tight",.6,0},{"mid",.6,30},{"fast",.3,60}}) do
  engine:deleteAllObjects()
  car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.39)))
  step(400)
  car:queueLuaCommand(probe)
  car:queueLuaCommand("controller.mainController.setGearboxMode('realistic');controller.mainController.shiftToGearIndex(2);input.event('parkingbrake',0,1);input.event('throttle',1,1)")
  if run[3]>0 then
    car:queueLuaCommand("thrusters.applyVelocity(vec3(0,"..(-run[3]/3.6)..",0),.1)")
    step(30)
  end
  car:queueLuaCommand("input.event('steering',"..run[2]..",1)")
  for i=1,20 do
    window(run[1]..i,50)
    if TRACE and i==17 then for k=1,40 do car:queueLuaCommand("shake('trace')");step(1) end end
  end
  car:queueLuaCommand("input.event('steering',0,1)")
  for i=1,4 do window(run[1].."out"..i,50) end
end
print("L67 FINISHED")
