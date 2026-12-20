-- Automated screenshots of the Eldorado mod in the running game (GE Lua).
-- Edit CFG for the shot list, launch the game with this mod in the profile.
local M = {dependencies = {}}
local logTag = 'eld76shots'
local S = {t = 0, stage = 'boot', stageT = 0, starting = false, shotI = 0}

local CFG = {
  bootDelay = 9,
  level = "utah",
  paintName = "Dunbarton Green",
  paint2Name = "Leather - Antique Light Buckskin",
  paint3Name = "Trim - Black",
  vehicle = "eld76_cadillac",
  config = "L67",
  settle = 6.0,
  openTop = false,
  superSample = 1,
  shots = {
    {name = "utah-closed-front", time = 0.243, a = 7.0, b = -4.4, c = 0.95, ta = 0.3, tb = 0.0, tc = 0.62, fov = 30},
    {name = "utah-closed-rear", time = 0.24, a = -7.0, b = 4.3, c = 0.92, ta = 0.3, tb = 0.0, tc = 0.62, fov = 30},
    {name = "utah-closed-low", time = 0.243, a = 5.6, b = -3.4, c = 0.50, ta = 0.2, tb = -0.1, tc = 0.66, fov = 22},
    {name = "utah-closed-cockpit", time = 0.238, a = -0.10, b = -0.265, c = 1.17, ta = 8.0, tb = -0.32, tc = 1.02, fov = 46, wait = 3.0},
  },









}

local function logi(...) log('I', logTag, ...) end
local function loge(...) log('E', logTag, ...) end

local function setCamera(sh)
  local veh = getPlayerVehicle(0)
  if not veh then return false end
  local p = veh:getPosition()
  local d = veh:getDirectionVector()
  local fwd = vec3(d.x, d.y, 0)
  if fwd:squaredLength() < 1e-9 then fwd = vec3(0, 1, 0) end
  fwd:normalize()
  local right = fwd:cross(vec3(0, 0, 1))
  right:normalize()
  local gz = p.z - 0.45
  local function rel(a, b, h) return vec3(p.x + fwd.x * a + right.x * b, p.y + fwd.y * a + right.y * b, gz + h) end
  local pos = rel(sh.a, sh.b, sh.c)
  local tgt = rel(sh.ta, sh.tb, sh.tc)
  local dir = tgt - pos
  dir:normalize()
  local q = quatFromDir(dir, vec3(0, 0, 1))
  core_camera.setPosRot(0, pos.x, pos.y, pos.z, q.x, q.y, q.z, q.w)
  if sh.fov then
    local ok, err = pcall(extensions.ui_photomode_camera.setCameraFov, sh.fov)
    if not ok then loge('fov failed ' .. tostring(err)) end
  end
  logi(string.format('shot %s cam %.2f %.2f %.2f target %.2f %.2f %.2f', sh.name, pos.x, pos.y, pos.z, tgt.x, tgt.y, tgt.z))
  return true
end

local function startShot(i)
  local sh = CFG.shots[i]
  S.stage = 'shot_prep'
  S.stageT = 0
  if sh.time or sh.cloud then
    local state = {__lerpSeconds = 0, play = false}
    if sh.time then state.time = sh.time end
    if sh.cloud then state.cloudCover = sh.cloud end
    local ok, res = pcall(extensions.ui_photomode_scene.setSceneState, state)
    logi('scene set ' .. tostring(ok) .. ' ' .. tostring(res and res.ok) .. ' ' .. tostring(res and res.reason))
  end
  setCamera(sh)
  if sh.wait then S.waitExtra = sh.wait else S.waitExtra = 2.2 end
end

function M.onUpdate(dtReal, dtSim, dtRaw)
  local dt = dtReal or 0.016
  S.t = S.t + dt
  S.stageT = S.stageT + dt
  if S.stage == 'boot' then
    local ready = core_levels and core_levels.isListLoaded and core_levels.isListLoaded()
    if S.t > CFG.bootDelay and ready and not S.starting then
      S.starting = true
      logi('start freeroam ' .. CFG.level .. ' t=' .. string.format('%.1f', S.t))
      local ok, err = pcall(function()
        freeroam_freeroam.resetSpawningOptions()
        freeroam_freeroam.spawningOptionsHelper.trafficMode = "disabled"
        freeroam_freeroam.spawningOptionsHelper.trafficParked = "disabled"
        freeroam_freeroam.spawningOptionsHelper.trafficPolice = "disabled"
        freeroam_freeroam.spawningOptionsHelper.timeOfDay = "current"
        local modelData = core_vehicles.getModel(CFG.vehicle)
        local paints = modelData and modelData.model and modelData.model.paints or {}
        local opts = {config = CFG.config}
        local names = {{'paint', CFG.paintName}, {'paint2', CFG.paint2Name}, {'paint3', CFG.paint3Name}}
        for _, pair in ipairs(names) do
          if pair[2] and paints[pair[2]] then opts[pair[1]] = paints[pair[2]]
          else logi('paint not found: ' .. tostring(pair[2])) end
        end
        logi('paint ' .. tostring(opts.paint ~= nil) .. ' ' .. tostring(opts.paint2 ~= nil) .. ' ' .. tostring(opts.paint3 ~= nil))
        local r = freeroam_freeroam.startFreeroamByName(CFG.level, nil, false, {CFG.vehicle, opts}, nil)
        logi('startFreeroamByName -> ' .. tostring(r))
      end)
      if not ok then loge('start failed: ' .. tostring(err)) end
      S.stage = 'loading'; S.stageT = 0
    end
  elseif S.stage == 'loading' then
    local veh = getPlayerVehicle(0)
    local loading = core_gamestate.getLoadingStatus('levels') or core_gamestate.getLoadingStatus('freeroam')
    if veh and scenetree.MissionGroup and not loading and S.stageT > 2.0 then
      logi('mission loaded after ' .. string.format('%.1f', S.stageT) .. ' s')
      S.stage = 'settle'; S.stageT = 0
    elseif S.stageT > 260 then
      loge('loading timeout, retry'); S.stage = 'boot'; S.t = 0; S.starting = false
    end
  elseif S.stage == 'settle' then
    if not S.navigated and S.stageT > 0.5 then
      S.navigated = true
      local ok, err = pcall(function() extensions.ui_router.navigate('play') end)
      logi('navigate play ok=' .. tostring(ok) .. ' ' .. tostring(err))
      if CFG.openTop then
        local ok2, err2 = pcall(function() getPlayerVehicle(0):queueLuaCommand("controller.getControllerSafe('eld76Motion').toggle('roof')") end)
        logi('roof toggle ok=' .. tostring(ok2) .. ' ' .. tostring(err2))
      end
    end
    if S.stageT > CFG.settle then
      local veh = getPlayerVehicle(0)
      local p = veh:getPosition(); local d = veh:getDirectionVector()
      logi(string.format('veh pos %.3f %.3f %.3f dir %.3f %.3f %.3f', p.x, p.y, p.z, d.x, d.y, d.z))
      local ok, res = pcall(extensions.ui_photomode_session.beginPhotomodeSession, {})
      logi('photomode begin ok=' .. tostring(ok) .. ' res=' .. tostring(res))
      S.stage = 'prep'; S.stageT = 0
    end
  elseif S.stage == 'prep' then
    if S.stageT > 1.5 then
      local ok, st = pcall(extensions.ui_photomode_scene.getSceneState)
      logi('scene ' .. tostring(ok) .. ' ' .. tostring(st and jsonEncode(st)))
      local okT, optsT = pcall(core_levels.getTimeOfDayOptions, CFG.level)
      logi('tod options ' .. tostring(okT) .. ' ' .. tostring(optsT and jsonEncode(optsT)))
      local ok2, cs = pcall(extensions.ui_photomode_camera.getCameraState)
      logi('camstate ' .. tostring(ok2) .. ' ' .. tostring(cs and jsonEncode(cs)))
      S.shotI = 1
      startShot(1)
    end
  elseif S.stage == 'shot_prep' then
    if S.stageT > S.waitExtra then
      S.stage = 'shot_wait'; S.stageT = 0
    end
  elseif S.stage == 'shot_wait' then
    if S.stageT > 0.5 then
      local ss = require('screenshot')
      local ok, err = pcall(ss.takeCustomScreenShot, CFG.superSample or 1, 1)
      logi('screenshot request ' .. CFG.shots[S.shotI].name .. ' ok=' .. tostring(ok) .. ' ' .. tostring(err))
      S.stage = 'shot_write'; S.stageT = 0
    end
  elseif S.stage == 'shot_write' then
    if S.stageT > (CFG.writeTime or 5.0) then
      S.shotI = S.shotI + 1
      if S.shotI > #CFG.shots then
        S.stage = 'done'; S.stageT = 0
        logi('ELD76SHOTS ALL DONE')
      else
        startShot(S.shotI)
      end
    end
  elseif S.stage == 'done' then
    if S.stageT > 3.0 and not S.loggedDone then
      S.loggedDone = true
      logi('ELD76SHOTS FINISHED')
    end
  end
end

function M.onExtensionLoaded()
  logi('extension loaded')
end

return M
