# Checks for "Every Loop". Needs numpy and scipy. Change SEED and try to break it.
import numpy as np, itertools
from scipy.integrate import solve_ivp
from scipy.optimize import linprog
SEED=1; rng=np.random.default_rng(SEED)

def web(n,extra):                      # a ring through everybody (shuffled) plus extra links: strongly connected
    q=rng.permutation(n); E={(q[k],q[(k+1)%n]) for k in range(n)}
    for i in range(n):
        for j in range(n):
            if i!=j and rng.random()<extra: E.add((i,j))
    return [(int(i),int(j)) for i,j in E]
def loops(n,E):                        # every simple loop, by brute force
    out=[[] for _ in range(n)]
    for i,j in E: out[i].append(j)
    L=[]
    def go(s,path):
        for j in out[path[-1]]:
            if j==s: L.append(path[:])
            elif j>s and j not in path: go(s,path+[j])
    for s in range(n): go(s,[s])
    return L
def potential(n,E,w):                  # p with w_ij + p_j - p_i >= 0, or None (Bellman-Ford)
    p=np.zeros(n)
    for _ in range(n+1):
        ch=False
        for i,j in E:
            if p[i]>p[j]+w[i,j]+1e-12: p[i]=p[j]+w[i,j]; ch=True
        if not ch: return p
    return None
def run(n,E,a,b,L0,T):                 # integrate log-odds: L_i' = sum a x_j/x_i - b (1-x_j)/(1-x_i)
    I=np.array([e[0] for e in E]);J=np.array([e[1] for e in E])
    A=np.array([a[e] for e in E]);B=np.array([b[e] for e in E])
    sp=lambda z:np.logaddexp(0,z)
    def f(t,L):
        d=A*np.exp(np.clip(-sp(-L[J])+sp(-L[I]),-700,700))-B*np.exp(np.clip(-sp(L[J])+sp(L[I]),-700,700))
        return np.bincount(I,d,minlength=n)
    return solve_ivp(f,(0,T),L0,method='LSODA',rtol=1e-8,atol=1e-8,dense_output=False,t_eval=np.linspace(0,T,60))

# 1. Every loop above 1: min(L-p) must rise at least at rate delta, from any start and any speeds
bad=0;N=0;ratio=[]
while N<400:
    n=int(rng.integers(2,7)); E=web(n,.3)
    p0=rng.normal(size=n)*1.5; w={e:rng.exponential(.5)+.02-p0[e[1]]+p0[e[0]] for e in E}
    C=loops(n,E); mean=min(np.mean([w[c[k],c[(k+1)%len(c)]] for k in range(len(c))]) for c in C); mu=np.exp(mean)
    p=potential(n,E,{e:w[e]-mean+1e-9 for e in E})
    b={e:np.exp(rng.normal()) for e in E}; a={e:b[e]*np.exp(w[e]) for e in E}
    d=min(sum(b[e]*(mu-1)*min(1,np.exp(p[e[0]]-p[e[1]])) for e in E if e[0]==i) for i in range(n))
    s=run(n,E,a,b,rng.normal(size=n)*4-3,8/max(d,.05)); m=(s.y-p[:,None]).min(0)
    gain=np.diff(m)-d*np.diff(s.t); bad+=(gain.min()<-1e-5*(1+d*s.t[-1])); N+=1; ratio.append((m[-1]-m[0])/s.t[-1]/d)
print("1. every loop up:",N,"webs, broke the rate",bad,"times | real rate / promised: least",round(min(ratio),4),"median",round(np.median(ratio),2))

# 2. A single ring: only the product counts
wrong=0
for _ in range(400):
    n=int(rng.integers(2,9)); E=[(k,(k+1)%n) for k in range(n)]; w=rng.normal(size=n)*1.2; w+=(-w.sum()+rng.choice([-1,1])*rng.uniform(.3,1.5))/n
    b={E[k]:np.exp(rng.normal()*.7) for k in range(n)}; a={e:b[e]*np.exp(w[e[0]]) for e in E}
    M=lambda up,dn: max(np.linalg.eigvals(np.array([[-dn[i,(i+1)%n] if i==j else 0 for j in range(n)] for i in range(n)])+
        np.array([[up[i,j] if (i,j) in up else 0 for j in range(n)] for i in range(n)])).real)
    r=max(M(a,b),M(b,a)); s=run(n,E,a,b,rng.normal(size=n)*2,40/r+5); e=s.y[:,-1]
    wrong+= not (np.all(e*np.sign(w.sum())>0))
print("2. single rings: 400, product called the winner wrongly",wrong,"times")
for r12 in (.34,.36):
    n=12;E=[(k,(k+1)%n) for k in range(n)];b={e:1. for e in E};a={e:(1.1 if e[0]<11 else r12) for e in E}
    s=run(n,E,a,b,np.zeros(n),6000 if r12<.35 else 6000);print("   eleven arrows at 1.1, the twelfth at",r12,"-> product",round(1.1**11*r12,4),"| least and most log-odds at the end",s.y[:,-1].min().round(1),s.y[:,-1].max().round(1))

# 3. One bad loop, others slow: love can't finish. Two separate loops that disagree: neither ever wins
E=[(0,1),(1,0),(2,3),(3,2),(1,2),(3,0)]; r={(0,1):2,(1,0):2,(2,3):.5,(3,2):.5,(1,2):1,(3,0):1}
for eta in (.05,3.):
    b={e:(1. if e in E[:4] else eta) for e in E}; a={e:b[e]*r[e] for e in E}
    xs=[1/(1+np.exp(-run(4,E,a,b,L0,3000).y[:,-1])) for L0 in (np.full(4,-8.),np.full(4,8.))]
    print("3. two loops that disagree, bridge speed",eta,"-> love share from nearly none",xs[0].round(3),"and from nearly all",xs[1].round(3))

# 4. Least mending: the LP over loops against the circulation (flow) LP
worst=0
for _ in range(300):
    n=int(rng.integers(3,7)); E=web(n,.35); m=len(E); w=rng.normal(size=m)*1.; c=rng.uniform(.5,2,size=m); ix={e:k for k,e in enumerate(E)}
    C=loops(n,E); A=np.zeros((len(C),m)); 
    for q,cy in enumerate(C):
        for k in range(len(cy)): A[q,ix[cy[k],cy[(k+1)%len(cy)]]]+=1
    P=linprog(c,A_ub=-A,b_ub=A@w,bounds=[(0,None)]*m).fun
    B=np.zeros((n,m))
    for k,(i,j) in enumerate(E): B[i,k]+=1;B[j,k]-=1
    D=-linprog(w,A_eq=B,b_eq=np.zeros(n),bounds=[(0,ck) for ck in c]).fun; worst=max(worst,abs(P-D))
print("4. least mending: loops against flows, 300 webs, biggest difference",worst)

# 5. The start decides: ratios 3, 1/2, 1/3, 2, and only the speeds change
E=[(0,1),(1,0),(0,2),(2,0)]; r=dict(zip(E,(3,.5,1/3,2)))
for t in (.05,.12,.2,1/3,.5,.62,.75,2.):
    b=dict(zip(E,(t,*np.exp(rng.normal(size=1)),1.,*np.exp(rng.normal(size=1))))); a={e:b[e]*r[e] for e in E}
    got=[]; mid=1/6<t<2/3
    o=np.log(np.array([1,.5,2])*(2-3*t)/(6*t-1)) if mid else None
    for L0 in ((o-.1,o+.1) if mid else (np.full(3,-6.),np.full(3,6.))):
        e=run(3,E,a,b,L0,4000).y[:,-1]; got.append("love" if e.min()>3 else "hate" if e.max()<-3 else "neither")
    print("5. t =",round(t,3),"| start just below / above the ridge:" if mid else "| nearly all hate / nearly all love at the start:",got)
