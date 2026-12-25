#!/usr/bin/env python3
"""Erdos #856, k=3: exact f_3(N) for N = 120, 150, 200, 250, 300.

f_3(N) = max sum_{n in A} 1/n over A subset of {1..N} containing no three
distinct elements with the same pairwise least common multiple.

Certificate (exact, no floating point in the logic):
  For each N an explicit set A is given below.  The script checks directly
  from the definition that A is admissible, and computes f = sum 1/n exactly
  as a Fraction.  It then proves A is the unique optimum as follows.
  With S = 10^15 and integer weights w_i = floor(S/i), CP-SAT maximises
  sum w_i x_i over admissible sets x != A (one no-good cut), giving OPT2.
  Every admissible B != A then satisfies
      sum_{i in B} 1/i <= sum_{i in B} (w_i+1)/S <= (OPT2 + N)/S,
  and the script checks (OPT2 + N)/S < f exactly.  Hence no admissible
  set other than A reaches f, so f_3(N) = f with unique optimiser A.
  (The gap f - (OPT2+N)/S is between 4e-4 and 4e-3, far above the
  scaling error N/S = 3e-13.)

Controls: the admissibility checker rejects {6,10,15} (pairwise lcm 30);
the known N=35 optimiser (B_34 minus {7}) + {14,21,35} passes the same
certificate, while the non-optimal B_35 fails it.

Requires: pip install ortools   (CP-SAT)
Runtime: about 2 minutes.
"""
import time
from itertools import combinations
from math import lcm
from fractions import Fraction
from ortools.sat.python import cp_model

S = 10**15

CAND = {120: [1, 2, 3, 4, 7, 8, 9, 10, 11, 13, 15, 16, 17, 19, 23, 25, 27, 29, 31, 32, 35, 37, 41, 42, 43, 47, 49, 53, 55, 59, 61, 64, 65, 66, 67, 71, 73, 78, 79, 81, 83, 85, 89, 95, 97, 101, 102, 103, 107, 109, 113, 114, 115], 150: [1, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26, 27, 28, 29, 31, 32, 34, 37, 38, 41, 43, 44, 46, 47, 49, 52, 53, 58, 59, 61, 62, 64, 67, 68, 71, 73, 74, 76, 79, 81, 82, 83, 86, 89, 92, 94, 97, 101, 103, 105, 106, 107, 109, 113, 116, 118, 120, 121, 122, 124, 125, 127, 128, 131, 134, 137, 139, 142, 146, 148, 149], 200: [1, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26, 27, 28, 29, 31, 32, 34, 37, 38, 41, 43, 44, 46, 47, 49, 52, 53, 58, 59, 61, 62, 64, 67, 68, 71, 73, 74, 76, 79, 81, 82, 83, 86, 89, 92, 94, 97, 101, 103, 105, 106, 107, 109, 113, 116, 118, 120, 121, 122, 124, 125, 127, 128, 131, 134, 137, 139, 142, 146, 148, 149, 151, 157, 158, 163, 164, 165, 166, 167, 169, 172, 173, 178, 179, 181, 188, 191, 193, 194, 195, 197, 199], 250: [1, 3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 34, 37, 38, 40, 41, 43, 44, 46, 47, 49, 52, 53, 56, 58, 59, 61, 62, 64, 67, 68, 71, 73, 74, 76, 79, 81, 82, 83, 86, 88, 89, 92, 94, 97, 101, 103, 104, 105, 106, 107, 109, 113, 116, 118, 121, 122, 124, 125, 127, 128, 131, 134, 136, 137, 139, 142, 146, 148, 149, 151, 152, 157, 158, 163, 164, 165, 166, 167, 169, 172, 173, 178, 179, 181, 184, 188, 191, 193, 194, 195, 197, 199, 202, 206, 211, 212, 214, 218, 223, 226, 227, 229, 232, 233, 236, 239, 240, 241, 243, 244, 248], 300: [1, 3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 34, 37, 38, 40, 41, 43, 44, 46, 47, 49, 52, 53, 56, 58, 59, 61, 62, 64, 67, 68, 71, 73, 74, 76, 79, 81, 82, 83, 86, 88, 89, 92, 94, 97, 101, 103, 104, 106, 107, 109, 113, 116, 118, 121, 122, 124, 125, 127, 128, 131, 134, 136, 137, 139, 142, 146, 148, 149, 151, 152, 157, 158, 163, 164, 165, 166, 167, 169, 172, 173, 178, 179, 181, 184, 188, 191, 193, 194, 195, 197, 199, 202, 206, 210, 211, 212, 214, 218, 223, 226, 227, 229, 231, 232, 233, 236, 239, 240, 241, 243, 244, 248, 251, 254, 255, 256, 257, 262, 263, 268, 269, 271, 273, 274, 277, 278, 281, 283, 284, 285, 289, 292, 293, 296, 298]}

EXPECTED_DECIMAL = {120: '3.685222189104', 150: '3.785183955919', 200: '3.905171371752', 250: '3.980495425298', 300: '4.064134366528'}

def forbidden_triples(N):
    return [t for t in combinations(range(1, N + 1), 3)
            if lcm(t[0], t[1]) == lcm(t[0], t[2]) == lcm(t[1], t[2])]

def admissible(A, F):
    Aset = set(A)
    return all(not (a in Aset and b in Aset and c in Aset) for a, b, c in F)

def exclusion_optimum(N, A, F):
    """Max of sum floor(S/i) x_i over admissible x != A (CP-SAT, exact)."""
    Aset = set(A)
    m = cp_model.CpModel()
    x = {i: m.NewBoolVar(f"x{i}") for i in range(1, N + 1)}
    for a, b, c in F:
        m.Add(x[a] + x[b] + x[c] <= 2)
    m.Add(sum(x[i] for i in Aset)
          - sum(x[i] for i in range(1, N + 1) if i not in Aset)
          <= len(Aset) - 1)
    m.Maximize(sum((S // i) * x[i] for i in x))
    s = cp_model.CpSolver()
    s.parameters.num_search_workers = 8
    s.parameters.max_time_in_seconds = 900
    status = s.Solve(m)
    assert status == cp_model.OPTIMAL, status
    return int(s.ObjectiveValue())

def certify(N, A):
    """Return (f, bound) with f = sum_{A} 1/n exact and bound an exact
    upper bound for every other admissible set."""
    F = forbidden_triples(N)
    assert admissible(A, F), f"candidate for N={N} is not admissible"
    f = sum(Fraction(1, i) for i in A)
    opt2 = exclusion_optimum(N, A, F)
    bound = Fraction(opt2 + N, S)
    return f, bound, len(F)

def omega(n):
    c, d = 0, 2
    while d * d <= n:
        if n % d == 0:
            c += 1
            while n % d == 0:
                n //= d
        d += 1
    return c + (n > 1)

def main():
    t0 = time.time()
    # Control 1: checker rejects a forbidden triple (lcm(6,10)=lcm(6,15)=lcm(10,15)=30)
    assert not admissible([6, 10, 15], forbidden_triples(15))
    # Control 2: known optimiser at N=35 passes; non-optimal B_35 fails.
    B34 = {n for n in range(1, 35) if omega(n) != 2}
    A35 = sorted((B34 - {7}) | {14, 21, 35})
    f, bound, _ = certify(35, A35)
    assert bound < f, "N=35 control should certify"
    B35 = sorted(n for n in range(1, 36) if omega(n) != 2)
    fB, boundB, _ = certify(35, B35)
    assert boundB >= fB, "B_35 is not optimal, certificate must fail"
    print(f"controls OK (N=35 f={float(f):.12f}, B_35 correctly rejected)")
    for N in sorted(CAND):
        A = CAND[N]
        f, bound, nf = certify(N, A)
        assert f"{float(f):.12f}" == EXPECTED_DECIMAL[N]
        assert bound < f, f"N={N}: exclusion bound does not certify"
        print(f"N={N}: |A|={len(A)} forbidden triples={nf} "
              f"f_3({N})={float(f):.12f} gap={float(f-bound):.3e} "
              f"unique optimiser certified")
    print(f"PASS in {time.time()-t0:.1f}s")

if __name__ == "__main__":
    main()
