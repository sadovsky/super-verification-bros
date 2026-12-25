# Three certificates for the run

A certificate names the game, the button presses and one claim about the console's memory at the end of a frame. [Rattletoads](https://github.com/sadovsky/rattletoads) has a checker that replays the input and answers `VALID` or `INVALID`. Rattletoads is by one of the authors of everybitplayed, so this is not an outside check.

| Certificate | Claim after 4,246 frames | Meaning |
|---|---|---|
| `mario-3416-world8.cert` | `$075F` = 7 | World 8 |
| `mario-3416-mode2.cert` | `$0770` = 2 | the ending mode |
| `mario-3416-ending.cert` | `$0772` = 4 | the last line of the ending text has been printed |

Read the ending mode only together with World 8. With one button of controller 1 changed (entry 3453), the ending mode still comes, but World 8 does not. At 4,246 frames the checker refuses the ending mode claim for that input too.

`mario-3416.pads` and `mario-3416.pads2` hold the buttons of controllers 1 and 2, one byte per frame. They are made from Lysenko's movie, without its first line (the Reset) and cut after the ending text. His MIT license covers them.

## What they prove

The checker's core is proved to accept only what Rattletoads' specification calls `valid`: the game file is accepted, the machine starts from the stated power-on state (zero RAM and a fixed video start), runs 4,246 frames with these buttons, and ends with that byte at that value.

## What they do not prove

- That a real console does the same. The specification is a model, and it is still waiting for human review.
- Anything about other power-on RAM, or about the Reset in row 0.
- The picture or the text on it. We saw those in a separate, unproved frame dump.
- How the glitch works, or that the run is the fastest.
- The file reading and the SHA-256 checks, which are outside the proof.

## Check them

Build the checker in a copy of Rattletoads (the first build takes hours): `bazel build //harness/replay:nes_replay_o3`. Then, from the main folder of this repo:

```sh
python3 scripts/certificates.py /path/to/rattletoads/bazel-bin/harness/replay/nes_replay_o3 smb.nes
python3 scripts/certificates.py /path/to/rattletoads/bazel-bin/harness/replay/nes_replay_o3 smb.nes --controls
```

The last line must be `ALL AS EXPECTED`. The script compares the SHA-256 of the game and of both input files with the certificates first. We used an existing build of Rattletoads commit 2416173 and did not rebuild or re-prove it for this check.

Rattletoads' own `tools/verify-cert.sh` works too. It looks for the game as `smb-ines1.nes` in the main folder of this repo, with a plain iNES header (bytes 7 to 15 are zero). `certificates.py` makes that header itself.

## Controls

Entries are positions in the input files, counted from 0. Entry k is row k + 1 of the movie.

| Change | Claim | Frames | Answer |
|---|---|---|---|
| no controller 2 | World 8; ending mode | 4,246 | INVALID; INVALID |
| one wrong button on controller 2 (A in entry 3452) | ending mode | 4,246 | INVALID |
| one wrong button on controller 1 (A in entry 3453) | World 8 | 3,456 | INVALID |
| the same | ending mode | 3,456 | **VALID** |
| none, one frame too few | World 8 | 3,453 | INVALID |
| none, one frame too few | ending mode | 3,455 | INVALID |
| none, one frame too few | ending text | 4,245 | INVALID |
| none, first possible frame | World 8 | 3,454 | VALID |
| none, first possible frame | ending mode | 3,456 | VALID |
| none, wrong value (`$0772` = 5) | ending text | 4,246 | INVALID |
| pause one frame longer | World 8; ending mode | 3,500 | **VALID; VALID** |
| A released after the third brick (entry 3448) | World 8; ending mode | 3,500 | **VALID; VALID** |

The last two rows are changes that the run survives, checked up to frame 3,500: it does not depend on every single input.
