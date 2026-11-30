# Updated10 paired RNA inference and evaluation

Four models, ten targets, two conditions: query-only baseline and supplied capped MSA. Inference uses no native structures. Evaluation is CPU Colab with the frozen references; do not replace them with later mapping revisions in this historical experiment.

| Model | Inference runtime | Input bundle |
|---|---|---|
| RhoFold+ | Kaggle GPU | `RNA3D_RhoFoldPlus_Updated10_Kaggle_Inputs.zip` |
| NuFold | Kaggle GPU | `RNA3D_NuFold_Updated10_Kaggle_Inputs.zip` |
| trRosettaRNA2 | Colab GPU | Same NuFold bundle |
| Protenix | Kaggle GPU | Same NuFold bundle |

All evaluations require `RNA3D_Updated10_Evaluation_References.zip` and the matching original model final archive at the Drive path specified in the notebook. Request authorized access to private project artifacts from the team; do not publish raw archives or weights without permission. `reproducibility.json` records exact archive hashes, configurations and notebook hashes.

RhoFold+ defaults to reusing six historical paired runs and executing four new pairs; see the notebook for a fresh-run option and timing scope caveats. NuFold's setup now includes torchvision 0.20.1 with CUDA 12.1, matching the successful runtime. Protenix includes the exact corrected wrapper archived after the successful inference run, accounting for its extra internal query row. The other inference and evaluation notebooks are unchanged.

The frozen evaluation scores nine targets per model; R1288 was not scored in this run, and R1212 has low native coverage and is excluded from the primary eight-target summary. Later mapping reviews are separate. Strict template scarcity and training independence are not established. Runtime and confidence comparisons are descriptive, with model-specific measurement conventions.

Notebook format and Python syntax were checked locally; the edited notebooks were not rerun on GPU. No claim of a new successful run is made.
