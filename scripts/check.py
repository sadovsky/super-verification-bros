"""Check a run from its RAM records (2,048 bytes a frame), or check the ROM.

    python3 scripts/check.py RUN.ram          compare with ram-hashes.txt; exit code 0 = the run is confirmed
    python3 scripts/check.py --rom GAME.nes   is this the right game?
    python3 scripts/check.py --write RUN.ram FIRST_ROW   make a new ram-hashes.txt

Compared: rows 60 to 4970 of the movie, all RAM except the stack page ($0100-$01FF).
"""
import hashlib
import os
import sys

STORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ram-hashes.txt")
ROM_MD5 = "8e3630186e35d477231bf8fd50e54cdd"


def digest(ram):
    return hashlib.sha256(ram[:0x100] + ram[0x200:]).hexdigest()[:12]


def main():
    if sys.argv[1] == "--rom":
        ok = hashlib.md5(open(sys.argv[2], "rb").read()[16:16 + 40960]).hexdigest() == ROM_MD5
        print("the right game" if ok else "a different game or version")
        return 0 if ok else 1
    write = sys.argv[1] == "--write"
    data = open(sys.argv[2 if write else 1], "rb").read()
    ram = [data[i:i + 2048] for i in range(0, len(data) - 2047, 2048)]
    if write:
        first = int(sys.argv[3])
        with open(STORE, "w", newline="\n") as f:
            for row in range(60, 4971):
                f.write("%d %s\n" % (row, digest(ram[row - first])))
        return 0
    want = {int(a): b for a, b in (l.split() for l in open(STORE))}
    have = [digest(r) for r in ram]
    # the emulators count their first frame differently: find which movie row record 0 belongs to
    first = max(range(-3, 6), key=lambda s: sum(want.get(k + s) == h for k, h in enumerate(have)))
    got = {k + first: h for k, h in enumerate(have)}
    same = sum(got.get(r) == h for r, h in want.items())
    bad = next((r for r in sorted(want) if got.get(r) != want[r]), None)
    print("record 0 is movie row", first)
    print("equal frames: %d of %d%s" % (same, len(want), "" if bad is None else "; first difference at row %d" % bad))

    def when(test):
        return next((k + first for k, r in enumerate(ram) if k + first > 60 and test(r)), None)
    world8 = when(lambda r: r[0x75F] == 7)
    victory = when(lambda r: r[0x770] == 2)
    text = when(lambda r: r[0x770] == 2 and r[0x719] == 7)
    print("World 8: %s   ending mode: %s   ending text complete: %s" % (world8, victory, text))
    ok = bad is None and None not in (world8, victory, text)
    print("CONFIRMED" if ok else "NOT CONFIRMED: this is not the published run, or it did not play through")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
