require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
engine:setDynamicCollisionEnabled(1)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local path="vehicles/eld76_cadillac/"
-- The headless loader erases props in loadBundle. Inspect them before that step.
local loader=require("jbeam/loader")
local data=loader.loadJbeam(1,nil,{"/"..path,"/vehicles/common/"},nil)
local lamps={lowbeam_filament=0,highbeam_filament=0,signal_L_filament=0,signal_R_filament=0,steering=0,eld76_speedo=0}
for _,p in pairs(data.vdata.props or {}) do
  local pos=p.baseTranslationGlobal or {}
  if lamps[p.func] then
    lamps[p.func]=lamps[p.func]+1
    if p.func=="steering" then
      assert(data.vdata.nodes[p.idRef].name=="steer0" and pos.z>.95 and pos.z<.96 and p.baseRotationGlobal.x>78)
    elseif p.func=="eld76_speedo" then
      -- Round 13: sweep needle about the tick pivot, clockwise from the seat.
      assert(p.mesh=="eld76_r13needle" and p.rotation.z==-1 and p.rotation.x==0 and p.rotation.y==0)
      assert(pos.z>.94 and pos.z<.96 and p.baseRotationGlobal.x>99 and p.baseRotationGlobal.x<101)
      assert(p.min==-70 and p.max==70 and p.multiplier==1 and p.offset==0)
    else
      assert(p.mesh=="SPOTLIGHT" and pos.y< -2.6 and p.baseRotationGlobal.z==180 and not p.disable)
      assert(p.lightIntensityCd>0 and p.lightScaling)
      if p.func:find("^signal_") then
        assert(data.vdata.nodes[p.idRef].name:find("^bumperF") and pos.x*(p.func=="signal_L_filament" and 1 or -1)>0)
      else
        assert(p.cookieName:find("sealed_beam_"..p.func:match("^(%a+)beam")))
      end
    end
  end
  print(string.format("PROP %s %s %s %s %s pos=%s,%s,%s cd=%s disabled=%s",p.func,p.mesh,p.idRef,p.idX,p.idY,tostring(pos.x),tostring(pos.y),tostring(pos.z),tostring(p.lightIntensityCd),tostring(p.disable)))
end
assert(lamps.lowbeam_filament==2 and lamps.highbeam_filament==4 and lamps.steering==2 and lamps.eld76_speedo==1)
assert(lamps.signal_L_filament==1 and lamps.signal_R_filament==1)
local mirror=assert(data.vdata.mirrors[0])
assert(mirror.mesh=="eld76_mirror_center" and data.vdata.nodes[mirror.idRef].name=="header0")
local plates={}
assert(data.vdata.activePartsData.eld76_trim_custom.skinName=="custom")
local supports={}
for _,f in pairs(data.vdata.flexbodies) do
  if f.mesh=="eld76_bumper_F" or f.mesh=="eld76_rear_panel" then
    local ids={}
    for _,id in ipairs(f._group_nodes) do ids[id]=true end
    supports[f.mesh=="eld76_bumper_F"]=ids
  end
end
for _,f in pairs(data.vdata.flexbodies) do
  if f.mesh=="licenseplate" then
    local front=f.pos.y<0
    assert(#f._group_nodes>0 and f.rot.z==(front and 0 or 180))
    for _,id in ipairs(f._group_nodes) do assert(supports[front][id]) end
    assert(not plates[front])
    plates[front]=true
    print("PLATE "..f.pos.y.." "..f.rot.z.." "..#f._group_nodes)
  end
  if f.mesh=="eld76_dashboard" or f.mesh:find("eld76_door_bright") then
    assert(#f._group_nodes>0)
    for _,id in ipairs(f._group_nodes) do
      local n=data.vdata.nodes[id].name
      assert(not n:find("^steer") and (f.mesh=="eld76_dashboard" or n:find("^door"..f.mesh:sub(-1))))
    end
    print("BIND "..f.mesh.." "..#f._group_nodes)
  end
end
assert(plates[true] and plates[false])
loader.loadBundle(1,data,nil)
local packed=lpack.encode({vdata=data.vdata,config=data.config})
local car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.39)))
print("L67 loaded "..car:getNodeCount().." nodes, "..car:getBeamCount().." beams")
car:queueLuaCommand([[
obj:setSleepingEnabled(false)
function health(tag)
  local broken,plastic,peak,where,heat,smoke=0,0,0,"-",0,0
  for i,b in pairs(v.data.beams) do
    local a,c=v.data.nodes[b.id1],v.data.nodes[b.id2]
    if obj:beamIsBroken(i) then
      broken=broken+1
      if broken<=6 then print("TORN "..tag.." "..tostring(a.name).."/"..tostring(c.name).." "..tostring(b.breakGroup)) end
    elseif a.name and c.name and not b.eldActuator and not b.beamPrecompressionTime and not b.inputSource and not a.name:find("^rack") then
      local d=math.abs(obj:getBeamRestLength(i)-(vec3(a.pos)-vec3(c.pos)):length())
      if d>.0005 then plastic=plastic+1 end
      if d>peak then peak=d;where=a.name.."/"..c.name end
    end
  end
  for _,w in pairs(wheels.wheels) do
    heat=math.max(heat,w.brakeSurfaceTemperature or 0)
    smoke=math.max(smoke,w.smokeParticleTick or 0)
    if tag:find("idle") then print(string.format("BRAKE %s %s av=%.3f coupled=%.3f torque=%.1f T=%.1f",tag,w.name,w.angularVelocity,w.angularVelocityBrakeCouple,w.brakingTorque,w.brakeSurfaceTemperature)) end
  end
  local e=electrics.values
  for k in pairs(beamstate.deformGroupsTriggerBeam) do print("EARLY_DAMAGE "..tag.." "..k) end
  print(string.format("HEALTH %s broken=%d plastic=%d worst=%.2fmm %s brakes=%.1f smoke=%.2f water=%s oil=%s speed=%.4f",tag,broken,plastic,peak*1000,where,heat,smoke,tostring(e.watertemp),tostring(e.oiltemp),obj:getVelocity():length()))
end
local span={}
function motion(tag)
  local function at(k) return obj:getNodePosition(beamstate.nodeNameMap[k]) end
  local x=(at("left")-at("right")):normalized()
  local z=x:cross(at("back")-at("origin")):normalized()
  local y=z:cross(x)
  for i,n in pairs(v.data.nodes) do
    if n.name then
      local p=obj:getNodePosition(i)-at("origin")
      local q=vec3(p:dot(x),p:dot(y),p:dot(z))
      local m=span[n.name] or {q,0}
      m[2]=math.max(m[2],(q-m[1]):length())
      span[n.name]=m
    end
  end
  if tag then
    local a={}
    for k,m in pairs(span) do table.insert(a,{k,m[2]}) end
    table.sort(a,function(u,v) return u[2]>v[2] end)
    local out={}
    for i=1,5 do out[i]=string.format("%s:%.2f",a[i][1],a[i][2]*1000) end
    for _,k in ipairs({"r0L1","c16D2","header0","steer0","hood_3_2","doorL_2_3","bow0_0","FLi","RLi"}) do
      table.insert(out,string.format("%s:%.2f",k,span[k][2]*1000))
    end
    print("MOTION "..tag.." mm "..table.concat(out," "))
    span={}
  end
end
function eldReport()
  local m,front,z,n=0,0,0,0
  for i,node in pairs(v.data.nodes) do
    local kg=obj:getNodeMass(i)
    m=m+kg
    front=front+kg*(1.497-node.pos.y)/3.208
    z=z+kg*node.pos.z
  end
  for i,b in pairs(v.data.beams) do if obj:beamIsBroken(i) then n=n+1 end end
  local function at(name) return obj:getPosition()+obj:getNodePosition(beamstate.nodeNameMap[name]) end
  local function wheel(c) return (at(c.."o")+at(c.."i"))*.5 end
  local F,R=wheel("FL"),wheel("RL")
  local df=(at("towerL").z-F.z)-.342
  local dr=(at("rstL").z-R.z)-.344
  local x=(at("left")-at("right")):normalized()
  local y=(at("back")-at("origin")):normalized()
  local vertical=x:cross(y):normalized()
  local flex=0
  local group=""
  for i,node in pairs(v.data.nodes) do
    if node.name and not node.name:find("bow") and not node.name:find("indow") and not node.name:find("door") then
      local p=obj:getNodePosition(i)
      local err=(vec3(p:dot(x),p:dot(y),p:dot(vertical))-vec3(node.pos)+vec3(0,0,.35)):length()
      if err>flex then flex=err;group=node.name end
    end
  end
  print(string.format("L67 geometry max=%.3f at=%s bumper=%.3f hood=%.3f doorR=%.3f",
    flex,group,(at("bumperF_1_4")-at("origin")):dot(y),(at("hood_3_2")-at("origin")):dot(vertical), (at("doorR_2_3")-at("origin")):dot(x)))
  print(string.format("L67 rear gap=%.1f, axle offset=%.1f, toe delta=%.1f, camber delta=%.1f",
    1000*(at("r10L0").z-R.z)-52.4,1000*(R.x-at("origin").x)-807.5,1000*(at("RLo").y-at("RLi").y),1000*(at("RLo").z-at("RLi").z)))
  for _,g in ipairs({"windowL","quarterWindowL"}) do
    local lo,hi,zlo,zhi=9,-9,9,-9
    for i,node in pairs(v.data.nodes) do
      if node.name and node.name:find("^"..g.."_%d") then
        local q=at(node.name)-at("origin")
        lo=math.min(lo,q:dot(x));hi=math.max(hi,q:dot(x))
        zlo=math.min(zlo,q:dot(vertical)+.35);zhi=math.max(zhi,q:dot(vertical)+.35)
      end
    end
    print(string.format("GLASS %s x=%.3f..%.3f z=%.3f..%.3f",g,lo,hi,zlo,zhi))
  end
  print(string.format("L67 kg=%.1f front=%.2f%% z=%.3f broken=%d speed=%.2f F/R=%.1f/%.1f dz=%.1f/%.1f door=%.3f roof=%.3f glass=%.3f rpm=%.0f",
    m,100*front/m,z/m,n,obj:getVelocity():length(),1000*F.z,1000*R.z,1000*df,1000*dr,
    at("doorL_2_3").x-at("origin").x,at("bow0_0").z-at("origin").z,at("windowL_1_1").z-at("origin").z,electrics.values.rpm or -1))
end
eldReport()
]])
local function step(n)
  for i=1,n do
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
local function measure(tag)
  for i=1,100 do step(1);car:queueLuaCommand("motion()") end
  car:queueLuaCommand("motion('"..tag.."');health('"..tag.."')")
  step(1)
end
step(400)
measure("idle5")
car:queueLuaCommand([[
local hist={}
for i,b in pairs(v.data.beams) do
  if obj:beamIsBroken(i) then
    local a=(v.data.nodes[b.id1].name or "?"):gsub("[%d_]+.*$","")
    local c=(v.data.nodes[b.id2].name or "?"):gsub("[%d_]+.*$","")
    local k=a.."-"..c.." "..tostring(b.breakGroup or "")
    hist[k]=(hist[k] or 0)+1
  end
end
for k,n in pairs(hist) do print("SPAWNBREAK "..n.." "..k) end
function sag(tag)
  local function cur(name) return obj:getNodePosition(beamstate.nodeNameMap[name]) end
  local function rest(name) local id=beamstate.nodeNameMap[name]; return vec3(v.data.nodes[id].pos) end
  local function frame(get)
    local a,b,c=get("r6L0"),get("r6R0"),get("r8L0")
    local o=(a+b)*.5
    local x=(a-b):normalized()
    local y=(c-a); y=(y-x*y:dot(x)):normalized()
    return o,x,y,x:cross(y)
  end
  local o1,x1,y1,z1=frame(cur)
  local o0,x0,y0,z0=frame(rest)
  local worst={}
  local groupMax={}
  for i,node in pairs(v.data.nodes) do
    if node.name then
      local p=obj:getNodePosition(i)-o1
      local q=vec3(node.pos)-o0
      local d=vec3(p:dot(x1)-q:dot(x0),p:dot(y1)-q:dot(y0),p:dot(z1)-q:dot(z0))
      local g=node.name:gsub("[%d_]+.*$","")
      local m=groupMax[g]
      if not m or d:length()>m[1] then groupMax[g]={d:length(),node.name,d} end
    end
  end
  for g,m in pairs(groupMax) do
    if m[1]>.02 then print(string.format("SAG %s %s %.0f mm at %s (%.0f %.0f %.0f)",tag,g,1000*m[1],m[2],1000*m[3].x,1000*m[3].y,1000*m[3].z)) end
  end
end
sag("rest")
electrics.toggle_lights()
local plastic={}
for i,b in pairs(v.data.beams) do
  local d=obj:getBeamDeformation(i)
  if d and math.abs(d-1)>.002 and math.abs(d)>.002 then
    local a=(v.data.nodes[b.id1].name or "?"):gsub("[%d_]+.*$","")
    plastic[a]=(plastic[a] or 0)+1
  end
end
for k,n in pairs(plastic) do print("PLASTIC "..k.." "..n) end
local shown=0
for i,b in pairs(v.data.beams) do
  local a=v.data.nodes[b.id1].name or "?"
  local c=v.data.nodes[b.id2].name or "?"
  if (a:find("^hood") or c:find("^hood")) and shown<12 then
    local p1,p2=vec3(v.data.nodes[b.id1].pos),vec3(v.data.nodes[b.id2].pos)
    local l0=(p1-p2):length()
    local rl=obj:getBeamRestLength(i)
    local len=obj:getBeamLength(i)
    if math.abs(rl-l0)>.003 or math.abs(len-l0)>.01 then
      print(string.format("HOODBEAM %s-%s l0=%.3f rest=%.3f now=%.3f def=%s k=%s",a,c,l0,rl,len,tostring(obj:getBeamDeformation(i)),tostring(b.beamSpring)))
      shown=shown+1
    end
  end
end
]])
step(100)
car:queueLuaCommand([[
function checkLights(mode)
  local e=electrics.values
  print("LIGHT "..mode.." "..tostring(e[mode.."beam"]).." filament "..tostring(e[mode.."beam_filament"]))
  assert(e[mode.."beam_filament"]>.9 and e[mode=="low" and "highbeam_filament" or "lowbeam_filament"]<.01)
  electrics.toggle_lights()
end
checkLights("low")
]])
step(100)
car:queueLuaCommand([[checkLights("high")
function blinkSample(tag,last)
  local e=electrics.values
  blink=blink or {L={1,0},R={1,0}}
  for _,side in ipairs({"L","R"}) do
    local v=e["signal_"..side.."_filament"]
    local r=blink[side]
    r[1],r[2]=math.min(r[1],v),math.max(r[2],v)
    if last then
      print(string.format("BLINK %s %s %.3f..%.3f",tag,side,r[1],r[2]))
      assert(r[1]<.05 and ((tag==side or tag=="both") and r[2]>.9 or (tag~=side and tag~="both" and r[2]<.01)))
    end
  end
  if last then blink=nil end
end]])
for _,test in ipairs({{"left","L"},{"right","R"},{"warn","both"}}) do
  local toggle="electrics.toggle_"..test[1].."_signal()"
  step(40)
  car:queueLuaCommand(toggle)
  for n=1,30 do
    step(5)
    car:queueLuaCommand("blinkSample('"..test[2].."',"..tostring(n==30)..")")
  end
  car:queueLuaCommand(toggle)
end
step(4630)
measure("idle60")
car:queueLuaCommand("sag('late')")
car:queueLuaCommand([[eldReport();for _,s in ipairs({"doorL","doorR"}) do controller.getControllerSafe("eld76Motion").toggle(s) end]])
step(200)
car:queueLuaCommand("health('doors')")
car:queueLuaCommand([[eldReport();for _,s in ipairs({"doorL","doorR","roof"}) do controller.getControllerSafe("eld76Motion").toggle(s) end]])
for _,n in ipairs({240,400,430}) do step(n);car:queueLuaCommand("eldReport()") end
car:queueLuaCommand([[controller.getControllerSafe("eld76Motion").toggle("roof")]])
step(1100)
car:queueLuaCommand("eldReport();health('top')")
car:queueLuaCommand([[
controller.mainController.setGearboxMode('realistic')
controller.mainController.shiftToGearIndex(2)
input.event('parkingbrake',0,1)
input.event('throttle',1,1)
function driveReport()
  local e=electrics.values
  local p=obj:getPosition()
  local v=obj:getVelocity()
  local info=""
  for _,w in pairs(wheels.wheels) do
    info=info..string.format(" %s: %.1f rad/s %d Nm %d N",w.name,w.angularVelocity*w.wheelDir,w.propulsionTorque*w.wheelDir,w.downForce or -1)
  end
  print("ROAD"..info)
  print(string.format("DRIVE %.2f km/h vy=%.2f x=%.2f y=%.2f gear=%s rpm=%.1f throttle=%.2f wheel=%.2f speedo=%s",3.6*v:length(),v.y,p.x,p.y,tostring(e.gear),e.rpm or -1,e.throttle or -1,e.wheelspeed or -1,tostring(e.eld76_speedo)))
end
]])
for i=1,14 do
  if i==10 then measure("road") else step(100) end
  car:queueLuaCommand("driveReport()")
end
car:queueLuaCommand("eldReport()")
car:queueLuaCommand("input.event('throttle',0,1);input.event('brake',1,1)")
for i=1,5 do step(100);car:queueLuaCommand("driveReport()") end
car:queueLuaCommand("health('stop')")
measure("settle")
step(400)
measure("settle6")
-- Repeated starts, alternate steering and hard stops without repairing or resetting.
for cycle=1,3 do
  car:queueLuaCommand("input.event('brake',0,1);input.event('throttle',.65,1)")
  step(430)
  car:queueLuaCommand("input.event('throttle',0,1);driveReport()")
  for _,s in ipairs({.24,-.24,.24,-.24,0}) do
    car:queueLuaCommand("input.event('steering',"..s..",1)")
    step(85)
  end
  car:queueLuaCommand("input.event('brake',.85,1)")
  step(380)
  measure("cycle"..cycle)
end
car:queueLuaCommand("thrusters.applyVelocity(vec3(0,0,1.4),.08)")
step(350)
measure("landing")
step(2)
engine:deleteAllObjects()
car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.39)))
step(450)
car:queueLuaCommand([[
controller.mainController.setGearboxMode('realistic')
controller.mainController.shiftToGearIndex(2)
input.event('parkingbrake',0,1)
input.event('throttle',.37,1)
function steeringReport()
  local function at(name) return obj:getNodePosition(beamstate.nodeNameMap[name]) end
  local x=(at("left")-at("right")):normalized()
  local y=(at("back")-at("origin")):normalized()
  local function angle(code)
    local v=at(code.."o")-at(code.."i")
    return math.deg(math.atan(v:dot(y)/v:dot(x)))
  end
  local count=0
  for i,b in pairs(v.data.beams) do if obj:beamIsBroken(i) then count=count+1 end end
  print(string.format("STEER v=%.2f input=%.2f FL=%.2f FR=%.2f roll=%.2f broken=%d",
    3.6*obj:getVelocity():length(),electrics.values.steering_input or 0,angle("FL"),angle("FR"),math.deg(math.asin(x.z)),count))
end
]])
step(360)
car:queueLuaCommand("steeringReport();input.event('throttle',0,1);input.event('steering',.25,1)")
for i=1,3 do step(50);car:queueLuaCommand("steeringReport()") end
car:queueLuaCommand("input.event('steering',-.25,1)")
for i=1,3 do step(50);car:queueLuaCommand("steeringReport()") end
step(2)
-- Release every support on a stationary car. A free hood should land on
-- other parts of the car instead of falling through to the ground.
engine:deleteAllObjects()
car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.39)))
step(500)
car:queueLuaCommand([[
local function hood(i)
  local n=v.data.nodes[i].name or ""
  return n:find("^hood_")~=nil or n:find("^hoodrib_")~=nil
end
local released=0
for id,b in pairs(v.data.beams) do
  if hood(b.id1)~=hood(b.id2) then obj:breakBeam(id);released=released+1 end
end
print("RELEASE hood "..released)
function hoodHeight(tag)
  local id=beamstate.nodeNameMap.hood_3_2
  local z=(obj:getNodePosition(id)+obj:getPosition()).z
  print(string.format("CONTACT hood %s %.3f",tag,z))
end
hoodHeight("latched")
]])
step(100)
car:queueLuaCommand("hoodHeight('free')")
step(5)
local wpath="vehicles/eld76_wall/"
local wall=require("jbeam/loader").loadVehicleStage1(2,wpath,nil)
for _,test in ipairs({{"parking",0,-4,0},{"urban",0,-10,160},{"full",0,-35,360},{"offset",3.17,-10,0},{"severe",0,-10,0}}) do
engine:deleteAllObjects()
engine:setDynamicCollisionEnabled(1)
print("RIG "..test[1])
local barrier=assert(engine:spawnObject2(2,wpath,lpack.encode({vdata=wall.vdata,config=wall.config}),Vector3(test[2],test[3],0)))
car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.39)))
step(450)
car:queueLuaCommand([[
controller.mainController.setGearboxMode('realistic')
controller.mainController.shiftToGearIndex(2)
input.event('parkingbrake',0,1)
input.event('throttle',1,1)
function impact(final)
  local n,g,d,clips,plastic=0,0,0,0,0
  local brackets={}
  for i,b in pairs(v.data.beams) do
    if obj:beamIsBroken(i) then n=n+1; if b.deformGroup then g=g+1 end end
    local name=v.data.nodes[b.id1].name or ""
    if not obj:beamIsBroken(i) and (name:find("^hood_") or name:find("^wing") or name:find("^nose") or name:find("^bumperF")) then
      local length=(vec3(v.data.nodes[b.id1].pos)-vec3(v.data.nodes[b.id2].pos)):length()
      if math.abs(obj:getBeamLength(i)-length)>.010 then d=d+1 end
      if math.abs(obj:getBeamRestLength(i)-length)>.002 then plastic=plastic+1 end
    end
    if obj:beamIsBroken(i) and b.breakGroup and tostring(b.breakGroup):find("bumperF") then
      clips=clips+1
      brackets[b.breakGroup]=true
    end
  end
  local function at(name) return obj:getPosition()+obj:getNodePosition(beamstate.nodeNameMap[name]) end
  local F=at("bumperF_1_4")
  -- Peak against final crush: how much of the dent springs back.
  local function rest0(a) local id=beamstate.nodeNameMap[a]; return vec3(v.data.nodes[id].pos) end
  local function crush(a,b) return 1000*((rest0(a)-rest0(b)):length()-(at(a)-at(b)):length()) end
  peak=peak or {}
  for _,pair in ipairs({{"bumperF_1_4","r4L0"},{"nose_1_4","c1D2"},{"hood_0_2","hood_5_2"},{"r0L0","r4L0"},{"wingL_0_2","c1P3L"}}) do
    local key=pair[1]
    peak[key]=math.max(peak[key] or 0,crush(pair[1],pair[2]))
    if final then print(string.format("SPRINGBACK %s peak=%.0f final=%.0f mm back=%.0f%%",key,peak[key],crush(pair[1],pair[2]),
      peak[key]>5 and 100*(peak[key]-crush(pair[1],pair[2]))/peak[key] or 0)) end
  end
  if final then
    local cracked={}
    local failed={}
    for name in pairs(brackets) do failed[#failed+1]=name end
    table.sort(failed)
    print("BRACKETS "..table.concat(failed," "))
    for name,id in pairs(beamstate.deformGroupsTriggerBeam) do
      table.insert(cracked,name)
      local b=v.data.beams[id]
      if b then print("TRIGGER "..name.." "..tostring(v.data.nodes[b.id1].name).." "..tostring(v.data.nodes[b.id2].name)) end
    end
    table.sort(cracked)
    print("CRACKED "..table.concat(cracked," "))
    local function rest(a)
      local id=beamstate.nodeNameMap[a]
      return vec3(v.data.nodes[id].pos)
    end
    local function gap(a,b)
      return 1000*((at(a)-at(b)):length()-(rest(a)-rest(b)):length())
    end
    print(string.format("CRUSH plastic2=%d railL=%.0f railR=%.0f nose=%.0f hood=%.0f mm",
       plastic,-gap("r0L0","r4L0"),-gap("r0R0","r4R0"),-gap("nose_2_4","c1D2"),-gap("hood_0_2","hood_5_2")))
    print(string.format("CELL doorL=%.0f doorR=%.0f floorL=%.0f floorR=%.0f cowl=%.0f mm",
      gap("c1P4L","c7P4L"),gap("c1P4R","c7P4R"),gap("c0F2L","c5F2L"),gap("c0F2R","c5F2R"),gap("c1D0L","c1D0R")))
    local graph={}
    for i,node in pairs(v.data.nodes) do graph[i]={} end
    for i,b in pairs(v.data.beams) do
      if not obj:beamIsBroken(i) and not tostring(b.breakGroup):find("bumperFsupport") then
        table.insert(graph[b.id1],b.id2)
        table.insert(graph[b.id2],b.id1)
      end
    end
    local seen={}
    local function walk(id)
      if seen[id] then return end
      seen[id]=true
      for _,j in ipairs(graph[id]) do walk(j) end
    end
    walk(beamstate.nodeNameMap.origin)
    for _,group in ipairs({"bumperF","wingL","wingR","hood","nose","screen","doorL","doorR"}) do
      local total,lost=0,0
      for i,node in pairs(v.data.nodes) do
        if (node.name or ""):find("^"..group) then
          total=total+1
          if not seen[i] then lost=lost+1 end
        end
      end
      print("DETACH "..group.." "..lost.."/"..total)
    end
  end
  print(string.format("IMPACT y=%.2f vy=%.2f km/h bumperY=%.2f broken=%d glass=%d panelDelta10=%d mounts=%d x=%.2f",obj:getPosition().y,3.6*obj:getVelocity().y,F.y,n,g,d,clips,F.x))
end
]])
if test[4]==0 then
  local vy=test[1]=="parking" and -2.35 or test[1]=="offset" and -19.5 or -23
  car:queueLuaCommand("input.event('throttle',0,1);thrusters.applyVelocity(vec3(0,"..vy..",0),.12)")
end
step(test[4])
for i=1,22 do step(5);car:queueLuaCommand("impact()") end
car:queueLuaCommand("input.event('throttle',0,1)")
step(150)
car:queueLuaCommand("impact(true)")
step(3)
end
print("L67 FINISHED")
