from itertools import product
from collections import defaultdict
O = [[[3,2],[1,0]],[[3,1],[0,2]],[[0,3],[2,1]],[[2,0],[1,3]]]
P = [[4,2,1,7],[0,5,3,6],[4,3,6,1],[2,0,7,5]]
r = [{d:j for j,d in enumerate(row)} for row in P]
m, n = len(P), len(O)
def stable_vectors(Q, verbose=True):
    ans=[]; feasible_total=0
    for q in Q:
        feasible=0; good=[]
        for x in product(range(3), repeat=n):
            M=[[] for _ in range(m)]
            for j,k in enumerate(x):
                if k<2:
                    for b,h in enumerate(O[j][k]): M[h].append(2*j+b)
            if any(len(M[h])>q[h] for h in range(m)): continue
            feasible+=1
            def accepts(h,d):
                return len(M[h])<q[h] or d in M[h] or any(r[h][d]<r[h][a] for a in M[h])
            ordered = [(j,z) for j,k in enumerate(x) for z in range(k)]
            if not any(all(accepts(h,2*j+b) for b,h in enumerate(O[j][z])) for j,z in ordered):
                good.append(x)
        feasible_total+=feasible
        if verbose: print(q, feasible, len(good))
        if good: ans.append((q,good))
    return ans,feasible_total
q, f = stable_vectors(product((1,2), repeat=m))
assert not q
print("Total feasible",f)
plus, _=stable_vectors(product((1,2,3), repeat=m),False)
print("First enlarged",plus[:5])
balanced, _=stable_vectors((q for q in product((0,1,2),repeat=m) if sum(q)>=m),False)
print("With closures aggregate>=4, #stable capacities",len(balanced), "first",balanced[:5])
