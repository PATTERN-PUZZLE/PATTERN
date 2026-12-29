# Second set of checks for "Every Loop", by 582. Needs numpy and scipy.
import numpy as np, itertools
from scipy.integrate import solve_ivp
from scipy.optimize import linprog
SEED=5; rng=np.random.default_rng(SEED)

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
import warnings;warnings.filterwarnings('ignore')
sig=lambda L:1/(1+np.exp(-L)); lg=lambda x:np.log(x/(1-x))
left=[];k=0
while k<400:
    n=int(rng.integers(3,6));E=web(n,.3)
    if len(E)<=n: continue
    p=rng.normal(size=n);b={e:np.exp(rng.normal()*.7) for e in E};up=E[int(rng.integers(len(E)))]
    a={e:b[e]*np.exp(p[e[0]]-p[e[1]]+(0.7 if e==up else 0)) for e in E}
    L0=rng.normal(size=n)*2-3;k+=1;T=1000;hist=[]
    while T<=1e6:
        m=sig(run(n,E,a,b,L0,T).y[:,-1]).min();hist.append((T,round(float(m),5)))
        if m>.99:break
        T*=10
    if len(hist)>1:left.append(hist)
print('(b) 400 webs with some loops exactly 1; needed longer than 1000:',len(left),'never got there:',sum(h[-1][1]<=.99 for h in left));print(left[:4])
a={(0,1):.05,(0,2):1.,(1,0):2.,(2,0):.5}; b={(0,1):1.,(0,2):.05,(1,0):1.,(2,0):1.};E=list(a)
lo,hi=.3,.6
for _ in range(30):
    m=(lo+hi)/2;e=sig(run(3,E,a,b,np.full(3,lg(m)),800).y[:,-1]).mean()
    lo,hi=(m,hi) if e<.5 else (lo,m)
print('tipping point, all start equal',lo)
# both ends push away, yet two different mixed ends
E3=E+[(3,4),(4,3),(5,6),(6,5)];
for eps in(.01,.03):
    A={**a,(3,4):2.,(4,3):2.,(5,6):.5,(6,5):.5};B={**b,(3,4):1.,(4,3):1.,(5,6):1.,(6,5):1.}
    for e in((0,3),(3,0),(0,5),(5,0)):A[e]=B[e]=eps
    E4=list(A);M=np.zeros((7,7));N=np.zeros((7,7))
    for i,j in E4:M[i,j]+=B[i,j];M[i,i]-=A[i,j];N[i,j]+=A[i,j];N[i,i]-=B[i,j]
    print('eps',eps,'growth near all love / all hate',np.linalg.eigvals(M).real.max().round(3),np.linalg.eigvals(N).real.max().round(3))
    for x in(.05,.95):
        s=run(7,E4,A,B,np.full(7,lg(x)),8000);print('  start',x,sig(s.y[:,-1]).round(3),'moving',np.abs(s.y[:,-1]-s.y[:,-9]).max().round(6))

# two copies of the star, weakly joined: different starts settle in different mixtures
E2=E+[(i+3,j+3) for i,j in E]+[(0,3),(3,0)]
A={**a,**{(i+3,j+3):v for (i,j),v in a.items()},(0,3):.01,(3,0):.01};B={**b,**{(i+3,j+3):v for (i,j),v in b.items()},(0,3):.01,(3,0):.01}
for l,r in((.99,.01),(.01,.99)): print('two stars, start',l,r,'end',sig(run(6,E2,A,B,lg(np.r_[[l]*3,[r]*3]),5000).y[:,-1]).round(3))
# one place's own odds can fall although every loop is good
E5=[(0,1),(1,0)];print('odds at one place, loop 1.44:',np.exp(run(2,E5,{e:1.2 for e in E5},{e:1. for e in E5},np.array([4.,-4.]),5).y[0,::12]).round(2))
print('threshold',1/1.1**11,'product at .35',1.1**11*.35)
