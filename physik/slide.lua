-- Handbrake slide: 60 km/h, steer 25 % and pull the handbrake (rear brakes).
-- Rear wheel centres in the reference-node frame: lateral and vertical shake
-- above 3 Hz, axle yaw (rear steer) and the dominant frequency of the shake.
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local cars={"eld76_cadillac"}
if FS:fileExists("/stockslide.flag") then cars={"moonhawk","bluebuck","fullsize","eld76_cadillac"} end
local function step(n)
  for i=1,n do
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
local probe=[==[
obj:setSleepingEnabled(false)
controller.mainController.setGearboxMode('arcade')
local ref=v.data.refNodes[0]
local rear={}
for _,w in pairs(wheels.wheels) do if w.name=="RL" or w.name=="RR" then rear[w.name]={w.node1,w.node2} end end
local function frame()
  local o=obj:getNodePosition(ref.ref)
  local x=(obj:getNodePosition(ref.left)-o):normalized()
  local z=x:cross(obj:getNodePosition(ref.back)-o):normalized()
  return o,x,z:cross(x),z
end
local samples={}
function slideSample()
  local o,x,y,z=frame()
  local s={}
  for k,n in pairs(rear) do
    local p=(obj:getNodePosition(n[1])+obj:getNodePosition(n[2]))*.5-o
    s[k]=vec3(p:dot(x),p:dot(y),p:dot(z))
  end
  s.v=obj:getVelocity():length()
  s.av={}
  for _,w in pairs(wheels.wheels) do s.av[w.name]=w.angularVelocity*w.wheelDir end
  s.load={}
  for _,w in pairs(wheels.wheels) do s.load[w.name]=w.downForce or 0 end
  local function at(k) local id=beamstate.nodeNameMap[k]; if not id then return nil end local q=obj:getNodePosition(id)-o; return vec3(q:dot(x),q:dot(y),q:dot(z)) end
  s.rL,s.rR=at("r11L0"),at("r11R0")
  s.pL,s.pR=at("rflowerL"),at("rflowerR")
  s.aL,s.aR=at("ralowerL"),at("ralowerR")
  s.uL,s.uR=at("raupperL"),at("raupperR")
  if DUMP then
    local o2={}
    for _,k in ipairs(DUMP) do local q=at(k); if q then o2[#o2+1]=string.format("%s:%.5f,%.5f,%.5f",k,q.x,q.y,q.z) end end
    s.dump=table.concat(o2," ")
  end
  samples[#samples+1]=s
end
function slideReport(tag,dt)
  if DUMP and tag:find("0.25") then for i=1,#samples do print("DUMP "..i.." "..samples[i].dump) end end
  -- High-pass: subtract a 0.2 s moving average.
  local n=#samples
  local function series(f)
    local a={}
    for i=1,n do a[i]=f(samples[i]) end
    local h={}
    local w=math.floor(.1/dt)
    for i=1,n do
      local s,c=0,0
      for j=math.max(1,i-w),math.min(n,i+w) do s=s+a[j];c=c+1 end
      h[i]=a[i]-s/c
    end
    return h
  end
  local function rms(h,from,to) local s=0 for i=from,to do s=s+h[i]^2 end return math.sqrt(s/(to-from+1)) end
  local function freq(h,from,to) local c=0 for i=from+1,to do if (h[i]>0)~=(h[i-1]>0) then c=c+1 end end return c/2/((to-from)*dt) end
  local lat=series(function(s) return (s.RL.x+s.RR.x)/2 end)
  local vert=series(function(s) return (s.RL.z+s.RR.z)/2 end)
  local yaw=series(function(s) return math.atan2(s.RL.y-s.RR.y,s.RL.x-s.RR.x) end)
  local from,to=math.floor(.3/dt),n
  if samples[1].rL then
    local ryaw=series(function(s) return math.atan2(s.rL.y-s.rR.y,s.rL.x-s.rR.x) end)
    local rel=series(function(s) return math.atan2(s.RL.y-s.RR.y,s.RL.x-s.RR.x)-math.atan2(s.rL.y-s.rR.y,s.rL.x-s.rR.x) end)
    local plat=series(function(s) return (s.pL.x+s.pR.x)/2 end)
    local alat=series(function(s) return (s.RL.x+s.RR.x)/2-(s.pL.x+s.pR.x)/2 end)
    if tag:find("0.25") then
      local o={}
      for i=from,math.min(n,from+80) do
        local q=samples[i]
        o[#o+1]=string.format("%.2f/%.1f/%.1f/%.0f/%.0f/%.0f/%.0f",math.deg(rel[i]),alat[i]*1000,(q.RL.z-samples[from].RL.z)*1000,q.av.RL or 0,q.av.RR or 0,q.load.RL or 0,q.load.RR or 0)
      end
      print("SLIDETRACE "..table.concat(o," "))
    end
    local axy=series(function(s) return math.atan2(s.aL.y-s.aR.y,s.aL.x-s.aR.x)-math.atan2(s.rL.y-s.rR.y,s.rL.x-s.rR.x) end)
    local uxy=series(function(s) return math.atan2(s.uL.y-s.uR.y,s.uL.x-s.uR.x)-math.atan2(s.rL.y-s.rR.y,s.rL.x-s.rR.x) end)
    local whl=series(function(s) return math.atan2(s.RL.y-s.RR.y,s.RL.x-s.RR.x)-math.atan2(s.aL.y-s.aR.y,s.aL.x-s.aR.x) end)
    local lfa=series(function(s) return (s.aL.y-s.pL.y) end)
    print(string.format("SLIDEPARTS %s lowerLinkAxleYaw=%.3fdeg upperLinkAxleYaw=%.3fdeg wheelsToAxleYaw=%.3fdeg lowerLinkLength=%.2fmm",tag,math.deg(rms(axy,from,n)),math.deg(rms(uxy,from,n)),math.deg(rms(whl,from,n)),rms(lfa,from,n)*1000))
    print(string.format("SLIDEFRAME %s railYaw=%.3fdeg axleToRailYaw=%.3fdeg pinLat=%.2fmm axleToPinLat=%.2fmm",tag,
      math.deg(rms(ryaw,from,n)),math.deg(rms(rel,from,n)),rms(plat,from,n)*1000,rms(alat,from,n)*1000))
  end
  local stop=n
  for i=1,n do if samples[i].v<1 then stop=i break end end
  to=math.max(from+5,stop)
  local avj=0
  for _,k in ipairs({"RL","RR"}) do
    local h=series(function(s) return s.av[k] or 0 end)
    avj=math.max(avj,rms(h,from,to))
  end
  print(string.format("SLIDEWHEEL %s rearWheelJitter=%.2frad/s",tag,avj))
  print(string.format("SLIDE %s lateral=%.2fmm(%.0fHz) vertical=%.2fmm(%.0fHz) yaw=%.3fdeg(%.0fHz) duration=%.1fs",tag,
    rms(lat,from,to)*1000,freq(lat,from,to),rms(vert,from,to)*1000,freq(vert,from,to),math.deg(rms(yaw,from,to)),freq(yaw,from,to),(to-from)*dt))
end
]==]
for _,name in ipairs(cars) do
  local path="vehicles/"..name.."/"
  local pc=jsonReadFile("/"..path.."info.json").default_pc
  local config=name~="eld76_cadillac" and assert(jsonReadFile("/"..path..pc..".pc")) or nil
  local data=require("jbeam/loader").loadVehicleStage1(1,path,config)
  local packed=lpack.encode({vdata=data.vdata,config=data.config})
  for _,steer in ipairs({0,.25}) do
    engine:deleteAllObjects()
    local car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.4)))
    step(300)
    car:queueLuaCommand(probe)
    if FS:fileExists("/fineslide.flag") then car:queueLuaCommand([[DUMP={"RLo","RLi","RRo","RRi","raupperL","raupperR","ralowerL","ralowerR","axwebL","axwebR","axtopL","axtopR","axbackL","axbackR","shockL","shockR","rsL","rsR","rflowerL","rfupperL","r11L0","r11R0"}]]) end
    car:queueLuaCommand("input.event('parkingbrake',0,1);thrusters.applyVelocity(vec3(0,"..(-60/3.6)..",0),.25)")
    step(60)
    car:queueLuaCommand("input.event('steering',"..steer..",1);input.event('parkingbrake',1,1)")
    if FS:fileExists("/fineslide.flag") then
      step(80)
      for i=1,400 do engine:update(.001,.001);car:queueLuaCommand("slideSample()") end
    else
      for i=1,250 do step(1);car:queueLuaCommand("slideSample()") end
    end
    car:queueLuaCommand("slideReport('"..name.." steer="..steer.."',"..(FS:fileExists("/fineslide.flag") and ".001" or ".01001")..")")
    step(2)
  end
end
print("L67 FINISHED")
