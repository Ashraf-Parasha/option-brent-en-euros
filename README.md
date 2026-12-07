# Combien coûte une option sur le pétrole payée en euros ?

**Pétrole et change : prix d'une option d'achat sur le Brent exprimé en euros, par Monte-Carlo et Black-Scholes, et effet de la corrélation pétrole / dollar.**
Finance de marché · options · change · correction quanto · simulation Monte-Carlo · Python, NumPy, SciPy

![Prix de l'option selon la corrélation](figures/prix_selon_correlation.png)

📄 [Rapport PDF (6 pages)](rapport/rapport.pdf) · 🇬🇧 English version: [oil-fx-option-pricing](https://github.com/Ashraf-Parasha/oil-fx-option-pricing)

## Problématique

Une compagnie aérienne ou un raffineur européen paie son pétrole en dollars mais encaisse des euros : il porte à la fois
le risque du pétrole et celui du dollar. Pour se protéger, il peut acheter un call sur le prix du Brent converti en euros.
**Combien coûte cette option, et comment la corrélation entre le pétrole et le dollar modifie-t-elle son prix ?**

## Réponse en une ligne

Le call à la monnaie à six mois coûte **7,27 € par baril**, environ 10 % de son prix, et son prix varie de **−18 % à
+15 %** selon la corrélation : quand le pétrole monte pendant que le dollar baisse, le dollar sert de couverture naturelle.

## Méthode

- Le Brent en dollars et la valeur du dollar en euros sont deux mouvements browniens géométriques corrélés.
- Prix par Monte-Carlo (200 000 trajectoires) sous la probabilité risque neutre de l'euro, avec la correction quanto
  `- rho * sigma_petrole * sigma_change` sur la dérive du Brent.
- Vérification par Black-Scholes : le produit de deux lognormales est lognormal, de volatilité
  `sqrt(sigma_petrole^2 + sigma_change^2 + 2 * rho * sigma_petrole * sigma_change)`.

## Résultats

Paramètres illustratifs (non estimés sur des données de marché) : Brent à 80 USD, EUR/USD à 1,10, volatilités de 35 %
et 8 %, taux de 4 % (USD) et 2,5 % (EUR). Call à la monnaie, six mois. Graine 42.

| Corrélation | Volatilité en euros | Monte-Carlo (€) | Black-Scholes (€) | par rapport à rho = 0 |
|---|---|---|---|---|
| −0,8 | 29,00 % | 6,346 | 6,364 | −18,0 % |
| −0,5 | 31,76 % | 6,951 | 6,923 | −10,8 % |
| −0,3 | 33,48 % | 7,298 | 7,270 | −6,3 % |
| 0,0 | 35,90 % | 7,768 | 7,760 | 0,0 % |
| +0,3 | 38,17 % | 8,244 | 8,218 | +5,9 % |
| +0,5 | 39,61 % | 8,528 | 8,508 | +9,6 % |
| +0,8 | 41,68 % | 8,932 | 8,925 | +15,0 % |

Pour rho = −0,30, Monte-Carlo et Black-Scholes concordent à 0,13 % près. Une corrélation négative (pétrole en hausse,
dollar en baisse) fait du dollar une couverture naturelle partielle et abaisse le prix de l'option.

## Limites

- Paramètres illustratifs ; volatilité et corrélation constantes ; pas de sauts.
- Pétrole modélisé comme un actif au comptant, sans rendement d'opportunité (pas de courbe des contrats à terme).

## Reproduire

```bash
pip install -r requirements.txt
python option_brent_euros.py     # Monte-Carlo, Black-Scholes, balayage de la corrélation, figure
```

Rapport : `python rapport/donnees.py && cd rapport && pdflatex rapport.tex` (figures pgfplots, style commun `rapport-ash.sty`).

## Structure du dépôt

| Fichier | Rôle |
|---|---|
| `option_brent_euros.py` | Simulation corrélée, correction quanto, Black-Scholes, figure |
| `figures/prix_selon_correlation.png` | Prix de l'option selon la corrélation |
| `rapport/rapport.pdf`, `rapport/` | Rapport de 6 pages, sa source LaTeX et les données de ses figures |

---

Bilal Ashraf · Master Ingénierie Mathématique, Université Côte d'Azur
