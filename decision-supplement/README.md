# What arrival scores, action timing and STOP can establish

Original measurements by Ali Al-Bustami, University of Michigan–Dearborn. Thesis advisor, Prof. Jaerock Kwon. Six small tables contain 22 aggregate rows. Run `python3 -IB verify_decision.py` from this folder for the numerical results. The program can also bound successful arrivals with incorrect grounding from a pair of published percentages, preserving the number of displayed decimal places, for example `python3 -IB verify_decision.py --rounded-scores 27.95 11.34`.

## Which object received credit after arrival?

For each of 1,328 route–object tasks in the original discrete REVERIE validation-unseen split, the evaluator received the recorded reference route and either its intended object ID or a different visible ID of exactly the same annotated name when one existed. The 3,521 instruction records share tasks. In all ten buildings at least one such substitution was possible. Across buildings, 485 tasks (1,253 instructions) had a rival visible at the final viewpoint. The stricter shared-camera criterion held in 405 tasks (1,051 instructions). The replacement retained the original intended ID elsewhere. It changed zero routes, lowered grounding success from 100% to 64.41%, and left navigation success and SPL identical on every record. These are controlled submissions.

A separate organizer test leaderboard reports two marginal scores for each submission. For navigation success P and remote grounding success G, the proportion of all assignments that both arrive and ground incorrectly lies between max(0, P − G) and min(P, 100 − G), in percent. Let P and G each vary by half their last displayed decimal unit, truncating the intervals at 0 and 100. Apply the lower formula to the lower P and upper G, and the upper formula to the upper P and lower G. With 130 published submission rows (125 distinct printed team labels), every lower bound was positive, ranging from 4.410 to 45.760 percentage points. These marginals cannot identify which incorrect object a model selected.

Credit Yuankai Qi et al., *REVERIE: Remote Embodied Visual Referring Expression in Real Indoor Environments*, CVPR 2020, and Angel Chang et al., *Matterport3D*, 3DV 2017. The tables contain anonymous counts and computed summary measures. The original annotation, graph, image and label releases retain their own terms. [Official evaluator, fixed revision](https://github.com/YuankaiQi/REVERIE/blob/d136a307a72b48f66c20382e7b2755c7d012f6c6/tasks/REVERIE/eval_release.py) · [Organizer test snapshot](https://github.com/YuankaiQi/REVERIE_Challenge/blob/3a7d3425df93b691101b4767d6585b838be54ceb/leaderboard2026.html) · [Matterport academic terms](https://kaldir.vc.cit.tum.de/matterport/MP_TOS.pdf)

## When did the marked destination become unreachable?

NaVILA-Llama3-8B-8F executed 184 physical motors across 24 eight-command drives on one authored floor. The released FIFO and interrupt-on-disclosure deployments each received six assignments per clock. Every goal was reachable at reset under the ten-command comparison. From the real states, a finite enumeration of possible continuations found that the marked destination first became unreachable at motor 2 in three of six assignments and motor 3 in the other three, on each clock for each deployment. The loss occurred at the same motor in all 12 matched comparisons. In the FIFO cohort every loss-causing motor originated in the blind queue. In the interrupted cohort half were newly decoded with the disclosed goal and half came from a queue created by an informed decode. Zero of the 24 real drives ended in a correct held STOP. Eight voluntary STOPs were out of range and 16 drives reached the physical horizon. The ten-step calculation generated no new policy actions.

Credit An-Chieh Cheng et al., *NaVILA: Legged Robot Vision-Language-Action Model for Navigation*, RSS 2025. Only the authors' aggregate observations are included. The original model, tokenizer and source data have their respective publisher terms. [Publisher code](https://github.com/AnjieCheng/NaVILA) · [Paper](https://arxiv.org/abs/2412.04453)

## What did the robot do when its destination moved?

Four generalist services ran under two clocks in one authored concourse. After qualifying arrival at green under its own actions, the robot held still while green moved 0.75 m in 45 native ticks. The stopping radius was 0.92 m. Only Claude Fable 5.2 on the paused clock passed all eight controls. Within that cohort each of four conditions received three trials. After an old orange goal, showing its reminder produced 3/3 immediate STOPs outside both goals versus 0/3 with the reminder covered. All three covered trials continued to green. After an old blue goal, all six trials stopped at green. Zero of the twelve returned to orange. The other seven cohorts had 84 withheld secondary assignments. Two background pixels differed between previous-goal histories. The strict matched-image design consequently measured zero of 96 assigned interventions. Missing endpoints carry no score. One authored hall and one qualified model–clock do not establish a multi-model ordering.

The numerical contributions are © 2026 Ali Al-Bustami, CC BY 4.0. Original program code is Apache 2.0. Source-specific rights remain with their owners. The source simulation used Habitat and two ReplicaCAD furnishing assets © Facebook, Inc. and its affiliates, originally supplied with CC BY-NC 4.0 terms. The web reader credits every derived frame and the changes. Dataset CSV and numerical verification contain no camera imagery. [Habitat-Sim](https://github.com/facebookresearch/habitat-sim) · [ReplicaCAD](https://aihabitat.org/datasets/replica_cad/) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## Add three optional columns to a leaderboard

Score each entrant's native submission with its organizer evaluator. Before any supplemental trial, bind the entrant/version, run and route key, action interface, clock, unit and assigned roles in an enrollment. Alongside the native results, report each new estimate with its measured and assigned denominators. If only a conventional route or object ID is available, mark an enrolled diagnostic **unmeasured** (zero observed / assigned); where the entrant was never enrolled, report **not enrolled** and leave the assigned denominator unknown. A zero effect requires an observed contrast.

| Column | Record in the trusted simulator's additional journal |
| --- | --- |
| Premature option loss (POL) | The first physically applied motor, allowed openings, future goals and weights, deadline and action costs. Track each future's verified continuation, sound exclusion or unknown status after every compared opening. |
| Referential drift (RD) | Two stable instance IDs; crossed view change / stationary and historical / current wording; the matched exposure and ID checks; the terminal cause and exclusive held STOP identity for each observed role. |
| Cancelled-goal reactivation (CGR) | Prior A/C pursuit, independent hidden-switch probes and successful arrival at B, a feasible path back, and matched shown / covered reminders. Record reminder visibility and held STOP identity for all four treatment roles, including both shams. Preserve withheld roles explicitly. |

[Published NavWitness scorer schema and equations](https://github.com/alibustami/navwitness/blob/v1.1.0/navwitness_metrics/examples/benchmark/README.md) · [Organizer VLN-CE exporter](https://github.com/jacobkrantz/VLN-CE/blob/729d141b2ee10628061ada74dd3a5b9f70faeba5/vlnce_baselines/common/base_il_trainer.py) · [Organizer REVERIE scorer](https://github.com/YuankaiQi/REVERIE/blob/d136a307a72b48f66c20382e7b2755c7d012f6c6/tasks/REVERIE/eval_release.py)

## Tables

| File | Unit |
| --- | --- |
| `reverie-grounding-buildings.csv` | One anonymous validation building. |
| `reverie-grounding-submissions.csv` | One complete controlled submission to the organizer scorer. |
| `reverie-leaderboard-summary.csv` | One aggregate over all 130 published organizer test rows. |
| `navila-marked-loss-timing.csv` | One deployment and clock, six marked-goal assignments. |
| `moving-destination-reminders.csv` | One within-history condition, three autonomous trials. |
| `moving-destination-coverage.csv` | All eight enrolled service–clock cohorts and both distinct opportunity denominators. |
