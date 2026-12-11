"""Direct test of Theorem 3 (at most four hospitals: some BIS-stable
assignment exists at capacities q' with max(0, q-1) <= q' <= q+1), by brute
force over all capacity vectors in that box and all assignments, with the BIS
rule of Section 3 of the paper.  Independent of the proof.

Markets: 2, 3 or 4 hospitals; couples with strict lists of ordered pairs of
hospitals (same-hospital pairs included); singles with strict lists; every
hospital ranks every doctor (random strict order); quotas 0, 1 or 2.
Also markets made by adding random applicants to the two examples of the
paper.  Usage: python3 -I check_signed_unit_random.py [instances] [seed]
"""
import itertools, random, sys, time, json

# ---------------- BIS test (same rule as in check_examples.py)
def is_better(rank, h, x, z):
    return rank[h][x] < rank[h][z]

def blocks(apps, rank, cap, choice):
    nh = len(cap)
    at = [[] for _ in range(nh)]
    loc = {}
    owner = {}
    for i, (ds, opts) in enumerate(apps):
        for d in ds:
            owner[d] = i
        c = choice[i]
        if c < len(opts):
            for d, h in zip(ds, opts[c]):
                at[h].append(d)
                loc[d] = h
    vac = [cap[h] - len(at[h]) for h in range(nh)]
    for i, (ds, opts) in enumerate(apps):
        for o in range(choice[i]):
            opt = opts[o]
            if len(ds) == 1:
                d, h = ds[0], opt[0]
                if vac[h] > 0 or any(is_better(rank, h, d, z) for z in at[h]):
                    return True
                continue
            a, b = ds
            h, g = opt
            if h != g:
                def ok(x, hh):
                    return loc.get(x) == hh or vac[hh] > 0 or any(is_better(rank, hh, x, z) for z in at[hh])
                if ok(a, h) and ok(b, g):
                    return True
                continue
            inferior = [z for z in at[h] if is_better(rank, h, a, z) and is_better(rank, h, b, z)]
            stays = loc.get(a) == h or loc.get(b) == h
            v = vac[h]
            if v >= 2:
                return True
            if v == 1:
                if stays or inferior:
                    return True
                continue
            if inferior:
                paired = any(len(apps[owner[z]][0]) == 2 and all(loc.get(y) == h for y in apps[owner[z]][0])
                             for z in inferior)
                if stays or paired or len(inferior) >= 2:
                    return True
    return False

def loads(apps, choice, nh):
    L = [0] * nh
    for i, (ds, opts) in enumerate(apps):
        c = choice[i]
        if c < len(opts):
            for h in opts[c]:
                L[h] += 1
    return L

def all_choices(apps):
    return itertools.product(*[range(len(o) + 1) for _, o in apps])

def fast_exists(apps, rank, q, lo_step=1, hi_step=1):
    """Uses: for a fixed assignment, raising a capacity only adds blocks, so it
    suffices to test q'_h = max(lo_h, load_h) when that is <= hi_h."""
    nh = len(q)
    lo = [max(0, x - lo_step) for x in q]
    hi = [x + hi_step for x in q]
    for ch in all_choices(apps):
        L = loads(apps, ch, nh)
        cap = [max(lo[h], L[h]) for h in range(nh)]
        if any(cap[h] > hi[h] for h in range(nh)):
            continue
        if not blocks(apps, rank, cap, ch):
            return ch, cap
    return None

def literal_exists(apps, rank, q):
    """Every capacity vector in the box, every feasible assignment.
    Also checks the monotonicity used by fast_exists."""
    nh = len(q)
    lo = [max(0, x - 1) for x in q]
    found = None
    mono_ok = True
    for cap in itertools.product(*[range(lo[h], q[h] + 2) for h in range(nh)]):
        for ch in all_choices(apps):
            L = loads(apps, ch, nh)
            if any(L[h] > cap[h] for h in range(nh)):
                continue
            if not blocks(apps, rank, list(cap), ch):
                if found is None:
                    found = (ch, cap)
                mcap = [max(lo[h], L[h]) for h in range(nh)]
                if blocks(apps, rank, mcap, ch):
                    mono_ok = False
    return found, mono_ok

def random_market(rng, nh, ncpl, nsgl, maxopt):
    apps = []
    doc = 0
    pairs = [(h, g) for h in range(nh) for g in range(nh)]
    for _ in range(ncpl):
        k = rng.randint(1, min(maxopt, len(pairs)))
        apps.append(((doc, doc + 1), rng.sample(pairs, k)))
        doc += 2
    for _ in range(nsgl):
        k = rng.randint(1, nh)
        apps.append(((doc,), [(h,) for h in rng.sample(range(nh), k)]))
        doc += 1
    rank = []
    for h in range(nh):
        p = list(range(doc))
        rng.shuffle(p)
        rank.append({d: t for t, d in enumerate(p)})
    return apps, rank, doc

SMALL = ([((0, 1), [(0, 1), (1, 0)]), ((2, 3), [(0, 0), (1, 1)]), ((4, 5), [(0, 0), (0, 1)])],
         [[4, 1, 3, 2, 5, 0], [3, 1, 2, 0, 5, 4]], [2, 2])
DISJ = ([((0, 1), [(3, 2), (1, 0)]), ((2, 3), [(3, 1), (0, 2)]), ((4, 5), [(0, 3), (2, 1)]), ((6, 7), [(2, 0), (1, 3)])],
        [[4, 2, 1, 7], [0, 5, 3, 6], [4, 3, 6, 1], [2, 0, 7, 5]], [1, 1, 1, 1])

def extend_example(rng, ex):
    apps0, H, q0 = ex
    nh = len(q0)
    apps = [(ds, list(o)) for ds, o in apps0]
    doc = 2 * len(apps)
    pairs = [(h, g) for h in range(nh) for g in range(nh)]
    for _ in range(rng.randint(0, 1)):
        apps.append(((doc, doc + 1), rng.sample(pairs, rng.randint(1, 3))))
        doc += 2
    for _ in range(rng.randint(1, 2)):
        apps.append(((doc,), [(h,) for h in rng.sample(range(nh), rng.randint(1, nh))]))
        doc += 1
    # new doctors inserted at random places of the original hospital orders
    rank = []
    for h in range(nh):
        order = list(H[h])
        for d in range(2 * len(apps0), doc):
            order.insert(rng.randint(0, len(order)), d)
        for d in range(doc):            # doctors not ranked originally go last
            if d not in order:
                order.append(d)
        rank.append({d: t for t, d in enumerate(order)})
    q = list(q0) if rng.random() < 0.5 else [rng.randint(0, 2) for _ in range(nh)]
    return apps, rank, q

def ncho(apps):
    r = 1
    for _, o in apps:
        r *= len(o) + 1
    return r

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    rng = random.Random(seed)
    t0 = time.time()
    stats = {"instances": 0, "no_stable_at_q": 0, "no_stable_expansion_only": 0,
             "literal_checked": 0, "literal_disagree": 0, "monotonicity_fail": 0, "failures": 0}
    bynh = {2: 0, 3: 0, 4: 0}
    fails = []
    def one(apps, rank, q, nh, tag):
        stats["instances"] += 1
        r = fast_exists(apps, rank, q)
        if r is None:
            stats["failures"] += 1
            fails.append({"tag": tag, "q": q, "apps": apps, "rank": [sorted(rk, key=rk.get) for rk in rank]})
            print("COUNTEREXAMPLE", tag, q, apps, flush=True)
        if fast_exists(apps, rank, q, 0, 0) is None:
            stats["no_stable_at_q"] += 1
            if fast_exists(apps, rank, q, 0, 1) is None:
                stats["no_stable_expansion_only"] += 1
        if ncho(apps) * 3 ** nh <= 20000 and stats["instances"] % 5 == 0:
            stats["literal_checked"] += 1
            lit, mono = literal_exists(apps, rank, q)
            if (lit is None) != (r is None):
                stats["literal_disagree"] += 1
            if not mono:
                stats["monotonicity_fail"] += 1
    for it in range(N):
        nh = rng.choice((2, 3, 4))
        bynh[nh] += 1
        while True:
            ncpl = rng.randint(0, 4)
            nsgl = rng.randint(0, 4)
            if ncpl + nsgl == 0:
                continue
            apps, rank, nd = random_market(rng, nh, ncpl, nsgl, 4)
            if ncho(apps) <= 3000:
                break
        q = [rng.randint(0, 2) for _ in range(nh)]
        one(apps, rank, q, nh, "random")
        if (it + 1) % 5000 == 0:
            print("after %d random markets: %s, %.1f s" % (it + 1, stats, time.time() - t0), flush=True)
    for ex, name in ((SMALL, "first example plus applicants"), (DISJ, "disjoint example plus applicants")):
        for _ in range(N // 10):
            apps, rank, q = extend_example(rng, ex)
            if ncho(apps) > 20000:
                continue
            one(apps, rank, q, len(q), name)
    print("random markets by number of hospitals:", bynh)
    print("final:", stats)
    if fails:
        json.dump(fails, open("signed_unit_counterexamples.json", "w"), indent=1)
        print("counterexamples saved to signed_unit_counterexamples.json")
    print("time %.1f s" % (time.time() - t0))
    print("no market without a BIS-stable assignment in the signed unit box" if not fails else "COUNTEREXAMPLE FOUND")

if __name__ == "__main__":
    main()
