"""Check right-only formula and bounded smoothness endpoints against direct systems."""
import unittest
import numpy as np
from scipy.optimize import brentq

class RightSpectralSmoothness(unittest.TestCase):
    def test_right_only_reference_and_closed_interval(self):
        n=9
        y=np.array([.3,1.,-.2,2.,1.,4.,3.,2.,1.])
        for d in (1,2,3):
            D=np.diff(np.eye(n),n=d,axis=0)
            Q=D.T@D
            for weights in (np.ones(n),np.linspace(.5,2.,n)):
                P=np.sqrt(weights)
                W=np.diag(weights)
                L=D/P
                # NumPy returns both bases; this tests the right-only
                # mathematical representation, not backend speed.
                U,sigma,Vt=np.linalg.svd(L,full_matrices=False)
                V=Vt.T
                rho=sigma**2
                b=(Vt@(L.T@np.ones(n-d)))/rho
                np.testing.assert_allclose(b,(U.T@np.ones(n-d))/sigma,
                                           rtol=1e-10,atol=1e-10)
                for mu in (0.,.25):
                    z=Vt@(P*y)-mu*b
                    for s in (0.,.1,.5,.9,1.):
                        if s==0:
                            w=np.zeros(n-d)
                            direct=y
                        elif s==1:
                            w=np.ones(n-d)
                            # Weighted constrained solution via KKT.
                            KKT=np.block([[W,D.T],[D,np.zeros((n-d,n-d))]])
                            direct=np.linalg.solve(KKT,np.r_[W@y,mu*np.ones(n-d)])[:n]
                        else:
                            odds=s/(1-s)
                            lam=brentq(lambda x:np.mean(x*rho/(1+x*rho))-s,
                                       odds/rho.max(),odds/rho.min(),xtol=1e-13)
                            w=lam*rho/(1+lam*rho)
                            direct=np.linalg.solve(W+lam*Q,
                                W@y+lam*mu*D.T@np.ones(n-d))
                        tau=y-(V@(w*z))/P
                        np.testing.assert_allclose(tau,direct,rtol=1e-9,atol=1e-9)
                        self.assertAlmostEqual(w.mean(),s,places=10)
                        K=np.eye(n)-(V*w)@V.T
                        self.assertAlmostEqual(np.trace(K),n-(n-d)*s,places=10)
                        if s==1:
                            np.testing.assert_allclose(D@tau,mu,atol=1e-9)

if __name__=="__main__":
    unittest.main()
