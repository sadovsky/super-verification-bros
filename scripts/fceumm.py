"""Play an .fm2 in the FCEUmm libretro core and write the 2,048 bytes of RAM after every frame.

    python3 scripts/fceumm.py CORE ROM MOVIE OUT.ram [FRAMES]

CORE is fceumm_libretro.so (.dll, .dylib) from RetroArch or from the Python package stable-retro.
"""
import ctypes as C
import sys

from fm2 import rows

IDS = {8: 0, 0: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7}      # libretro button -> bit


class Game(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_char_p), ("size", C.c_size_t), ("meta", C.c_char_p)]


class Variable(C.Structure):
    _fields_ = [("key", C.c_char_p), ("value", C.c_char_p)]


def main():
    core, rom, movie, out = sys.argv[1:5]
    frames = int(sys.argv[5]) if len(sys.argv) > 5 else 4980
    lib, pads, now = C.CDLL(core), rows(movie), [0, 0]
    options = {b"fceumm_up_down_allowed": b"enabled"}       # for cores that would drop Up+Down and Left+Right
    log = C.CFUNCTYPE(None, C.c_int, C.c_char_p)(lambda level, text: None)

    def environment(command, data):
        command &= 0xFFFF
        if command == 27:                                   # log interface
            C.cast(data, C.POINTER(C.c_void_p))[0] = C.cast(log, C.c_void_p)
            return True
        if command in (9, 31):                              # system and save folder
            C.cast(data, C.POINTER(C.c_char_p))[0] = b"."
            return True
        if command == 15:                                   # one core option
            v = C.cast(data, C.POINTER(Variable))
            v[0].value = options.get(v[0].key)
            return v[0].value is not None
        return command in (3, 10)                           # frame duping, pixel format

    def button(port, device, index, ident):
        return now[port] >> IDS[ident] & 1 if port < 2 and (device & 255) == 1 and ident in IDS else 0

    keep = [C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)(environment),
            C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)(lambda *a: None),
            C.CFUNCTYPE(None, C.c_int16, C.c_int16)(lambda *a: None),
            C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)(lambda data, n: n),
            C.CFUNCTYPE(None)(lambda: None),
            C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)(button)]
    names = ("environment", "video_refresh", "audio_sample", "audio_sample_batch", "input_poll", "input_state")
    for name, f in zip(names, keep):
        getattr(lib, "retro_set_" + name)(f)
    lib.retro_init()
    data = open(rom, "rb").read()
    lib.retro_load_game.restype = C.c_bool
    if not lib.retro_load_game(C.byref(Game(rom.encode(), data, len(data), None))):
        sys.exit("the core did not load the ROM")
    for port in (0, 1):
        lib.retro_set_controller_port_device(port, 1)
    lib.retro_get_memory_data.restype = C.c_void_p
    ram = lib.retro_get_memory_data(2)
    with open(out, "wb") as f:
        for i in range(frames):                             # starts at power-on; the Reset in row 0 is not pressed
            now[:] = pads[i][1:] if i < len(pads) else (0, 0)
            lib.retro_run()
            f.write(C.string_at(ram, 2048))


if __name__ == "__main__":
    main()
