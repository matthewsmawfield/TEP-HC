import json
from pathlib import Path
import math


def test_fixed_likelihoods():
    results = Path(__file__).resolve().parents[1] / 'results'
    for step in (21, 27, 28):
        raw = next(results.glob(f'step_{step}_*.json')).read_text()
        assert 'delta_AIC' not in raw
    data = json.loads(raw)
    scan = data['fixed_point_density_scan']
    assert [r['offset_sigma'] for r in scan] == [-1, -.5, 0, .5, 1]
    comparison = data['full_6_likelihood_cobaya_zero_cdm_comparison']
    for mode, native in [('linear','native_zero_cdm_halo_kstar1p5'),
                         ('halofit','native_zero_cdm_geodesic_cs2_0')]:
        key = 'per_likelihood_chi2_' + native
        group = next(g for g in comparison.values() if isinstance(g, dict) and key in g)
        assert len(group[key]) == 6
        total = sum(group[key].values())
        for row in scan:
            assert math.isfinite(row[mode]['reference_chi2'])
            assert math.isclose(total - row[mode]['reference_chi2'],
                                row[mode]['native_minus_reference'], abs_tol=1e-8)
        assert math.isclose(sum(group['per_likelihood_chi2_free_omega_cdm'].values()),
                            scan[2][mode]['reference_chi2'], abs_tol=1e-8)
