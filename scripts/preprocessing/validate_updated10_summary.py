"""Verify release hashes and audit summary consistency; not biological clearance."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / 'data/manifests/updated10'
META = ROOT / 'data/metadata/RNA3D_MSA_Exploratory_Updated10.csv'
MODELS = {'NuFold', 'Protenix', 'RhoFold+', 'trRosettaRNA2'}
TARGETS = {'R1209', 'R1205', 'R1296', 'R1288', 'R1242', 'R1212',
           '8YDC_A', '8HZL_B', '9DIB_B', '8XTP_A'}
FILES = [META, MANIFEST / 'README.md', MANIFEST / 'provenance.json',
         MANIFEST / 'msa_quality_summary.csv', MANIFEST / 'native_coverage_manifest.csv',
         MANIFEST / 'four_model_leakage_audit.csv', MANIFEST / 'template_scarcity_primary.csv',
         Path(__file__).resolve()]


def verify_hashes():
    hashes = json.loads((MANIFEST / 'release_sha256.json').read_text(encoding='utf-8'))
    expected = {f.relative_to(ROOT).as_posix() for f in FILES}
    if set(hashes) != expected:
        raise ValueError(f'Hash manifest path mismatch: missing={expected-set(hashes)}, extra={set(hashes)-expected}')
    for name, digest in hashes.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'SHA-256 mismatch: {name}')
    print(f'PASS: {len(hashes)}/{len(hashes)} release file hashes match.')


def read(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f'Invalid or duplicate CSV headers: {path.name}')
        rows = list(reader)
    if any(None in r or any(v is None for v in r.values()) for r in rows):
        raise ValueError(f'Inconsistent CSV row width: {path.name}')
    return rows


def validate_summaries():
    errors = []
    def check(ok, msg):
        if not ok:
            errors.append(msg)
    meta = read(META)
    msa = read(MANIFEST / 'msa_quality_summary.csv')
    native = read(MANIFEST / 'native_coverage_manifest.csv')
    leak = read(MANIFEST / 'four_model_leakage_audit.csv')
    screen = read(MANIFEST / 'template_scarcity_primary.csv')
    for name, rows in [('metadata', meta), ('MSA', msa), ('native', native)]:
        check(len(rows) == 10 and {r['inference_id'] for r in rows} == TARGETS,
              f'{name}: expected ten distinct frozen targets')
    lengths = {r['inference_id']: int(r['length']) for r in meta}
    check(all('best_template_tm' not in k and 'panel_max_tm' not in k for k in meta[0]),
          'Unexpected best-template score column in presentation metadata')
    for r in msa:
        t = r['inference_id']
        depth = int(r['supplied_depth'])
        check(int(r['length']) == lengths.get(t) and int(r['baseline_depth']) == 1 and
              1 <= depth <= min(128, int(r['full_depth'])) and
              1 <= float(r['neff80_supplied']) <= depth and
              r['query_match'] == r['aligned_width'] == r['input_hashes'] == 'PASS',
              f'{t}: MSA summary mismatch')
    expected = {(t, model) for t in TARGETS for model in MODELS}
    check(len(leak) == 40 and {(r['inference_id'], r['model']) for r in leak} == expected,
          'Leakage audit does not contain all 40 model-target pairs')
    check(all(r['training_clearance'] == 'UNVERIFIED' for r in leak),
          'Training independence must remain unverified in this evidence release')
    check(len(screen) == 40 and {(r['target'], r['model']) for r in screen} == expected,
          'Screening audit does not contain all 40 model-target pairs')
    for r in screen:
        tag = f"{r['model']}/{r['target']}"
        total, resolved, unresolved, hits = (int(r[k]) for k in
            ('expected_comparisons', 'resolved_comparisons', 'unresolved_comparisons', 'hit_count'))
        check(float(r['tm_threshold']) == .45 and min(total, resolved, unresolved, hits) >= 0 and
              total == resolved + unresolved and hits <= resolved, f'{tag}: screening counts/threshold mismatch')
        check(0 <= float(r['native_coverage_pct']) <= 100, f'{tag}: invalid screening coverage')
        check(hits == (2 if r['target'] == '8XTP_A' else 0), f'{tag}: detected-hit count differs from recorded evidence')
        check((hits > 0 and r['screening_result'].startswith('Historical matches detected')) or
              (hits == 0 and r['screening_result'].startswith('No matches detected')),
              f'{tag}: screening_result disagrees with hit_count={hits}')
        check('not established' in r['scope'].casefold(), f'{tag}: clearance scope is missing')
    totals = [sum(int(r[k]) for r in screen) for k in
              ('expected_comparisons','resolved_comparisons','unresolved_comparisons','hit_count')]
    check(totals == [181885,177485,4400,8], f'Screening totals differ from recorded evidence: {totals}')
    for r in native:
        t = r['inference_id']; length = int(r['query_length'])
        check(length == lengths.get(t), f'{t}: native query length mismatch')
        for cov, count in [('native_coverage', 'observed_residues'), ('latest_coverage', 'latest_observed_residues')]:
            if t == 'R1288' and cov == 'native_coverage':
                check(r[cov] == '' and r[count] == '' and
                      r['native_status'] == 'UNRESOLVED_NATIVE' and r['analysis_tier'] == 'UNRESOLVED',
                      'R1288: frozen reference was unresolved; frozen coverage/count must remain blank')
                continue
            try:
                value = float(r[cov]); observed = int(r[count])
                check(math.isfinite(value) and 0 <= value <= 1 and 0 <= observed <= length and
                      math.isclose(value, observed/length, abs_tol=1e-8), f'{t}: {cov} does not match {count}')
            except (ValueError, ZeroDivisionError):
                errors.append(f'{t}: invalid {cov} value {r[cov]!r}')
    n = {r['inference_id']: r for r in native}
    check(int(n['R1212']['latest_observed_residues']) == 117 and n['R1212']['analysis_tier'] == 'LOW_COVERAGE',
          'R1212 must retain partial native coverage')
    check(int(n['R1288']['latest_observed_residues']) == 58 and n['R1288']['latest_mapping'] == 'CHEMICAL_PARENT_EXACT',
          'R1288 latest chemical-parent mapping should contain 58 residues')
    check(n['R1288']['analysis_tier'] == 'UNRESOLVED' and n['R1288']['evaluation_status'] == 'FROZEN_EXCLUDED; SUPPLEMENTARY EVALUATION PENDING',
          'R1288: frozen evaluation excluded this target; latest mapping does not establish completed high-coverage evaluation')
    print('Checked 10 metadata/MSA/native rows and 40 leakage/screening rows.')
    print(f'Screening counts: {totals[0]} expected, {totals[1]} resolved, {totals[2]} unresolved, {totals[3]} hits.')
    print('Scope: summary validation only; strict clearance and training independence not established.')
    print('NOTE: individual hit-detail CSV absent from supplied release; exact hit identities not independently checked here.')
    if errors:
        for error in errors:
            print(f'FAIL: {error}')
        print(f'FAIL: {len(errors)} consistency issue(s); review CSV source evidence before publication.')
        return 1
    print('PASS: summary consistency.')
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hashes-only', action='store_true', help='Check byte integrity only; not publication approval')
    args = parser.parse_args()
    try:
        verify_hashes()
        if args.hashes_only:
            print('Integrity-only mode: scientific consistency not checked.')
            return 0
        return validate_summaries()
    except (OSError, ValueError, KeyError, IndexError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
