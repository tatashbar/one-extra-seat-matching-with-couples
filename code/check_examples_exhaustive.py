"""Exhaustive check of the two examples of the paper (Theorems 1 and 2) under
the BIS blocking rule as stated in Section 3 of the paper.

Standard library only. Every capacity vector in the stated box and every
assignment (each couple: a listed option or unmatched) is enumerated; each
assignment that respects the capacities is tested for every blocking option.
"""
import itertools, json, sys, time

# ---------------------------------------------------------------- BIS test
def make_market(hospitals, ranking, couples, singles=()):
    """hospitals: list of names; ranking: name -> list of doctors best first;
    couples: list of (name, (d1, d2), [option, ...]) with option a pair of
    hospital names (first doctor to first hospital);
    singles: list of (name, d, [hospital, ...])."""
    hidx = {h: i for i, h in enumerate(hospitals)}
    rank = [{d: t for t, d in enumerate(ranking[h])} for h in hospitals]
    apps = []
    for name, ds, opts in couples:
        apps.append((name, tuple(ds), [tuple(hidx[h] for h in o) for o in opts]))
    for name, d, opts in singles:
        apps.append((name, (d,), [(hidx[h],) for h in opts]))
    return {"H": hospitals, "rank": rank, "apps": apps}


def is_better(rank, h, x, z):
    """Hospital h ranks doctor x above doctor z (both must be ranked)."""
    return rank[h][x] < rank[h][z]


def blocks(mk, cap, choice, rule="BIS"):
    """Return the first blocking (applicant, option) or None.
    rule: 'BIS' (Section 3); 'noPair' = BIS without the clause
    'that inferior incumbent is part of an incumbent couple based entirely
    there'; 'exclPartner' = as BIS but a proposed doctor never counts its own
    partner as an inferior incumbent; 'freedSeat' = as BIS but a seat left by
    the partner counts as a vacancy for a split-couple offer."""
    rank, apps = mk["rank"], mk["apps"]
    nh = len(cap)
    at = [[] for _ in range(nh)]
    loc = {}
    for i, (name, ds, opts) in enumerate(apps):
        c = choice[i]
        if c < len(opts):
            for d, h in zip(ds, opts[c]):
                at[h].append(d)
                loc[d] = h
    vac = [cap[h] - len(at[h]) for h in range(nh)]
    owner = {}
    for i, (name, ds, opts) in enumerate(apps):
        for d in ds:
            owner[d] = i
    for i, (name, ds, opts) in enumerate(apps):
        for o in range(choice[i]):          # strictly preferred options only
            opt = opts[o]
            if len(ds) == 1:
                d, h = ds[0], opt[0]
                if vac[h] > 0 or any(is_better(rank, h, d, z) for z in at[h]):
                    return (name, o)
                continue
            a, b = ds
            h, g = opt
            if h != g:
                def ok(x, hh, partner):
                    if loc.get(x) == hh:
                        return True
                    if vac[hh] > 0:
                        return True
                    if rule == "freedSeat" and loc.get(partner) == hh:
                        return True
                    for z in at[hh]:
                        if rule == "exclPartner" and z == partner:
                            continue
                        if is_better(rank, hh, x, z):
                            return True
                    return False
                if ok(a, h, b) and ok(b, g, a):
                    return (name, o)
                continue
            # both spouses to the same hospital h
            inferior = [z for z in at[h] if is_better(rank, h, a, z) and is_better(rank, h, b, z)]
            stays = loc.get(a) == h or loc.get(b) == h
            v = vac[h]
            hit = False
            if v >= 2:
                hit = True
            elif v == 1:
                hit = stays or len(inferior) >= 1
            else:
                if inferior:
                    paired = False
                    for z in inferior:
                        j = owner[z]
                        zds = apps[j][1]
                        if len(zds) == 2 and all(loc.get(y) == h for y in zds):
                            paired = True
                    if rule == "noPair":
                        paired = False
                    hit = stays or paired or len(inferior) >= 2
            if hit:
                return (name, o)
    return None


def assignments(mk):
    return itertools.product(*[range(len(opts) + 1) for _, _, opts in mk["apps"]])


def feasible(mk, cap, choice):
    load = [0] * len(cap)
    for i, (name, ds, opts) in enumerate(mk["apps"]):
        c = choice[i]
        if c < len(opts):
            for h in opts[c]:
                load[h] += 1
    return all(load[h] <= cap[h] for h in range(len(cap)))


def scan(mk, cap, rule="BIS"):
    nfeas, stable = 0, []
    for ch in assignments(mk):
        if not feasible(mk, cap, ch):
            continue
        nfeas += 1
        if blocks(mk, cap, ch, rule) is None:
            stable.append(ch)
    return nfeas, stable


def show(mk, ch):
    out = []
    for i, (name, ds, opts) in enumerate(mk["apps"]):
        c = ch[i]
        if c < len(opts):
            out.append(name + " at " + "".join(mk["H"][h] for h in opts[c]))
        else:
            out.append(name + " unmatched")
    return ", ".join(out)


# ---------------------------------------------------------------- instances (as printed in the paper)
SMALL = make_market(
    ["X", "Y"],
    {"X": list("ebdcfa"), "Y": list("dbcafe")},
    [("A", ("a", "b"), [("X", "Y"), ("Y", "X")]),
     ("B", ("c", "d"), [("X", "X"), ("Y", "Y")]),
     ("C", ("e", "f"), [("X", "X"), ("X", "Y")])])

DISJ = make_market(
    ["0", "1", "2", "3"],
    {"0": ["c", "b", "a'", "d'"], "1": ["a", "c'", "b'", "d"],
     "2": ["c", "b'", "d", "a'"], "3": ["b", "a", "d'", "c'"]},
    [("A", ("a", "a'"), [("3", "2"), ("1", "0")]),
     ("B", ("b", "b'"), [("3", "1"), ("0", "2")]),
     ("C", ("c", "c'"), [("0", "3"), ("2", "1")]),
     ("D", ("d", "d'"), [("2", "0"), ("1", "3")])])


def json_matches(path):
    """Compare instances.json with the profiles above."""
    J = json.load(open(path))
    res = []
    for key, mk, names in (("small", SMALL, list("abcdef")),
                           ("disjoint", DISJ, ["a", "a'", "b", "b'", "c", "c'", "d", "d'"])):
        I = J[key]
        ok = True
        for h in range(len(mk["H"])):
            mine = sorted(mk["rank"][h], key=lambda d: mk["rank"][h][d])
            theirs = [names[t] for t in I["H"][h]]
            ok &= mine == theirs
        for i, c in enumerate(I["C"]):
            ok &= tuple(names[t] for t in c["c"]) == mk["apps"][i][1]
            ok &= [tuple(o) for o in c["o"]] == mk["apps"][i][2]
        ok &= I["S"] == []
        res.append((key, ok))
    return res


def box(base, lo_step, hi_step):
    return itertools.product(*[range(max(0, q - lo_step), q + hi_step + 1) for q in base])


def main():
    t0 = time.time()
    if len(sys.argv) > 1:
        for key, ok in json_matches(sys.argv[1]):
            print("instances.json entry %s equals the profile printed in the paper: %s" % (key, ok))
    allok = True
    # Theorem 1
    tot = 0
    for cap in box((2, 2), 0, 1):
        nf, st = scan(SMALL, cap)
        tot += nf
        print("Theorem 1, capacities %s: %d feasible assignments, %d BIS-stable" % (cap, nf, len(st)))
        allok &= not st
    print("Theorem 1 total feasible:", tot)
    # Theorem 2
    tot = 0
    for cap in box((1, 1, 1, 1), 0, 1):
        nf, st = scan(DISJ, cap)
        tot += nf
        print("Theorem 2, capacities %s: %d feasible assignments, %d BIS-stable" % (cap, nf, len(st)))
        allok &= not st
    print("Theorem 2 total feasible:", tot)
    # positive controls
    def control(mk, cap, want):
        nf, st = scan(mk, cap)
        good = [show(mk, s) for s in st]
        print("control %s: stable assignments %s; assignment named in the paper is stable: %s" % (cap, good, want in good))
        return want in good
    allok &= control(SMALL, (2, 4), "A at YX, B at YY, C at XY")
    allok &= control(SMALL, (3, 1), "A at XY, B at XX, C unmatched")
    allok &= control(DISJ, (1, 1, 1, 3), "A at 32, B at 31, C at 03, D unmatched")
    allok &= control(DISJ, (0, 1, 1, 2), "A unmatched, B unmatched, C at 21, D unmatched")
    # minimum expansion in sup-norm for each example
    for nm, mk, base in (("first example", SMALL, (2, 2)), ("disjoint example", DISJ, (1, 1, 1, 1))):
        for k in range(0, 4):
            caps = [c for c in box(base, 0, k)]
            hit = [c for c in caps if scan(mk, c)[1]]
            if hit:
                minimal = [c for c in hit if max(c[h] - base[h] for h in range(len(base))) == k]
                print("%s: minimum expansion in sup-norm = %d; stable capacity vectors with that norm: %s"
                      % (nm, k, minimal))
                break
    # signed unit repairs of the disjoint example
    signed = [c for c in box((1, 1, 1, 1), 1, 1) if scan(DISJ, c)[1]]
    closes = all(0 in c for c in signed)
    print("disjoint example: %d signed unit capacity vectors admit a BIS-stable assignment; every one closes a hospital: %s"
          % (len(signed), closes))
    print("  same total capacity (4) among them:", [c for c in signed if sum(c) == 4])
    allok &= closes and (0, 1, 1, 2) in signed
    # signed unit repairs of the first example
    s1 = [c for c in box((2, 2), 1, 1) if scan(SMALL, c)[1]]
    print("first example: signed unit capacity vectors with a BIS-stable assignment:", s1)
    # other blocking conventions
    ch = (2, 1, 0)   # A unmatched, B at YY, C at XX
    for rule in ("BIS", "noPair"):
        b = blocks(SMALL, (2, 2), ch, rule)
        print("first example, capacities (2,2), B at YY, C at XX, A unmatched, rule %s: %s"
              % (rule, "stable" if b is None else "blocked by %s option %d" % b))
    allok &= blocks(SMALL, (2, 2), ch, "noPair") is None and blocks(SMALL, (2, 2), ch, "BIS") is not None
    for rule in ("noPair", "exclPartner", "freedSeat"):
        st1 = [c for c in box((2, 2), 0, 1) if scan(SMALL, c, rule)[1]]
        st2 = [c for c in box((1, 1, 1, 1), 0, 1) if scan(DISJ, c, rule)[1]]
        print("rule %s: unit-expansion capacity vectors with a stable assignment: first example %s; disjoint example %s"
              % (rule, st1, st2))
    print("time %.1f s" % (time.time() - t0))
    print("ALL CHECKS PASSED" if allok else "SOME CHECK FAILED")


if __name__ == "__main__":
    main()
