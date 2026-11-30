# Run the three decision metrics

Ali Al-Bustami, student author. Thesis advisor Prof. Jaerock Kwon, University of Michigan–Dearborn.

Install the supplied wheel with Python 3.11 or later. The evaluator uses only the standard library. From a clean installation, the following command reads the included fixed enrollment and physical journal, checks the binding between them, and scores all three metrics.

~~~sh
python -m pip install --no-index ./release/navwitness_metrics-1.1.0-py3-none-any.whl
navwitness-benchmark --example --format markdown
~~~

For your own evaluator, register the actor, role, deadline, clock and operating interface in a suite. Have the trusted simulator logger emit a journal tied to the suite fingerprint. Keep all assigned units, including failed controls and missing observations. Use the sample suite and journal as a working input contract.

~~~sh
navwitness-benchmark --fingerprint navwitness_metrics/examples/benchmark/suite.json
navwitness-benchmark navwitness_metrics/examples/benchmark/suite.json navwitness_metrics/examples/benchmark/journal.jsonl --format json
~~~

| Measure | Registered comparison | What the worked example establishes |
|---|---|---|
| Premature option loss | At a common partially informed start, compute the best shared first motor's reachable goal probability minus that retained by the actor's motor. Use independent physical witnesses, exclusions and unresolved cells under the same deadline. | Twelve real NaVILA first motors across six placement–clock units, with a four-action menu. A STOP made much later is a separate event. |
| Referential drift | Compute (earlier minus current wording) wrong-object STOP rate under reversal, minus the same difference under a stationary view. The object must have a persistent physical identity. | The selector example uses already adjudicated real STOPs. The NaVILA panel separately reports physical command endpoints and technical outcomes. A STOP outside both regions contributes to neither wrong nor correct object counts. |
| Cancelled-goal reactivation | Cross verified old pursuit A versus comparison pursuit C with the appearance of A versus a matched sham after replacement B wins. Contrast the return rate to the same old A across the four arms. | Two eligible mappings of a fitted specialist, plus a separate assisted generalist whose failed switch checks withheld all four treatments. The latter has no measured effect. |

Each line names the control interface and its own independent unit. A bounds interval accounts for unresolved or missing outcomes. Repeated motors of one drive are not independent trials. The example reorganizes original numerical evidence from the immutable v1.0 public release. `evidence.json` in the installed example maps public sources and records the numerical physical gate and action evidence. The strictly assisted and specialized rows do not establish autonomous generalist reactivation. [Public original numerical data](https://huggingface.co/datasets/alibustami/navwitness/tree/2de271da524504f89f218814e7bc4e8051494a02) · [Original public scorer cases](https://github.com/alibustami/navwitness/tree/v1.0.0/examples) · [Matterport academic agreement for the selector measurements](https://kaldir.vc.cit.tum.de/matterport/MP_TOS.pdf)
