-- BizHawk (NesHawk): load this while the movie plays (see the README). Writes the 2,048 bytes of RAM after every frame.
-- OUT = the .ram file to write (default bizhawk.ram next to this script), FRAMES = how many (default 4980)
local path = os.getenv("OUT") or "bizhawk.ram"
local frames = tonumber(os.getenv("FRAMES") or "4980")
assert(movie.mode() == "PLAY", "start the movie first")
local out = assert(io.open(path, "wb"))
client.speedmode(6400)
while emu.framecount() < frames do
  if client.ispaused() then client.unpause() end
  emu.frameadvance()
  local bytes, t = memory.read_bytes_as_array(0, 2048, "RAM"), {}
  for i = 1, 2048 do t[i] = string.char(bytes[i]) end
  out:write(table.concat(t))
end
out:close()
local done = io.open(path .. ".done", "w"); done:write("ok\n"); done:close()
client.exit()
