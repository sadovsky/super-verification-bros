-- Mesen 2: play the movie like mesen.lua and write the steps of the glitch as a list (compare with trace/trace.txt).
-- Environment: MOVIE = the .fm2, OUT = the text file to write
local rows, file = {}, assert(os.getenv("MOVIE"), "set MOVIE")
for line in io.lines(file) do
  local p1, p2 = line:match("^|%d+|([^|]*)|([^|]*)|")
  if p1 then rows[#rows + 1] = {p1, p2} end
end
local names = {"right", "left", "down", "up", "start", "select", "b", "a"}
local function pad(text)
  local t = {}
  for i, n in ipairs(names) do local c = text:sub(i, i); t[n] = c ~= "" and c ~= "." and c ~= " " end
  return t
end
local path = assert(os.getenv("OUT"), "set OUT")
local out = assert(io.open(path, "w"))
local row, pc, section = 1, 0, ""   -- the first call is for row 2, as in mesen.lua
local function ram(a) return emu.read(a, emu.memType.nesInternalRam) end
local function put(what, where, how, text) out:write(string.format("%d  %-6s  %-9s  %-6s  %s\n", row, what, where, how, text)) end
local function title(t) if t ~= section then section = t; out:write("\n", t, "\n") end end

-- address, first frame, last frame, heading, text. Only writes that change the value are listed.
local kills = "Score numbers: the distance of each beaten enemy from the left edge of the screen"
local over = "Overflow: too many lines in the list of things to draw"
local second, pause, third = "Second brick: Mario is thrown to the left edge", "Pause", "Third brick"
local pads = "Seven frames of typing, and two jumps into the title screen's code"
local watch = {
  {0x0300, 3341, 3343, over, "length of the first list (room for 63 bytes)"},
  {0x0340, 3343, 3343, over, "length of the second list, which holds the next level column"},
  {0x03EE, 3343, 3343, over, "which brick was hit (should be 0 or 1)"},
  {0x006D, 3378, 3379, second, "the screen of the level Mario is on"},
  {0x0086, 3379, 3379, second, "Mario's position across"},
  {0x03EE, 3378, 3378, second, "which brick was hit"},
  {0x0776, 3385, 3430, pause, "pause flag"},
  {0x001D, 3448, 3448, third, "what Mario is doing"},
  {0x03EE, 3448, 3448, third, "which brick was hit"},
  {0x0772, 3449, 3449, "The jump into memory", "which part of the game is running; the list has only 0 to 3"},
  {0x008C, 3450, 3456, pads, "first jump address, low half"}, {0x008D, 3450, 3456, pads, "first jump address, high half"},
  {0x0086, 3455, 3456, pads, "second jump address, low half"}, {0x0087, 3452, 3453, pads, "second jump address, high half"},
  {0x001D, 3450, 3456, pads, "what Mario is doing"},
  {0x075F, 3450, 3456, pads, "world, counted from 0"},
  {0x0770, 3450, 3456, pads, "mode: 1 is play, 2 is the ending"}, {0x0772, 3450, 3456, pads, "which part of the game is running"},
}
for a = 0x0117, 0x011B do watch[#watch + 1] = {a, 2990, 3440, kills, "score number " .. (a - 0x0116)} end
local by = {}
for _, w in ipairs(watch) do by[w[1]] = by[w[1]] or {}; table.insert(by[w[1]], w) end

local function write(address, value)
  local a = address & 0x7FF
  local old = ram(a)
  if old == value then return end
  for _, w in ipairs(by[a] or {}) do
    if row >= w[2] and row <= w[3] then
      title(w[4])
      put(string.format("$%04X", a), string.format("$%02X>$%02X", old, value), string.format("$%04X", pc), w[5])
    end
  end
end
local function counters(text)
  local t = {}
  for a = 0x07B9, 0x07BF do t[#t + 1] = string.format("%02X", ram(a)) end
  put("$07B9", "", "", "sound counters $07B9-$07BF: " .. table.concat(t, " ") .. " " .. text)
end
local function run(address)
  pc = address
  if address < 0x2000 and row >= 3449 and row <= 3456 then
    title(row == 3449 and "The jump into memory" or pads)
    local first = address & 0x7FF
    if address == 0x1804 then counters("(at the jump; $07BB still counts)") end
    if row == 3449 or first == 0x06FC then
      put("", "", string.format("$%04X", address), string.format("runs from memory: %02X %02X %02X", ram(first), ram(first + 1), ram(first + 2)))
    end
  elseif address == 0xBCFA and row >= 3340 then
    title(row < 3370 and over or row < 3400 and second or third)
    put("", "", "$BCFA", string.format("Mario hits a brick; brick number in use: $%02X", emu.getState()["cpu.x"]))
  elseif (address == 0x82A0 and row == 3454) or (address == 0x82EE and row == 3456) then
    put("", "", string.format("$%04X", address), "the jump arrives here")
  end
end
out:write("frame  address  old>new  by      what\n")
emu.addEventCallback(function()
  row = row + 1   -- everything until the next call happens in the frame that reads this row
  local r = rows[row + 1] or {"", ""}
  emu.setInput(pad(r[1]), 0, 0)
  emu.setInput(pad(r[2]), 0, 1)
  if row == 2990 then
    emu.addMemoryCallback(run, emu.callbackType.exec, 0, 0xFFFF)
    for mirror = 0, 0x1800, 0x800 do for a in pairs(by) do emu.addMemoryCallback(write, emu.callbackType.write, a + mirror) end end
  end
  if row == 3386 then title(pause); counters("(when the pause starts)") end
  if row == 3431 then counters("(when it ends)") end
  if row == 3460 then out:close(); emu.stop(0) end
end, emu.eventType.inputPolled)
