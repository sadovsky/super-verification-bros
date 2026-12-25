-- FCEUX: load this while the movie plays (see the README). Writes the 2,048 bytes of RAM after every frame.
-- OUT = the .ram file to write (default fceux.ram in the folder FCEUX runs in), FRAMES = how many (default 4980)
local path = os.getenv("OUT") or "fceux.ram"
local frames = tonumber(os.getenv("FRAMES") or "4980")
local out = assert(io.open(path, "wb"))
emu.speedmode("maximum")
for _ = 1, frames do
  emu.frameadvance()
  out:write(memory.readbyterange(0, 2048))
end
out:close()
local done = io.open(path .. ".done", "w"); done:write("ok\n"); done:close()
emu.exit()
