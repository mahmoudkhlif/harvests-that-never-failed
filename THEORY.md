# A small theory of filled-in harvests

Two explanations could make disasters vanish from a statistical file. Governments may stay silent when the news is bad. Or silence may be innocent, and the filling-in does the damage. The two make different predictions, so the data can choose.

## Setup

The change in a harvest in year $t$ is

$$g_t = \mu + \beta s_t + \varepsilon_t,$$

where $s_t = 1$ in a drought year and $\beta < 0$. The government reports ($r_t = 1$) or stays silent ($r_t = 0$). When it is silent, the agency publishes $\hat g$, its best guess from past harvests. It does not see this year's rain, so $\hat g = \mathbb{E}[g_t] = m$. The file therefore contains

$$z_t = r_t g_t + (1 - r_t)\, m .$$

Let $\rho = \Pr(r_t = 1)$ be the share reported.

## Proposition 1. Innocent silence still erases risk

Suppose silence is independent of the harvest and the weather. Then

1. the average is right: $\mathbb{E}[z] = m$;
2. the variance shrinks: $\operatorname{Var}(z) = \rho \operatorname{Var}(g)$;
3. for any collapse threshold $c$ below $m$, collapses are undercounted: $\Pr(z < c) = \rho \Pr(g < c)$;
4. the measured effect of drought is $\rho\beta$.

*Proof.* Condition on $r$. Given $r = 1$, $z = g$. Given $r = 0$, $z = m$, a constant. (1) $\rho m + (1-\rho) m = m$. (2) Both conditional means equal $m$, so only the within-group variance remains, $\rho \operatorname{Var}(g) + (1-\rho)\cdot 0$. (3) $m > c$, so filled-in years never count. (4) $\mathbb{E}[z \mid s=1] - \mathbb{E}[z \mid s=0] = \rho\beta$. $\blacksquare$

**Corollary.** Take two countries with the same true risk. The one that reports less looks safer.

A user who checks only totals and averages finds nothing wrong, by point 1. The error is entirely in the risk.

## Proposition 2. Strategic silence leaves a fingerprint

Now let the government choose. It gains from a harvest that looks good, reporting costs $k \ge 0$, and readers take the published number at face value. It reports when $g_t - k \ge m$, so it hides every bad year. Then

$$\Pr(r_t = 0 \mid s_t = 1) > \Pr(r_t = 0 \mid s_t = 0),$$

and the file's average is too high, $\mathbb{E}[z] > m$.

*Proof.* Silence occurs when $\varepsilon_t < m + k - \mu - \beta s_t$. Since $\beta < 0$, the cut-off is higher in a drought year, so silence is more likely whenever $\varepsilon$ has positive density there. In reported years $g_t \ge m + k$, and in silent years $z_t = m$, so the average exceeds $m$. $\blacksquare$

## Proposition 3. The filler removes the penalty for silence

In the classic disclosure argument (Grossman 1981, Milgrom 1981), readers treat silence as bad news. The government with the best hidden harvest then gains by revealing it, the next best follows, and as $k \to 0$ all but the worst report. That argument needs a reader who becomes suspicious. A file that replaces silence with $m$ is a reader who never does, so the pressure to report is gone. Laboratory evidence that people under-react to missing information is in Jin, Luca and Martin (2021).

Filling gaps therefore makes hiding *possible*. Whether governments use the opportunity is an empirical question.

## What the data say

| Prediction | Strategic silence | Innocent silence | Data |
|---|---|---|---|
| Drought raises the share of crops not reported | yes | no change | −0.6 points (s.e. 0.5) |
| The same, one year later | yes | no change | −0.7 points (s.e. 0.5) |
| Drought makes a government stop reporting a crop | yes | no change | −0.5 points (s.e. 0.4) |
| File's drought effect ÷ reported effect, all crops | depends on the harvest distribution | ρ = 0.72 | 0.76 |
| File's drought effect ÷ reported effect, cereals | depends on the harvest distribution | ρ = 0.87 | 0.91 |

In the same years, drought cuts the median harvest by 2.8% (s.e. 0.6), so the shock is real. An increase in silence larger than about 0.4 points in a drought year is outside the 95% interval.

The last two rows use no estimated parameter: ρ is a simple count. The data sit slightly above ρ for a known reason. Some gaps are filled with figures from other agencies, and those do contain droughts.

## Where the model is too simple

- The guess is not a constant. FAO's estimates move a little and do contain some collapses (3.5% of years, against 13.3% in reported figures).
- Silence and reporting differ between countries. The estimates remove fixed differences between crops, countries and years, and Proposition 1 then applies within each crop.
- Drought is one kind of bad news. Governments may still hide other kinds. The estimate for war is positive and imprecise (3.0 points, s.e. 2.5).

## References

- Grossman, S. (1981). The informational role of warranties and private disclosure about product quality. *Journal of Law and Economics* 24(3).
- Hollyer, J., Rosendorff, B. P. and Vreeland, J. (2018). *Information, Democracy, and Autocracy*. Cambridge University Press.
- Jin, G. Z., Luca, M. and Martin, D. (2021). Is no news (perceived as) bad news? *American Economic Journal: Microeconomics* 13(2), 141–173.
- Milgrom, P. (1981). Good news and bad news: representation theorems and applications. *Bell Journal of Economics* 12(2).
- Rubin, D. (1987). *Multiple Imputation for Nonresponse in Surveys*. Wiley.
