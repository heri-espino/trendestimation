"""Deterministic algebra regression, not a performance experiment."""
import unittest
import numpy as np

def spectral(y, D, W, mu, lam):
    ev, E = np.linalg.eigh(W)
    P = (E * np.sqrt(ev)) @ E.T
    Pinv = (E / np.sqrt(ev)) @ E.T
    L = D @ Pinv
    U, sig, Vt = np.linalg.svd(L, full_matrices=False)
    V = Vt.T
    rho = sig**2
    w = lam*rho/(1+lam*rho)
    z = Vt @ (P @ y) - mu*(U.T @ np.ones(D.shape[0]))/sig
    tau = y-Pinv @ (V @ (w*z))
    K = np.eye(len(y))-(V*w)@V.T
    H = Pinv@K@P
    e = V@(w*z)
    return tau, H, K, e, w, z, V, rho

class WeightedIdentities(unittest.TestCase):
    def test_weighted_fit_trace_cv(self):
        y=np.array([0.,-2.,3.,1.,-.5,2.,1.,4.])
        for d in (1,2,3):
            D=np.diff(np.eye(len(y)),n=d,axis=0)
            Q=D.T@D
            weights=np.linspace(.4,2.1,len(y))
            W=np.diag(weights)
            for mu in (0.,.25):
                for lam in (.03,1.,40.):
                    tau,H,K,e,w,z,V,rho=spectral(y,D,W,mu,lam)
                    A=W+lam*Q
                    direct=np.linalg.solve(A,W@y+lam*mu*D.T@np.ones(D.shape[0]))
                    np.testing.assert_allclose(tau,direct,rtol=1e-10,atol=1e-10)
                    np.testing.assert_allclose(H,np.linalg.solve(A,W),atol=1e-10)
                    np.testing.assert_allclose(e,np.sqrt(weights)*(y-tau),atol=1e-10)
                    np.testing.assert_allclose(e@e,np.sum((w*z)**2),atol=1e-10)
                    np.testing.assert_allclose(1-np.diag(H),(V*V)@w,atol=1e-10)
                    self.assertAlmostEqual(np.trace(H),len(y)-w.sum())
                    for i in range(len(y)):
                        Wdel=W.copy()
                        Wdel[i,i]=0
                        td=np.linalg.solve(Wdel+lam*Q,Wdel@y+lam*mu*D.T@np.ones(D.shape[0]))
                        self.assertAlmostEqual(np.sqrt(weights[i])*(y[i]-td[i]),e[i]/(1-H[i,i]),places=8)
                    scaled=spectral(y,D,3*W,mu,3*lam)
                    np.testing.assert_allclose(tau,scaled[0],atol=1e-10)
                    np.testing.assert_allclose(w,scaled[4],atol=1e-10)
    def test_dense_spd_fit_not_diagonal_invariance(self):
        y=np.arange(6.)**.5
        D=np.diff(np.eye(6),n=2,axis=0)
        W=np.diag(np.linspace(.7,1.8,6))+.18*np.ones((6,6))
        mu=.2; lam=2.
        tau,H,K,e,w,z,V,rho=spectral(y,D,W,mu,lam)
        A=W+lam*D.T@D
        np.testing.assert_allclose(tau,np.linalg.solve(A,W@y+lam*mu*D.T@np.ones(4)),atol=1e-10)
        np.testing.assert_allclose(W@H,H.T@W,atol=1e-10)
        self.assertAlmostEqual(np.trace(H),np.trace(K))
        self.assertGreater(np.max(np.abs(np.diag(H)-np.diag(K))),1e-5)
        np.testing.assert_allclose(e@e,(y-tau)@W@(y-tau),atol=1e-10)

if __name__=="__main__":
    unittest.main()
