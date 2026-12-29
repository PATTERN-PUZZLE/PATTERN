# Checks for "All of It". Needs numpy only. Change the seed, then try to break it.
import numpy as np, itertools, math
rng = np.random.default_rng(7)
def say(*a): print(*a, flush=True)

# 1. Too much: harm starts at twice the best amount (quadratic); later if V' is convex, earlier if concave
def zero(V):
    t = np.linspace(1e-6, 60, 600001); v = V(t); b = t[v.argmax()]; return b, t[(t > b) & (v < 0)][0]
for nm, V in (("quadratic", lambda t: 10*t-t*t), ("V' convex", lambda t: 5*(1-np.exp(-t))-t), ("V' concave", lambda t: 5*t-t**3/3)):
    b, z = zero(V); say("1  %-10s harm starts / best amount = %.3f" % (nm, z/b))

# 2. The ring
bad = [0]*6; top = 0
for _ in range(4000):
    n = rng.integers(2, 13); a = rng.uniform(.2, 3, n); b = rng.uniform(.2, 3, n)
    M = -np.diag(a).astype(float)
    for i in range(n): M[i, (i+1) % n] += b[i]
    lam = np.linalg.eigvals(M).real.max()
    bad[0] += (lam > 0) != (b.prod() > a.prod())
    bad[1] += abs(np.log(lam+a).sum()-np.log(b).sum()) > 1e-7
    j = rng.integers(n); K = np.delete(np.delete(M, j, 0), j, 1)
    bad[2] += np.linalg.eigvals(K).real.max() > -np.delete(a, j).min()+1e-7*0+1e-2 if n > 2 else 0
    g = []
    for i in range(n):
        N = M.copy(); N[i, (i+1) % n] *= 1+1e-6; g.append((np.linalg.eigvals(N).real.max()-lam)/1e-6)
    want = 1/(1/(lam+a)).sum(); bad[3] += max(abs(np.array(g)-want)) > 1e-3*max(1, want)
    T = np.triu(rng.uniform(0, 5, (n, n)), 1)-np.diag(a); bad[4] += abs(np.linalg.eigvals(T).real.max()+a.min()) > 1e-9
    B = rng.uniform(0, 2, (n, n))*(rng.random((n, n)) < .5); np.fill_diagonal(B, 0); G = B/a[:, None]
    bad[5] += (np.linalg.eigvals(B-np.diag(a)).real.max() > 1e-9) != (abs(np.linalg.eigvals(G)).max() > 1+1e-9)
say("2  ring: failures of (sign, equation, one left out, every join counts the same, no loop, any web):", bad, "of 4000")

# 3. False top
w = 0
for _ in range(2000):
    n = rng.integers(2, 9); X = rng.normal(size=(n, n+2)); Q = X@X.T/n+.1*np.eye(n); g = rng.normal(size=n); j = rng.integers(n)
    k = [i for i in range(n) if i != j]; x = np.zeros(n); x[k] = np.linalg.solve(Q[np.ix_(k, k)], g[k]); V = lambda x: g@x-.5*x@Q@x
    s = 1/np.linalg.inv(Q)[j, j]; w = max(w, abs(V(np.linalg.solve(Q, g))-V(x)-(g-Q@x)[j]**2/(2*s)))
say("3  false top: shortfall formula, largest error", w)

# 4. Temperature: chance of having crossed by time t is at most t|B|exp(-d/T)
def walk(Phi, T):
    n = len(Phi); P = np.zeros((n, n))
    for i in range(n):
        for j in (i-1, i+1):
            if 0 <= j < n: P[i, j] = .5*min(1, math.exp((Phi[j]-Phi[i])/T))
        P[i, i] = 1-P[i].sum()
    return P
Phi = np.array([3, 2, 1, 0, 1, 2, 3, 4, 5.]); r = 0
for T in (.3, .5, 1):
    P = walk(Phi, T); Q = P.copy(); Q[3] = 0; Q[3, 3] = 1; v = np.zeros(9); v[0] = 1
    for t in range(1, 3001):
        v = v@Q; r = max(r, v[3]/(t*math.exp(-3/T)))
say("4  temperature: crossed / limit, largest %.3f (must be <= 1)" % r)

# 5. Lock-in with weights k^2 (Rubin's clocks): cdf of the total time, then who wins
t = np.linspace(1e-4, 40, 400001); dt = t[1]-t[0]; k = np.arange(1, 400)[:, None]
def cdf(s):
    out = np.zeros_like(s); 
    for i in range(1, 300):
        z = np.exp(-i*i*s); out += 2*(-1)**i*z
    out += 1; out[s < .02] = 0; return np.clip(out, 0, 1)
F = cdf(t); f = np.gradient(F, dt)
say("5  lock-in, weight k^2: chance the worse one ends up used for ever, when the better is", {q: round(float((f*(1-cdf(t*q))).sum()*dt), 3) for q in (1, 1.5, 2, 3)}, "times as good")
def urn(q, n, first=False):
    c = 0; m = 0
    for _ in range(n):
        x = [1, 1]
        if first: x[0] += 1
        for _ in range(300):
            a = x[0]**2; b = q*x[1]**2; x[rng.random()*(a+b) >= a] += 1
        c += x[0] > x[1]
    return c/n
say("   by playing it: equal %.3f, twice as good %.3f, equal but the first turn went my way %.3f" % (urn(1, 3000), urn(2, 3000), urn(1, 3000, True)))
E1 = rng.exponential(size=(400000, 60))/np.arange(1, 61)**2; E2 = rng.exponential(size=(400000, 60))/np.arange(1, 61)**2
say("   by the clocks: first turn my way %.3f" % (E1[:, 1:].sum(1) < E2.sum(1)).mean())

# 6. Count the moves
c = 0
for _ in range(1500):
    n = rng.integers(3, 8); A = (rng.random((n, n)) < .5)*1.; 
    if (np.linalg.matrix_power(A+np.eye(n), n) == 0).any(): continue
    l = abs(np.linalg.eigvals(A)).max(); i, j = map(int, rng.choice(np.argwhere(A > 0))); B = A.copy(); B[i, j] = 0
    c += abs(np.linalg.eigvals(B)).max() > l-1e-9
say("6  taking away one move and not losing futures:", c)

# 7. Five ways, and the sixth
w = 0
for _ in range(3000):
    p = rng.random(2); p = np.r_[p[0], 1-p[0]]; J = np.eye(2); r = 1; mu = p
    cor = lambda m, T: (lambda j: (j[1, 1]-j[1].sum()*j[:, 1].sum())/math.sqrt(j[1].sum()*j[0].sum()*j[:, 1].sum()*j[:, 0].sum()))(m[:, None]*T)
    for _ in range(5):
        x = rng.random(2); T = np.array([[1-x[0], x[0]], [1-x[1], x[1]]]); r *= cor(mu, T); mu = mu@T; J = J@T
    w = max(w, abs(cor(p, J)-r))
say("7  yes/no chain of five: correlations multiply, largest error", w, "| .6 five times:", round(.6**5, 3))
shut = fixed = stuck = 0
def rnd(m, k): return rng.dirichlet(np.ones(k)*.5, size=m)
def flat(P): return np.ptp(P, axis=0).max() < 1e-12
for _ in range(3000):
    k = rng.integers(3, 5); u = rng.dirichlet(np.ones(k)); q = rng.normal(size=k)   # build a pair that carries nothing as it stands
    d = rng.normal(size=k); d -= d.mean(); q -= q.mean(); q -= d*(d@q)/(d@d); P = np.array([u*0+1/k+.1*d/abs(d).max(), u*0+1/k-.1*d/abs(d).max()])
    Q = np.c_[.5+.4*q/abs(q).max(), .5-.4*q/abs(q).max()]
    stuck += flat(np.round(P@Q, 12)); fixed += any(not flat(P[:, list(s)]@Q) for s in itertools.permutations(range(k)))
say("   sixth way: pairs of open links that carry nothing %d, opened by a translator %d, of 3000" % (stuck, fixed))

# 9-10. Budget of doubt; led without a lie
say("9  doubt you can afford in the whole story, H=99 G=1: %.4f | five parts at 8 in 10: %.3f" % (math.log(1+1/99), .8**5))
m = 0
for _ in range(20000):
    p, ps = sorted(rng.random(2)); k = rng.integers(2, 6); q1 = rng.dirichlet(np.ones(k)*.3); q0 = rng.dirichlet(np.ones(k)*.3)
    tot = p*q1+(1-p)*q0; m = max(m, tot[p*q1 >= ps*tot].sum()/(p/ps))
say("10 led without a lie: largest yes-rate over p/p* = %.4f" % m, "| .3 with bar .5:", .3/.5, "| bar .99:", round(.3/.99, 3))

# 11. Forty Tuesdays
s, mm = .1, 10; b = 0.; g = []
for d in range(400): y = s*d; g.append(y-b); b += (y-b)/mm
say("11 moving baseline: gap settles at %.3f (s*m = %.1f); against a dated note after 400: %.1f" % (g[-1], s*mm, s*399))
N = 20000; Y = s*np.arange(1, 81)+rng.normal(size=(N, 80)); D = np.diff(np.c_[rng.normal(size=N), Y], axis=1)
say("   chance of a 1-in-100 alarm on day 40: against yesterday %.3f, against a good note of how it was %.3f" % ((D[:, 39] > 2.326*2**.5).mean(), (Y[:, 39] > 2.326).mean()))

# 12-13. Take it back; news in a group
X = rng.normal(.2, 1, 1000000); c = .3
say("12 worth more if you can undo it: %.4f = %.4f" % (np.maximum(X, -c).mean()-X.mean(), np.maximum(-c-X, 0).mean()))
u = np.sqrt; say("13 two who share a risk: agreed first %.3f, told first %.3f" % (u(.5), .5*u(1)+.5*u(0)))

# 14. What raises a chance
w = 0
for _ in range(1000):
    n = 6; P = rng.dirichlet(np.ones(n+2), size=n); R = rng.dirichlet(np.ones(n+2), size=n)
    h = lambda P: np.linalg.solve(np.eye(n)-P[:, :n], P[:, n]); hh = np.r_[h(P), 1, 0]
    w = max(w, abs(h(R)-h(P)-np.linalg.inv(np.eye(n)-R[:, :n])@((R-P)@hh)).max())
say("14 what raises a chance: formula error", w)
def rung(p, s, N=12):
    P = np.zeros((N-1, N-1)); e = np.zeros(N-1)
    for x in range(1, N):
        if x < N-1: P[x-1, x] = p
        else: e[x-1] = p
        if x > 1: P[x-1, x-2] = 1-p
    G = np.linalg.inv(np.eye(N-1)-P); h = np.r_[0, G@e, 1]; return h[s], np.array([G[s-1, x-1]*(h[x+1]-h[x-1]) for x in range(1, N)])
for p in (.4, .5, .6): h0, v = rung(p, 4); say("   ladder of 12, standing on 4, up %.1f: chance %.3f; worth of help on rungs 1..11:" % (p, h0), np.round(v/v.max(), 2))

# 15. Waiting
a, b, Gn, hc = 2, 5, 50, 4; T = np.linspace(0, 200, 200001); S = (b/(b+T))**a   # still no change by T
val = Gn*(1-S)-hc*np.cumsum(S)*(T[1]-T[0]); say("15 when to stop waiting: best %.2f, formula %.2f" % (T[val.argmax()], a*Gn/hc-b), "| chance it still happens within 100 of leaving: %.2f" % (1-((a*Gn/hc)/(a*Gn/hc+100))**a))

# 16. Turning points
def arg(f, lo, hi): x = np.linspace(lo, hi, 2000001); return x[f(x).argmin()]
sg, c, H, D, st, e, L, v1, v2 = 2., .05, 40., .3, .05, .08, 1.7, 1.2, .4
say("16 formula / grid:", [tuple(round(float(z), 3) for z in q) for q in (
 (sg/c**.5, arg(lambda k: sg**2/k+c*k, .1, 50)), (math.log(H*D/c)/D, arg(lambda n: H*np.exp(-D*n)+c*n, 0, 60)),
 (1/c**.5-.7, arg(lambda a: 1/(.7+a)+c*a, 0, 20)), ((2*sg**2/st**2)**(1/3), arg(lambda m: (st*m/2)**2+sg**2/m, .5, 60)),
 (v2/(v1+v2), arg(lambda s: s*s*v1+(1-s)**2*v2, 0, 1)), (1-e**.5, arg(lambda r: -r+e/(1-r), 0, .999)), (1/e, arg(lambda l: -l*np.exp(-e*l), 0, 60)))])

# 17. Shared luck: 1.5 or 0.6
def gr(n): return sum(math.comb(n, k)/2**n*math.log((1.5*k+.6*(n-k))/n) for k in range(n+1))
say("17 growth per go, sharing among 1..5:", [round(gr(n), 4) for n in range(1, 6)], "| 100 after 100 goes, alone and in threes:", [round(100*math.exp(100*gr(n)), 2) for n in (1, 3)])

# 20-21. Three who compare
def keep(d, c, t=400):
    m = 1.
    for _ in range(t): m = (1-2*d)*(c*m+(1-c)*(3*m-m**3)/2)
    return m
say("20 slip .05: one line after 20 hands %.3f; threes for ever %.3f (formula %.3f)" % (.5+.5*.9**20, .5+.5*keep(.05, 0), .5+.5*((1-.3)/(.9))**.5))
say("   limit on slips:", [(c, round((1-c)/(2*(3-c)), 4), keep((1-c)/(2*(3-c))-.004, c, 40000) > .01, keep((1-c)/(2*(3-c))+.004, c, 40000) > .01) for c in (0, .5, .9)])
pop = np.ones(30000, bool)
for _ in range(60): pop = (pop[rng.integers(0, 30000, (3, 30000))].sum(0) >= 2) ^ (rng.random(30000) < .05)
say("   30,000 tellers, 60 rounds, slip .05: right", pop.mean()); d = .05; say("21 ceiling: times higher with majority %.2f, if one keeper is enough %.0f" % (d/(3*d*d-2*d**3), 1/d**2))
q = .5
for _ in range(9999): q = math.exp(1.1*(q-1))
say("   ten pass to eleven: one start dies %.3f; one of twenty lives %.3f" % (q, 1-q**20))

# 24-25. Who's missing
w = 0
for _ in range(20000):
    k = 5; W = rng.dirichlet(np.ones(k)); p = rng.random((2, k)); a = (W*p[0]*p[1]).sum(); b = (W*p[0]*(1-p[1])).sum(); c = (W*(1-p[0])*p[1]).sum(); d = (W*(1-p[0])*(1-p[1])).sum()
    w += (b*c/a <= d) != ((W*p[0]*p[1]).sum()-(W*p[0]).sum()*(W*p[1]).sum() >= 0)
say("24 two looks: guess too low exactly when they're alike, failures:", w)
A = rng.random(1000) < .7; B = rng.random(1000) < .6; m = (A & B).sum(); say("   1000 people, two looks saw %d; missing really %d, worked out %.0f" % ((A | B).sum(), (~A & ~B).sum(), (A & ~B).sum()*(B & ~A).sum()/m))
C = np.where(rng.random(1000) < .8, A, B); m = (A & C).sum(); say("   second look mostly copies the first: missing really %d, worked out %.0f" % ((~A & ~C).sum(), (A & ~C).sum()*(C & ~A).sum()/m))
# 26. Dead ends
say("26 share of random turning places that are dead ends:", [float(np.mean([np.linalg.eigvalsh((lambda X: X+X.T)(rng.normal(size=(n, n)))).max() < 0 for _ in range(20000)])) for n in (1, 2, 3, 4)], "limit 2^-n")
# 14(b). Any ladder, any rungs: worth of a small push, against the formula, and the best rung when rungs are alike
w = 0; best = 0
for _ in range(2000):
    N = int(rng.integers(4, 14)); x = rng.dirichlet((2, 2, 1), size=N-1); 
    def ch(p, q):
        A = np.zeros((N-1, N-1)); 
        for i in range(N-1):
            A[i, i] = p[i]+q[i]
            if i < N-2: A[i, i+1] = -p[i]
            if i: A[i, i-1] = -q[i]
        e = np.zeros(N-1); e[-1] = p[-1]; return np.linalg.solve(A, e)
    p, q = x[:, 0]+.02, x[:, 1]+.02; h = ch(p, q); r, s = rng.integers(0, N-1, 2); E = 1e-6*min(p[r], q[r]); d = np.zeros(N-1); d[r] = E
    f = E*(1/p[r]+1/q[r])*h[min(r, s)]*(1-h[max(r, s)]); g = (ch(p+d, q-d)[s]-ch(p-d, q+d)[s])/2; w = max(w, abs(f-g)/f if f > 1e-9 else 0)
    p0 = rng.uniform(.25, .75); h = ch(np.full(N-1, p0), np.full(N-1, 1-p0)); v = [h[min(k, s)]*(1-h[max(k, s)]) for k in range(N-1)]; best += int(np.argmax(v)) != s
say("14b push on any ladder: largest relative error %.1e; times the best rung wasn't their own: %d of 2000" % (w, best))
