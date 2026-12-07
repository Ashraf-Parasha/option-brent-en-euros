"""
Prix d'une option d'achat sur le Brent exprimé en euros.

Un acheteur européen (compagnie aérienne, raffineur) paie son pétrole en
dollars mais encaisse des euros : il porte deux risques à la fois, le prix
du pétrole et le dollar.

    Brent_EUR(t) = Brent_USD(t) * Z(t),      Z = valeur de 1 USD en euros

Brent_USD et Z sont deux mouvements browniens géométriques corrélés. Le call
sur Brent_EUR est évalué par Monte-Carlo et vérifié par Black-Scholes, car le
produit de deux lognormales est lognormal, de volatilité

    sigma_EUR = sqrt(sigma_petrole^2 + sigma_change^2 + 2 * rho * sigma_petrole * sigma_change)

Usage :  python option_brent_euros.py
"""
import os

import numpy as np
from scipy.stats import norm
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# -------------------------------------------------- paramètres illustratifs
BRENT_USD = 80.0          # Brent au comptant, dollars par baril
EURUSD = 1.10             # dollars pour un euro  ->  Z0 = 1 / EURUSD
SIGMA_PETROLE = 0.35      # volatilité annuelle du Brent en dollars
SIGMA_CHANGE = 0.08       # volatilité annuelle du dollar contre l'euro
RHO = -0.30               # corrélation entre le Brent (en dollars) et la valeur du dollar
R_USD, R_EUR = 0.040, 0.025
MATURITE = 0.5            # 6 mois
N_TRAJ = 200_000
GRAINE = 42


def call_black_scholes(spot, strike, taux, sigma, maturite):
    """Prix Black-Scholes d'un call européen (sans dividende)."""
    d1 = (np.log(spot / strike) + (taux + 0.5 * sigma**2) * maturite) / (sigma * np.sqrt(maturite))
    d2 = d1 - sigma * np.sqrt(maturite)
    return spot * norm.cdf(d1) - strike * np.exp(-taux * maturite) * norm.cdf(d2)


def sigma_eur(rho):
    """Volatilité du prix du Brent exprimé en euros."""
    return np.sqrt(SIGMA_PETROLE**2 + SIGMA_CHANGE**2 + 2 * rho * SIGMA_PETROLE * SIGMA_CHANGE)


def call_monte_carlo(strike_eur, rho, rng):
    """Prix Monte-Carlo en euros d'un call sur Brent_EUR. Renvoie (prix, erreur type).

    Simulation sous la probabilité risque neutre de l'euro :
      - Z (un dollar vu d'Europe) dérive au taux r_eur - r_usd ;
      - Brent_USD dérive à r_usd - rho * sigma_petrole * sigma_change (correction quanto),
    de sorte que Brent_EUR = Brent_USD * Z dérive à r_eur, comme tout actif coté en euros.
    """
    t = MATURITE
    z1 = rng.standard_normal(N_TRAJ)
    z2 = rho * z1 + np.sqrt(1 - rho**2) * rng.standard_normal(N_TRAJ)   # chocs corrélés

    derive_petrole = R_USD - rho * SIGMA_PETROLE * SIGMA_CHANGE
    petrole = BRENT_USD * np.exp((derive_petrole - 0.5 * SIGMA_PETROLE**2) * t
                                 + SIGMA_PETROLE * np.sqrt(t) * z1)
    change = (1 / EURUSD) * np.exp((R_EUR - R_USD - 0.5 * SIGMA_CHANGE**2) * t
                                   + SIGMA_CHANGE * np.sqrt(t) * z2)

    gain = np.exp(-R_EUR * t) * np.maximum(petrole * change - strike_eur, 0.0)
    return gain.mean(), gain.std(ddof=1) / np.sqrt(N_TRAJ)


def main():
    rng = np.random.default_rng(GRAINE)
    spot_eur = BRENT_USD / EURUSD
    strike = round(spot_eur, 2)                      # call à la monnaie, en euros
    print(f"Brent = {BRENT_USD:.2f} USD = {spot_eur:.2f} EUR   strike = {strike:.2f} EUR   T = {MATURITE} an")

    mc, et = call_monte_carlo(strike, RHO, rng)
    bs = call_black_scholes(spot_eur, strike, R_EUR, sigma_eur(RHO), MATURITE)
    print(f"\nrho = {RHO:+.2f}   volatilité du Brent en euros = {sigma_eur(RHO):.2%}")
    print(f"Monte-Carlo   = {mc:.4f} EUR  (erreur type {et:.4f})")
    print(f"Black-Scholes = {bs:.4f} EUR  (écart {abs(mc - bs) / bs:.2%})")

    print("\n--- Effet de la corrélation pétrole / dollar ---")
    rhos = np.array([-0.8, -0.5, -0.3, 0.0, 0.3, 0.5, 0.8])
    reference = call_black_scholes(spot_eur, strike, R_EUR, sigma_eur(0.0), MATURITE)
    prix_mc, prix_bs = [], []
    for rho in rhos:
        p_mc, _ = call_monte_carlo(strike, rho, rng)
        p_bs = call_black_scholes(spot_eur, strike, R_EUR, sigma_eur(rho), MATURITE)
        prix_mc.append(p_mc)
        prix_bs.append(p_bs)
        print(f"rho = {rho:+.1f}   vol EUR = {sigma_eur(rho):6.2%}   MC = {p_mc:6.3f}   "
              f"BS = {p_bs:6.3f}   par rapport à rho=0 : {p_bs / reference - 1:+6.1%}")

    fin = np.linspace(-0.9, 0.9, 50)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(fin, [call_black_scholes(spot_eur, strike, R_EUR, sigma_eur(r), MATURITE) for r in fin],
            color="#1F5A8C", lw=2, label="Black-Scholes (formule fermée)")
    ax.scatter(rhos, prix_mc, color="#D9822B", zorder=3, label="Monte-Carlo")
    ax.set_xlabel("Corrélation entre le Brent (en dollars) et le dollar")
    ax.set_ylabel("Prix du call (euros par baril)")
    ax.set_title("Call à la monnaie à 6 mois sur le Brent en euros")
    ax.legend()
    fig.tight_layout()
    os.makedirs("figures", exist_ok=True)
    fig.savefig("figures/prix_selon_correlation.png", dpi=150)
    print("\nFigure enregistrée : figures/prix_selon_correlation.png")


if __name__ == "__main__":
    main()
