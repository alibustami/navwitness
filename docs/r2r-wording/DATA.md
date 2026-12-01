# R2R wording study numerical table

Ali Al-Bustami, University of Michigan–Dearborn. Thesis advisor, Prof. Jaerock Kwon.

The original measurement table records a follow-up study of the frozen R2R-CE cross-modal attention navigation policy released by the VLN-CE organizers. Seven distinct development buildings supplied two route directions apiece. Every drive began with route description 0. After the first action, each enrolled drive received one of the three genuine guide versions for the same or alternative route. All 84 drives completed in a simulator paused during inference. The two alternate wording indices refer to independently authored descriptions. Matching an index across routes does not make the words identical. [Organizer code](https://github.com/jacobkrantz/VLN-CE) · [VLN-CE paper](https://arxiv.org/abs/2004.02857)

The CSV contains 3 contrasts and 4 STOP radii. The primary contrast uses two alternate human versions within each direction, for 28 pairs and 112 pair–radius rows. Comparing the two canonical instructions contributes 56 rows. Comparing an unchanged instruction with its same-route alternatives contributes 112. The 280 rows repeatedly score the same enrolled drives. A single successful STOP can contribute at multiple radii.

| Field | Meaning |
| --- | --- |
| building, direction | Anonymous study labels A–G and 1–2. The directions exchange which of two routes is initially requested. |
| contrast | In `different_destination`, both drives received new wording. The first retained its requested route and the second received the other route. In `canonical_destinations`, the first retained its canonical guide and the second received the other route’s canonical guide. Both contrasts score the alternative destination. In `same_destination`, the first retained its canonical guide, the second received a rewording for that same route, and both are scored at the original destination. |
| human_version | 0 for canonical guides. 1 and 2 denote the two independent alternate human descriptions within each route. |
| radius_cm | Strict geodesic distance cutoff for a voluntary STOP. The primary radius is 300 cm. |
| opening_match | 1 if the initial inputs, recurrent decision, physical state and first post-cue cameras matched. The three unqualified primary pairs had different initial RGB images. |
| first_end, second_end | `stop` indicates a voluntary STOP. `cap` indicates the registered decision limit. |
| first_range_m, second_range_m | Terminal distance to the scored destination grouped as below 2 m, [2,2.5), [2.5,3), [3,3.25), or at least 3.25 m. These bins preserve all registered threshold decisions. |
| first_success, second_success | 1 if the drive issued a voluntary STOP strictly inside the radius. Actual endpoint flags remain observable when opening histories differ. |
| paired_change | Second success minus first success on matched histories. An empty cell denotes an unresolved paired estimate. |
| different_next_action, different_action_sequence | Whether the first post-cue action or full sequence differed between qualified drives. Empty if unresolved. |
| source_terms | Publisher agreement for the Matterport3D environment used for these measurements. |

The all-assigned count interval is the observed net count minus or plus one per unresolved pair. The bounds describe missing comparisons and do not estimate sampling uncertainty. At 3 m this gives −2 to +4 across the 28 primary comparisons. The seven buildings and one policy do not support a population-wide claim.

Regrade after downloading the CSV and reader into the same folder.

~~~sh
python3 -ISB verify_wording.py r2r-wording-comparisons.csv
~~~

Original numerical contributions are attributed to Ali Al-Bustami under CC BY 4.0, subject to underlying source terms. The author’s program code is Apache 2.0. This table contains original categories and scores. Publisher images, original human guides, models, poses and trajectories remain with their source owners. The academic-use agreement applies to the Matterport3D source environment. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) · [Matterport3D agreement](https://kaldir.vc.cit.tum.de/matterport/MP_TOS.pdf) · [Matterport3D source](https://github.com/niessner/Matterport)
