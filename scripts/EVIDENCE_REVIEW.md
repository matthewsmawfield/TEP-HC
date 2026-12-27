# Evidence comparison and numerical diagnostics

The existing remote jobs are not changed by these local edits. Do not replace a
running deployment or resume its checkpoint with changed model settings merely
to obtain these diagnostics.

When both remote result files have been copied back, run from TEP-HC:

```sh
python scripts/compare_evidence.py results/evidence_lcdm.json results/evidence_tep_ttteee.json --output results/evidence_comparison.json
```

The command is read-only except for the requested report. Missing files produce
`pending`; missing metadata, failures or incompatible settings produce
`review_required` and exit code 2. It computes ΔlnZ = lnZ_TEP - lnZ_LCDM, the
quadrature combination of independent-run reported errors, log10(Bayes factor),
and posterior ESS = 1/sum(normalized weights squared). It checks recorded shared
priors, likelihoods, theory options and fixed/derived parameter definitions.
No blanket ESS threshold or automatic scientific-significance label is applied.
`automatic_checks_passed` is not a certification of model correctness or adequate
sampling. A runtime code/data/build identity comparison remains a manual check.

The current configs compare a background TEP modification with a matched LCDM
baseline. Both contain a nonzero CDM density parameter. A positive ΔlnZ supports
that configured comparison, not every TEP sector or a fully CDM-free replacement.

For subsequent local invocations, evidence_dynesty.py records a YAML hash and
configuration snapshot, a runner hash, weight-based ESS, and per-worker JSONL
evaluation records under results/evidence_evaluations/<invocation-id>/.
--evaluation-log-dir can change the root. Records distinguish finite evaluations,
model-returned minus infinity, NaN/+infinity, exceptions, timeouts and child
failures; unsuccessful records retain the sampled parameters for diagnosis.
Model-returned minus infinity is not automatically a physical exclusion: the
underlying solver may itself convert numerical failures to rejection.
The likelihood score and prior definitions are unchanged. Numerical failures
still receive -infinity, but are now visible and require investigation before a
scientific evidence claim. Audit write failures are not silently ignored.

On resumed runs the audit is labelled current_invocation_only. The missing past
history is not certified. Existing remote output weights allow ESS recomputation,
but final JSONs cannot reveal the causes or locations of past timeouts/errors.
Use original logs and targeted evaluations to investigate; a rerun is needed
only if that review demonstrates an unresolved material numerical bias.

The old runner's n_eff field was an efficiency-derived count, not posterior ESS.
The new n_eff and ess both use importance weights; sampling_efficiency_percent
preserves the separate computational-efficiency diagnostic.

Tests (no production inference or remote access):

```sh
python -m unittest discover -s tests -p test_evidence_review.py -v
```

## epsilon_T prior-domain asymmetry (identified 26 December 2026, audit of the December invocations)

The patched solver rejects negative `epsilon_T` by design:
`tep_background_init` raises `TEP error: epsilon_T must be non-negative`
for every `epsilon_T < 0` before any cosmological computation. This was
reproduced directly: three recorded failed evaluation points
(`epsilon_T` = -0.0176, -0.0112, -0.0126) return `model_returned_minus_inf`
on re-evaluation, while the identical parameter vectors with the sign flipped
or zero evaluate finitely.

The evidence configuration `data/cobaya/tep_native_mcmc_ttteee.yaml` samples
`epsilon_T` uniformly on [-1, 1]. Because the negative half of the prior
volume therefore has identically zero likelihood, it contributes nothing to
the evidence integral. The consequences are exact, not approximate:

- The evidence computed over [-1, 1] is exactly one half of the evidence
  over the physical domain [0, 1], so the reported lnZ for the TEP run is
  exactly ln 2 = 0.693147 below the physical-domain value. The converged
  evidence pair gives LCDM lnZ = -1232.799 +/- 0.383 and TEP lnZ =
  -1238.409 +/- 0.310, so the as-sampled difference is Delta lnZ =
  -5.610 +/- 0.493 (log10 BF = -2.436). Applying the exact deterministic
  volume ratio gives Delta lnZ_corrected = (lnZ_TEP + ln 2) - lnZ_LCDM =
  -4.916 +/- 0.493 (log10 BF = -2.135), with no additional uncertainty.
  This correction must be stated alongside any quoted Bayes factor and is
  recorded explicitly in `results/evidence_comparison.json`.
- The high rate of `model_returned_minus_inf` evaluations in the TEP run
  (46,747 of 500,834 logged evaluations across all four TEP invocations,
  versus 4 of 78,928 in the LCDM invocation) is dominated by this domain
  veto: 38,238 of 46,747 (81.8%) across all TEP invocations are exact
  negative-epsilon vetoes, and 33,526 of 46,747 (71.7%) sit at
  |epsilon_T| < 0.02 (of which 33,336 are negative-epsilon vetoes) purely
  because late-stage sampling concentrates near the posterior. In the final
  converged TEP invocation (`0cacd83587b04e129697603d1aec4b4d`; 13,137
  total evaluations, 12,210 finite, 927 `model_returned_minus_inf`),
  924 of 927 (99.7%) are negative-epsilon vetoes, leaving only 3
  positive-amplitude failures in 13,137 evaluations.
- Failures at epsilon_T > 0.1 (7,545 of 46,747, or 16.1% of all TEP
  non-finite evaluations) are genuine numerical breakdown of the solver in
  a region that is astronomically excluded in any case: at
  epsilon_T = +0.0126 the likelihood is already logL = -29849 versus -1213
  at the fiducial point, so the posterior mass above epsilon_T ~ 0.02 is
  nil and the breakdown region cannot materially bias the evidence in
  either direction.
- The negative-epsilon veto does not bias the posterior or the evidence
  shape within the physical domain: rejection exactly encodes the model's
  own restriction. Nested-sampling compression proceeds on the correct
  prior measure.

Recommended follow-up for future runs (do not alter the yaml while a run
using it is in flight — the provenance hash is taken from the file bytes at
startup): sample epsilon_T on a non-negative range so that no volume is
wasted and the ln2 correction becomes unnecessary, and record the physical
justification (the drift sign fixed by the observed redshift direction) in
the configuration comments. A restarted-from-scratch run is not required
for the current comparison because the correction is exact.
