# Checks for "Nobody Left Out: Answers". Needs numpy and scipy. Change SEED, then try to break it.
import numpy as np, itertools, functools
from scipy.linalg import expm
SEED = 1
rng = np.random.default_rng(SEED)
lap = lambda A: np.diag(A.sum(1)) - A
rho = lambda P: abs(np.linalg.eigvals(P)).max()

# Rota theorem: plain bands, mutual links, any rota. Must never be below 0 (tiny rounding aside).
worst = 9
for _ in range(4000):
    n, S = rng.integers(2, 6), rng.integers(2, 7); P = np.eye(n); Mb = 0
    for s in range(S):
        A = np.triu(np.exp(2*rng.normal(size=(n, n)))*(rng.random((n, n)) < .6), 1); A += A.T
        M = lap(A) + np.diag(np.exp(rng.normal(size=n))*(rng.random(n) < .5)); P = expm(-M) @ P; Mb = Mb + M
    worst = min(worst, np.linalg.eigvalsh(Mb)[0] + np.log(rho(P)))
print("Rota theorem: all-at-once minus rota, smallest:", worst)

# No limit on turns: turns against all at once, directions 90, 22.5, -22.5 degrees
k = 2*np.log(1+2**.5)
for k1 in (4, 8, 16):
    P, Kb = np.eye(2), 0
    for a, q in zip(np.radians([90, 22.5, -22.5]), (k1, k, k)):
        u = np.array([np.cos(a), np.sin(a)]); K = q*np.outer(u, u); P = expm(-K) @ P; Kb = Kb + K/3
    print("No limit on turns: big shove", k1, "turns", -np.log(rho(P))/3, "| average", np.trace(Kb)/2, "| at once", np.linalg.eigvalsh(Kb)[0])

# Conjecture A, the weak-band theorem, the exact identity, the trace lemma
top = weak = idn = 0; tri = 9
for _ in range(3000):
    n, d = rng.integers(2, 6), rng.integers(2, 4); A = np.exp(rng.normal(size=(n, n))); np.fill_diagonal(A, 0)
    c = np.exp(1.5*rng.normal() - 1); Ks = [c*X @ X.T for X in (rng.normal(size=(d, rng.integers(1, d+1))) for _ in range(n))]
    pi = np.linalg.solve(lap(A).T + 1, np.ones(n)); M = np.kron(lap(A), np.eye(d))
    for i in range(n): M[i*d:i*d+d, i*d:i*d+d] += Ks[i]
    w, R = np.linalg.eig(M); avg = sum(p*np.trace(K) for p, K in zip(pi, Ks))/d; top = max(top, w.real.min()/avg)
    s = np.sqrt(pi); G = s[:, None]*lap(A)/s; g = np.linalg.eigvalsh((G+G.T)/2)[1]
    e = (3+8**.5)*(max(np.linalg.eigvalsh(K)[-1] for K in Ks)/g)**2
    if e < 1: weak = max(weak, w.real.min()*(1-e)/avg)
    ix = rng.permutation(n*d)[:d]; F = [R[i*d:i*d+d][:, ix] for i in range(n)]
    if min(abs(np.linalg.det(X)) for X in F) > 1e-5:
        r = avg*d - sum(pi[i]*A[i, j]*(np.trace(np.linalg.solve(F[i], F[j]))-d) for i in range(n) for j in range(n))
        idn = max(idn, abs(w[ix].sum()-r)/(1+abs(r)))
    t = np.exp(rng.normal()); V = np.kron(np.ones((n, 1)), np.eye(d)); Phi = (expm(-M*t) @ V).reshape(n, d, d)
    tri = min(tri, sum(pi[i]*np.trace(Phi[i]) for i in range(n)) - d*(1-t*avg))
print("Conj A speed/average, largest (must stay <= 1):", top, "| weak bands:", weak, "| identity error", idn, "| trace lemma slack", tri)

# Holds, part (c): start on the edge of the resistance rule; stretch must stay <= 1
worst = 0; gain = []
for _ in range(600):
    n = rng.integers(3, 9); A = np.triu(rng.random((n, n)) < .6, 1)*1.; A += A.T; k_ = np.exp(rng.normal(size=n))*(rng.random(n) < .5)
    if np.linalg.eigvalsh(lap(A))[1] < 1e-9 or k_.sum() == 0: continue
    M = lap(A) + np.diag(k_); I = np.linalg.inv(M); B = [(i, j) for i in range(n) for j in range(i) if A[i, j]]
    r = max(I[i, i]+I[j, j]-2*I[i, j] for i, j in B); x = rng.normal(size=(n, 2)); x /= np.sqrt(r*np.einsum('ia,ij,ja', x, M, x)); gain.append(1/r)
    l, V = np.linalg.eigh(M)
    for t in np.r_[0, np.geomspace(1e-3, 30/l[0], 150)]:
        X = (V*np.exp(-l*t)) @ V.T @ x; worst = max(worst, max(np.linalg.norm(X[i]-X[j]) for i, j in B))
print("Holds: worst stretch", worst, "| gain over 4E: median", np.median(gain), "max", max(gain))

# How few checks: brute-force game against the formula
def tree(m):
    pool, E, nx = list(range(m)), [], m
    while len(pool) > 3:
        ch = [int(c) for c in rng.choice(pool, size=rng.integers(2, min(4, len(pool)-2)+1), replace=False)]
        for c in ch: pool.remove(c)
        E += [(nx, c) for c in ch]; pool.append(nx); nx += 1
    return nx+1, E+[(nx, c) for c in pool]
def game(N, E, m):
    W = rng.integers(1, 60, size=len(E)); Q = N+len(E); D = np.full((Q, Q), 10**9); np.fill_diagonal(D, 0)
    for q, ((a, b), l) in enumerate(zip(E, W)):
        for x, y, z in ((a, N+q, 2*l), (N+q, b, 3*l)): D[x, y] = D[y, x] = z
    for h in range(Q): D = np.minimum(D, D[:, [h]]+D[[h], :])
    D = D[:, :m]
    @functools.lru_cache(None)
    def val(ps, i):
        if len({tuple(D[p]-D[p, i]) for p in ps}) == 1: return 0
        best = 99
        for j in range(m):
            cl = {}
            for p in ps: cl.setdefault(int(D[p, j]-D[p, i]), []).append(p)
            if len(cl) > 1: best = min(best, 1+max(val(tuple(c), i) for c in cl.values()))
        return best
    return min(1+val(tuple(range(Q)), i) for i in range(m))
def formula(N, E, m):
    adj = [[] for _ in range(N)]
    for a, b in E: adj[a].append(b); adj[b].append(a)
    def r(v, p):
        c = sorted((r(u, v) for u in adj[v] if u != p), reverse=True); return max((x+i for i, x in enumerate(c)), default=1)
    return min(1+r(adj[i][0], i) for i in range(m))
same = tot = 0
for _ in range(120):
    m = int(rng.integers(3, 8)); N, E = tree(m); tot += 1; same += game(N, E, m) == formula(N, E, m)
print("How few checks: brute force agrees", same, "of", tot)

# Four advisers: story or difficulty?
def four(f, r, g):
    N = 1_000_000; g = rng.choice(g, size=N); Z = np.where(rng.random(N) < (1+r)/2, 1, -1)
    Y = [Z*np.where(rng.random(N) < (1+a*g)/2, 1, -1) for a in f]; return (Y[0]*Y[1]*Y[2]*Y[3]).mean()/((Y[0]*Y[1]).mean()*(Y[2]*Y[3]).mean())
print("Four advisers, ratio: story", four([.6, .7, .5, .65], .4, [1.]), "| difficulty", four([.6, .7, .5, .65], 1, [.4, 1.4]), "(theory 1.721)")

# Liar, part (a): a false report is somebody else's honest world
err = 0
for _ in range(1000):
    n = rng.integers(3, 8); A = np.exp(rng.normal(size=(n, n))); np.fill_diagonal(A, 0); kk = rng.random(n)+.05; L = lap(A); k2 = kk.copy(); k2[0] *= rng.random()
    W = np.linalg.solve(L+np.diag(k2), np.ones(n)); J = np.arange(1, n)
    err = max(err, abs(np.linalg.solve((L+np.diag(kk))[np.ix_(J, J)], 1+A[J, 0]*W[0])-W[J]).max())
print("Liar: difference anybody else could see:", err)

# Turning costs pulling, and Conjectures B and C. Ratios must stay <= 1. Paths are products of rank-one pulls along spirals.
turn = B = C_ = 0
for _ in range(12000):
    d, J = int(rng.integers(2, 5)), int(rng.integers(5, 25)); X = rng.normal(size=(d, d)) + 1j*rng.normal(size=(d, d))
    w, V = np.linalg.eigh(X + X.conj().T); w = w/abs(w).max()*np.pi*rng.uniform(.3, 2); u0 = rng.normal(size=d) + 1j*rng.normal(size=d); u0 /= np.linalg.norm(u0)
    q = rng.uniform(1, 9)/J; P = np.eye(d, dtype=complex)
    for s in range(J): u = V @ (np.exp(1j*w*s/J)*u0); P = P - (1-np.exp(-q))*np.outer(u, u.conj() @ P)
    p = np.linalg.eigvals(P); e, f, T = -np.log(abs(p)), np.angle(p), q*J
    B, C_ = max(B, (f**2).sum()/(e**2).sum()), max(C_, abs(f).sum()/T)
    for k in range(1, d):
        for S in itertools.combinations(range(d), k):
            E, F = e[list(S)].sum(), f[list(S)].sum(); F = abs((F+np.pi) % (2*np.pi) - np.pi)
            if E*(T-E) > 1e-3: turn = max(turn, F*F/(E*(T-E)))
print("Turning theorem, largest ratio:", turn, "| Conjecture B:", B, "| Conjecture C:", C_)

# The wait is the surprise: what the plan earns, less log sum e^-beta. The proof says never below -2.47.
def plan(b):
    lv = np.floor(b).astype(int); N = {l: int((lv == l).sum()) for l in range(lv.min(), lv.max()+1)}; hi = lv.max()
    W = {l: sum(N[j]*np.exp(-float(j)) for j in N if j >= l) for l in range(lv.min(), hi+2)}
    s = next(l for l in N if W[l+1] < W[l]/np.e); val, left = 0., 1.
    for l in range(lv.min(), s):
        if N[l]: h = 1-(1-np.exp(-(l+np.log(W[l]))))**N[l]; val += left*h*np.log(W[l]); left *= 1-h
    return val + left*((1/np.arange(1, N[s]+1)).sum() - s - 1)
low = 9
for _ in range(4000):
    b = np.concatenate([np.full(max(1, int(np.exp(j)*rng.uniform(.01, 1.5))), j+rng.random()) for j in range(rng.integers(1, 11))]) if rng.random() < .5 else rng.exponential(size=rng.integers(1, 200))*rng.uniform(.1, 20)
    low = min(low, plan(b) - np.log(np.exp(-b).sum()))
print("The wait is the surprise, worst case:", low, "(allowed: -2.47)")
