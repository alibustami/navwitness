# Automated manuscript reviews

The two services reviewed the same scientific manuscript for the Conference on Robot Learning. PaperOrchestra received the complete 42-page PDF. PaperReview.ai limits its analysis to the first 15 pages, which included the eight-page main text. The input to each was the first named preprint, SHA-256 `35b137329bef4d105053f5c1b633dad40cc5dccc948d1152e87bf5c8112da0f8`. The publication credits were subsequently updated. The released PDF and its exact digest appear in the [release checksums](release/SHA256SUMS).

| Reviewer and scope | First assessment | Main issues |
|---|---|---|
| Google Research PaperOrchestra, one AgentReview assessor, complete PDF | 8/10, Accept, confidence 4/5 | The two-goal prior is a design choice. Incomplete physical searches yield wide bounds. Hosted policies can change, and the range of setups makes the narrative harder to follow. |
| Stanford ML Group PaperReview.ai, first 15 pages | Lean weak reject | The reviewer valued the certificates and logging recommendations and questioned the methodological novelty, the breadth of the narrative, the dependence on discrete actions and the small number of settings in several studies. |

The services provided editorial feedback before submission. The measurement notes explain how the alternative goals were assigned, which actions were searched, and how the conclusions change with the prior and budget. [Measurement notes](MEASUREMENT-NOTES.md) · [PaperOrchestra](https://github.com/google-research/paper-orchestra) · [PaperReview.ai](https://paperreview.ai/)
