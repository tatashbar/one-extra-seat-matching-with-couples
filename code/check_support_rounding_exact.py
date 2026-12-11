"""Census of the support-rounding property used for Theorem 3, written from
Lemma 1 and the proof of Theorem 3 of the paper, with exact rational
arithmetic (fractions.Fraction) and Gaussian elimination.

Groups: a single's support is a set of at least two distinct vectors from
{0, e_i}; a couple's support is a set of at least two distinct vectors from
{0, e_i + e_j : i <= j}.  A support chart is a multiset of groups whose
numbers of difference columns k_j = |support| - 1 add up to d, 1 <= d <= n.
For each chart:
  * full rank: rank of the n x d difference matrix D equals d (elimination);
  * pivot rows: d independent rows chosen greedily from the LAST row upward
    (check_support_rounding.cjs chooses the lexicographically first set);
  * integer targets: every integer vector on the pivot rows in the CLOSED box
    [sum of minima, sum of maxima] (option --strict uses the open box, as in
    the paper); weights lambda solved by the inverse from Fraction
    elimination; kept iff lambda > 0, each group sum < 1, and every other row
    of base + D lambda is an integer;
  * a target is covered iff some choice of one support vector per group has
    sum within one of the target in every coordinate.
Reports: charts, full rank, integer targets, uncovered, and the number of
targets found on the boundary of the closed box (the paper says none).
"""
import itertools, math, sys, time
from fractions import Fraction

def vectors(n):
    z = (0,) * n
    U = [tuple(1 if j == i else 0 for j in range(n)) for i in range(n)]
    P = [tuple((j == i) + (j == k) for j in range(n)) for i in range(n) for k in range(i, n)]
    return z, U, P

def catalog(n):
    z, U, P = vectors(n)
    groups = []
    for base in ([z] + U, [z] + P):
        for size in range(2, n + 2):
            for S in itertools.combinations(base, size):
                groups.append(S)
    return groups

def rank_and_pivots(cols, n):
    """cols: list of d integer column vectors of length n. Returns (rank, rows)
    where rows are d independent row indices chosen from the last row upward."""
    d = len(cols)
    chosen = []
    basis = []          # reduced row vectors (length d) of chosen rows, Fraction
    for h in range(n - 1, -1, -1):
        r = [Fraction(c[h]) for c in cols]
        for piv, b in basis:
            if r[piv] != 0:
                f = r[piv] / b[piv]
                r = [x - f * y for x, y in zip(r, b)]
        nz = [i for i, x in enumerate(r) if x != 0]
        if nz:
            basis.append((nz[0], r))
            chosen.append(h)
            if len(chosen) == d:
                break
    return len(chosen), sorted(chosen)

def inverse(M):
    d = len(M)
    A = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(d)] for i, row in enumerate(M)]
    for c in range(d):
        p = next(r for r in range(c, d) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]
        A[c] = [x / pv for x in A[c]]
        for r in range(d):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [row[d:] for row in A]

def charts(groups, n):
    sizes = [len(g) - 1 for g in groups]
    def rec(start, d, acc):
        if d:
            yield acc
        for i in range(start, len(groups)):
            if d + sizes[i] <= n:
                yield from rec(i, d + sizes[i], acc + [groups[i]])
    yield from rec(0, 0, [])

def chart_stats(arg):
    """Returns (full rank 0/1, integer targets, uncovered, boundary targets, uncovered list)."""
    ch, n, strict = arg
    cols, gsize = [], []
    for g in ch:
        for v in g[1:]:
            cols.append(tuple(a - b for a, b in zip(v, g[0])))
        gsize.append(len(g) - 1)
    d = len(cols)
    rk, rows = rank_and_pivots(cols, n)
    if rk < d:
        return 0, 0, 0, 0, []
    ntar = nunc = nbound = 0
    uncovered = []
    base = [sum(g[0][h] for g in ch) for h in range(n)]
    lo = [sum(min(v[h] for v in g) for g in ch) for h in range(n)]
    hi = [sum(max(v[h] for v in g) for g in ch) for h in range(n)]
    inv = inverse([[c[h] for c in cols] for h in rows])
    den = 1                      # common denominator for integer arithmetic below
    for row in inv:
        for x in row:
            den = den * x.denominator // math.gcd(den, x.denominator)
    invI = [[int(x * den) for x in row] for row in inv]
    others = [h for h in range(n) if h not in rows]
    allocs = None
    rng = [range(lo[h] + 1, hi[h]) if strict else range(lo[h], hi[h] + 1) for h in rows]
    for xs in itertools.product(*rng):
        rhs = [x - base[h] for x, h in zip(xs, rows)]
        num = [sum(a * b for a, b in zip(r, rhs)) for r in invI]   # lambda = num / den
        if any(t <= 0 for t in num):
            continue
        k = 0
        ok = True
        for s in gsize:
            if sum(num[k:k + s]) >= den:
                ok = False
                break
            k += s
        if not ok:
            continue
        target = [None] * n
        for x, h in zip(xs, rows):
            target[h] = Fraction(x)
        for h in others:
            val = Fraction(base[h] * den + sum(c[h] * t for c, t in zip(cols, num)), den)
            if val.denominator != 1:
                ok = False
                break
            target[h] = val
        if not ok:
            continue
        ntar += 1
        if any(target[h] == lo[h] or target[h] == hi[h] for h in rows):
            nbound += 1
        if allocs is None:
            allocs = [tuple(map(sum, zip(*pick))) for pick in itertools.product(*ch)]
        if not any(all(abs(a[h] - target[h]) <= 1 for h in range(n)) for a in allocs):
            nunc += 1
            uncovered.append((ch, target))
    return 1, ntar, nunc, nbound, uncovered

def run(n, strict=False, jobs=1):
    t0 = time.time()
    groups = catalog(n)
    nch = nfull = ntar = nunc = nbound = 0
    uncovered = []
    args = ((ch, n, strict) for ch in charts(groups, n))
    if jobs > 1:
        import multiprocessing as mpc
        pool = mpc.Pool(jobs)
        results = pool.imap_unordered(chart_stats, args, chunksize=500)
    else:
        pool = None
        results = map(chart_stats, args)
    for f, t, u, b, ul in results:
        nch += 1
        nfull += f
        ntar += t
        nunc += u
        nbound += b
        uncovered += ul
    if pool:
        pool.close()
        pool.join()
    dt = time.time() - t0
    print("n=%d (%s box): support charts %d, full rank %d, integer targets %d, uncovered %d, targets on a box boundary %d, time %.1f s"
          % (n, "open" if strict else "closed", nch, nfull, ntar, nunc, nbound, dt), flush=True)
    for u in uncovered[:5]:
        print("UNCOVERED", u)
    return nch, nfull, ntar, nunc

if __name__ == "__main__":
    strict = "--strict" in sys.argv
    jobs = 1
    for a in sys.argv[1:]:
        if a.startswith("--jobs="):
            jobs = int(a.split("=")[1])
    ns = [int(a) for a in sys.argv[1:] if not a.startswith("--")] or [1, 2, 3]
    for n in ns:
        run(n, strict, jobs)
