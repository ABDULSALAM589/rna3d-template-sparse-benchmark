# Updated10 exploratory benchmark — data audit

This is a compact data-only release for the frozen ten-target experiment, not a certified template-free or training-independent benchmark. Six CASP16 targets and four shorter replacement targets are retained; replacement context is recorded in the metadata. The original candidate screening produced no strict shortlist. R1209/R1296 are related variants, not independent targets. Synthetic/complex construct eligibility is not fully resolved.

## Interpretation
- Supplied MSA depth is capped at 128. Neff80 for supplied rows strips lowercase insertions, normalizes T to U, uses >=80% identity over shared canonical positions with >=50% query overlap, and sums reciprocal neighbor counts including self. Original Neff scopes are separately labeled.
- Native coverage columns without `latest_` preserve the frozen scoring cohort (eight high-coverage targets, R1212 sensitivity only, R1288 excluded). R1288 now has chemical-parent-supported exact mapping (GDP→G, A1IEA→A), both A/B chains match; supplementary evaluation has not been performed. R1212 remains 117/247 observed.
- Leakage: 36 original negative PDB proxies, four original incomplete R1288 proxies; supplementary chemical-parent self-control supports negative proxy interpretation, not a rerun or proof of training independence. All 40 training clearances remain unverified.
- Historical screen uses model-specific BGSU representatives plus prior candidates and target-observed C3′ normalized US-align. Threshold 0.45 is unchanged. 181,885 comparisons: 56,955 scored, 120,530 bounded below threshold, 4,400 unresolved. Nine targets have no detected hit in completed comparisons; 8XTP_A has two historical hits per model scope (three distinct entries overall: 5G2X/A, 7D1A/A, 8H2H/A). Neither incomplete coverage nor no detected hit is strict clearance. No target is strictly cleared. Sensitivity thresholds and exact raw results are preserved in the private evidence archives.
- No raw sequences, A3M, PDB, weights, evidence ZIPs or model outputs are included in this public-facing release. Sequence hashes and source links identify the private frozen inputs. Review source permissions and cite sources before redistributing any raw assets. Main dataset excludes best-template TM-score fields; Individual detected-hit details are retained in the original private evidence; the hit-detail CSV is not included in this supplied release.

## Files
`../../metadata/RNA3D_MSA_Exploratory_Updated10.csv` identifies the cohort. The other CSVs report MSA quality, frozen and updated native mapping, original and supplementary leakage status, 40 model-target structural screening summaries with hit counts. `provenance.json` records private evidence hashes, configuration and source references. Original evidence remains with the team. This package is a presentation/summary layer; it does not replace frozen inference metadata.

## Validate
Run `python scripts/preprocessing/validate_updated10_summary.py` from the repository root. This checks summary consistency and file integrity, not fresh biological screening. Credit actual contributors and distinguish data preparation, review, validation and repository integration.

## Release corrections and remaining scope
The R1288 frozen evaluation fields are restored to unresolved (blank count and coverage), while the later chemical-parent mapping records 58/58 observed residues. The four 8XTP_A result descriptions now correctly report historical matches, and original native audit flags are restored. All 40 screening counts and trace coverages were checked against the strict recovery evidence. The compact release retains the five CSVs; the separate hit-detail CSV is absent and original private evidence remains authoritative. Screening trace coverage and evaluation coverage have different scopes. Source permissions and synthetic/complex construct review remain open; strict global clearance and training independence are not established.

For a byte-integrity check only, run `python scripts/preprocessing/validate_updated10_summary.py --hashes-only`. A successful hash check is not a biological clearance.
