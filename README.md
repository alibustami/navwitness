# NavWitness

Two navigation systems can both succeed with a perfect SPL and still leave different destinations within reach. NavWitness measures what a motor choice preserves, which object a referring expression tracks, and whether an old goal draws the robot back after a verified switch. Use it alongside your benchmark’s ordinary scores. [Paper and demonstrations](https://alibustami.github.io/navwitness/) · [Paper files](https://github.com/alibustami/navwitness/tree/main/paper) · [Numerical evidence](https://huggingface.co/datasets/alibustami/navwitness) · [Software citation](CITATION.cff)

Ali Al-Bustami developed NavWitness at the University of Michigan–Dearborn. Prof. Jaerock Kwon served as his thesis advisor.

## Score a decision in one minute

From the extracted directory, run the following with Python 3.11 or later. No installation or network connection is needed.

```sh
python3 -ISB navwitness_metrics/evaluate.py examples/pol-registered.json
python3 -ISB navwitness_metrics/evaluate.py examples/rd-latest.json
python3 -ISB navwitness_metrics/evaluate.py examples/cgr-specialist.json
python3 -ISB verify_examples.py
```

The first example compares two prescribed first moves followed by the same learned controller on one authored floor. Across 24 requests per opening, FORWARD left 24 requested goals attainable and produced eight correct STOPs. The turn left 12 attainable and produced six correct STOPs. One command earlier the same physical comparison favors the turn. The examples retain the clock, goal weights and deadline. [Earlier deadline](examples/pol-earlier.json)

| Diagnostic | Required evidence | Reading the output |
|---|---|---|
| Premature option loss (POL) | For each opening and possible goal, supply a witnessed continuation, a complete physical exclusion or an unresolved cell. Choose the goal probabilities in advance. | Compare recoverable goal mass to the best common opening. A failed rollout leaves the alternative unresolved. |
| Referential drift (RD) | Cross stationary/reversing camera history with historical/current wording and score the persistent object at STOP. | In two eligible homes, the latest-view selector made 4/4 wrong STOPs in the reversed/historical arm per home and 0/4 elsewhere. Six assigned homes had no eligible drives. |
| Cancelled-goal reactivation (CGR) | Independently verify both histories switched to B, match the cue or sham and verify return feasibility. | The specialist completed eight treatments over two mappings and never stopped at the old target. In the separate assisted example, failed switch probes left the contrast unmeasured. |

## Use the Python API

```python
import json
from pathlib import Path
from navwitness_metrics.evaluate import score

for name in ("pol-registered", "rd-latest", "cgr-specialist", "cgr-withheld"):
    manifest = json.loads(Path(f"examples/{name}.json").read_text())
    print(name, score(manifest)["coverage"])
```

Download the wheel attached to v1.0.0, then install the downloaded file offline with `python3 -m pip install --no-index navwitness_metrics-1.0.0-py3-none-any.whl`. The installed `navwitness-evaluate` command accepts a manifest filename or `-` for standard input. The package also includes `navwitness-witnesses` for endpoint observations, `navwitness-goals` for preregistering destinations from locally obtained annotations and `navwitness-inverse-turns` for applied motor logs. Each command documents its inputs with `--help`. The v1.0 distribution uses the audited scorer implementation from version 0.5.0. [Download the v1.0.0 wheel](https://github.com/alibustami/navwitness/releases/download/v1.0.0/navwitness_metrics-1.0.0-py3-none-any.whl)

The commands above replay recorded measurements. For live commissioning, the repository includes a simulator entry point and a reproduction guide with the hardware, scene-access and model requirements of each route. [Reproduction guide](https://github.com/alibustami/navwitness/blob/main/REPRODUCING.md) · [Simulator](https://github.com/alibustami/navwitness/tree/main/simulator)

## Citation and reuse

For the software, cite Ali Al-Bustami, *NavWitness*, version 1.0.0 (2026). For the scientific findings, cite the accompanying paper and the benchmark and policy authors whose results you use. Original software and the example measurements have distinct terms. [Software license](LICENSE) · [Case attribution, measurement terms and upstream notices](SOURCES.md)
