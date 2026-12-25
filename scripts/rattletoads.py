"""Play an .fm2 in Rattletoads and write the 2,048 bytes of RAM after every frame.

    python3 scripts/rattletoads.py NES_FRAMES ROM MOVIE OUT.ram [FRAMES]

NES_FRAMES is bazel-bin/harness/frames/nes_frames_o3 of github.com/sadovsky/rattletoads.
"""
import os
import subprocess
import sys
import tempfile

from fm2 import rows


def main():
    exe, rom, movie, out = sys.argv[1:5]
    frames = sys.argv[5] if len(sys.argv) > 5 else "4980"
    pads = rows(movie)[1:]          # row 0 only presses Reset; Rattletoads starts at power-on instead
    with tempfile.TemporaryDirectory() as d:
        def put(name, data):
            path = os.path.join(d, name)
            open(path, "wb").write(data)
            return path
        image = open(rom, "rb").read()
        # the same program and picture data behind a plain iNES header
        game = put("game.nes", b"NES\x1a\x02\x01\x01\x00" + bytes(8) + image[16:16 + 40960])
        one, two = put("1", bytes(p[1] for p in pads)), put("2", bytes(p[2] for p in pads))
        subprocess.run([exe, game, frames, os.path.abspath(out), one, "ram2", two], check=True)


if __name__ == "__main__":
    main()
