require("lua/console/console-lib").initConsole()
local data=require("jbeam/loader").loadVehicleStage1(1,"vehicles/fullsize/",nil)
local vd=data.vdata
local parts={}
local function med(t) table.sort(t) return t[math.max(1,math.ceil(#t/2))] or 0 end
for _,b in pairs(vd.beams) do
  local p=tostring(b.partOrigin or "?")
  parts[p]=parts[p] or {k={},d={},y={},f={},n=0}
  local q=parts[p]
  local k=tonumber(b.beamSpring) or 0
  if k>0 and k<1e9 then
    table.insert(q.k,k);table.insert(q.d,tonumber(b.beamDamp) or 0)
    local y=tonumber(b.beamDeform) or 1e9; table.insert(q.y,y>1e8 and 1e9 or y)
    local f=tonumber(b.beamStrength) or 1e9; table.insert(q.f,f>1e8 and 1e9 or f)
    q.n=q.n+1
  end
end
local nw={}
for _,n in pairs(vd.nodes) do local p=tostring(n.partOrigin or "?"); nw[p]=nw[p] or {}; table.insert(nw[p],n.nodeWeight or 0) end
for p,q in pairs(parts) do
  if q.n>20 then print(string.format("PART %-32s beams=%4d k=%8.0f d=%5.0f deform=%8.0f strength=%10.0f nodeW=%.2f nodes=%d",p,q.n,med(q.k),med(q.d),med(q.y),med(q.f),med(nw[p] or {0}),#(nw[p] or {}))) end
end
for _,w in pairs(vd.wheels or {}) do if w.name=="FL" then
  print("HUB", w.hubBeamSpring, w.hubBeamDamp, w.hubTreadBeamSpring, w.hubPeripheryBeamSpring, w.hubSideBeamSpring, w.hubReinfBeamSpring, w.hubNodeWeight, w.brakeTorque)
end end
