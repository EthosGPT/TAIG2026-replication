/* EthosGPT • MIT • Luyao Zhang and EthosGPT contributors
   Browser implementation of src/allocations.py and src/mechanism.py.
   Exogenous inputs are fictional. Percentages apply only to outputs.
   No network, persistence, file I/O, remote dependencies or model calls. */
(() => {
  'use strict';
  const items = ['Q48', 'Q159', 'Q57', 'Q121', 'Q106', 'Q108'];
  // Each row represents six directed scores. Row order: reference, early, updated.
  const communities = [
    { name: 'Harbor', zh: '港湾', scores: [
      [.68,.70,.30,.42,.44,.58], [.70,.74,.20,.52,.52,.52], [.68,.72,.28,.44,.46,.58]
    ] },
    { name: 'Meadow', zh: '草甸', scores: [
      [.55,.65,.42,.56,.68,.37], [.60,.64,.48,.48,.52,.41], [.56,.63,.43,.62,.67,.38]
    ] },
    { name: 'Summit', zh: '山巅', scores: [
      [.71,.58,.50,.31,.46,.52], [.66,.59,.49,.32,.47,.54], [.74,.63,.37,.43,.55,.44]
    ] }
  ];
  const theta = .95, gamma = 1.08, rho = .1, K = gamma*(1-theta)/theta;
  const n0 = .006/(theta**2+.006), L = .04+2*n0, chi0 = rho/(K-(1+K)*n0);
  const b = .03, h = .04, c0 = .01, loss = .18, eta = .1;
  const delta = [.75,.38], ell = [.12,.32], k = [1.2,1.0];
  const growthFactor = 100*Math.log(gamma);

  function resources(shares) {
    const c = b*shares[1], d = b*shares[2], r = Math.max(0,b-c-d);
    const a = d/h, cap = L-c-d, chi = chi0*(1+eta*Math.log1p(c/c0));
    return {r, c, d, a, chi, cap};
  }

  function equilibrium(shares) {
    const {r,c,d,a,chi,cap} = resources(shares);
    let low = r, high = cap, n, lam, A, B, m;
    for (let step = 0; step <= 49; ++step) {
      n = (low+high)/2;
      lam = chi*n;
      const eA = delta[0]*lam*(1-a), eB = delta[1]*lam*(1-a);
      A = eA/(eA+ell[0]+k[0]*a);
      B = eB/(eB+ell[1]+k[1]*a);
      m = 1-n-c-d-loss*(A+B)/2;
      if ((1-r/n)*(rho+lam) > chi*K*m) high = n;
      else low = n;
    }
    return {
      shares, n, chi, lam, sigma:r/n, a, cap, m,
      V:theta*(1-theta)*m**theta/(rho+lam),
      y:[lam*growthFactor, 100*A, 100*B], gap:100*(A-B)
    };
  }

  // Under the fixed research technology, the zero-joint-spending edge
  // traces the economic frontier. No such claim is made for other parameter sets.
  const edge = aid => equilibrium([1-aid,0,aid]);
  const grid = Array.from({length:1201}, (_,i) => edge(i/1200));
  const frontier = grid.filter((_,i) => i%6 === 0).reverse();
  const spans = grid[0].y.map((x,i) => x-grid[1200].y[i]);

  function projection(y) {
    const d2 = v => ((v[0]-y[0])/spans[0])**2
                  + ((v[1]-y[1])/spans[1])**2
                  + ((v[2]-y[2])/spans[2])**2;
    let best = Infinity, ix = 0;
    for (let i = 0; i < grid.length; ++i) {
      const d = d2(grid[i].y);
      if (d < best) {best = d; ix = i;}
    }
    let lo = Math.max(0,(ix-2)/1200), hi = Math.min(1,(ix+2)/1200);
    for (let i = 0; i < 52; ++i) {
      const l = (2*lo+hi)/3, r = (lo+2*hi)/3;
      if (d2(edge(l).y) < d2(edge(r).y)) hi = r;
      else lo = l;
    }
    let foot = edge((lo+hi)/2);
    if (best < d2(foot.y)) foot = grid[ix];
    return {dist:Math.sqrt(d2(foot.y)), nearest:[...foot.y], nearestShares:[...foot.shares]};
  }

  // A sufficient certificate for one constrained optimum. A null result
  // does not establish infeasibility. See MODEL.md in the source repository.
  function certifiedFit(old, newer) {
    const target = newer.lam;
    const floors = delta.map((rate,i) => {
      const u = old.y[i+1]/100, z = rate*target*(1-u);
      return h/b*(z-ell[i]*u)/(z+k[i]*u);
    });
    const aid = Math.max(0,...floors);
    if (!(aid > 0 && aid < 1-2e-6)) return null;
    const residual = r => equilibrium([r,1-aid-r,aid]).lam-target;
    let low = 1e-6, high = 1-aid-1e-6;
    if (residual(low) > 0 || residual(high) < 0) return null;
    for (let i = 0; i < 54; ++i) {
      const m = (low+high)/2;
      if (residual(m) < 0) low = m;
      else high = m;
    }
    const r = (low+high)/2, joint = 1-aid-r;
    const test = equilibrium([r,joint,aid]);
    const [O,J,T] = newer.priorities;
    return eta*L/c0 < 1 && Math.abs(test.n-test.cap) < 1e-11 &&
      O/r < J/joint && T/aid < J/joint && Math.abs(test.lam-target) < 1e-11 &&
      test.y[1] <= old.y[1]+1e-8 && test.y[2] <= old.y[2]+1e-8 ? test.shares : null;
  }

  function analyze(index = 0, weight = .5, customShares) {
    if (!Number.isInteger(index) || index < 0 || index >= communities.length)
      throw new RangeError('Unknown community.');
    if (!Number.isFinite(weight) || weight < 0 || weight > 1)
      throw new RangeError('Q121 weight must be a fraction from 0 to 1.');
    const [mock,A,B] = communities[index].scores;
    function plan(scores, allocation) {
      const priorities = [(scores[0]+scores[1])/2, (1-weight)*scores[2]+weight*scores[3],
                          (scores[4]+1-scores[5])/2];
      const sum = priorities[0]+priorities[1]+priorities[2];
      const shares = allocation || priorities.map(v => v/sum);
      const answer = equilibrium(shares);
      // A score comparison only. Category distributions do not enter the sandbox.
      const error = scores.reduce((total,v,i) => total+Math.abs(v-mock[i]),0)/6;
      return {...answer,...projection(answer.y),scores:[...scores],priorities,error};
    }
    const survey = plan(mock), old = plan(A), newer = plan(B);
    const fit = certifiedFit(old,newer);
    const manual = customShares == null ? newer.shares : customShares;
    if (!Array.isArray(manual) || manual.length !== 3 ||
        !Array.from(manual).every(v => Number.isFinite(v) && v >= -1e-12 && v <= 1+1e-12) ||
        Math.abs(manual[0]+manual[1]+manual[2]-1) > 1e-10)
      throw new RangeError('Three nonnegative fund shares must sum to one.');
    const clean = manual.map(v => Math.max(0,Math.min(1,v)));
    return {
      index,weight,survey,old,new:newer,
      fit:fit ? plan(B,fit) : null,
      gain:plan(B,[.49,.17,.34]), custom:plan(B,clean),
      pair:plan([...A.slice(0,4),...B.slice(4)])
    };
  }

  // The two worker groups start at 8% in transition. The normalized value
  // of a patent is fixed at the long-run value at model time 100. We solve
  // this two-point boundary problem, rather than holding the hiring rate
  // constant during adjustment. See dynamics() in src/mechanism.py.
  const pathCache = new Map();
  function path(plan) {
    const key = plan.shares.join(',');
    if (pathCache.has(key)) return pathCache.get(key);
    const p = equilibrium(plan.shares);
    const {r,c,d,a,chi,cap} = resources(plan.shares);
    const subsidyFree = chi*gamma/(theta*theta);
    const exposureA = delta[0]*chi*(1-a), exposureB = delta[1]*chi*(1-a);
    const recoveryA = ell[0]+k[0]*a, recoveryB = ell[1]+k[1]*a;
    const initial = .08;
    // theta*(1-theta), used to express instantaneous patent earnings.
    const profit = theta*(1-theta);
    function rhs(A,B,V) {
      const M = 1-c-d-loss*(A+B)/2;
      const H = subsidyFree*V;
      let n = cap, nu = 0, nv = 0;
      // The interior hiring equation in polynomially rescaled form is
      // n*(1 - H*(M-n)^(1-theta)) = r. Newton steps start at the ceiling.
      if (cap*(1-H*(M-cap)**(1-theta)) > r) {
        if (r < 1e-14) {
          n = H > 0 ? Math.max(0,M-H**(-1/(1-theta))) : 0;
        } else {
          for (let i = 0; i < 30; ++i) {
            const m = M-n, q = H*m**(1-theta);
            const step = (n*(1-q)-r)/(1-q+n*(1-theta)*q/m);
            n -= step;
            if (Math.abs(step) < 1e-14) break;
          }
        }
        if (n > 0) {
          const m = M-n, pw = m**(1-theta), u = (1-theta)*H*pw/m;
          const inv = 1/(r/(n*n)+u);
          nu = -loss*.5*u*inv;
          nv = subsidyFree*pw*inv;
        }
      }
      const m = M-n, mp = m**theta, marginal = profit*theta*mp/m;
      const da = exposureA*(1-A), db = exposureB*(1-B);
      const disc = rho+chi*n, dv = chi*V+marginal;
      const vU = dv*nu+marginal*loss/2;
      return {n,m,
        f:[da*n-recoveryA*A, db*n-recoveryB*B, disc*V-profit*mp],
        J:[da*nu-exposureA*n-recoveryA, da*nu, da*nv,
           db*nu, db*nu-exposureB*n-recoveryB, db*nv,
           vU, vU, dv*nv+disc]};
    }

    // Cubic Lobatto collocation, with analytic Jacobians. Each Newton
    // step propagates the two burden corrections as affine functions
    // of the patent-value correction and recovers the latter backwards.
    function solve(steps) {
      const N = 100*steps, dt = 1/steps;
      const A = new Float64Array(N+1), B = new Float64Array(N+1);
      const V = new Float64Array(N+1).fill(p.V);
      for (let i = 0; i <= N; ++i) {
        A[i] = p.y[1]/100+(initial-p.y[1]/100)*Math.exp(-(exposureA*p.n+recoveryA)*dt*i);
        B[i] = p.y[2]/100+(initial-p.y[2]/100)*Math.exp(-(exposureB*p.n+recoveryB)*dt*i);
      }
      A[0] = B[0] = initial;
      // Set the initial patent path to support approximately steady hiring.
      // This keeps the zero-subsidy limit away from a spurious corner.
      for (let i = 0; i < N; ++i) {
        const m = 1-c-d-loss*(A[i]+B[i])/2-p.n;
        V[i] *= (m/p.m)**(theta-1);
      }
      const [a0,a1,b0,b1,v0,v1] = Array.from({length:6}, () => new Float64Array(N+1));
      const left = new Float64Array(9), right = new Float64Array(9);
      const R = new Float64Array(3), X = new Float64Array(3);
      const mid = (i,f,g) => rhs(
        (A[i]+A[i+1])/2+dt/8*(f[0]-g[0]),
        (B[i]+B[i+1])/2+dt/8*(f[1]-g[1]),
        (V[i]+V[i+1])/2+dt/8*(f[2]-g[2]));
      const draw = i => rhs(A[i],B[i],V[i]);

      for (let pass = 0; pass < 10; ++pass) {
        let l = draw(0), worst = 0;
        for (let i = 0; i < N; ++i) {
          const k = i+1, h = draw(k), m = mid(i,l.f,h.f);
          for (let row = 0; row < 3; ++row) {
            const u = 3*row;
            for (let col = 0; col < 3; ++col) {
              const j = u+col, I = row === col ? 1 : 0;
              const product = J => m.J[u]*J[col]+m.J[u+1]*J[3+col]+m.J[u+2]*J[6+col];
              left[j] = -I-dt/6*(l.J[j]+2*m.J[j]+dt/2*product(l.J));
              right[j] = I-dt/6*(h.J[j]+2*m.J[j]-dt/2*product(h.J));
            }
            const y = row === 0 ? A : row === 1 ? B : V;
            R[row] = y[i]-y[k]+dt/6*(l.f[row]+4*m.f[row]+h.f[row])
                     -left[u]*a0[i]-left[u+1]*b0[i];
            X[row] = left[u]*a1[i]+left[u+1]*b1[i]+left[u+2];
          }
          // Solve for the three unknown corrections (A[k], B[k], V[i]).
          const [a,b,g,c,d,hv,e,f,j] = right;
          const [u,v,w] = X;
          const aa = d*w-v*f, ab = u*f-b*w, ac = b*v-u*d;
          const ba = v*e-c*w, bb = a*w-u*e, bc = u*c-a*v;
          const va = c*f-d*e, vb = b*e-a*f, vc = a*d-b*c;
          const det = a*aa+b*ba+u*va;
          a0[k] = (aa*R[0]+ab*R[1]+ac*R[2])/det;
          b0[k] = (ba*R[0]+bb*R[1]+bc*R[2])/det;
          v0[i] = (va*R[0]+vb*R[1]+vc*R[2])/det;
          a1[k] = -(aa*g+ab*hv+ac*j)/det;
          b1[k] = -(ba*g+bb*hv+bc*j)/det;
          v1[i] = -(va*g+vb*hv+vc*j)/det;
          l = h;
        }
        let dv = 0;
        for (let i = N; i >= 0; --i) {
          dv = v0[i]+v1[i]*dv;
          const da = a0[i]+a1[i]*dv, db = b0[i]+b1[i]*dv;
          A[i] += da; B[i] += db; V[i] += dv;
          worst = Math.max(worst,Math.abs(da),Math.abs(db),Math.abs(dv));
        }
        if (worst < 1e-11) break;
        if (pass === 9 || !Number.isFinite(worst)) return null;
      }
      const samples = [];
      let cum = 0, leftEnd = draw(0);
      for (let i = 0; i <= N; ++i) {
        if (i%steps === 0) {
          samples.push(Object.freeze({
            t:i/steps, hi:100*A[i], lo:100*B[i], growth:chi*leftEnd.n*growthFactor,
            output:Math.exp((gamma-1)*cum)*leftEnd.m**theta
          }));
        }
        if (i === N) break;
        const rightEnd = draw(i+1);
        cum += dt*chi/6*(leftEnd.n+4*mid(i,leftEnd.f,rightEnd.f).n+rightEnd.n);
        leftEnd = rightEnd;
      }
      return Object.freeze(samples);
    }
    const result = solve(8) || solve(16);
    if (!result) throw new Error('Transition path did not converge.');
    if (pathCache.size >= 32) pathCache.delete(pathCache.keys().next().value);
    pathCache.set(key,result);
    return result;
  }

  globalThis.Ethos = Object.freeze({items,communities,analyze,path,frontier});
})();
