# Super Verification Bros.

Checks of Mikola Lysenko's 56.8-second Super Mario Bros. run in five emulators, and a trace of how it works.

**The glitch and the run are Lysenko's work.** His movie, `mario-3416.fm2`, is published in [ratnes](https://github.com/mikolalysenko/ratnes). It reaches the ending from World 1-2, 3,416 frames after the first press of Start. Ours is only the check and the explanation: AI agents (Claude) under human direction replayed his movie and traced why it works.

## The explanation

- **[Video: the run explained, in five minutes](https://www.youtube.com/watch?v=tmgtPCGKOYQ).** Narrated, with both controllers on screen.
- **[Website: how the run works, step by step](https://everybitplayed.com/nes/credits-warp/).** Without the jargon. You can step through the seven frames and press the buttons of both controllers yourself.
- **[Website: how the whole game works](https://everybitplayed.com/nes/library/super-mario-bros/).** Our notes on Super Mario Bros.

## Lysenko's posts

- **[His page about this run](https://github.com/mikolalysenko/ratnes/blob/main/runs/README.md#1-super-mario-bros--mario-3416fm2-3416-frames-056839)**, with the movie file.
- His posts on X, December 24, 2026. They show earlier, slower versions, not the run checked here:
  - ["now with actual text"](https://x.com/MikolaLysenko/status/2135938856042000781), the first run with the ending text
  - ["now this one is good"](https://x.com/MikolaLysenko/status/2136059339370873132), the ending from World 1-2
  - ["sub 1 minute credits"](https://x.com/MikolaLysenko/status/2136069235290055025), under a minute
- [Which AI he used](https://x.com/MikolaLysenko/status/2135943369876533740): "ensemble of models but mostly claude 5.6"

## Repeat the checks

With your own copy of the game you can repeat every check here. The game is not included. Not affiliated with or endorsed by Nintendo.

![Mario in the underground level under the ending text. The status bar says World 8-2.](images/ending.png)

## Result

| Emulator | How the movie was played | World 8 | Ending mode | Text complete | Equal frames |
|---|---|---|---|---|---|
| Mesen 2.1.1 | a script feeds the movie's buttons | 3455 | 3457 | 4247 | the reference |
| FCEUX 2.6.6 | its own movie player | 3455 | 3457 | 4247 | 4,911 of 4,911 |
| BizHawk 2.11.1, NesHawk core | its own importer and movie player | 3455 | 3457 | 4247 | 4,911 of 4,911 |
| FCEUmm, core build 98b2bed9 | a script feeds the movie's buttons | 3455 | 3457 | 4247 | 4,911 of 4,911 |
| [Rattletoads](https://github.com/sadovsky/rattletoads), commit 2416173 | its frame runner, with the movie's buttons | 3455 | 3457 | 4247 | 4,911 of 4,911 |

Frames are rows of the movie file, counted from 0. The number is the first row at whose start the change can be seen.

**Compared:** the console's 2,048 bytes of memory, for rows 60 to 4970. **Left out:** the stack page (`$0100`-`$01FF`), where up to 128 bytes keep their power-on value (0 in Mesen as started here, 255 in FCEUX and BizHawk), and rows 0 to 59, the start-up.

**Row 0** of the movie presses Reset. FCEUX and BizHawk do that. In the other three the run starts from power-on without it.

**Rattletoads** is an emulator by one of the authors of everybitplayed, so it is not an outside check. A separate comparison there covered all 2,048 bytes, the stack page included: equal to FCEUmm on 5,100 of 5,100 frames, and to Mesen on 4,979 of 4,980. The one difference is in its frame 41, at `$022C` and `$0230`. The scripts here do not repeat that comparison.

Lysenko's own notes report the same run in ratnes, Mesen and FCEUX.

## Quick start

You need Python 3, one of the emulators and your copy of the game, called `smb.nes` here. Run everything from this folder.

```sh
python3 scripts/check.py --rom smb.nes          # is it the right version?
python3 scripts/fm2.py movie/mario-3416.fm2 out # makes the folder out and the two control movies
```

The right game is "Super Mario Bros. (World)". Without the 16-byte header its MD5 is `8e3630186e35d477231bf8fd50e54cdd`.

Each script below writes a memory record. Then `python3 scripts/check.py out/NAME.ram` must say `CONFIRMED`.

**Mesen** (Linux; about 1 minute). A new Mesen first needs a settings file next to the program: `echo '{}' > /path/to/settings.json`

```sh
MOVIE=$PWD/movie/mario-3416.fm2 OUT=$PWD/out/mesen.ram /path/to/Mesen --testrunner --timeout=600 \
  --debug.scriptWindow.allowIoOsAccess=true --nes.ramPowerOnState=AllZeros --nes.autoConfigureInput=false \
  --nes.port1.type=NesController --nes.port2.type=NesController scripts/mesen.lua smb.nes
```

**FCEUX** (Windows, Command Prompt; use full paths)

```bat
set OUT=C:\check\out\fceux.ram
fceux64.exe -lua C:\check\scripts\fceux.lua -playmovie C:\check\movie\mario-3416.fm2 -readonly 1 C:\check\smb.nes
```

**BizHawk** (Windows, Command Prompt; use full paths). It asks for the game again to import the movie: press OK and choose `smb.nes`. The import writes a `.bk2` file next to the movie.

```bat
set OUT=C:\check\out\bizhawk.ram
EmuHawk.exe --movie=C:\check\movie\mario-3416.fm2 --lua=C:\check\scripts\bizhawk.lua C:\check\smb.nes
```

**FCEUmm** (the libretro core from RetroArch or the Python package `stable-retro`)

```sh
python3 scripts/fceumm.py /path/to/fceumm_libretro.so smb.nes movie/mario-3416.fm2 out/fceumm.ram
```

**Rattletoads** (Linux). Its first build takes hours, because it builds its own compiler; see its README. Then `bazel build //harness/frames:nes_frames_o3`.

```sh
python3 scripts/rattletoads.py /path/to/rattletoads/bazel-bin/harness/frames/nes_frames_o3 smb.nes movie/mario-3416.fm2 out/rattletoads.ram
```

## Controls: two runs that must fail

Play `out/no-p2.fm2` and `out/no-pause.fm2` the same way. `check.py` must say `NOT CONFIRMED` for both.

| Movie | Change | First different frame | What happens |
|---|---|---|---|
| `no-p2.fm2` | controller 2 is never pressed | 3451 | the game hangs in World 1 |
| `no-pause.fm2` | the pause (rows 3385 to 3430) is cut out | 3386 | the third brick hit still works, but the sound counters hold the wrong bytes and the game hangs |

## Certificates

[certificates/](certificates/README.md) holds three claims about the run that Rattletoads' checker accepts: World 8, the ending mode and the finished ending text, each after 4,246 frames. `scripts/certificates.py` checks them and runs the controls.

## How it works

In World 1-2, three kills in one frame, a coin, the timer and a broken brick put 86 bytes into a 63-byte list of screen updates at `$0301`. The overflow changes the length of the next list, so a column of level tiles is written too far along and leaves `$47` in `$03EE`, the brick slot number, which should only be 0 or 1. The next brick hit uses that slot: its state byte lands on `$6D`, Mario’s screen number, the game pulls him back to the left edge, and the slot number flips to `$46`. On the third hit, the height where Mario hits the brick is written to `$D7` + `$46`, which wraps around within the first 256 bytes and sets `$1D`, Mario’s state, to `$40`. The game’s jump routine doesn’t check its range, reads far past a table of four entries and jumps to `$1804`, a mirror of RAM address `$0004`. The bytes there branch to the sound counters at `$07B9`, most of them stopped by the pause. Three of them read `20 17 19`, or `JSR $1917`, a mirror of `$0117`, where the game keeps the X positions of the floating score numbers. Mario’s kills have left `28 0F 72 1F 40` there: `PLP`, `SLO $1F72`, `RTI`. The undocumented `SLO` shifts `$0772`, the game’s current task, from 3 to 6, past the end of another table of four, so from then on the game runs code at `$06FC` once per frame. That byte and the next hold the buttons of controllers 1 and 2, and a zero follows, so controller 1 supplies the opcode and controller 2 the address. Seven frames enter `ASL $008C`, `ASL $008D`, `INC $0087`, `ASL $001D`, `JMP ($008C)`, `ASL $0086` and `JMP ($0086)`. The first jump reaches `$82A0`, in the title screen’s world select, which sets World 8. The second reaches `$82EE`, in the middle of an instruction in the start-game code, and runs on into `INC $0770`, which takes the game from playing (1) to the ending (2).

[trace/trace.txt](trace/trace.txt) shows these steps from the replay: the frame, the address, the old and new value and the instruction that wrote it. To make it yourself, use the Mesen command with `scripts/trace.lua` and `OUT=$PWD/out/trace.txt`; the two files must be the same.

![Mario at the left edge of the screen after the second brick, with a patch of letters and tiles over the level.](images/thrown-left.png)

*Row 3380: the second brick has thrown Mario to the left edge. The patch of letters is the overflowed list on the screen.*

## Limits

- The five replays are tests, not a proof. The [certificates](certificates/README.md) prove the result for Rattletoads' model of the console, not for a real one. Rattletoads is by one of the authors of everybitplayed.
- The scripts were tested on one computer: Mesen, FCEUmm and Rattletoads on Linux, FCEUX and BizHawk on Windows. For BizHawk, a script answered the two windows that ask for the game. In two of those runs it got stuck on a "File not found" message, which we closed by hand; both runs then finished normally.
- We did not try it on a real console. Lysenko's notes say that he has not either.
- That every one of the kills, the coin and the timer is needed follows from counting bytes. We did not test it by removing them one by one.
- The memory hashes come from our Mesen replay, so they show agreement between emulators, not correctness.

## Credits and other work

- **The run:** Mikola Lysenko. His notes credit HappyLee ([TASVideos 1715](https://tasvideos.org/1715M)) for the route through the first part of World 1-1, an unknown movie maker for the second half, and MrWint's [smb-opt](https://github.com/MrWint/smb-opt) for the mushroom in 1-2.
- **[Kan18/smb1](https://github.com/Kan18/smb1/blob/main/docs/memory-corruption.md)** explained the overflow and two earlier runs in World 2-1 before us, and noted that World 1-2 can put `$47` into `$03EE`.
- **[ntuaha/mario_speedrun_2026](https://github.com/ntuaha/mario_speedrun_2026)** rebuilt and explained an earlier run from World 2-1.
- **RiledDragon** [announced a separate find](https://x.com/RiledDragon/status/2135966098461700303) in the same week. We have not studied it.

## Licenses

- `movie/mario-3416.fm2` and the button files made from it in `certificates/` are Mikola Lysenko's, under his MIT license in [movie/LICENSE](movie/LICENSE).
- Our scripts, trace and text are under the MIT license in [LICENSE](LICENSE).
- The game and the pictures from it belong to Nintendo and are not covered by either license.
