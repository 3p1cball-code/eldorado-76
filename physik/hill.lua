-- Round 13: the right wheels coast over a one-sided hill (eld76_hill, 250 mm,
-- 1.2 m ramps), as on a roadside bank. Front suspension per side: camber and
-- toe of the hub axis in the body frame, spring compression from the static
-- length (bump stop at 109 mm), lower ball joint travel, broken and yielded
-- beams. Same coasting start as rough.lua.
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
local hpath="vehicles/eld76_hill/"
local hillData=require("jbeam/loader").loadVehicleStage1(2,hpath,nil)
local hillPacked=lpack.encode({vdata=hillData.vdata,config=hillData.config})
local path="vehicles/eld76_cadillac/"
local data=require("jbeam/loader").loadVehicleStage1(1,path,nil)
local packed=lpack.encode({vdata=data.vdata,config=data.config})
local probe=[[
obj:setSleepingEnabled(false)
local N=beamstate.nodeNameMap
local function P(k) return obj:getNodePosition(N[k]) end
local ref=v.data.refNodes[0]
local function frame()
  local o=obj:getNodePosition(ref.ref)
  local x=(obj:getNodePosition(ref.left)-o):normalized()
  local z=x:cross(obj:getNodePosition(ref.back)-o):normalized()
  return o,x,z:cross(x),z
end
local function loc(p,o,x,y,z) p=p-o return vec3(p:dot(x),p:dot(y),p:dot(z)) end
local R0,base,stat,t,breaks={}, {}, {}, 0, {}
trace={}
-- Peak forces in the spring and bump-stop beams per side (N, +compression).
local forceBeams,peak={},{}
for i,b in pairs(v.data.beams) do
  local a,c=v.data.nodes[b.id1].name,v.data.nodes[b.id2].name
  for _,s in ipairs({"L","R"}) do
    if (a=="tower"..s and c=="lower"..s) or (c=="tower"..s and a=="lower"..s) then
      local kind=(b.name or ""):find("^bumpStop") and "stop" or "spring"
      forceBeams[#forceBeams+1]={i,s..kind};peak[s..kind]=0
    end
  end
end
local function axis(side,o,x,y,z)
  local a=loc(P("F"..side.."o"),o,x,y,z)-loc(P("F"..side.."i"),o,x,y,z)
  a=a:normalized()
  return math.deg(math.asin(a.z)),math.deg(math.atan2(a.y,math.abs(a.x)))
end
function hillStart()
  for i,b in pairs(v.data.beams) do
    if (b.beamType or 0)==0 and not obj:beamIsBroken(i) then R0[i]=obj:getBeamRestLength(i) end
  end
  local o,x,y,z=frame()
  for _,s in ipairs({"L","R"}) do
    local c,toe=axis(s,o,x,y,z)
    base[s]={camber=c,toe=toe,spring=(P("tower"..s)-P("lower"..s)):length(),ball=loc(P("lower"..s),o,x,y,z),tower=loc(P("tower"..s),o,x,y,z)}
    stat[s]={camber=0,toe=0,comp=0,up=0,down=0}
  end
end
function hillSample()
  t=t+1
  for i,b in pairs(v.data.beams) do
    if not breaks[i] and obj:beamIsBroken(i) then breaks[i]=string.format("%.2fs:%s/%s",t*.01,tostring(v.data.nodes[b.id1].name),tostring(v.data.nodes[b.id2].name)) end
  end
  local now={}
  for _,f in ipairs(forceBeams) do local key=f[2];now[key]=-obj:getBeamStress(f[1]);peak[key]=math.max(peak[key],now[key]) end
  if TRACE then
    local c=base.R.spring-(P("towerR")-P("lowerR")):length()
    if c>.06 then trace[#trace+1]=string.format("%.2f:%.0f/%.1f/%.1f",t*.01,c*1000,(now.Rspring or 0)/1000,(now.Rstop or 0)/1000) end
  end
  local o,x,y,z=frame()
  for _,s in ipairs({"L","R"}) do
    local b,st=base[s],stat[s]
    local c,toe=axis(s,o,x,y,z)
    if math.abs(c-b.camber)>math.abs(st.camber) then st.camber=c-b.camber end
    if math.abs(toe-b.toe)>math.abs(st.toe) then st.toe=toe-b.toe end
    st.comp=math.max(st.comp,b.spring-(P("tower"..s)-P("lower"..s)):length())
    local dz=loc(P("lower"..s),o,x,y,z).z-b.ball.z
    st.up=math.max(st.up,dz);st.down=math.min(st.down,dz)
  end
end
function hillReport(tag)
  local o,x,y,z=frame()
  local out={}
  for _,s in ipairs({"L","R"}) do
    local b,st=base[s],stat[s]
    local c=axis(s,o,x,y,z)
    local tw=(loc(P("tower"..s),o,x,y,z)-b.tower):length()
    out[#out+1]=string.format("F%s camber=%+.1f/end%+.1fdeg toe=%+.1fdeg spring=%.0fmm ball=%+.0f/%+.0fmm tower=%.1fmm force=%.1f/%.1fkN",
      s,st.camber,c-b.camber,st.toe,st.comp*1000,st.up*1000,st.down*1000,tw*1000,(peak[s.."spring"] or 0)/1000,(peak[s.."stop"] or 0)/1000)
  end
  local list,n={},0
  for _,txt in pairs(breaks) do n=n+1; if #list<10 then list[#list+1]=txt end end
  table.sort(list)
  local yielded={}
  for i,r in pairs(R0) do
    if not obj:beamIsBroken(i) then
      local d=obj:getBeamRestLength(i)-r
      if math.abs(d)>.001 then yielded[#yielded+1]={math.abs(d),string.format("%s/%s:%+.1f",tostring(v.data.nodes[v.data.beams[i].id1].name),tostring(v.data.nodes[v.data.beams[i].id2].name),d*1000)} end
    end
  end
  table.sort(yielded,function(a,b) return a[1]>b[1] end)
  local top={}
  for k=1,math.min(8,#yielded) do top[k]=yielded[k][2] end
  if TRACE then print("TRACE "..table.concat(trace," ")) end
  print(string.format("HILL %s %s | broken=%d %s | yielded=%d %s",tag,table.concat(out," | "),n,table.concat(list," "),#yielded,table.concat(top," ")))
end
]]
local speeds={15,30,50}
if FS:fileExists("/hill.speeds") then
  speeds={}
  for s in readFile("/hill.speeds"):gmatch("[%d.]+") do speeds[#speeds+1]=tonumber(s) end
end
for _,kmh in ipairs(speeds) do
  engine:deleteAllObjects()
  local road=assert(engine:spawnObject2(2,hpath,hillPacked,Vector3(0,-14,-1.3)))
  road:queueLuaCommand([[
    local function height(k) return (obj:getPosition()+obj:getNodePosition(beamstate.nodeNameMap[k])).z end
    assert(math.abs(height("q0_0"))<.0001 and math.abs(height("q1_1")-.25)<.0001)
  ]])
  local car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.4)))
  step(300)
  car:queueLuaCommand(probe)
  if FS:fileExists("/hill.trace") then car:queueLuaCommand("TRACE=true") end
  car:queueLuaCommand([[
controller.mainController.setGearboxMode('realistic')
controller.mainController.shiftToGearIndex(0)
input.event('parkingbrake',0,1)
hillStart()
]])
  step(1)
  car:queueLuaCommand(string.format("thrusters.applyVelocity(vec3(0,%.4f,0),.25)",-kmh/3.6))
  for n=1,700 do step(1);car:queueLuaCommand("hillSample()") end
  car:queueLuaCommand(string.format("hillReport('v=%g y='..string.format('%%.1f',obj:getPosition().y))",kmh))
  step(2)
end
print("L67 FINISHED")
