"""Repeat the Step 28 transfer check at tighter tolerances, checking all endpoints."""
import json
from pathlib import Path
import sys
import numpy as np
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.steps import step_28_native_scalar_boltzmann_closure as solver


def main():
    data = json.loads((ROOT / 'results/step_28_native_scalar_boltzmann_closure.json').read_text())
    rows = data['non_cdm_halo_cutoff_transfer_spectrum_cross_check']
    omega = data['sound_horizon_3d_frobenius_rms_closure']['canonical_k_16p03']['omega_phi_RMS_derived']
    integrate = solver.solve_ivp

    def checked(*args, **kwargs):
        kwargs.update(rtol=1e-8, atol=1e-10)
        result = integrate(*args, **kwargs)
        if not result.success or result.t[-1] != 0 or not np.isfinite(result.y[:, -1]).all():
            raise RuntimeError(result.message)
        return result

    with patch.object(solver, 'solve_ivp', checked):
        result = solver.standalone_python_boltzmann_transfer_verifier(
            [row['k_h_Mpc'] for row in rows], solver.H0_FID, solver.OMEGA_B_FID, omega, kstar_h=1.5)
    values = result['python_radau_Pk_halo_over_geodesic']
    if len(values) != len(rows) or not np.isfinite(values).all():
        raise ValueError('Incomplete transfer ratios')
    for row, value in zip(rows, values):
        row['tight_radau'] = float(value)
        row['tolerance_shift'] = float(value - row['python_radau_Pk_halo_over_geodesic'])
        row['shift_from_hiclass'] = float(value - row['hiclass_Pk_halo_over_geodesic'])
    print(json.dumps(rows, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
