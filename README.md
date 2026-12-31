# Temporal Equivalence Principle: Native hi_class Conformal Implementation, Linear Perturbation Closure, and CMB Acoustic Peak Preservation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20572722.svg)](https://doi.org/10.5281/zenodo.20572722)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
![TEP-HC: Native hi_class Conformal Implementation, Linear Perturbation Closure, and CMB Acoustic Peak Preservation](site/public/image.webp)

**Author:** Matthew Lukin Smawfield  
**Version:** v0.11 (Cambridge)  
**First published:** 8 June 2026 · **Last updated:** 31 December 2026
**Status:** Preprint  
**DOI:** [10.5281/zenodo.20572722](https://doi.org/10.5281/zenodo.20572722)  
**Website:** [https://mlsmawfield.com/tep/hc/](https://mlsmawfield.com/tep/hc/)  
**Paper Series:** TEP Series · Group F (VI. Cosmological Transport, Horizon Boundary & Standard Sirens) · Paper 18 (`F18`)

## Abstract

<!-- Generated from site/components/1_abstract.html; update the manuscript source, then run tools/sync_current_corpus_readmes.py. -->

Standard cosmology explains the Cosmic Microwave Background (CMB) acoustic peaks, the pre-recombination sound horizon, and the thermal scaling relevant to Big Bang Nucleosynthesis (BBN) within an FLRW expansion history conventionally extrapolated toward a physical singularity. This paper demonstrates that the CMB acoustic-sector and conformal thermal/sound-horizon scalings are preserved with high fidelity under a static conformal temporal-transport geometry governed by the Temporal Equivalence Principle (TEP).

In the TEP framework, matter clocks, rulers, and photon phases evolve on the reciprocal causal matter metric $\tilde g_{\mu\nu}=-A_{\rm loc}²(u_{\rm grav}(\mathbf x))U_\mu U_\nu+A_{\rm loc}^{-2}(u_{\rm grav}(\mathbf x))A_{\rm sp}²(u_{\rm drift}(t,\mathbf x))\Pi_{\mu\nu}+B_{\rm eff}(\phi,X)\bigl[\nabla_\mu\phi\nabla_\nu\phi-(U\cdot\nabla\phi)² U_\mu U_\nu\bigr]$ ($U_\mu\equiv-\nabla_\mu\theta/\sqrt{-(\nabla\theta)²}$; Paper 0, §2.2), reducing on the homogeneous intergalactic background ($u_{\rm grav}=0$, $A_{\rm loc}=1$) to $\tilde{g}_{\mu\nu} = A_{\rm sp}²(u_{\rm drift}) g_{\mu\nu}$ (on static gravitational 3-space $\gamma_{ij}$).

Because homogeneous chronometric unit drift $A_{\rm sp}(z)=(1+z)^{-1}$ is mathematically isomorphic to the FLRW scale factor $a(t)$ for photon phase transport, Einstein–Boltzmann solvers such as hi_class and CLASS operate natively as conformal-frame calculators, while the parameter traditionally identified as Dark Energy ($\Omega_\Lambda$) is determined without fitting as the homogeneous temporal-shear fraction $\Omega_\phi = 1 - \Omega_{m,\rm eff} - \Omega_r = 0.697$.

For photon propagation, an evolving clock scale on static space and an expanding spatial metric give the same background sound-horizon integral. Agreement at recombination therefore tests the numerical implementation of this correspondence. The acoustic peaks pose a further question. What supplies the gravitational wells that drive the oscillations?

A conditional effective-fluid fixed-point calculation tests whether TEP can supply the pre-recombination acoustic well-driving density and CMB lensing response without a separate particulate cold-dark-matter component, using a single zero-free-parameter action. Because the proper-time field $\phi$ fills all space as a continuous ambient medium with cosmic-drift chronometric threshold $g_t=\Lambda_T²/(\sqrt{2}M_{\rm Pl})=cH_0/2$ ($\Lambda_T⁴=M_{\rm Pl}² H_{\rm drift}²/c²$) and conformally invariant sound-horizon acceleration ratio $q_s=g_b(r_s)/g_t=\Omega_b(H_0 r_s/c)$, the two-branch field equation $\nabla\cdot[P_{,X}(\xi_{\rm grav})\nabla u_{\rm grav}]=\beta_A\rho_b$ ($P_{,X}=k\sqrt{\xi_{\rm grav}}+2\xi_{\rm grav}$, $k=16.03$ fixed by $a_0$) evaluated at the sound horizon ($r_s=144.95\text{ Mpc}$, $q_s=1.594\times10^{-3}$, $y_s=7.436$) predicts a baryon-sourced clock-slope well-driving density $\omega_\phi=\omega_b(y_s/\sqrt{2})=0.11815$ ($\omega_{m,\rm eff}=0.1406$, matching the unconstrained full-Planck TTTEEE MCMC posterior $0.11813\pm0.00117$ to $0.02\sigma$).

Removing dark matter without this clock-slope response collapses the third acoustic peak and degrades Planck TTTEEE by $\Delta\chi²=+1.31\times10⁶$ to $+1.98\times10⁶$. In addition to the effective-fluid fixed-point check through the pressureless omega_cdm slot ($\omega_\phi=\omega_b(y_s/\sqrt{2})=0.11815$, $\Delta\chi²=-0.17$; Step 21, with the high-multipole check in Step 27) and the cosmic-web reciprocal-refraction transfer profile ($86.3\times$–$472.6\times$ boost over bare baryons, 9-bin CMBMarged lensing $\chi²=13.40$; Step 21), Step 28 closes the perturbation sector natively inside hi_class with particulate cold dark matter eliminated identically (omega_cdm = 0, has_cdm == _FALSE_, tep_clock_well_mode = yes). Derived from the covariant synchrony-foliation shift current $\tilde\nabla_\mu(\tilde\varrho_\phi\tilde U^\mu)=0$ ($\tilde U_\mu=-\nabla_\mu\theta/\sqrt{-\tilde g^{\alpha\beta}\nabla_\alpha\theta\nabla_\beta\theta}$) with exact 3D Frobenius/RMS sound-horizon stiffness $K_{\rm sp}^{\rm RMS}=\sqrt{(2K_\perp²+K_\parallel²)/3}=0.19024$ ($\omega_\phi^{\rm RMS}=\omega_b/K_{\rm sp}^{\rm RMS}=0.11812$, matching the unconstrained Planck TTTEEE posterior $0.11813\pm0.00117$ at $-0.013\sigma$; $0.11823$, $+0.08\sigma$ at exact dyadic $k=16$), single-clock adiabatic initial conditions ($\mathcal S_{\phi\gamma}\equiv 0$, $\theta_{\phi,\rm ini}=\tfrac12 k²\eta\Psi_{\rm ini}$), and zero-parameter acceleration-crossover halo dispersion $c_{s,\phi}²=2.244\times10^{-8}$ ($c_{s,\phi}=44.91\text{ km s}^{-1}$, $k_*=1.5\,h\,\text{Mpc}^{-1}$), the native $\omega_{\rm cdm}=0$ solver verifies synchronous-versus-Newtonian gauge invariance to $27\text{ ppm}$ in $C_\ell^{TT}$ ($78\text{ ppm}$ in $C_L^{\phi\phi}$), reproduces $100\theta_s=1.04196$, peaks $\ell=(220,537,813,1127)$ ($H_2/H_1=0.4525$, $H_3/H_2=0.9779$), $r_d=147.50\text{ Mpc}$, linear $\sigma_8=0.8247$, high-$\ell$ Planck 2018 plik_lite TTTEEE $\chi²=582.05$ (vs. $582.12$ free-$\omega_{\rm cdm}$), and the official 9-bin Planck 2018 CMBMarged lensing likelihood at $\chi²=8.65$ ($\chi²/N=0.96$, zero post-hoc lensing transfer parameters), while suppressing autonomous linear clustering by $>99.69\%$ above $k=5\,h\,\text{Mpc}^{-1}$ so virialized galaxies transition without mimetic caustics or NFW particle cusps to the static baryon-only RAR law ($v_{\rm circ}\simeq175.8\text{ km s}^{-1}$). Across the full 6-likelihood Cobaya dataset (low-$\ell$ TT/EE + high-$\ell$ TTTEEE + native lensing + SDSS DR12 BAO + Pantheon+), native $\omega_{\rm cdm}=0$ achieves $\Delta\chi²=-0.27$ on pure linear Boltzmann spectra ($\Delta\chi²=-0.16$ on geodesic $c_{s,\phi}²=0$ under standard halofit), whereas baryon-slaved ($\delta_\phi\equiv\delta_b$, $\chi²=1.34\times10⁵$) and heuristic high-$c_p²$ ($5.04\times10^{-3}$, $\chi²=1759.3$) ablations fail outright. These remain fixed-point likelihood comparisons pending full multi-chain zero-CDM nested-sampling Bayes-factor integration and a non-CDM two-branch nonlinear lensing transfer formula. Nested-sampling evaluation of the separate one-parameter high-$z$ homogeneous background-drift control ($z_T=5$, $n_T=2$, CDM retained; Section 4.5) provides the expected Occam confirmation of high-redshift conformal isomorphism ($\epsilon_T=0.0039\pm0.0029$, consistent with zero at $1.3\sigma$, corrected $\Delta\ln\mathcal Z=-4.9\pm0.5$), remaining distinct from Paper 26's late-time native history ($z_T=0.50$, $\epsilon_T=0.0194$) and the spatially varying environmental TEP field.

Two complementary checks in hi_class separate background evolution from perturbation stability. The first recovers the sound-horizon ratio $r_s^{\rm TEP}/r_s^{\Lambda\rm CDM}=0.999994$, a numerical check at $<6$ ppm precision as $A_{\rm clock}\to 0$ replaces the Big Bang singularity with an asymptotic temporal horizon. The second tests the stability of active scalar perturbations using a model-independent background spline ($H_{\rm diag}(z)=H_{\Lambda\rm CDM}(z)M(z;\epsilon_{\rm diag})$ with regular $\delta\phi$ Bellini–Sawicki closure $\alpha_M=-2\alpha_A$, $\alpha_B=2\alpha_A$, $\alpha_K=w_c\alpha_A²$, $\alpha_T=0$). In this calculation canonical kineticity ($w_c=-5$, $Z_E=1$) is linearly tachyonic despite $D>0$, unscreened $w_c=+7$ ($Z_E=13$) is excluded ($\sigma_8\simeq 1.6$), and the kinetically screened nonlinear branch ($Z_E\gtrsim 7\times 10²$) is stable ($\sigma_8=0.824$) while bounding any extra high-$z$ homogeneous spline departure to $\epsilon_{\rm diag}=0.0043\pm 0.0025$ ($\epsilon_{\rm diag}<0.0087$ at 95% CL at $z_T=5$, $\Delta\chi²=-0.11$). This bound is consistent with companion Paper 26's single physical late-time cosmic-web drift turnover ($\epsilon_T=0.0194$, $z_T=0.50$, $\Delta\chi²=-8.06$ on Pantheon+ + DESI DR2 BAO + Planck $\theta_*$) and Paper 11's late-time environmental Cepheid resolution of the $H_0$ tension ($\lambda_0\rho_T=0.233\pm 0.086\ {\rm g\,cm^{-3}}$ six-model median; $0.226\pm 0.084\ {\rm g\,cm^{-3}}$ standalone screened).

Keywords: cosmology theory, cosmic microwave background, static conformal geometry, scalar-tensor theories, conformal gravity, hi_class, Horndeski, temporal equivalence principle, proper time, Cobaya, Planck 2018

Current manuscript source: [1_abstract.html](site/components/1_abstract.html).

## Key Results

The current results and their comparison assumptions are reported in [5. Results and Constraints](site/components/6_results.html), [6. Conclusion](site/components/7_conclusion.html). The abstract above is synchronized from the current manuscript.

## The TEP Research Program

| Paper | Repository | Title | DOI |
|-------|-----------|-------|-----|
| **Paper 0** | [TEP](https://github.com/matthewsmawfield/TEP) | Temporal Equivalence Principle: Dynamic Time & Emergent Light Speed | [10.5281/zenodo.16921911](https://doi.org/10.5281/zenodo.16921911) |
| **Paper 11** | [TEP-H0](https://github.com/matthewsmawfield/TEP-H0) | The Cepheid Bias: Resolving the Hubble Tension | [10.5281/zenodo.18209702](https://doi.org/10.5281/zenodo.18209702) |
| **Paper 15** | [TEP-EFA](https://github.com/matthewsmawfield/TEP-EFA) | Clock-Sector Response in the Earth Flyby Anomaly | [10.5281/zenodo.19454862](https://doi.org/10.5281/zenodo.19454862) |
| **Paper 17** | [TEP-LLR](https://github.com/matthewsmawfield/TEP-LLR) | Lunar Laser Ranging and the Nordtvedt Effect | [10.5281/zenodo.19446028](https://doi.org/10.5281/zenodo.19446028) |
| **Paper 18** | **TEP-HC** (This repo) | Native hi_class Conformal Implementation, Linear Perturbation Closure, and CMB Acoustic Peak Preservation | [10.5281/zenodo.20572722](https://doi.org/10.5281/zenodo.20572722) |
| **Paper 19** | [TEP-LENS](https://github.com/matthewsmawfield/TEP-LENS) | Geometric Route-Closure Test in Multiply-Imaged Supernovae | — |
| **Paper 26** | [TEP-C0](https://github.com/matthewsmawfield/TEP-C0) | Covariant Alternative to Cosmic Expansion (Pantheon+ + full Planck) | [10.5281/zenodo.20370143](https://doi.org/10.5281/zenodo.20370143) |
| **Paper 27** | [TEP-TH](https://github.com/matthewsmawfield/TEP-TH) | Temporal Horizon Cosmology and the Absence of a Physical Big Bang Singularity | [10.5281/zenodo.20723059](https://doi.org/10.5281/zenodo.20723059) |
| **Paper 29** | [TEP-BBN](https://github.com/matthewsmawfield/TEP-BBN) | Dynamical Proper Time and the Illusion of Primordial Deuterium | [10.5281/zenodo.21841147](https://doi.org/10.5281/zenodo.21841147) |

## Repository Structure

```text
TEP-HC/
├── data/
│   └── cobaya/              # Cobaya MCMC configuration (regenerated by step 06)
├── external/
│   ├── hi_class/hi_class/   # Compiled hi_class with native tep_mode
│   └── patches/             # hiclass_tep_native.patch (applied on install)
├── logs/                    # Execution logs
├── manuscripts/             # Series mirror + generated outputs
├── results/                 # MCMC chains, figures, synthesis
├── scripts/
│   ├── steps/               # Numbered pipeline (00–09)
│   ├── run_all.py           # Full pipeline orchestrator
│   ├── generate_figures.py  # Manual figure generation (post-pipeline)
│   └── generate_site_pdf.py
├── site/
│   └── components/          # HTML source of truth
├── README.md
├── CITATION.cff
├── VERSION.json
├── version.txt
├── zenodo.txt
└── requirements.txt
```

## Installation

```bash
git clone https://github.com/matthewsmawfield/TEP-HC.git
cd TEP-HC
pip install -r requirements.txt
```

## Reproduction Pipeline

```bash
# Full pipeline (auto-installs Cobaya + Planck likelihoods on step 01)
python scripts/run_all.py

# Quick smoke test: skip hi_class/Planck install (step 1), MCMC (7), posteriors (8)
python scripts/run_all.py --skip-steps 1,7,8

# Stop after Jordan-frame scan (no Cobaya/MCMC)
python scripts/run_all.py --stop-step 5

# Generate publication figures (requires pipeline results in results/)
python scripts/generate_figures.py

# Build manuscript from HTML
cd site && npm ci && npm run build:markdown
# Output: F18-TEP-HC-v0.11-Cambridge.md

# Build static site (figures copied from results/figures/)
cd site && npm ci && npm run build
```

MCMC chains (`results/mcmc_chains/`) are gitignored because each run is ~5.5 h on a typical workstation. Reproduce with `python scripts/run_all.py` (or `--start-step 6 --stop-step 8` after a prior full install). Summary statistics are committed in `results/07_mcmc_summary_full.json`.

## Pipeline Steps

| Step | Module | Description |
|------|--------|-------------|
| 00 | `step_00_setup` | Environment check |
| 01 | `step_00b_install` | Install Cobaya + Planck 2018 likelihoods + hi_class (native TEP patch) |
| 02 | `step_02_background` | TEP-modified background evolution $H(z)$ |
| 03 | `step_03_alphas` | Bellini–Sawicki $\alpha_i$ mapping (archived reference) |
| 04 | `step_04_cmb_spectra` | hi_class CMB spectra vs $\Lambda$CDM at Planck best-fit |
| 05 | `step_04b_jordan_frame` | Jordan-frame acoustic-scale dual scan |
| 06 | `step_05_cobaya` | Generate Cobaya YAML configs (`data/cobaya/`) |
| 07 | `step_06_mcmc` | Execute Cobaya MCMC |
| 08 | `step_07_posteriors` | Posterior analysis and Gelman–Rubin diagnostics |
| 09 | `step_08_synthesis` | Results synthesis JSON and summary markdown |

Figures are generated separately via `python scripts/generate_figures.py` and copied into the static site by `cd site && npm run build`.

## Citation

```bibtex
@article{tep_hc_paper,
  title={Temporal Equivalence Principle: Native hi_class Conformal Implementation, Linear Perturbation Closure, and CMB Acoustic Peak Preservation},
  author={Smawfield, Matthew Lukin},
  year={2026},
  note={Preprint v0.11 (Cambridge)},
  url={https://mlsmawfield.com/tep/hc}
}
```

---

## Open Science Statement

These are working preprints shared in the spirit of open science—all manuscripts, analysis code, and configuration files are openly available under Creative Commons licenses to encourage replication. Feedback and collaboration are warmly invited.

---

**Contact:** matthew@mlsmawfield.com  
**ORCID:** [0009-0003-8219-3159](https://orcid.org/0009-0003-8219-3159)
