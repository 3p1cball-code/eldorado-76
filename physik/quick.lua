require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local path="vehicles/eld76_cadillac/"
local data=require("jbeam/loader").loadVehicleStage1(1,path,nil)
local packed=lpack.encode({vdata=data.vdata,config=data.config})
local car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.39)))
print("L67 loaded "..car:getNodeCount().." nodes, "..car:getBeamCount().." beams")
car:queueLuaCommand([[
obj:setSleepingEnabled(false)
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
step(500)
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
step(1)
car:queueLuaCommand("eldReport()")
step(2)
print("L67 FINISHED")
