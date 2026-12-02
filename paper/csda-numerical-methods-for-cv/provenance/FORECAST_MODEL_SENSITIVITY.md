Forecast model-configuration sensitivity, reproducible specification:
- n=288, six sine cycles, period 48, seed 32.
- y_t=sin(2 pi t/48)+0.4 epsilon_t/sqrt(omega_t), epsilon iid N(0,1).
- omega=(1.5,1.0,0.5) on consecutive blocks of 96; mean one; W=diag(omega) is proportional to inverse noise covariance.
- H=8, delta=0.15, mu_d=delta/binom(H+d-1,d), d=1,2,3. These are predeclared sensitivity references, not estimated true means.
- Configurations: (d=1,mu1,I), (d=2,mu2,I), (d=3,mu3,I), (d=3,0,I), (d=3,mu3,diag(omega)).
- For each fixed configuration, use the 2001-point s grid, invert its own S_d(lambda;W), and choose the grid minimizer of its native weighted LOOCV. Report raw-unit deletion RMSE separately.
- Fit once at the selected s, continue by imposing D_d tau_future=mu. No future data, test set or forecast error.
- Renderer checks direct weighted normal equations, six deletion folds per selected model and the extended zero-fidelity normal equations. Unit tests additionally check every deletion index for small systems.
