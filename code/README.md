# Programs for "One Extra Seat Is Not Enough: Capacity Expansion in Matching Markets with Couples"

All programs are exact (integer or rational arithmetic, exhaustive enumeration
or a seeded random search), use no network, no data and no package outside the
standard libraries of Node.js (18 or later) and Python 3. Run them from this
folder. The saved output of each run is in `outputs/` (first line: the
command). Run times below were measured on one desktop core.

Doctors in `instances.json` are numbered in the order of the paper:
first example a, b, c, d, e, f = 0..5, hospitals X, Y = 0, 1; disjoint example
a, a', b, b', c, c', d, d' = 0..7, hospitals 0..3. An option lists the hospital
of the first spouse, then of the second.

## Examples (Theorems 1 and 2)

`node check_examples_bis.cjs` (0.5 s). Enumerates, for every capacity vector
in {2,3}^2 (first example) and {1,2}^4 (disjoint example), every assignment
of each couple to an option or to unmatched, and tests the BIS blocking rule of
Section 3 (single doctor; couple to two different hospitals; couple to the same
hospital with its vacancy, spouse-stays, colocated-pair and two-inferior
cases). Asserts the number of feasible assignments per capacity vector and that
none is BIS-stable, and checks the four stable assignments named in the paper
at (2,4), (3,1), (1,1,1,3) and (0,1,1,2). Last line:
`four positive controls passed`.

`python3 check_disjoint_example.py` (0.6 s). A separate program for the
disjoint example only, with the blocking test for options at two different
hospitals (the only kind in that example). Prints the feasible and BIS-stable
counts for each capacity vector in {1,2}^4, the first stable capacity vectors
in {1,2,3}^4, and the 32 capacity vectors in {0,1,2}^4 with total at least
four that admit a BIS-stable assignment. Last line begins
`With closures aggregate≥4, #stable capacities 32`.

`python3 check_examples_exhaustive.py instances.json` (1 s). Written
separately from the two programs above, with the profiles entered as printed
in the paper (and compared with `instances.json`). Checks Theorems 1 and 2
exhaustively (58 and 392 feasible assignments, none BIS-stable), the four
stable assignments named in the paper, the minimum expansion in the sup-norm
(two in both examples), that every signed unit capacity vector of the disjoint
example with a BIS-stable assignment closes a hospital (60 such vectors, 18 of
them with total capacity four), and the claim under "Other blocking
conventions": at (2,2), B at YY, C at XX, A unmatched is blocked under BIS
(by B at XX) and stable when a couple may not displace the worse member of a
colocated incumbent pair. It also reports the examples under three other
readings of the rule (the first example then has stable assignments at (2,2)
and (3,3) under the weaker colocated rule; both examples keep no stable
assignment when a doctor may not count the partner as an inferior incumbent,
or when the partner's vacated seat counts as a vacancy). Last line:
`ALL CHECKS PASSED`.

`python3 check_disjoint_baselines.py` (10 s). The extension in Theorem 2:
adds q_h - 1 top-ranked singles at each hospital h and finds no BIS-stable
assignment for q' between q and q + 1, literally for every baseline q in
{1,2}^4 and, using the minimal capacity vector max(q, load) for each
assignment, for every q in {1,2,3}^4. Last lines: `total BIS-stable found: 0`.

## Proposition 1

`python3 check_disjoint_three_couples.py` (68 s with 12 worker processes;
`--serial` runs one process without the reduction by renaming couples, much
slower). Exhaustive over markets
with one to three couples, no singles, two options per couple at two
different hospitals with disjoint hospital sets, all hospital rankings and all
positive baselines, up to the reduction stated in the program: hospitals used
by one couple never reject, a capacity at least the number of couples using a
hospital never rejects, the doctor of a couple at a hospital is determined by
the couple, and for each assignment the minimal capacity vector max(q, load)
is tested. Markets are taken up to renaming of hospitals and couples. It
first confirms that the four-couple example has no stable assignment in this
encoding. Line before the time: `total: 1168 structures, 4872651 instances,
0 without a BIS-stable assignment under unit expansion`. Together with the
four-couple example this also checks that four couples are necessary on this
domain when there are no singles.

## Support rounding (Table 1 and Theorem 3)

`node check_support_rounding.cjs` (about 2 minutes). The census of the proof of
Theorem 3 for 3 and 4 hospitals: all multisets of supports, full-rank
difference matrices, the first set of d independent rows, every integer
value strictly between the sums of minima and maxima on those rows, weights
by Cramer's rule, positivity, group sums below one, integrality on the other
rows, and a search over all integral choices for one within one seat in each
coordinate. Prints
`{"n":3,"trials":5187,"full":2505,"targets":554,"none":null}` and
`{"n":4,"trials":1289398,"full":455565,"targets":99933,"none":null}`.

`python3 check_support_rounding_exact.py 1 2 3` (3 s) and
`python3 check_support_rounding_exact.py 4 --jobs=12` (9 minutes with 12
worker processes; without `--jobs` it runs in one process, over an hour). The same census
written separately in Python with fractions: rank and independent rows by
Gaussian elimination with rows taken from the last one upward, weights by the
inverse matrix, and integer values on the closed box (sum of minima to sum of
maxima, ends included). Reproduces Table 1 and reports that no integer target
lies on an end of the box on the independent rows. It also covers 1 and 2
hospitals (2, 2, 1, 0 and 59, 41, 11, 0). Line for 4 hospitals:
`n=4 (closed box): support charts 1289398, full rank 455565, integer targets
99933, uncovered 0, targets on a box boundary 0`.

These programs check the finite rounding property of Lemma 1. They do not
check Lemma 1 itself (the passage from a dominating fractional assignment to
that property) or the existence of the fractional assignment, which rest on
the cited work.

## Direct test of Theorem 3

`python3 check_signed_unit_random.py 60000 1` (22 minutes). Random markets with
2, 3 or 4 hospitals, up to four couples (up to four options each, pairs at the
same hospital allowed) and up to four singles, complete random hospital
rankings, quotas 0 to 2, plus markets made by adding a couple and singles to
the two examples. For each market it searches all assignments and the capacity
vectors in the signed unit box for a BIS-stable assignment (for every fifth
small market also over every capacity vector literally, and it confirms that
raising a capacity never removes a block). Any market without one would be
saved to `signed_unit_counterexamples.json`. This is a random search, not a
proof. In the saved run, 72,000 markets were tested: 6,430 have no BIS-stable
assignment at their quotas q, 252 have none for any q' between q and q + 1,
and all have one in the signed unit box. Last line: `no market without a
BIS-stable assignment in the signed unit box`.
