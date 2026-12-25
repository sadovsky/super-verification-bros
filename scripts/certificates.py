#!/usr/bin/env python3
"""Check the three certificates with Rattletoads' replay checker.

usage: certificates.py NES_REPLAY ROM [--controls] [--jobs N]

NES_REPLAY is bazel-bin/harness/replay/nes_replay_o3 (or nes_replay) of github.com/sadovsky/rattletoads.
--controls also runs changed copies of the input and wrong claims, and compares each answer with the expected one."""
import argparse, hashlib, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "certificates")
CLAIMS = {"world8": "World 8", "mode2": "ending mode", "ending": "ending text finished"}
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("nes_replay"); a.add_argument("rom")
a.add_argument("--controls", action="store_true"); a.add_argument("--jobs", type=int, default=4)
a = a.parse_args()

def read(path):
    with open(path, "rb") as f: return f.read()
def sha(data): return hashlib.sha256(data).hexdigest()

rom = read(a.rom)
rom = rom[:7] + bytes(9) + rom[16:]     # the certificates are for the plain iNES header
certs = {}
for name in CLAIMS:
    c = dict(l.split(None, 1) for l in read(f"{FOLDER}/mario-3416-{name}.cert").decode().splitlines() if l and l[0] != "#")
    c = {k: v.strip() for k, v in c.items()}
    pads, pads2 = read(f"{FOLDER}/{c['pads']}"), read(f"{FOLDER}/{c['pads2']}")
    for what, data, want in (("game", rom, c["sha256"]), ("controller 1", pads, c["pads_sha256"]), ("controller 2", pads2, c["pads2_sha256"])):
        if sha(data) != want: sys.exit(f"INVALID: {what} is not the file that {name} names")
    certs[name] = (int(c["frames"]), c["address"], c["value"])

# (label, controller 1, controller 2, frames, address, value, expected answer)
runs = [(CLAIMS[n], pads, pads2, *certs[n], "VALID") for n in CLAIMS]
if a.controls:
    end = certs["world8"][0]
    world8, mode2, ending = (certs[n][1:] for n in CLAIMS)
    def put(data, at, value): return data[:at] + bytes([value]) + data[at + 1:]
    def longer(data): return (data[:3429] + b"\0" + data[3429:])[:end]     # one empty frame before the Start that ends the pause
    none, early_a, one_bit = bytes(end), put(pads, 3448, 2), put(pads2, 3452, pads2[3452] ^ 1)
    changed = put(pads, 3453, pads[3453] ^ 1)
    runs += [
        ("no controller 2: World 8", pads, none, end, *world8, "INVALID"),
        ("no controller 2: ending mode", pads, none, end, *mode2, "INVALID"),
        ("one wrong button on controller 2: ending mode", pads, one_bit, end, *mode2, "INVALID"),
        ("one wrong button on controller 1: World 8", changed, pads2, 3456, *world8, "INVALID"),
        ("one wrong button on controller 1: ending mode", changed, pads2, 3456, *mode2, "VALID"),
        ("one frame too few: World 8", pads, pads2, 3453, *world8, "INVALID"),
        ("one frame too few: ending mode", pads, pads2, 3455, *mode2, "INVALID"),
        ("one frame too few: ending text", pads, pads2, end - 1, *ending, "INVALID"),
        ("first possible frame: World 8", pads, pads2, 3454, *world8, "VALID"),
        ("first possible frame: ending mode", pads, pads2, 3456, *mode2, "VALID"),
        ("wrong value: ending text", pads, pads2, end, ending[0], "05", "INVALID"),
        ("pause one frame longer: World 8", longer(pads), longer(pads2), 3500, *world8, "VALID"),
        ("pause one frame longer: ending mode", longer(pads), longer(pads2), 3500, *mode2, "VALID"),
        ("A released after the third brick: World 8", early_a, pads2, 3500, *world8, "VALID"),
        ("A released after the third brick: ending mode", early_a, pads2, 3500, *mode2, "VALID"),
    ]

with tempfile.TemporaryDirectory() as tmp:
    def store(data):
        path = os.path.join(tmp, sha(data))
        with open(path + ".part%d" % id(data), "wb") as f: f.write(data)
        os.replace(f.name, path)
        return path
    rom_path = store(rom)
    jobs = [(r, store(r[1]), store(r[2])) for r in runs]
    def run(job):
        (label, _, _, frames, address, value, want), p1, p2 = job
        t = time.time()
        r = subprocess.run([a.nes_replay, rom_path, p1, str(frames), address, value, p2], capture_output=True, text=True)
        got = (r.stdout.strip() or "no answer: " + r.stderr.strip()).splitlines()[-1]
        print(f"{got:8} {'as expected' if got == want else 'NOT AS EXPECTED'}  {label} (${address} = ${value} after {frames} frames, {time.time() - t:.0f} s)", flush=True)
        return got == want
    with ThreadPoolExecutor(a.jobs) as pool: good = list(pool.map(run, jobs))
print("ALL AS EXPECTED" if all(good) else "SOMETHING IS WRONG")
sys.exit(not all(good))
