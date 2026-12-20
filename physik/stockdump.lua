-- Dump the resolved truss of the stock full-size car and of the test car for
-- statics.py --compare. Same loader, same unit conventions for both.
require("lua/console/console-lib").initConsole()
local loader=require("jbeam/loader")
for _,name in ipairs({"fullsize","eld76_cadillac"}) do
  local vd=loader.loadVehicleStage1(1,"vehicles/"..name.."/",nil).vdata
  local out={nodes={},beams={}}
  for cid,n in pairs(vd.nodes) do
    out.nodes[#out.nodes+1]={cid=cid,name=tostring(n.name),x=n.pos.x,y=n.pos.y,z=n.pos.z,
      m=n.nodeWeight,group=type(n.group)=="table" and tostring(n.group[1]) or tostring(n.group),
      part=tostring(n.partOrigin),wheel=n.wheelID~=nil}
  end
  for cid,b in pairs(vd.beams) do
    out.beams[#out.beams+1]={a=b.id1,b=b.id2,k=tonumber(b.beamSpring) or 0,d=tonumber(b.beamDamp) or 0,
      type=tostring(b.beamType),pre=tonumber(b.beamPrecompression) or 1,part=tostring(b.partOrigin),
      deform=tonumber(b.beamDeform) or 0,strength=tonumber(b.beamStrength) or 0}
  end
  jsonWriteFile("/dump_"..name..".json",out,false)
  print("DUMP "..name.." "..#out.nodes.." nodes "..#out.beams.." beams")
end
print("L67 FINISHED")
