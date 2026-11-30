# NavWitness reference controls · LeRobot v3

This recording contains **all 24 previously acquired programmed continuations** in the project-authored two-chair reference control. It has **304 applied decisions and 608 original 640 × 480 RGB arrays**. Three placements, two simulator clocks (paused or advancing), two reference exposures (reversal or stationary) and two physical chair targets form the 24 independently reset episodes. Both camera channels are included at every motor row.

The local geometry-informed oracle used the robot pose and selected chair position to turn, advance and stop. The cameras document the physical observations. This oracle did not infer its actions from the images or from natural-language prompts. Each episode's final STOP was held for 31 native samples, without contact and within 0.92 m of its assigned chair, outside that radius for the other chair. The original 24 drives supply measured paths for the project's reference-rule control calculations. They are not additional learned-agent trials.

## Open on CPU

Extract `navwitness-lerobot-controls-v1.0.zip`. The `lerobot/` directory is the standard LeRobot v3 dataset with PNG images embedded in Parquet. With Python 3.12 and `lerobot[dataset]==0.7.0` installed, run the following from the extraction directory. The reader works offline once its dependencies are installed.

```sh
HF_HUB_OFFLINE=1 OMP_NUM_THREADS=1 python verify.py
```

```python
from pathlib import Path
from lerobot.datasets.lerobot_dataset import LeRobotDataset

data = LeRobotDataset("local/navwitness-reference-controls", root=Path("lerobot"),
                      video_backend="pyav", download_videos=False)
row = data[0]
front = row["observation.images.front"]          # RGB float tensor, C × H × W
reference = row["observation.images.reference"]  # original pre-exposure camera
action = int(row["action"].item())
```

| Field | Meaning |
| --- | --- |
| `observation.images.reference` | Original earlier camera, held for the episode. A scripted reversal exchanges the apparent order of the two fixed chairs; the stationary exposure preserves it. |
| `observation.images.front` | Actual shutter at the current oracle decision. Each row includes its corresponding applied command. |
| `action` | Integer code: 0 STOP, 1 FORWARD (0.25 m), 2 LEFT (15°), 3 RIGHT (15°). |
| `observation.capture_tick`, `execution.return_tick` | Simulator ticks relative to the first post-exposure capture of this episode, at 60 Hz. Return time is when the oracle's action was available. |
| `execution.stop_hold_samples` | 31 on the terminal STOP, zero on the preceding rows. |
| `timestamp` | Standard nominal LeRobot timestamp, one index unit per decision. Use the native tick fields for physical elapsed time. |
| `task`, `episodes.csv` | Descriptive goal labels for the dataset user, public placement/clock/history labels, episode lengths and content checksums. They are not language instructions presented to the oracle. |

The verifier opens every row with the stock API, identifies both decoded images and all four values, and checks the original episode ordering. The numerical metadata and image observations are separate works with different terms.

**Credit and terms.** Ali Al-Bustami, *NavWitness*, University of Michigan–Dearborn, 2026. The original numerical data in this archive carry [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The Python reader carries [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0); a complete copy is included as `LICENSE-code.txt`. The camera renders of project-authored room geometry and props are © 2026 Ali Al-Bustami, distributed with the academic release. No additional reuse license is granted for the images. No simulator scene model, provider output or third-party room imagery is included. [Project page](https://alibustami.github.io/navwitness/)
