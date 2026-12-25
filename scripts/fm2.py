"""Read the two controllers of an .fm2 movie. Run it to make the two control movies.

    python3 scripts/fm2.py movie/mario-3416.fm2 out

writes out/no-p2.fm2 (controller 2 never pressed) and out/no-pause.fm2 (rows 3385-3430, the pause, cut out).
"""
import os
import sys

ORDER = "RLDUTSBA"      # the .fm2 column order: Right Left Down Up sTart Select B A


def rows(path):
    """(command, controller 1, controller 2) for each frame; in the bytes, A is bit 0 and Right is bit 7."""
    out = []
    for line in open(path, encoding="ascii"):
        if line.startswith("|"):
            f = line.rstrip("\r\n").split("|")
            byte = [sum(1 << (7 - i) for i, c in enumerate(f[k][:8]) if c not in ". ") for k in (2, 3)]
            out.append((int(f[1]), *byte))
    return out


def main():
    movie, folder = sys.argv[1:3]
    os.makedirs(folder, exist_ok=True)
    lines = open(movie, encoding="ascii").read().splitlines()
    head = [l for l in lines if not l.startswith("|")]
    body = [l for l in lines if l.startswith("|")]
    no_p2 = ["|".join(l.split("|")[:3] + ["........", "", ""]) for l in body]
    for name, b in (("no-p2", no_p2), ("no-pause", body[:3385] + body[3431:])):
        path = os.path.join(folder, name + ".fm2")
        open(path, "w", encoding="ascii", newline="\n").write("\n".join(head + b) + "\n")
        print("wrote", path)


if __name__ == "__main__":
    main()
