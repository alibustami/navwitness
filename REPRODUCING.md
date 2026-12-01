# Reproduce NavWitness v1.1

Use the wheel and offline instructions in the [benchmark guide](navwitness_metrics/examples/benchmark/README.md). Run `python3 -ISB research-data/verify_research.py` for the five new numerical tables. The standard repository replay runs the original checks and these new controls.

# Reproducing NavWitness

Clone the repository or download the v1.0.0 source. Python 3.11 or later can replay the published scoring examples, the numerical dataset and the manuscript's figure checks offline.

```sh
python3 -ISB reproduce.py
```

| What to reproduce | Input and computation | Where to look |
|---|---|---|
| Score an individual decision | Six JSON cases include the assigned goals, clocks, horizons and withheld cells. The scorer accepts either a filename or a JSON manifest on stdin. | [Examples](examples/) · [Scorer API and CLI](README.md) |
| Recalculate the benchmark headline | The verifier groups the 4,827 drives by physical start, reconciles physical reachability per first motor and enumerates unresolved assignments to bound the event counts. It also verifies the four selected unrounded SPL ties on their paired starts. | [Numerical dataset and reading guide](https://huggingface.co/datasets/alibustami/navwitness) · [Offline data archive](release/navwitness-data-v1.0.zip) |
| Run a physical control | The authored-room simulator example specifies its software environment, initial conditions, motor alphabet, deadline and expected comparisons with the archived run. | [Simulator](simulator/) |
| Inspect the programmed reference controls | Each recording retains the issued action and the recorded camera observations. The recording guide describes how to reconstruct episode boundaries and which controller supplied the command. | [Recording guide](recordings/) |
| Read or rebuild the paper | The source directory includes LaTeX, references, figures, source credits and build instructions for the preprint and IEEE companion report. | [Editable manuscript](paper/) · [Preprint](docs/papers/navwitness-paper.pdf) · [IEEE report](docs/papers/navwitness-ieee-report.pdf) |
| Review a specific result visually | The project page pairs the measurements with two captioned films, a historical/current reference task, a cue comparison, and a twelve-assignment option table. | [Project page](https://alibustami.github.io/navwitness/) |

## What each number means

**Premature option loss.** The denominator for the main recorded-action bounds is the number of successful drives on the stated split. The three instructions for a physical start share one reachability problem. The alternative endpoint and remaining travel budget are part of the intervention. The supplied data support recomputing those bounds and examining several alternative allowances and goal priors.

**Referential drift.** Report correct and wrong exclusive STOPs, technical outcomes and observed stops outside either region. Both wrong and correct STOPs can be zero. The current and earlier camera histories, wording and application clock determine which physical object counts as correct.

**Cancelled-goal reactivation.** The cue comparison requires two independently witnessed switches and an available return. A failed switch leaves the post-arrival effect unmeasured. The released strict example uses a task-specific fitted policy. The four named generalist services have ordinary and diagnostic measurements under other conditions.

The paper reports simulation experiments. The released numerical tables have different units and reuse some placements, trajectories and treatments. Adding their row counts does not estimate a number of independent trials. New inference from hosted model products can change with the provider deployment. The release preserves what the agents actually did in the cases it publishes.

The measurement notes reconstruct how the second goal was selected at all 1,609 starts, describe the supported motor settings and show how a change in the prior affects the attainable goal mass. [Goal selection, control granularity and sensitivity](MEASUREMENT-NOTES.md)

## Reuse

Ali Al-Bustami's code is Apache 2.0 and his original numerical measurements are CC BY 4.0. Scanned-building derivatives, apartment imagery, papers, fonts and reconstructions have source-specific terms. Consult the row groups and media credits for the files you use. [Dataset and code sources](SOURCES.md) · [Manuscript and figure notice](paper/NOTICE.md) · [Website credits](https://alibustami.github.io/navwitness/#credits)

## Decision evidence supplement

Run `python3 -IB decision-supplement/verify_decision.py` for the new six tables. For the source-derived article, see [the build and source licenses](paper-decision-evidence/README.md).
