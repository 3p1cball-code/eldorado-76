-- Standing start at full throttle in D on level asphalt, as in period road tests:
-- times to 30 to 100 mph and 100 km/h, quarter mile, shift points.
require("lua/console/console-lib").initConsole()
local engine=initBeamEngine(2000)
local gm=require("lua/console/console-lib").createGroundModel({staticFrictionCoefficient=1,slidingFrictionCoefficient=.83,collisiontype="ASPHALT"})
for _,name in ipairs({"default","DEFAULT","ASPHALT"}) do engine:setGroundModel(name,gm) end
local cars={"eld76_cadillac"}
if FS:fileExists("/stockaccel.flag") then cars={"moonhawk","bluebuck","fullsize","eld76_cadillac"} end
local function step(n)
  for i=1,n do
    engine:update(.01001,.01001)
    assert(not engine:instabilityDetected(),"unstable")
  end
end
for _,name in ipairs(cars) do
  local path="vehicles/"..name.."/"
  local pc=jsonReadFile("/"..path.."info.json").default_pc
  local config=name~="eld76_cadillac" and assert(jsonReadFile("/"..path..pc..".pc")) or nil
  local data=require("jbeam/loader").loadVehicleStage1(1,path,config)
  engine:deleteAllObjects()
  local car=assert(engine:spawnObject2(1,path,lpack.encode({vdata=data.vdata,config=data.config}),Vector3(0,0,.4)))
  step(300)
  car:queueLuaCommand([==[
obj:setSleepingEnabled(false)
controller.mainController.setGearboxMode('arcade')
input.event('parkingbrake',0,1)
input.event('brake',0,1)
local t,dist,last,marks,quarter,gear,shifts=0,0,nil,{},nil,nil,{}
local targets={{"30mph",30*1.609344},{"40mph",40*1.609344},{"50mph",50*1.609344},{"60mph",60*1.609344},
  {"100kmh",100},{"70mph",70*1.609344},{"80mph",80*1.609344},{"90mph",90*1.609344},{"100mph",100*1.609344}}
function accel(dt)
  if t==0 then input.event('throttle',1,1) end
  t=t+dt
  local v=obj:getVelocity():length()
  dist=dist+v*dt
  local kmh=v*3.6
  for _,m in ipairs(targets) do if not marks[m[1]] and kmh>=m[2] then marks[m[1]]=t end end
  if not quarter and dist>=402.336 then quarter={t,kmh} end
  local gb=powertrain.getDevice("gearbox"); local g=gb and gb.gearIndex or electrics.values.gear
  if gear and g~=gear then shifts[#shifts+1]=string.format("%s>%s@%.0fkm/h,%.0frpm",tostring(gear),tostring(g),kmh,electrics.values.rpm or 0) end
  gear=g
end
function accelReport(tag)
  local out={}
  for _,m in ipairs(targets) do out[#out+1]=string.format("%s=%s",m[1],marks[m[1]] and string.format("%.1f",marks[m[1]]) or "-") end
  print(string.format("ACCEL %s %s quarter=%s shifts=%s",tag,table.concat(out," "),
    quarter and string.format("%.1fs@%.0fmph",quarter[1],quarter[2]/1.609344) or "-",table.concat(shifts," ")))
end
]==])
  step(2)
  for i=1,4500 do car:queueLuaCommand("accel(.01001)");step(1) end
  car:queueLuaCommand("accelReport('"..name.." "..(pc or "L67").."')")
  step(2)
end
print("L67 FINISHED")
