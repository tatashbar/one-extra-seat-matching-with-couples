"""Check of the extension in Theorem 2: for a positive baseline q on the four
hospitals, add q_h - 1 singles at each hospital h who apply only there and
outrank every original doctor there.  Claim: no BIS-stable assignment at any
capacity vector q' with q <= q' <= q + 1.

Baselines in {1,2}^4: every capacity vector and every assignment (literal).
Baselines in {1,2,3}^4: for each assignment, the capacity vector
max(q, load) (raising a capacity only adds blocks; this monotonicity is
checked literally on the first group).
"""
import itertools, time

def is_better(rank, h, x, z):
    return rank[h][x] < rank[h][z]

def blocks(apps, rank, cap, choice):
    # only distinct-hospital couple options and singles occur in this market
    nh = len(cap)
    at = [[] for _ in range(nh)]
    loc = {}
    for i, (ds, opts) in enumerate(apps):
        c = choice[i]
        if c < len(opts):
            for d, h in zip(ds, opts[c]):
                at[h].append(d)
                loc[d] = h
    vac = [cap[h] - len(at[h]) for h in range(nh)]
    def ok(x, h):
        return loc.get(x) == h or vac[h] > 0 or any(is_better(rank, h, x, z) for z in at[h])
    for i, (ds, opts) in enumerate(apps):
        for o in range(choice[i]):
            opt = opts[o]
            assert len(ds) == 1 or opt[0] != opt[1]
            if all(ok(x, h) for x, h in zip(ds, opt)):
                return True
    return False

COUPLES = [((0, 1), [(3, 2), (1, 0)]), ((2, 3), [(3, 1), (0, 2)]),
           ((4, 5), [(0, 3), (2, 1)]), ((6, 7), [(2, 0), (1, 3)])]
ORDERS = [[4, 2, 1, 7], [0, 5, 3, 6], [4, 3, 6, 1], [2, 0, 7, 5]]

def market(q):
    apps = list(COUPLES)
    rank = []
    doc = 8
    for h in range(4):
        tops = list(range(doc, doc + q[h] - 1))
        for d in tops:
            apps.append(((d,), [(h,)]))
        doc += q[h] - 1
        rank.append({d: t for t, d in enumerate(tops + ORDERS[h])})
    return apps, rank

def loads(apps, ch):
    L = [0] * 4
    for i, (ds, opts) in enumerate(apps):
        if ch[i] < len(opts):
            for h in opts[ch[i]]:
                L[h] += 1
    return L

def main():
    t0 = time.time()
    bad = 0
    mono_fail = 0
    for q in itertools.product((1, 2), repeat=4):
        apps, rank = market(q)
        nst = nf = 0
        for cap in itertools.product(*[(x, x + 1) for x in q]):
            for ch in itertools.product(*[range(len(o) + 1) for _, o in apps]):
                L = loads(apps, ch)
                if any(L[h] > cap[h] for h in range(4)):
                    continue
                nf += 1
                if not blocks(apps, rank, list(cap), ch):
                    nst += 1
                    if blocks(apps, rank, [max(q[h], L[h]) for h in range(4)], ch):
                        mono_fail += 1
        print("baseline %s (literal): %d feasible (capacity, assignment) pairs, %d BIS-stable" % (q, nf, nst))
        bad += nst
    print("monotonicity failures in the literal group:", mono_fail)
    cnt = 0
    for q in itertools.product((1, 2, 3), repeat=4):
        apps, rank = market(q)
        nst = 0
        for ch in itertools.product(*[range(len(o) + 1) for _, o in apps]):
            L = loads(apps, ch)
            cap = [max(q[h], L[h]) for h in range(4)]
            if any(cap[h] > q[h] + 1 for h in range(4)):
                continue
            if not blocks(apps, rank, cap, ch):
                nst += 1
        cnt += 1
        bad += nst
        if nst:
            print("baseline %s: %d stable assignments" % (q, nst))
    print("baselines in {1,2,3}^4 checked:", cnt)
    print("total BIS-stable found:", bad)
    print("time %.1f s" % (time.time() - t0))

if __name__ == "__main__":
    main()
