# NavWitness

Two navigation systems can both succeed with a perfect SPL and still leave different destinations within reach. NavWitness measures what a motor choice preserves, which object a referring expression tracks, and whether an old goal draws the robot back after a verified switch. Use it alongside your benchmark’s ordinary scores. [Paper and demonstrations](https://alibustami.github.io/navwitness/) · [Paper files](https://github.com/alibustami/navwitness/tree/main/paper) · [Numerical evidence](https://huggingface.co/datasets/alibustami/navwitness) · [Software citation](CITATION.cff)

Ali Al-Bustami developed NavWitness at the University of Michigan–Dearborn. Prof. Jaerock Kwon served as his thesis advisor.

## Run the v1.3 scorer

Download the [self-contained Python application](docs/adoption/navwitness-vln.pyz) or use the [scorer guide and six control results](docs/adoption/index.html). Python 3.11 or later runs it offline with the standard library.

```sh
python3 -ISB navwitness-vln.pyz demo --table
python3 -ISB navwitness-vln.pyz examples inputs
python3 -ISB navwitness-vln.pyz episode r2r inputs/r2r.json 1
python3 -ISB navwitness-vln.pyz episode r2r inputs/r2r.json 1 \
  --suite inputs/suite.json --journal inputs/journal.jsonl --binding inputs/r2r-binding.json
```

The ordinary example is one NaVILA drive on the author’s chair floor. The same drive also appears in English RxR-CE submission format. Replace `r2r inputs/r2r.json` and `inputs/r2r-binding.json` with `rxr inputs/rxr.jsonl` and `inputs/rxr-binding.json` for that representation. With only the path, all three diagnostics are unmeasured. The fingerprint-checked enrollment links one role to the previously published six-unit NaVILA option-loss panel (+50 percentage points). Both other metrics remain unmeasured for that actor. The separate scripted reference and specialist cancellation panels retain their own controls. An evaluator can record its own applied actions and physical events using [Recorder](navwitness_vln/recorder.py). [Example provenance and terms](navwitness_vln/NOTICE.md)

From a source checkout, rebuild the exact download using `python3 -ISB tools/build_vln.py rebuilt.pyz`. To install the CLI offline, run `python3 -m pip install --no-index ./release/navwitness_metrics-1.3.0-py3-none-any.whl`, then `navwitness-vln demo --table`. Existing metric commands are also available.

The [cumulative v1.3 numerical dataset](https://huggingface.co/datasets/alibustami/navwitness) has 65 named configurations and 27,806 rows. The seven-building [pair explorer](docs/r2r-wording/index.html) and `r2r_wording_comparisons` contain the same 280 measured comparison rows. This software and data release includes the existing seven-page v1.2 reference paper. The new wording comparisons contribute zero direct POL, RD or CGR cells. [Reference paper](docs/papers/navwitness-decision-evidence.pdf)

## Decision evidence supplement

The [seven-page IEEE reading copy](docs/papers/navwitness-decision-evidence.pdf) covers three proposed navigation measurements, with a new [matched moving-destination reader](docs/decision-evidence/index.html). The [six aggregate tables, source credits and offline check](decision-supplement/README.md) document an official REVERIE score control, NaVILA's marked-goal loss times and 12 earned moving-destination trials. The [editable paper and figure notices](paper-decision-evidence/README.md) accompany this edition. The linked eleven-page v1.1 edition and its reviews remain separately available.

The [seven-building R2R wording study](docs/r2r-wording/index.html) compares new guides that kept or changed the requested destination. Inspect every registered pair at four STOP radii, or [download and regrade its numerical outcomes and ordinary controls](docs/r2r-wording/DATA.md).

## Research edition v1.1

The [11-page paper](docs/papers/navwitness-research.pdf) follows a first motor, a chair identity and a cancelled goal. In one real R2R fork, giving Uni-NaVid the full guide let it enter the requested checkpoint with time to stop in 5/6 drives, versus 3/6 after only the three common words. It stopped correctly in 0/6 under either instruction. Across a separate three-home study, early goal disclosure improved correct voluntary stops from 2/18 to 5/18 by command 40. [Interactive first-move figure](docs/checkpoints/) · [Editable manuscript and figures](paper-research/) · [Exact paper and source terms in one download](docs/papers/navwitness-research-and-terms.zip) · [Version-specific automated reviews](REVIEW.md)

The visual comparison enrolled 60 candidate chair pairs in 20 scanned homes. Twenty-two pairs qualified across 12 homes. With the same supplied boxes and time parser, Faster R-CNN and Swin-T chose the rival chair on 14/44 and 8/44 changed-view, earlier-reference trials. Their other 132 measured assignments per model were correct. This was a box-selection test. The physical cancellation experiment uses a separate interface and requires an independently verified old pursuit, replacement arrival, old-object reminder and matched sham. The semantic navigator provided movement while the agent chose the object and whether to finish. The unassisted generalist outcome is unresolved.

Install the supplied Python 3.11+ wheel using `python -m pip install --no-index ./release/navwitness_metrics-1.1.0-py3-none-any.whl`, then run `navwitness-benchmark --example --format markdown` for the complete three-measure scorecard. Run `python3 -ISB research-data/verify_research.py` for the five new numerical data tables. [Benchmark definitions and input contract](navwitness_metrics/examples/benchmark/README.md) · [Data schema](research-data/tables.json) · [Reviewed public v1.0](https://github.com/alibustami/navwitness/releases/tag/v1.0.0) · [Matterport academic terms and other source rights](RESEARCH-NOTICE.md)

## Reproduce the original v1.0 cases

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

For the software, cite Ali Al-Bustami, *NavWitness*, version 1.3.0 (2026). For the scientific findings, cite the accompanying paper and the benchmark and policy authors whose results you use. Original software and the example measurements have distinct terms. [Software license](LICENSE) · [Case attribution, measurement terms and upstream notices](SOURCES.md)
