-- Mesen 2: play an .fm2 from power-on and write the 2,048 bytes of RAM at the start of every frame.
-- Environment: MOVIE = the .fm2, OUT = the .ram file to write, FRAMES = how many (default 4980), SHOT = a frame to save as OUT.png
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
local out = assert(io.open(path, "wb"))
local frames, shot = tonumber(os.getenv("FRAMES") or "4980"), tonumber(os.getenv("SHOT") or "-1")
local row = 2   -- Mesen asks for buttons the first time when the movie is at row 2; rows 0 and 1 are empty
emu.addEventCallback(function()
  local r = rows[row + 1] or {"", ""}
  emu.setInput(pad(r[1]), 0, 0)
  emu.setInput(pad(r[2]), 0, 1)
  local t = {}
  for a = 0, 2047 do t[a + 1] = string.char(emu.read(a, emu.memType.nesInternalRam)) end
  out:write(table.concat(t))
  if row == shot then local f = io.open(path .. ".png", "wb"); f:write(emu.takeScreenshot()); f:close() end
  row = row + 1
  if row == frames then out:close(); emu.stop(0) end
end, emu.eventType.inputPolled)
