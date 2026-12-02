# RNA 3D structure prediction — Updated10 statistical analysis

**Date:** 2026-11-27 | **Status:** Exploratory; not a confirmatory benchmark.

## Data and integrity

Four models (RhoFold+, NuFold, trRosettaRNA2, Protenix), ten targets, two paired conditions (query-only and supplied MSA), 80 predictions. The four evaluation archives contain 564 recorded file checksums; all match. Each evaluation archive's referenced inference archive SHA-256 and the shared native reference ZIP SHA-256 match local source files. The two conditions' supplied A3M inputs are byte-identical across all four model archives for each target. Common US-align release/commit/binary and metric definitions were verified. See `source_provenance.csv` and `all_predictions_80.csv`.

72 predictions have native structural scores. The primary descriptive cohort is eight targets with >=90% observed native C3' coverage (64 predictions; 32 model-target pairs). R1288 is unscored (unresolved mapping); R1212 (47.37% coverage) is retained only for sensitivity/partial-native results. Confidence and performance summaries use all ten targets. R1209 and R1296 are related HIV RRE variants; the primary tests combine them by arithmetic mean within one cluster, giving seven provisional target clusters. Other family-level independence is not established.

## Statistical methods

- Primary endpoint: native-observed-normalized TM-score. Secondary structural endpoints: fixed-correspondence C3' Kabsch RMSD, heavy-atom lDDT, INF-All, INF-WC (WC+GU), INF-NWC and INF-Stack. Positive differences denote improvement (baseline minus MSA for RMSD; MSA minus baseline otherwise).
- Target-weighted means/SDs and counts are descriptive. Inferential estimates are equally weighted cluster means, paired standardized effect size dz = mean cluster difference / sample SD, and unadjusted 95% percentile bootstrap intervals (50,000 cluster resamples, seed 101). Exact two-sided sign-flip tests enumerate all 2^7 sign assignments; they assume independent, sign-exchangeable cluster differences under the null. Because these assumptions are unverified for a selected observational dataset, p-values are exploratory. Bootstrap CIs are not adjusted for multiple comparisons and are not inversions of the permutation tests.
- Holm-adjusted p-values separately cover the four model-specific TM tests; the 24 model-specific secondary metric tests; seven across-model mean structural tests; six pairwise model comparisons of MSA TM-score; and all 84 exploratory correlation tests. These testing families and primary endpoint were chosen retrospectively, not preregistered. No corrected p-value below 0.05 was observed in these families.
- Across-model analysis averages effects across the four fixed models within each target before averaging variants within each cluster; models are not independent replicates. Cross-model comparisons are paired by the same target clusters. Sensitivity analyses include R1212 or omit one related variant; those p-values are unadjusted and exploratory.
- Spearman correlations use cluster means and exact two-sided rank permutations (7! assignments). Supplied alignment Neff80 was recomputed uniformly from the actual capped input A3Ms: lowercase insertion characters removed, T->U, A/C/G/U overlap >=ceil(0.5 L), identity >=80% among overlapping valid positions; each sequence contributes inverse neighbor count (minimum 1). This measures diversity of supplied rows, not internal model-specific feature processing. It is not interchangeable with the original metadata's mixed full/capped Neff values; prior audited values are not overwritten.

## Principal results

| Model | Baseline TM | MSA TM | Target mean gain | Relative gain | Improved of 8 | Cluster mean gain | 95% bootstrap CI | dz | Exact p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| RhoFold+ | .186867 | .246901 | .060034 | 32.13% | 8 | .064480 | [.036304,.091544] | 1.583 | .015625 | .062500 |
| NuFold | .241690 | .254848 | .013158 | 5.44% | 5 | .014136 | [-.000986,.030759] | .612 | .156250 | .250000 |
| trRosettaRNA2 | .233098 | .263513 | .030415 | 13.05% | 6 | .036609 | [.005739,.077983] | .670 | .046875 | .140625 |
| Protenix | .243923 | .266846 | .022924 | 9.40% | 5 | .030679 | [.001623,.057500] | .749 | .125000 | .250000 |

All four models show higher mean TM-score, lower mean RMSD and higher mean heavy-atom lDDT. TM-score increases in 24/32 primary model-target pairs (75%), but these pairs are dependent. Across-model target mean TM gain = .031633; cluster mean = .036476 (95% descriptive bootstrap interval [.014270,.060900], raw exact p=.03125, Holm p=.21875 across seven structural endpoints). No individual model TM result survives the four-test Holm adjustment. None of the 24 individual-model secondary endpoint tests survive their correction. Protenix has the highest observed MSA mean TM-score (.266846) and lDDT (.5552 approx.); no pairwise model MSA TM-score comparison survives Holm adjustment. Do not claim significant model superiority.

8YDC_A has the largest average gain across models (+.092057); R1242 (+.059190) and 8XTP_A (+.058235) improve in every model. R1209 has a negative average gain (-.006480). R1242's supplied alignment has 33 rows but Neff80=1; R1209/R1296 each have 128 supplied rows but Neff80=1. This illustrates why depth alone is not diversity. Across-model gain correlations: supplied depth rho=-.519 (raw p=.245), supplied Neff80 rho=.198 (p=.667), length rho=.143 (p=.783). None establish a reliable association. Longer targets tend toward lower MSA TM-score in this cohort (rho=-.643, raw p=.139; adjusted p=1). These correlations are confounded by family, sequence length, alignment quality, and model effects; they do not establish causation.

Mean pLDDT change (all ten targets): RhoFold+ +17.46, NuFold +2.85, trRosettaRNA2 -0.27, Protenix +5.83. trRosettaRNA2's average structural improvement despite a small decline in average confidence demonstrates that confidence and structural metrics are distinct. Correlations of cluster-mean pLDDT gain and TM gain are RhoFold+ .821 (raw p=.034), NuFold .536 (.236), trRosettaRNA2 .857 (.024), Protenix .321 (.498); none survive correction. Confidence calibration and atom/residue averaging differ across models.

Sensitivity: positive mean TM gain persists for every model whether R1209 or R1296 is omitted, or R1212 is included. RhoFold+ remains the largest observed gain. These are sensitivity analyses, not independent replication. The low-coverage R1212 scores do not establish full-chain accuracy.

## Computational performance (descriptive, all 10 pairs)

| Model | Mean inference seconds: baseline → MSA | Sampled device VRAM MiB: baseline → MSA |
|---|---|---|
| RhoFold+ | 13.26 → 14.57 (+9.86%) | 3009 → 3116 |
| NuFold | 24.82 → 25.16 (+1.35%) | 866 → 872 |
| trRosettaRNA2 | 5.95 → 7.18 (+20.69%) | 568 → 698 |
| Protenix | 27.67 → 27.87 (+0.75%) | 3403 → 3403 |

Timing and VRAM scopes differ across models (e.g. weight loading/transfer, SS stages; six RhoFold+ legacy sampled VRAM runs include relaxation and one relaxation timed out). Full-process RhoFold+ runtime means are particularly distorted by relaxation and should not be used for cross-model speed comparison. These are logged point estimates, not standardized hardware profiling or repeated-run estimates. PyTorch memory unavailable for RhoFold+; do not impute missing values.

## Research limitations and interpretation

Small selected target set, known related variants, additional possible family dependence, template scarcity and checkpoint training independence not established, single seed/sampling per condition, trRosettaRNA2 upstream SS training mode retained, different architecture-specific MSA use (including SS input policy, Protenix internal duplicate query and parser deduplication), synthetic constructs and isolated chains from complexes, low absolute native-observed TM-scores, native mapping exclusions, and possible selection bias limit generalizability. No claim of accurate global folding, causal architecture superiority, or statistically confirmed MSA benefit is warranted. Results suggest target- and model-dependent benefit worth testing on a larger independently screened benchmark with repeated seeds, predeclared endpoints, and controlled MSA depth/quality ablations.

## Reproduction and artifacts

Run `python analysis.py --source /path/to/source_archives --out /path/to/output` with Python, NumPy, pandas, SciPy and Matplotlib. The source directory must contain the four original evaluation ZIPs, four original final inference ZIPs, `RNA3D_Updated10_Evaluation_References.zip`, and `RNA3D_MSA_Exploratory_Updated10.csv`. Exact archive names/hashes are in `source_provenance.csv`. The original source ZIPs are not duplicated in this analysis bundle. The script revalidates them and recreates the CSVs and plots. Structural scores are reused from verified evidence; US-align/Barnaba are not rerun here.

- `all_predictions_80.csv` — consolidated individual results; missing structural metrics remain missing.
- `paired_targets_40.csv` — paired target-level deltas, including inference-only rows.
- `paired_structural_statistics.csv` — descriptive means, effect sizes, intervals, corrected tests.
- `across_model_cluster_statistics.csv`, `msa_tm_pairwise_models.csv` — combined and between-model comparisons.
- `sensitivity_analysis.csv`, `exploratory_correlations.csv` — secondary analyses.
- `target_msa_metadata.csv`, `performance_descriptive.csv`, `source_provenance.csv` — MSA, performance and integrity records.
- Four PNG charts, executable `analysis.py`, `analysis_log.txt`, `requirements.txt`, and output SHA-256 manifest.

## Repository layout and subsequent audit context

The original numerical analysis is frozen as of 2026-11-27. Tables are in `../../results/updated10/`, and figures are in `../../figures/updated10/`. From repository root, install `python -m pip install -r analysis/updated10/requirements.txt` and run `python analysis/updated10/analysis.py --source /path/to/frozen_archives --out /path/to/reproduced_results`. Use the original frozen dataset CSV, not a later compact metadata presentation copy. The script produces a flat output directory; compare its CSVs against the published results and its figures against the published figures. No GPU or new inference is required.

Subsequent native review (2026-11-29) supports chemical-parent mapping of R1288 (58/58 residues); it was not rescored in this frozen analysis. R1212 remains low coverage. The subsequent historical representative-set audit retains 4,400 unresolved comparisons and detected structural hits for 8XTP_A at the original 0.45 threshold. Strict template scarcity and checkpoint training independence remain unestablished. These updates do not silently change the frozen cohort, scores, p-values, or reported conclusions. See the corresponding dataset audit in `data/manifests/updated10/` once integrated. A new structural evaluation would require a separately versioned analysis.

Repository integration is distinct from generating the research results; preserve actual author and contributor credit. Raw prediction archives, native structures and alignments are not included.
