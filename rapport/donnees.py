"""Données des figures du rapport (pgfplots). Reprend option_brent_euros.py sans le modifier.
Usage : python rapport/donnees.py (depuis la racine du dépôt)."""
import os, sys
import numpy as np
ici = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ici))
import option_brent_euros as o

out = os.path.join(ici, "donnees"); os.makedirs(out, exist_ok=True)
spot = o.BRENT_USD / o.EURUSD; k = round(spot, 2)
rng = np.random.default_rng(o.GRAINE)
o.call_monte_carlo(k, o.RHO, rng)                 # même suite aléatoire que le script
with open(os.path.join(out, "mc.dat"), "w") as f:
    f.write("rho mc et\n")
    for rho in [-0.8, -0.5, -0.3, 0.0, 0.3, 0.5, 0.8]:
        p, e = o.call_monte_carlo(k, rho, rng)
        f.write(f"{rho} {p:.4f} {e:.4f}\n")
with open(os.path.join(out, "bs.dat"), "w") as f:
    f.write("rho bs vol\n")
    for rho in np.linspace(-0.9, 0.9, 37):
        f.write(f"{rho:.3f} {o.call_black_scholes(spot, k, o.R_EUR, o.sigma_eur(rho), o.MATURITE):.4f} {o.sigma_eur(rho)*100:.3f}\n")
# Distribution du Brent en euros à 6 mois (rho = -0.3), histogramme
rng = np.random.default_rng(1)
t = o.MATURITE; z1 = rng.standard_normal(o.N_TRAJ); z2 = o.RHO*z1 + np.sqrt(1-o.RHO**2)*rng.standard_normal(o.N_TRAJ)
pet = o.BRENT_USD*np.exp((o.R_USD - o.RHO*o.SIGMA_PETROLE*o.SIGMA_CHANGE - 0.5*o.SIGMA_PETROLE**2)*t + o.SIGMA_PETROLE*np.sqrt(t)*z1)
chg = (1/o.EURUSD)*np.exp((o.R_EUR-o.R_USD-0.5*o.SIGMA_CHANGE**2)*t + o.SIGMA_CHANGE*np.sqrt(t)*z2)
y = pet*chg
h, b = np.histogram(y, bins=60, range=(20, 160), density=True)
with open(os.path.join(out, "distribution.dat"), "w") as f:
    f.write("x d\n" + "".join(f"{(b[i]+b[i+1])/2:.2f} {h[i]:.6f}\n" for i in range(len(h))))
print("P(Y>K)", (y > k).mean(), "moyenne actualisée", np.exp(-o.R_EUR*t)*y.mean(), "spot", spot)
