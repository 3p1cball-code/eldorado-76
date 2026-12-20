-- Severe road loads: vertical drops and a fixed bump at speed. For each case:
-- broken beams, triggered damage groups, permanent set and the decay of the
-- elastic motion of the body and the rear wheels in the reference-node frame.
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
if FS:fileExists("/stockrough.flag") then cars={"moonhawk","bluebuck","fullsize","eld76_cadillac"} end
local bpath="vehicles/eld76_bump/"
local bumpData=require("jbeam/loader").loadVehicleStage1(2,bpath,nil)
local bumpPacked=lpack.encode({vdata=bumpData.vdata,config=bumpData.config})
local probe=[[
obj:setSleepingEnabled(false)
local ref=v.data.refNodes[0]
local wheelNode={}
for i,n in pairs(v.data.nodes) do if n.wheelID~=nil then wheelNode[i]=true end end
local all={}
for i in pairs(v.data.nodes) do if not wheelNode[i] then all[#all+1]=i end end
table.sort(all)
-- Track at most 800 evenly spread body nodes over time.
local body={}
for k=1,#all,math.max(1,math.floor(#all/800)) do body[#body+1]=all[k] end
local function frame()
  local o=obj:getNodePosition(ref.ref)
  local x=(obj:getNodePosition(ref.left)-o):normalized()
  local z=x:cross(obj:getNodePosition(ref.back)-o):normalized()
  return o,x,z:cross(x),z
end
local function local3(p,o,x,y,z) p=p-o; return vec3(p:dot(x),p:dot(y),p:dot(z)) end
local rear,axleY,allHubs={},{},{}
for _,w in pairs(wheels.wheels) do
  allHubs[#allHubs+1]={w.node1,w.node2,w.name}
  if w.name=="RL" or w.name=="RR" then rear[#rear+1]={w.node1,w.node2,w.name} end
  axleY[w.name:sub(1,1)]=v.data.nodes[w.node1].pos.y
end
-- Body twist: roll angle of a slab of nodes at the cowl (0.6 to 1.0 m behind
-- the front axle) against a slab ahead of the rear axle (0 to 0.4 m), each
-- from the centroids of its left and right halves above 0.6 m.
local slabs={{},{}}
-- The L67 names its shell nodes c<station><role>; use only those when present.
local shellOnly=false
for _,i in ipairs(all) do if (v.data.nodes[i].name or ""):find("^c%d+[A-Z]") then shellOnly=true break end end
for _,i in ipairs(all) do
  local p=v.data.nodes[i].pos
  if p.z>.6 and math.abs(p.x)>.3 and (not shellOnly or (v.data.nodes[i].name or ""):find("^c%d+[A-Z]")) then
    local k=(p.y>axleY.F+.6 and p.y<axleY.F+1.0) and 1 or ((p.y>axleY.R-.4 and p.y<axleY.R) and 2 or nil)
    if k then table.insert(slabs[k],i) end
  end
end
local function roll(list)
  local l,r,nl,nr=vec3(),vec3(),0,0
  for _,i in ipairs(list) do
    local p=obj:getNodePosition(i)
    if v.data.nodes[i].pos.x>0 then l=l+p;nl=nl+1 else r=r+p;nr=nr+1 end
  end
  local d=l/nl-r/nr
  return math.atan2(d.z,math.sqrt(d.x*d.x+d.y*d.y))
end
local R0,P0,series,hubs,twist,t
function roughStart()
  R0={}
  for i,b in pairs(v.data.beams) do
    if (b.beamType or 0)==0 and not wheelNode[b.id1] and not wheelNode[b.id2] and not obj:beamIsBroken(i) then
      R0[i]=obj:getBeamRestLength(i)
    end
  end
  local o,x,y,z=frame()
  P0={}
  for _,i in ipairs(body) do P0[i]=local3(obj:getNodePosition(i),o,x,y,z) end
  series,hubs,twist,t={},{},{},0
end
local brokenAt={}
local order={}
function roughSample()
  t=t+1
  for i,b in pairs(v.data.beams) do
    if not brokenAt[i] and obj:beamIsBroken(i) then
      brokenAt[i]=t
      if #order<12 then order[#order+1]=string.format("%.2fs:%s/%s(%s)",t*.02,tostring(v.data.nodes[b.id1].name),tostring(v.data.nodes[b.id2].name),tostring(b.breakGroup or "")) end
    end
  end
  local o,x,y,z=frame()
  local s={}
  for k,i in ipairs(body) do s[k]=local3(obj:getNodePosition(i),o,x,y,z) end
  series[t]=s
  local h={}
  for k,r in ipairs(rear) do h[k]=local3((obj:getNodePosition(r[1])+obj:getNodePosition(r[2]))*.5,o,x,y,z) end
  for k,r in ipairs(allHubs) do h[10+k]=local3((obj:getNodePosition(r[1])+obj:getNodePosition(r[2]))*.5,o,x,y,z) end
  hubs[t]=h
  twist[t]=roll(slabs[1])-roll(slabs[2])
end
function roughReport(tag,dt)
  local broken,shellBreaks={},0
  for i,b in pairs(v.data.beams) do
    if obj:beamIsBroken(i) then
      local function cabin(id)
        local name=v.data.nodes[id].name or ""
        return name:find("^c%d+[A-Z]") or name:find("^apillar") or name:find("^header") or name:find("^dash")
      end
      if shellOnly and cabin(b.id1) and cabin(b.id2) then shellBreaks=shellBreaks+1 end
      local key=tostring(b.breakGroup or "")
      if key=="" then key=tostring(v.data.nodes[b.id1].name).."/"..tostring(v.data.nodes[b.id2].name) end
      if wheelNode[b.id1] or wheelNode[b.id2] then key="tyre" end
      broken[key]=(broken[key] or 0)+1
    end
  end
  if shellOnly then print("SHELL "..tag.." broken="..shellBreaks) end
  local list={}
  for k,n in pairs(broken) do list[#list+1]=k.."x"..n end
  table.sort(list)
  local groups={}
  for g in pairs(beamstate.deformGroupsTriggerBeam) do groups[#groups+1]=g end
  table.sort(groups)
  local plastic,worst,where=0,0,"-"
  for i,r in pairs(R0) do
    if not obj:beamIsBroken(i) then
      local d=math.abs(obj:getBeamRestLength(i)-r)
      if d>.001 and d>.005*r then plastic=plastic+1 end
      if d>worst then worst=d;where=tostring(v.data.nodes[v.data.beams[i].id1].name).."/"..tostring(v.data.nodes[v.data.beams[i].id2].name) end
    end
  end
  -- Permanent shape change and elastic motion relative to the final state.
  local final=series[t]
  local set,setMax=0,0
  for k,i in ipairs(body) do
    local d=(final[k]-P0[i]):length()
    set=set+d*d
    setMax=math.max(setMax,d)
  end
  set=math.sqrt(set/#body)
  local rms={}
  local peak,ipeak=0,1
  for n=1,t do
    local s,acc=series[n],0
    for k in ipairs(body) do acc=acc+(s[k]-final[k]):squaredLength() end
    rms[n]=math.sqrt(acc/#body)
    if rms[n]>peak then peak,ipeak=rms[n],n end
  end
  local settle=t
  for n=t,ipeak,-1 do if rms[n]>math.max(.15*peak,.0005) then settle=n;break end end
  local function at(sec) local n=math.min(t,ipeak+math.floor(sec/dt+.5)); return rms[n]*1000 end
  local tlo,thi,tset=1e9,-1e9,ipeak
  for n=ipeak,t do
    tlo,thi=math.min(tlo,twist[n]),math.max(thi,twist[n])
  end
  local tpeak=thi-tlo
  for n=t,ipeak,-1 do if math.abs(twist[n]-twist[t])>math.max(.15*tpeak/2,.00002) then tset=n;break end end
  local tdrift=twist[t]-twist[1]
  -- Nodes that still move 1 to 3 s after the peak, relative to the final state.
  local late={}
  for k,i in ipairs(body) do
    local amp=0
    for n=math.min(t,ipeak+math.floor(1/dt)),math.min(t,ipeak+math.floor(3/dt)) do
      amp=math.max(amp,(series[n][k]-final[k]):length())
    end
    late[#late+1]={amp,tostring(v.data.nodes[i].name)}
  end
  table.sort(late,function(a,b) return a[1]>b[1] end)
  local top={}
  for k=1,math.min(10,#late) do top[k]=string.format("%s:%.1f",late[k][2],late[k][1]*1000) end
  -- Ride: vertical wheel travel 1 to 3 s after the peak, relative to the end.
  local ride=0
  for k in ipairs(allHubs) do
    for n=math.min(t,ipeak+math.floor(1/dt)),math.min(t,ipeak+math.floor(3/dt)) do
      ride=math.max(ride,math.abs(hubs[n][10+k].z-hubs[t][10+k].z))
    end
  end
  print(string.format("LATE %s ride=%.1fmm %s",tag,ride*1000,table.concat(top," ")))
  if #order>0 then print("BREAKS "..tag.." "..table.concat(order," ")) end
  if TRACE_NODE then
    for k,i in ipairs(body) do
      if v.data.nodes[i].name==TRACE_NODE then
        local o={}
        for n=1,t do local d=series[n][k]-final[k]; o[#o+1]=string.format("%.1f/%.1f/%.1f",d.x*1000,d.y*1000,d.z*1000) end
        print("TRACE "..tag.." "..TRACE_NODE.." "..table.concat(o," "))
      end
    end
  end
  local lateral,lateralEnd,hubSettle=0,0,0
  for k in ipairs(rear) do
    local lo,hi=1e9,-1e9
    local last=hubs[t][k]
    for n=ipeak,t do
      local q=hubs[n][k].x
      lo,hi=math.min(lo,q),math.max(hi,q)
      if math.abs(q-last.x)>.002 then hubSettle=math.max(hubSettle,n) end
    end
    lateral=math.max(lateral,hi-lo)
  end
  print(string.format("ROUGH %s broken=%s groups=%s plastic=%d worst=%.1fmm(%s) set=%.1f/%.1fmm elastic peak=%.1f +0.25s=%.2f +0.5s=%.2f +1s=%.2f settle=%.2fs twist p-p=%.3fdeg settle=%.2fs set=%.3fdeg rearLat=%.1fmm rearSettle=%.2fs",
    tag,#list>0 and table.concat(list,",") or "-",#groups>0 and table.concat(groups,",") or "-",plastic,worst*1000,where,
    set*1000,setMax*1000,peak*1000,at(.25),at(.5),at(1),(settle-ipeak)*dt,math.deg(tpeak),(tset-ipeak)*dt,math.deg(tdrift),lateral*1000,math.max(0,hubSettle-ipeak)*dt))
end
]]
for _,name in ipairs(cars) do
  local path="vehicles/"..name.."/"
  local pc=jsonReadFile("/"..path.."info.json").default_pc
  local config=name~="eld76_cadillac" and assert(jsonReadFile("/"..path..pc..".pc")) or nil
  local data=require("jbeam/loader").loadVehicleStage1(1,path,config)
  local packed=lpack.encode({vdata=data.vdata,config=data.config})
  for _,test in ipairs({{"drop",.5},{"drop",1.0},{"drop",1.6},{"bump",50},{"bump",100}}) do
    engine:deleteAllObjects()
    if test[1]=="bump" then
      local road=assert(engine:spawnObject2(2,bpath,bumpPacked,Vector3(0,-14,-1.3)))
      road:queueLuaCommand([[
        local function height(k) return (obj:getPosition()+obj:getNodePosition(beamstate.nodeNameMap[k])).z end
        assert(math.abs(height("q6_3"))<.0001 and math.abs(height("q6_2")-.08)<.0001)
        print(string.format("ROAD bump %.3f..%.3f",height("q6_3"),height("q6_2")))
      ]])
    end
    local car=assert(engine:spawnObject2(1,path,packed,Vector3(0,0,.4)))
    step(300)
    car:queueLuaCommand(probe)
    if FS:fileExists("/trace.flag") then car:queueLuaCommand("TRACE_NODE='"..readFile("/trace.flag"):gsub("%s","").."'") end
    car:queueLuaCommand([[
controller.mainController.setGearboxMode('realistic')
controller.mainController.shiftToGearIndex(0)
input.event('parkingbrake',0,1)
roughStart()
]])
    step(1)
    if test[1]=="drop" then
      car:queueLuaCommand(string.format("thrusters.applyVelocity(vec3(0,0,%.4f),.05)",math.sqrt(2*9.81*test[2])))
    else
      car:queueLuaCommand(string.format("thrusters.applyVelocity(vec3(0,%.4f,0),.25)",-test[2]/3.6))
    end
    -- 4.5 s of samples at 20 ms; the bump is reached after about 0.5 to 0.8 s.
    for n=1,225 do step(2);car:queueLuaCommand("roughSample()") end
    local tag=string.format("%s %s %s=%g",name,pc or "-",test[1],test[2])
    car:queueLuaCommand("roughReport('"..tag.."',.02)")
    step(2)
  end
end
print("L67 FINISHED")
