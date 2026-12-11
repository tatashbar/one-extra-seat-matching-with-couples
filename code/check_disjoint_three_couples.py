"""Exhaustive check of Proposition 1 (disjoint domain, no singles, at most
three couples: some BIS-stable assignment exists at capacities q' with
q <= q' <= q + 1, for every positive baseline q).

Reduction used (each step is argued in the comments and the README):
 * Every option sends the two spouses to two different hospitals and the two
   options of a couple use disjoint hospital sets, so a couple has at most one
   doctor at any hospital, and a couple that deviates to an option has no
   member at that option's hospitals.  Hence a blocking test at hospital h
   is: vacancy at h, or the proposed doctor outranks some incumbent at h.
   Which spouse goes where does not matter; the doctor of couple i at h is
   identified with the pair (i, h).
 * A hospital used by only one couple has load at most one and capacity at
   least one: it always accepts. Such hospitals are written F ("private").
 * A hospital used by k couples has load at most k; a capacity >= k never
   rejects. So baselines 1..k cover all positive baselines (k = no rejection).
 * For a fixed assignment, raising a capacity only adds vacancies, so the
   assignment is BIS-stable for some q' in the box iff it is stable at
   q'_h = max(q_h, load_h), provided this is <= q_h + 1.
 * Shared hospitals are labelled in order of first appearance (no other
   symmetry reduction). Hospital rankings: all orders of the couples using it.
"""
import itertools, sys, time

def options_list(m):
    labs = list(range(0, m + 1))       # 0 = private hospital
    out = []
    for x in labs:
        for y in labs:
            if x <= y and (x == 0 or x != y):
                out.append((x, y))
    return out

def shared(o):
    return {h for h in o if h}

def canonical(struct, m):
    seen = 0
    for c in struct:
        for o in c:
            for h in sorted(shared(o)):
                if h > seen + 1:
                    return False
                if h == seen + 1:
                    seen += 1
    return seen == m

def raw_structures(k, prefix=(), seen=0):
    if len(prefix) == k:
        yield prefix
        return
    lim = min(seen + 4, 6)              # a couple can introduce at most 4 new labels; m <= 6
    opts = options_list(lim)
    for a in opts:
        for b in opts:
            if shared(a) & shared(b):
                continue
            c = (a, b)
            new = prefix + (c,)
            mx = max([seen] + [h for o in c for h in o])
            if not canonical(new, mx):      # labels in order of first appearance
                continue
            yield from raw_structures(k, new, mx)

def structures(k, m):
    for struct in raw_structures(k):
        if not canonical(struct, m):
            continue
        users = {h: [i for i, c in enumerate(struct) if h in shared(c[0]) | shared(c[1])] for h in range(1, m + 1)}
        if any(len(u) < 2 for u in users.values()):
            continue
        yield struct, users

def solve(struct, users, rank, base, k):
    """rank[h]: dict couple -> position at h; base[h]: baseline 1..len(users[h])."""
    for x in itertools.product((0, 1, 2), repeat=k):
        at = {h: [] for h in users}
        for i, xi in enumerate(x):
            if xi < 2:
                for h in shared(struct[i][xi]):
                    at[h].append(i)
        cap = {}
        okcap = True
        for h in users:
            c = max(base[h], len(at[h]))
            if c > base[h] + 1:
                okcap = False
                break
            cap[h] = c
        if not okcap:
            continue
        blocked = False
        for i, xi in enumerate(x):
            for o in range(xi if xi < 2 else 2):
                acc = True
                for h in shared(struct[i][o]):
                    if len(at[h]) < cap[h]:
                        continue
                    if any(rank[h][i] < rank[h][j] for j in at[h]):
                        continue
                    acc = False
                    break
                if acc:
                    blocked = True
                    break
            if blocked:
                break
        if not blocked:
            return x
    return None

def relabel(struct):
    """First-appearance relabelling of shared hospitals."""
    mp = {}
    out = []
    for c in struct:
        cc = []
        for o in c:
            for h in sorted(shared(o)):
                if h not in mp:
                    mp[h] = len(mp) + 1
            cc.append(tuple(sorted(mp.get(h, 0) for h in o)))
        out.append(tuple(cc))
    return tuple(out)

def is_rep(struct):
    """Keep one structure per class under renaming of couples and hospitals
    (a fixed point of the minimum over couple orders always exists in each class)."""
    return all(struct <= relabel(p) for p in itertools.permutations(struct))

def precompute(struct, users, k):
    table = []
    for x in itertools.product((0, 1, 2), repeat=k):
        at = {h: [] for h in users}
        for i, xi in enumerate(x):
            if xi < 2:
                for h in shared(struct[i][xi]):
                    at[h].append(i)
        devs = [(i, tuple(shared(struct[i][o]))) for i, xi in enumerate(x) for o in range(min(xi, 2))]
        table.append((x, at, devs))
    return table

def solve_fast(table, rank, base):
    for x, at, devs in table:
        cap = {}
        okcap = True
        for h, lst in at.items():
            c = len(lst) if len(lst) > base[h] else base[h]
            if c > base[h] + 1:
                okcap = False
                break
            cap[h] = c
        if not okcap:
            continue
        blocked = False
        for i, hs in devs:
            acc = True
            for h in hs:
                lst = at[h]
                if len(lst) < cap[h]:
                    continue
                rh = rank[h]
                ri = rh[i]
                if any(ri < rh[j] for j in lst):
                    continue
                acc = False
                break
            if acc:
                blocked = True
                break
        if not blocked:
            return x
    return None

def work(item):
    k, m, struct, users = item
    table = precompute(struct, users, k)
    H = sorted(users)
    rank_choices = [list(itertools.permutations(users[h])) for h in H]
    base_choices = [range(1, len(users[h]) + 1) for h in H]
    n = 0
    fails = []
    for perms in itertools.product(*rank_choices):
        rank = {h: {c: t for t, c in enumerate(p)} for h, p in zip(H, perms)}
        for bs in itertools.product(*base_choices):
            base = dict(zip(H, bs))
            n += 1
            if solve_fast(table, rank, base) is None:
                fails.append((struct, rank, base))
    return k, m, n, fails

def main_parallel():
    import multiprocessing as mpc
    t0 = time.time()
    ex = (((3, 4), (1, 2)), ((2, 4), (1, 3)), ((1, 4), (2, 3)), ((1, 3), (2, 4)))
    exusers = {h: [0, 1, 2, 3] for h in (1, 2, 3, 4)}
    exrank = {1: {2: 0, 1: 1, 0: 2, 3: 3}, 2: {0: 0, 2: 1, 1: 2, 3: 3},
              3: {2: 0, 1: 1, 3: 2, 0: 3}, 4: {1: 0, 0: 1, 3: 2, 2: 3}}
    tab = precompute(ex, exusers, 4)
    print("control, four-couple example of Theorem 2 at baseline (1,1,1,1): stable assignment found:",
          solve_fast(tab, exrank, {h: 1 for h in exusers}))
    print("control, same couples at baseline (1,1,1,2): stable assignment found:",
          solve_fast(tab, exrank, {1: 1, 2: 1, 3: 1, 4: 2}))
    items = []
    for k in (1, 2, 3):
        for struct in raw_structures(k):
            m = max([0] + [h for c in struct for o in c for h in o])
            users = {h: [i for i, c in enumerate(struct) if h in shared(c[0]) | shared(c[1])] for h in range(1, m + 1)}
            if any(len(u) < 2 for u in users.values()):
                continue
            if not is_rep(struct):
                continue
            items.append((k, m, struct, users))
    print("structures after symmetry reduction: %d (%.1f s)" % (len(items), time.time() - t0), flush=True)
    cnt = {}
    fails = []
    workers = max(1, min(12, (mpc.cpu_count() or 2) - 2))
    with mpc.Pool(workers) as pool:
        for k, m, n, f in pool.imap_unordered(work, items, chunksize=4):
            s, i = cnt.get((k, m), (0, 0))
            cnt[(k, m)] = (s + 1, i + n)
            for z in f:
                fails.append(z)
                print("COUNTEREXAMPLE", k, z, flush=True)
    for (k, m) in sorted(cnt):
        s, i = cnt[(k, m)]
        print("couples %d, shared hospitals %d: %d structures, %d instances (rankings x baselines)" % (k, m, s, i))
    print("total: %d structures, %d instances, %d without a BIS-stable assignment under unit expansion"
          % (sum(s for s, _ in cnt.values()), sum(i for _, i in cnt.values()), len(fails)))
    print("time %.1f s with %d worker processes" % (time.time() - t0, workers))

def main():
    t0 = time.time()
    # control: the four-couple example of Theorem 2 in this encoding (hospital h -> label h+1)
    ex = (((3, 4), (1, 2)), ((2, 4), (1, 3)), ((1, 4), (2, 3)), ((1, 3), (2, 4)))
    exusers = {h: [0, 1, 2, 3] for h in (1, 2, 3, 4)}
    exrank = {1: {2: 0, 1: 1, 0: 2, 3: 3}, 2: {0: 0, 2: 1, 1: 2, 3: 3},
              3: {2: 0, 1: 1, 3: 2, 0: 3}, 4: {1: 0, 0: 1, 3: 2, 2: 3}}
    r = solve(ex, exusers, exrank, {h: 1 for h in exusers}, 4)
    print("control, four-couple example at baseline (1,1,1,1): stable assignment found:", r)
    r = solve(ex, exusers, exrank, {1: 1, 2: 1, 3: 1, 4: 2}, 4)
    print("control, same example at baseline (1,1,1,2) [box reaches (1,1,1,3)]: stable assignment found:", r)
    total = 0
    nstruct = 0
    fails = []
    for k in (1, 2, 3):
        groups = {}
        for struct in raw_structures(k):
            m = max([0] + [h for c in struct for o in c for h in o])
            users = {h: [i for i, c in enumerate(struct) if h in shared(c[0]) | shared(c[1])] for h in range(1, m + 1)}
            if any(len(u) < 2 for u in users.values()):
                continue
            groups.setdefault(m, []).append((struct, users))
        for m in sorted(groups):
            cnt_s = 0
            cnt_i = 0
            for struct, users in groups[m]:
                cnt_s += 1
                H = sorted(users)
                rank_choices = [list(itertools.permutations(users[h])) for h in H]
                base_choices = [range(1, len(users[h]) + 1) for h in H]
                for perms in itertools.product(*rank_choices):
                    rank = {h: {c: t for t, c in enumerate(p)} for h, p in zip(H, perms)}
                    for bs in itertools.product(*base_choices):
                        base = dict(zip(H, bs))
                        cnt_i += 1
                        if solve(struct, users, rank, base, k) is None:
                            fails.append((k, struct, rank, base))
                            print("COUNTEREXAMPLE", k, struct, rank, base, flush=True)
            nstruct += cnt_s
            total += cnt_i
            print("couples %d, shared hospitals %d: %d structures, %d instances (rankings x baselines), elapsed %.1f s"
                  % (k, m, cnt_s, cnt_i, time.time() - t0), flush=True)
    print("total: %d structures, %d instances, %d without a BIS-stable assignment under unit expansion"
          % (nstruct, total, len(fails)))
    print("time %.1f s" % (time.time() - t0))

if __name__ == "__main__":
    if "--serial" in sys.argv:
        main()
    else:
        main_parallel()
