local M = {type = "auxiliary"}
local links, pos, goal, boot
local function reset()
  pos = {doorL=0, doorR=0, roof=0, windows=0}
  goal = {doorL=0, doorR=0, roof=0, windows=0}
  boot = nil
end
local function init()
  reset()
  links = {}
  for id, b in pairs(v.data.beams) do
    if b.eldActuator then
      links[#links+1] = {id=id, mode=b.eldActuator, stroke=b.eldStroke}
    end
  end
end
local function toggle(mode)
  if goal[mode] and obj:getVelocity():length() < 1.4 then
    goal[mode] = 1 - goal[mode]
  end
end
local seconds = {roof=8, windows=2, doorL=1.5, doorR=1.5}
local function update(dt)
  if obj:getVelocity():length() >= 1.4 then return end
  goal.windows = (goal.roof == 1 or pos.roof > 0) and 1 or 0
  local moved = false
  for k,t in pairs(pos) do
    if t ~= goal[k] and (k ~= "roof" or pos.windows == 1) then
      pos[k] = t + math.max(-dt/seconds[k], math.min(dt/seconds[k],goal[k]-t))
      moved = true
    end
  end
  if not moved then return end
  for _,link in ipairs(links) do
    if not obj:beamIsBroken(link.id) then
      local t = pos[link.mode]
      local n = #link.stroke-1
      local u = n*t*t*(3-2*t)
      local i = math.min(n-1,math.floor(u))
      local a,b = link.stroke[i+1],link.stroke[i+2]
      obj:setBeamLengthRefRatio(link.id,a+(u-i)*(b-a))
    end
  end
end
-- Speedometer: needle angle of the printed sweep scale, from the pivot of
-- its ticks (degrees, positive towards higher speeds; meshwork.SPEEDO).
local speedo = {{0,-63.99},{10,-57.87},{20,-42.59},{30,-26.22},{40,-8.99},{50,8.52},
  {60,25.57},{70,41.70},{80,56.77},{85,63.57}}
local needle = -63.99
local function speedoAngle(mph)
  if mph <= speedo[1][1] then return speedo[1][2] end
  for i = 2, #speedo do
    local a, b = speedo[i-1], speedo[i]
    if mph <= b[1] then return a[2] + (mph-a[1])*(b[2]-a[2])/(b[1]-a[1]) end
  end
  return speedo[#speedo][2]
end
-- Log switch positions and the registered renderer triggers, not every flash.
local lastReport, timer = "", 0
local function updateGFX(dt)
  -- Driven by the front wheels like the cable from the transaxle, damped
  -- like the eddy-current drive (about 0.15 s).
  local target = speedoAngle(math.abs(electrics.values.wheelspeed or 0) * 2.2369363)
  needle = needle + (target - needle) * math.min(1, dt / .15)
  electrics.values.eld76_speedo = needle
  -- The cloth gathers into the well; the parade boot replaces it only at
  -- the end stop. The fold returns at the seams show while the top moves.
  local state = pos.roof >= .995 and 2 or (pos.roof > .005 and 1 or 0)
  if state ~= boot then
    boot = state
    local commands = {string.format("local v=be and be:getObjectByID(%d); if v then",obj:getID())}
    local function visible(mesh,show)
      commands[#commands+1] = string.format("v:setMeshAlpha(%d,'eld76_%s',false);",show and 1 or 0,mesh)
    end
    visible("top_well_cover",state==2)
    visible("top_well_piping",state==2)
    visible("backlight",state<2)
    visible("backlight_int",state<2)
    for i=0,3 do
      local suffix = i==0 and "" or "_"..i
      visible("convertible_top"..suffix,state<2)
      visible("roof_binding"..suffix,state<2)
      visible("gusset_"..i,state==1)
    end
    commands[#commands+1] = "end"
    obj:queueGameEngineLua(table.concat(commands," "))
  end
  timer = timer + dt
  if timer < .25 then return end
  timer = 0
  local e = electrics.values
  local parts = {string.format("lights=%s low=%s high=%s left=%s right=%s", tostring(e.lights_state),
    tostring(e.lowbeam), tostring(e.highbeam), tostring(e.signal_left_input), tostring(e.signal_right_input))}
  local lit, registered = 0, 0
  for _, t in pairs((v.data._materials or {}).triggers or {}) do
    if t.mesh and (t.mesh:find("^eld76_headlight") or t.mesh:find("^eld76_turnsignal") or t.mesh:find("^eld76_parking_")) then
      registered = registered + 1
      if t.mesh:find("^eld76_headlight") and t.evalFunction and (t.evalFunction() or 0) > .05 then lit = lit + 1 end
    end
  end
  parts[#parts+1] = string.format("frontSwitches=%d headOn=%d", registered, lit)
  for _, p in pairs(v.data.props or {}) do
    if p.func == "lowbeam_filament" or p.func == "highbeam_filament" or p.func == "signal_L_filament" or p.func == "signal_R_filament" then
      parts[#parts+1] = string.format("%s:%s:%s",p.func,tostring(p.pid),(p.hidden or p.disabled) and "off" or "ready")
    end
  end
  local groups = {}
  for g in pairs(beamstate.deformGroupsTriggerBeam or {}) do groups[#groups+1] = g end
  table.sort(groups)
  parts[#parts+1] = "triggered=" .. table.concat(groups, ",")
  local report = table.concat(parts, " | ")
  if report ~= lastReport then
    log("I", "eld76Light", report)
    lastReport = report
  end
end
M.init, M.reset, M.toggle, M.update, M.updateGFX = init, reset, toggle, update, updateGFX
M.position = function(k) return pos[k] end
return M
