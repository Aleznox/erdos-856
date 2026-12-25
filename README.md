# Erdős #856 — exact f₃(N) for N = 120, 150, 200, 250, 300

For Erdős problem #856, let f₃(N) be the maximum of Σ_{n∈A} 1/n over
A ⊆ {1, …, N} containing no three distinct elements with the same
pairwise least common multiple.

## Claim

Exact values, each with a **unique** optimiser (the explicit sets are in
`verify_erdos856.py`):

| N | f₃(N) | |A| |
|---|---|---|
| 120 | 3.685222189104… | 53 |
| 150 | 3.785183955919… | 80 |
| 200 | 3.905171371752… | 101 |
| 250 | 3.980495425298… | 126 |
| 300 | 4.064134366528… | 150 |

Decimals are truncations of the exact rational values, which the
verifier recomputes as `Fraction`s.

## Why this is new (checked 2026-12-25)

- The VERIFIED submission tyqylm on erdosproblemaday.com (reviewed
  24 Dec 2026) gives exact f₃(N) for N ≤ 88 and notes a Zenodo record
  (10.5281/zenodo.25561430, 23 Dec 2026) stating optimal sets computed
  up to N = 104.
- No exact value for any N > 104 was located on 2026-12-25 (problem page
  and web search). Novelty is claimed only as "not located in the
  sources above as of 2026-12-25".
- Scope, honestly: five exact values only. Nothing is claimed about
  other N, about k ≥ 4, or about the growth of f₃(N), which stays open.
  (For k ≥ 4 the initial optimiser is known to stay {n : ω(n) ≠ k−1}
  up to a large threshold, so no finite computation there is claimed.)

## Certificate

For each N the verifier checks the explicit set A directly against the
definition (all C(N,3) triples; 1,729 forbidden triples at N = 300),
computes f = Σ_{n∈A} 1/n exactly, and proves no other admissible set
reaches f: with S = 10¹⁵ and integer weights wᵢ = ⌊S/i⌋, CP-SAT
maximises Σ wᵢxᵢ over admissible sets x ≠ A, giving OPT₂. Every
admissible B ≠ A satisfies Σ_{i∈B} 1/i ≤ (OPT₂ + N)/S, and
(OPT₂ + N)/S < f is checked in exact rational arithmetic. The gaps
f − (OPT₂+N)/S range from 4.3×10⁻⁴ (N = 250) to 3.7×10⁻³ (N = 150),
far above the scaling error N/S = 3×10⁻¹³, so the certificate is not
borderline. Optimality of the CP-SAT solve itself is trusted, as with
any ILP certificate; as an independent check, HiGHS (via SciPy)
reproduced the same values at N = 120 and N = 300 in floating point.

Controls in the verifier: the admissibility checker rejects {6, 10, 15}
(pairwise lcm 30); the known N = 35 optimiser
({n ≤ 34 : ω(n) ≠ 2} ∖ {7}) ∪ {14, 21, 35} passes the same certificate,
while the non-optimal {n ≤ 35 : ω(n) ≠ 2} fails it.

## Verify

```
pip install ortools
python3 verify_erdos856.py   # ~1 minute, prints PASS
```

MIT License. Author: Aleznox, with AI assistance (Mega / Muse Spark),
declared separately in the submission.
