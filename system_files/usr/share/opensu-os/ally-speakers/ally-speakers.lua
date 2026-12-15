-- ROG Ally: the "ally-speakers" filter corrects the speakers only; the hidden card sink under it stays at 100%.

cutils = require ("common-utils")
log = Log.open_topic ("s-ally-speakers")

local CARD = "alsa_card.pci-0000_09_00.6"
local RAW = "alsa_output.pci-0000_09_00.6.analog-stereo"
local FILTER = "ally-speakers"

local mixer = Plugin.find ("mixer-api")

local nodes = ObjectManager {
  Interest { type = "node", Constraint { "node.name", "c", RAW, FILTER } },
}
local devices = ObjectManager {
  Interest { type = "device", Constraint { "device.name", "=", CARD } },
}

local function speakerShare ()
  local device = devices:lookup ()
  if device == nil then
    return 1.0
  end
  for p in device:iterate_params ("Route") do
    local route = cutils.parseParam (p, "Route")
    if route and route.direction == "Output" then
      return route.name == "analog-output-speaker" and 1.0 or 0.0
    end
  end
  return 1.0
end

local function applyShare ()
  local filter = nodes:lookup { Constraint { "node.name", "=", FILTER } }
  if filter == nil then
    return
  end
  local share = speakerShare ()
  log:info (string.format ("corrected share %.1f", share))
  filter:set_param ("Props", Pod.Object {
    "Spa:Pod:Object:Param:Props", "Props",
    params = Pod.Struct { "share:Offset", share },
  })
end

local function pinRaw ()
  local raw = nodes:lookup { Constraint { "node.name", "=", RAW } }
  if raw == nil then
    return
  end
  local state = mixer:call ("get-volume", raw ["bound-id"])
  if state == nil then
    return
  end
  local pinned = not state.mute
  for _, channel in pairs (state.channelVolumes or {}) do
    pinned = pinned and channel.volume == 1.0
  end
  if pinned then
    return
  end
  log:info (raw, "pinning the card sink at 100%")
  mixer:call ("set-volume", raw ["bound-id"], { volume = 1.0, mute = false })
end

nodes:connect ("object-added", function (_, node)
  if node.properties ["node.name"] == FILTER then
    applyShare ()
  else
    pinRaw ()
  end
end)

devices:connect ("object-added", function (_, device)
  device:connect ("params-changed", function (_, id)
    if id == "Route" then
      applyShare ()
    end
  end)
  applyShare ()
end)

mixer:connect ("changed", function (_, id)
  local raw = nodes:lookup { Constraint { "node.name", "=", RAW } }
  if raw and raw ["bound-id"] == id then
    pinRaw ()
  end
end)

nodes:activate ()
devices:activate ()
