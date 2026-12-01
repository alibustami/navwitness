# Sources and reuse

Ali Al-Bustami, University of Michigan–Dearborn, produced the NavWitness experiments, numerical projections and software. Prof. Jaerock Kwon served as thesis advisor. Please cite *NavWitness: What Did the First Move Cost?* (2026) and the corresponding primary studies. The author's original software carries Apache License 2.0; his original numerical measurements carry CC BY 4.0. Give author credit, include the applicable license and identify changes. These grants cover the rights the author holds. The manifests assign a source group to each example and table. [Project](https://alibustami.github.io/navwitness/) · [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

| Source group | Content in this edition and applicable terms |
|---|---|
| Authored floor / software (`authored`) | NavWitness apparatus, goal/chair conditions, calibrated control endpoints, finite scored examples and derived experimental counts. The service comparisons identify the participating deployments and only report applied physical outcomes and aggregate availability or latency. The original software, event projections and measured values come from Ali Al-Bustami. |
| Benchmark rooms (`mp3d`) | Chang et al., *Matterport3D* (2017); Anderson et al., *Room-to-Room* (2018); Krantz et al., *VLN in Continuous Environments* (2020); Ku et al., *Room-Across-Room* (2020). These tables contain scalar research measurements, ordinal groups and categorical certificates from development buildings. The Matterport3D academic agreement §§2.2 and 2.4 governs derived information, including its noncommercial academic scope. RxR authors separately license their annotations under CC BY 4.0. NavWitness recomputed first-motor reachability, landmark alternatives and counts. [Matterport3D and citation](https://niessner.github.io/Matterport/) · [Matterport3D agreement](https://kaldir.vc.in.tum.de/matterport/MP_TOS.pdf) · [R2R](https://bringmeaspoon.org/) · [VLN-CE](https://github.com/jacobkrantz/VLN-CE) · [RxR and license](https://github.com/google-research-datasets/RxR#license) |
| Furnished apartment (`replica`) | Szot et al., *Habitat 2.0* (2021). ReplicaCAD copyright Facebook, Inc. and its affiliates. The source asset license supplied with the experiment is CC BY-NC 4.0. The project moved chairs or a lamp, changed lights, sampled robot views and measured motor outcomes. The CSVs report scalar outputs on the resulting layouts. [ReplicaCAD attribution](https://aihabitat.org/datasets/replica_cad/) · [Asset license file](https://huggingface.co/datasets/ai-habitat/ReplicaCAD_dataset/blob/main/LICENSE.txt) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |
| Indexed actuator (`indexed`) | NavMorph's released R2R graph policy produced twelve first waypoints on the NavWitness authored fixture. Habitat-Sim executed their remaining primitives. The categorical outcomes measure those pre-existing commands through the eight-slot deadline. [NavMorph authors and implementation](https://github.com/Feliciaxyao/NavMorph) · [Habitat-Sim](https://github.com/facebookresearch/habitat-sim) |
| Model coverage (`coverage`) | One row per selected actor. Counts refer to closed placement × clock blocks, including separately labeled initial-turn studies. The same protocol may reuse physical placements. Zero denotes an unavailable complete original block. |

**Policy attribution.** NavWitness ran the released Uni-NaVid policy of Zhang et al. and measured the ordinary scores in the 4,827-drive table. For the four-camera NavGPT-3 comparisons, the original 8B success and SPL outcomes came from the NavGPT-3 authors. The four verified ties report their observed SPL alongside the NavWitness recomputation. The upstream evaluation card specifies no reuse license for the full per-episode files. NavGPT-3’s Apache 2.0 declaration applies to its implementation, subject to its component notices. [Uni-NaVid](https://arxiv.org/abs/2412.06224) · [NavGPT-3 authors](https://metacognitionai.github.io/NavGPT3/) · [Exact NavGPT-3 evaluation release](https://huggingface.co/datasets/ZGZzz/NavGPT-3-website-media/tree/42dbac871c99f2deec535ea1302d735bf7cb6a7c/evaluation) · [NavGPT-3 code and notices](https://github.com/metacognitionai/NavGPT-3/tree/f71232985b8a2edd2e2b57cc751f679c2f2b51b7)

The Qwen4-Max, GPT-6.2-Astra, Claude Fable and Gemini Hydrogen labels identify the model deployments observed at acquisition. The primary NavWitness contribution for these deployments is the physical experiment and measurement. NaVILA supplied a native action FIFO, and SimpleVLN supplied separately seeded decodes. Counts for these interfaces retain the original experimental conditions. [NaVILA](https://github.com/AnjieCheng/NaVILA) · [SimpleVLN](https://github.com/simplevln/SimpleVLN)

## Scorer case provenance

- `examples/rd-latest.json` — Original measurements: CC BY 4.0 within the Matterport3D academic terms; see SOURCES.md.
- `examples/pol-registered.json` — Author's original numerical contribution: CC BY 4.0.
- `examples/pol-earlier.json` — Author's original numerical contribution: CC BY 4.0.
- `examples/pol-capped.json` — Original measurements: CC BY 4.0 within the Matterport3D academic terms; see SOURCES.md.
- `examples/cgr-specialist.json` — Author's original numerical contribution: CC BY 4.0.
- `examples/cgr-withheld.json` — Author's original numerical contribution: CC BY 4.0.

## Decision evidence supplement

The six aggregate tables are original measurements. REVERIE and Matterport3D retain their academic source terms, and Native ReplicaCAD imagery carries the acquired asset's noncommercial terms. [Definitions and provider credits](decision-supplement/README.md) · [Matterport agreement](https://kaldir.vc.cit.tum.de/matterport/MP_TOS.pdf) · [ReplicaCAD legal notice shipped at the asset revision](https://huggingface.co/datasets/ai-habitat/ReplicaCAD_dataset/blob/3e8c7fe5759f64bfcbc3882f9cdf6de97f82a06d/LICENSE.txt).

## Seven-building R2R wording study

Ali Al-Bustami’s original endpoint categories and paired scores accompany the public analysis under CC BY 4.0 for the author’s contributions. The original code uses Apache 2.0. The organizer’s R2R-CE policy, human guides and Matterport3D scans retain their source terms. The table groups terminal distances into five intervals. It contains no guide text, camera frames, poses or scan identifiers. [Data dictionary](docs/r2r-wording/DATA.md) · [VLN-CE implementation](https://github.com/jacobkrantz/VLN-CE) · [Matterport3D agreement](https://kaldir.vc.cit.tum.de/matterport/MP_TOS.pdf)

## VLN scoring application

The CLI, recording adapter and deterministic package builder are original Apache 2.0 software. The authored chair-room traces and original numerical control observations use CC BY 4.0. The public ordinary inputs encode a single authored-world drive in two submission formats. [Authors, sources and scope of every fixture](navwitness_vln/NOTICE.md)
