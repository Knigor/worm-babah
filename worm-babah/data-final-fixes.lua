local graphics = "__worm-babah__/graphics/"
local character = data.raw.character.character
local frame_width, frame_height = 104, 112
local poses = 26
local sprite_scale = 0.5

local function make_animation(original, mode, directions)
  local timing = original.layers and original.layers[1] or original
  local count = timing.frame_count or 1
  local sequence = {}
  for i = 1, timing.frame_sequence and #timing.frame_sequence or count do
    local original_frame = timing.frame_sequence and timing.frame_sequence[i] or i
    local phase = (original_frame - 1) / count
    if mode == "idle" then
      -- Breathe with just the first few poses while standing still.
      sequence[i] = 1 + math.floor(2 * (1 - math.cos(2 * math.pi * phase)) + 0.5)
    else
      sequence[i] = 1 + math.floor(phase * poses)
    end
  end

  local stripes = {}
  for direction = 1, directions do
    local east = directions == 8 and direction >= 2 and direction <= 4
    stripes[direction] = {
      filename = graphics .. "crawl.png",
      width_in_frames = poses,
      height_in_frames = 1,
      y = east and frame_height or 0
    }
  end

  return {
    stripes = stripes,
    width = frame_width,
    height = frame_height,
    frame_count = poses,
    direction_count = directions,
    frame_sequence = sequence,
    animation_speed = timing.animation_speed,
    run_mode = timing.run_mode,
    repeat_count = timing.repeat_count,
    scale = sprite_scale,
    -- Ground contact is at pixel 108. A tile is 32 screen pixels at scale 1.
    shift = {0, (frame_height / 2 - 108) * sprite_scale / 32},
    usage = "player"
  }
end

local function reskin_ground_or_air(set, idle, idle_gun, moving, moving_gun)
  local rest = set[idle] or set[idle_gun]
  local move = set[moving] or set[moving_gun]
  if rest then set[idle] = make_animation(rest, "idle", 8) end
  if move then set[moving] = make_animation(move, "crawl", 8) end
  if set[idle_gun] then set[idle_gun] = make_animation(set[idle_gun], "idle", 8) end
  if set[moving_gun] then
    set[moving_gun] = make_animation(set[moving_gun], "crawl", 40)
  end
end

for _, set in ipairs(character.animations) do
  reskin_ground_or_air(set, "idle", "idle_with_gun", "running", "running_with_gun")
  reskin_ground_or_air(set, "idle_in_air", "idle_with_gun_in_air", "flying", "flying_with_gun")
  for _, action in ipairs({"mining_with_tool", "take_off", "landing"}) do
    if set[action] then set[action] = make_animation(set[action], "crawl", 8) end
  end
  set.flipped_shadow_running_with_gun = nil
end

local corpse = data.raw["character-corpse"][character.character_corpse]
for i = 1, #corpse.pictures do
  corpse.pictures[i] = {
    filename = graphics .. "corpse.png",
    width = 112,
    height = 72,
    frame_count = 2,
    scale = sprite_scale,
    usage = "player"
  }
end
