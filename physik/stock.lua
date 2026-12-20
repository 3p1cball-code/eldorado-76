-- Reference values from a stock vehicle: stiffness per node mass, panel weights, wheels.
-- console.x64 -userpath ... file stock.lua   (vehicle via STOCK env, default fullsize)
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
local name=os.getenv("STOCK") or "fullsize"
local data=require("jbeam/loader").loadVehicleStage1(1,"vehicles/"..name.."/",nil)
local vd=data.vdata
local sum,mass,grp={}, {}, {}
for _,n in pairs(vd.nodes) do
  mass[n.cid]=n.nodeWeight or 25
  local g=n.group
  if type(g)=="table" then g=g[1] end
  grp[n.cid]=tostring(g or "-")
end
local springs={}
local dsum={}
for _,b in pairs(vd.beams) do
  local k=tonumber(b.beamSpring) or 0
  local d=tonumber(b.beamDamp) or 0
  if k>0 and k<1e9 then
    sum[b.id1]=(sum[b.id1] or 0)+k
    sum[b.id2]=(sum[b.id2] or 0)+k
    dsum[b.id1]=(dsum[b.id1] or 0)+d
    dsum[b.id2]=(dsum[b.id2] or 0)+d
    local g=grp[b.id1]
    springs[g]=springs[g] or {}
    table.insert(springs[g],k)
  end
end
local by={}
for cid,s in pairs(sum) do
  local g=grp[cid]
  by[g]=by[g] or {}
  table.insert(by[g],{s*(1/2000)^2/mass[cid],mass[cid],(dsum[cid] or 0)*(1/2000)/mass[cid]})
end
local rows={}
for g,v in pairs(by) do
  local dv={} for _,q in ipairs(v) do table.insert(dv,q[3]) end table.sort(dv)
  print(string.format("DAMP med=%.3f p90=%.3f max=%.3f",dv[math.ceil(#dv/2)],dv[math.ceil(#dv*.9)],dv[#dv]))
  table.sort(v,function(a,b) return a[1]<b[1] end)
  local m=0 for _,q in ipairs(v) do m=m+q[2] end
  local ks=springs[g] or {0}
  table.sort(ks)
  table.insert(rows,string.format("BETA %-28s n=%3d med=%5.2f p90=%5.2f max=%5.2f  kg/node=%5.2f  k_med=%9.0f",g,#v,v[math.ceil(#v/2)][1],v[math.ceil(#v*.9)][1],v[#v][1],m/#v,ks[math.ceil(#ks/2)]))
end
table.sort(rows)
for _,r in ipairs(rows) do print(r) end
local total=0 for _,m in pairs(mass) do total=total+m end
print("TOTAL nodes",#vd.nodes+1,"beams",#vd.beams+1,"kg",total)
for _,w in pairs(vd.wheels or {}) do
  if w.name=="FL" or w.name=="RL" then
    local keys={"radius","hubRadius","tireWidth","hubWidth","numRays","pressurePSI","tireWeight","hubWeight","nodeWeight","hubNodeWeight",
      "beamSpring","beamDamp","wheelSideBeamSpring","wheelSideBeamDamp","wheelSideBeamSpringExpansion","wheelReinfBeamSpring",
      "wheelTreadBeamSpring","wheelTreadBeamDamp","wheelPeripheryBeamSpring","hubBeamSpring","frictionCoef","slidingFrictionCoef","treadCoef",
      "loadSensitivitySlope","noLoadCoef","fullLoadCoef","softnessCoef","wheelSideTransitionZone","wheelSideBeamPrecompression"}
    local s="WHEEL "..w.name
    for _,k in ipairs(keys) do if w[k]~=nil then s=s.." "..k.."="..tostring(w[k]) end end
    print(s)
  end
end
for _,b in pairs(vd.beams) do
  if b.beamType==1 or (b.beamPrecompression and tonumber(b.beamPrecompression) and tonumber(b.beamPrecompression)~=1 and (tonumber(b.beamSpring) or 0)>10000 and (tonumber(b.beamSpring) or 0)<200000) then
    print(string.format("SPRING %s-%s k=%s d=%s dr=%s pre=%s type=%s",tostring(vd.nodes[b.id1].name),tostring(vd.nodes[b.id2].name),tostring(b.beamSpring),tostring(b.beamDamp),tostring(b.beamDampRebound),tostring(b.beamPrecompression),tostring(b.beamType)))
  end
end
print("STOCK DONE")
