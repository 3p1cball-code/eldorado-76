-- Round 13: start from rest with full steering lock and full throttle, on a
-- level plane and on 15 and 25 % grades (eld76_slope*), lock to either side.
-- Per front wheel: plan angle of the spin axis against its rest direction in
-- the body frame (steer), camber change, spring travel, hydro length ratio;
-- broken and yielded beams; distance and heading change after 5 s.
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
local hyd={}
for _,h in pairs(v.data.hydros or {}) do
  local a=v.data.nodes[h.id1].name
  if a=="rackL" or a=="rackR" then hyd[a:sub(-1)]=h end
end
local R0,base,st,breaks={}, {}, {}, {}
local function axle(s,o,x,y,z) return (loc(P("F"..s.."o"),o,x,y,z)-loc(P("F"..s.."i"),o,x,y,z)):normalized() end
function lockStart()
  for i,b in pairs(v.data.beams) do
    if (b.beamType or 0)==0 and not obj:beamIsBroken(i) then R0[i]=obj:getBeamRestLength(i) end
  end
  local o,x,y,z=frame()
  for _,s in ipairs({"L","R"}) do
    base[s]={a=axle(s,o,x,y,z),spring=(P("tower"..s)-P("lower"..s)):length(),rod=(P("rack"..s)-P("arm"..s)):length()}
    st[s]={steerMin=0,steerMax=0,camber=0,comp=0,drop=0,rodMin=9,rodMax=0}
  end
  st.p0=obj:getPosition();st.dir0=obj:getDirectionVector()
end
trace={}
local tick=0
function lockSample()
  tick=tick+1
  if TRACE and tick%5==0 then
    local o,x,y,z=frame()
    local function L(k) return loc(P(k),o,x,y,z) end
    local a=axle("L",o,x,y,z)
    local a0=base.L.a
    local steer=math.deg(math.atan2(a0.x*a.y-a0.y*a.x,a0.x*a.x+a0.y*a.y))
    local lb,ub,to=P("lowerL"),P("upperL"),P("armL")
    trace[#trace+1]=string.format("%.2f st=%.0f cam=%.0f rod=%.0f lb-ub=%.0f lb-to=%.0f ub-to=%.0f lbz=%.0f ubz=%.0f ub-uf=%.0f ub-ua=%.0f lb-lf=%.0f lb-la=%.0f FLo-lb=%.0f",
      tick*.01,steer,math.deg(math.asin(a.z)-math.asin(a0.z)),(P("rackL")-to):length()*1000,(lb-ub):length()*1000,(lb-to):length()*1000,(ub-to):length()*1000,
      L("lowerL").z*1000,L("upperL").z*1000,(ub-P("upperforeL")):length()*1000,(ub-P("upperaftL")):length()*1000,(lb-P("lowerforeL")):length()*1000,(lb-P("loweraftL")):length()*1000,(P("FLo")-lb):length()*1000)
  end
  for i,b in pairs(v.data.beams) do
    if not breaks[i] and obj:beamIsBroken(i) then breaks[i]=string.format("%s/%s",tostring(v.data.nodes[b.id1].name),tostring(v.data.nodes[b.id2].name)) end
  end
  local o,x,y,z=frame()
  for _,s in ipairs({"L","R"}) do
    local a,a0,q=axle(s,o,x,y,z),base[s].a,st[s]
    local steer=math.deg(math.atan2(a0.x*a.y-a0.y*a.x,a0.x*a.x+a0.y*a.y))
    q.steerMin=math.min(q.steerMin,steer);q.steerMax=math.max(q.steerMax,steer)
    local cam=math.deg(math.asin(a.z)-math.asin(a0.z))
    if math.abs(cam)>math.abs(q.camber) then q.camber=cam end
    local d=base[s].spring-(P("tower"..s)-P("lower"..s)):length()
    q.comp=math.max(q.comp,d);q.drop=math.min(q.drop,d)
    local r=(P("rack"..s)-P("arm"..s)):length()/base[s].rod
    q.rodMin=math.min(q.rodMin,r);q.rodMax=math.max(q.rodMax,r)
  end
end
function lockReport(tag)
  local out={}
  for _,s in ipairs({"L","R"}) do
    local q=st[s]
    out[#out+1]=string.format("F%s steer=%+.1f..%+.1fdeg camber=%+.1fdeg spring=%+.0f/%+.0fmm rod=%.3f..%.3f",s,q.steerMin,q.steerMax,q.camber,q.comp*1000,q.drop*1000,q.rodMin,q.rodMax)
  end
  local list,n={},0
  for _,t in pairs(breaks) do n=n+1;if #list<8 then list[#list+1]=t end end
  local y={}
  for i,r in pairs(R0) do
    if not obj:beamIsBroken(i) then
      local d=obj:getBeamRestLength(i)-r
      if math.abs(d)>.001 then y[#y+1]={math.abs(d),string.format("%s/%s:%+.1f",tostring(v.data.nodes[v.data.beams[i].id1].name),tostring(v.data.nodes[v.data.beams[i].id2].name),d*1000)} end
    end
  end
  table.sort(y,function(a,b) return a[1]>b[1] end)
  local top={}
  for k=1,math.min(6,#y) do top[k]=y[k][2] end
  local dir=obj:getDirectionVector()
  local turn=math.deg(math.atan2(st.dir0.x*dir.y-st.dir0.y*dir.x,st.dir0.x*dir.x+st.dir0.y*dir.y))
  if TRACE then for _,l in ipairs(trace) do print("TRACE "..l) end end
  print(string.format("LOCK %s %s | moved=%.1fm turned=%+.0fdeg v=%.1fkm/h | broken=%d %s | yielded=%d %s",tag,table.concat(out," | "),
    (obj:getPosition()-st.p0):length(),turn,3.6*obj:getVelocity():length(),n,table.concat(list," "),#y,table.concat(top," ")))
end
]]
local cases={}
for _,g in ipairs({0,15,25}) do for _,lock in ipairs({1,-1}) do cases[#cases+1]={g,lock} end end
if FS:fileExists("/lock.case") then
  local g,l=readFile("/lock.case"):match("(%d+)%s+(-?%d+)")
  cases={{tonumber(g),tonumber(l)}}
end
for _,c in ipairs(cases) do
  local grade,lock=c[1],c[2]
  engine:deleteAllObjects()
  local spath="vehicles/eld76_slope"..grade.."/"
  local sd=require("jbeam/loader").loadVehicleStage1(2,spath,nil)
  assert(engine:spawnObject2(2,spath,lpack.encode({vdata=sd.vdata,config=sd.config}),Vector3(0,0,-1.3)))
  local car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,grade/100*30+.5)))
  car:queueLuaCommand("input.event('parkingbrake',1,1)")
  step(300)
  car:queueLuaCommand(probe)
  if FS:fileExists("/lock.case") then car:queueLuaCommand("TRACE=true") end
  car:queueLuaCommand("lockStart()")
  step(1)
  car:queueLuaCommand(string.format([[
controller.mainController.setGearboxMode('realistic')
controller.mainController.shiftToGearIndex(2)
input.event('steering',%d,1)
]],lock))
  for n=1,150 do step(1);car:queueLuaCommand("lockSample()") end
  car:queueLuaCommand("input.event('parkingbrake',0,1);input.event('throttle',1,1)")
  for n=1,500 do step(1);car:queueLuaCommand("lockSample()") end
  car:queueLuaCommand(string.format("lockReport('grade=%dpct lock=%s')",grade,lock>0 and "right" or "left"))
  step(2)
end
print("L67 FINISHED")
