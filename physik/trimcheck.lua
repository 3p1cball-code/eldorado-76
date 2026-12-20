-- Load each actual part selection, including a stock design and a missing
-- front plate. No vehicle spawn or graphics context needed.
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
local loader=require("jbeam/loader")
local dirs={"/vehicles/eld76_cadillac/","/vehicles/common/"}
for _,code in ipairs({"022","072","112","312","152","192","242","322","532","642","712"}) do
  local interior="eld76_trim_"..code
  local config={parts={skin_interior=interior,licenseplate_design_2_1="license_plate_Utah_2_1",
    eld76_licenseplate_F="none"}}
  local v=loader.loadJbeam(1,nil,dirs,config).vdata
  local active=v.activePartsData
  assert(active[interior] and active[interior].skinName=="trim"..code and not active.eld76_trim_custom)
  assert(active.license_plate_Utah_2_1.licenseplate_path:find("utah"))
  assert(not active.eld76_licenseplate_F and active.eld76_licenseplate_R)
  local count=0
  for _,f in pairs(v.flexbodies) do
    assert(f.mesh~="eld76_plate_F" and f.mesh~="eld76_plate_surround")
    if f.mesh=="licenseplate" then
      assert(f.pos.y>0)
      count=count+1
    end
  end
  assert(count==1)
  print("TRIM "..active[interior].information.name.." / Utah rear only")
end
print("L67 FINISHED")
