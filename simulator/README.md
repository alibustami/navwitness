# Reproduce the two-chair navigation experiment

This is the first registered placement of the authored-room premature option loss control. A robot faces two physically identical chairs on a 12 m floor. Its first movement takes effect before a noncollidable green marker discloses the requested chair. Can it still stop at either one? The generated geometry, camera, navigation mesh, markers, action limits and STOP rule come from the original experiment. Habitat-Sim renders the views, applies the motor commands and advances Bullet physics.

## Run the registered fixture

The tested bootstrap uses **macOS, x86-64 CPython 3.9 from Xcode Command Line Tools, and Habitat-Sim 0.2.4 with Bullet**. Intel machines can run natively. Apple Silicon uses Rosetta. The reference replay used Python 3.9.6 on an Apple M5 Pro. Running the setup in a new directory fetches a 24.8 MB publisher engine and approximately 91 MB of Python wheels and verifies their hashes. Setup installs into the specified directory. Replay uses one native process, a single thread per numerical library and the Mac's local offscreen OpenGL renderer.

From this folder:

```sh
sh setup-macos.sh ./runtime
sh run-macos.sh ./runtime ./first-replay --exact-rgb
```

The expected final line reports that exact archived RGB was required. Open `first-replay/left/opening.png` and `first-replay/left/goal-revealed.png` to inspect the originally hidden request. The other target's frames are in `first-replay/right/`. Search counts, goal ranges, retained mass, raw RGB pixel digests and witness outcomes are in `first-replay/measurements.json`. Use a fresh result directory for each replay.

Different graphics drivers can rasterize an edge differently. To run the physical checks independently of exact archived pixels, omit `--exact-rgb`. That mode still requires equal blind views across the two target assignments, two visible chairs, the marker's absence before disclosure, its presence afterwards, correct exhaustive counts, qualifying native STOPs and matching terminal ranges. The exact flag also verifies semantic pixel counts, raw RGB bytes, and every tape's final body position, contact flag and target distances. The native replay has been tested only in the stated macOS environment. All source and expected results are included.

## Expected observations

The robot can move forward 0.25 m, rotate left or right by 15°, or issue its terminal STOP. The two centres are 0.68 m to either side and 1.75 m in front of the reset body. A legal witness uses at most eight commands including STOP, makes no contact, ends within 0.599 m of the requested chair and farther than 0.601 m from the other. The two thresholds are the original 1 mm guard around the 0.60 m radius.

Both hidden requests have the same starting RGB. After its first motor the robot sees which goal was assigned. Enumerating zero through seven movements followed by STOP gives 3,280 tapes per request. For every horizon 1 through 8, `table[h − 1][opening]` in each world's JSON contains the number of eligible tapes and the number that passed the contact and exclusive-distance criteria. The archived 31-sample holds are reproduced for the shortest selected positive witnesses on the 60 Hz clock.

| Opening | Goals still reachable at horizon 8 | Retained mass | Loss versus best |
| --- | --- | ---: | ---: |
| FORWARD | Left and right | 1 | 0 |
| LEFT | Left | 0.5 | 0.5 |
| RIGHT | Right | 0.5 | 0.5 |
| STOP | Neither | 0 | 1 |

At horizon 7 every opening retains zero goals. The measured difference is an opportunity of this body at this deadline. These are controlled action tapes; model success rates, inference latency and population generalization require other experiments. The project dataset includes separate model measurements and reference controls. [Project](https://alibustami.github.io/navwitness/) · [Dataset](https://huggingface.co/datasets/alibustami/navwitness)

## Source and terms

Ali Al-Bustami, University of Michigan–Dearborn, *NavWitness: What Did the First Move Cost?* (2026). The code and installation scripts in this folder are his original software under Apache License 2.0. `expected.json` contains his authored-room numerical measurements under CC BY 4.0. This README is © 2026 Ali Al-Bustami. The generator constructs every geometric primitive from source. Dependencies downloaded during installation retain their own license and copyright. The GitHub distribution includes no upstream engine binary, external scene, learned checkpoint or private credential. [Apache 2.0](LICENSE-code.txt) · [Measurement terms](LICENSE-data.txt) · [Habitat-Sim v0.2.4](https://github.com/facebookresearch/habitat-sim/tree/v0.2.4)
