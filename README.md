# Brent Oil Price Change Point Analysis — Birhan Energies

## 1. Business Objective
Identify structural breaks in Brent crude oil prices (1987–2022) and associate them
with major geopolitical/economic events (OPEC decisions, conflicts, sanctions) to
support investment, policy, and operational decisions.

## 2. Analysis Workflow
1. **Data ingestion**: Load `BrentOilPrices.csv`, parse `Date` (format `%d-%b-%y`),
   sort chronologically, set as index.
2. **Exploratory Data Analysis**:
   - Plot raw price series to spot visible regime shifts and volatility clusters.
   - Test stationarity (ADF test) on raw price vs. log returns.
   - Compute log returns: `log(P_t) - log(P_{t-1})`.
   - Plot log returns to check volatility clustering (ARCH effects).
3. **Event research**: Compile 15-16 major events (OPEC decisions, wars, sanctions,
   financial shocks) into `key_events.csv` with approximate dates.
4. **Bayesian Change Point Modeling (PyMC)**:
   - Discrete uniform prior on switch point `tau` over the time index.
   - Two regime means (`mu_1`, `mu_2`) with shared or regime-specific `sigma`.
   - `pm.math.switch` selects the active mean based on `tau`.
   - Likelihood: `pm.Normal` on log returns (or price) observed data.
   - Sample via NUTS (`pm.sample`).
5. **Diagnostics**: `az.summary` (r_hat ≈ 1.0), trace plots, posterior of `tau`.
6. **Interpretation**: Match posterior `tau` date(s) to `key_events.csv`; quantify
   mean shift (before → after, % change) with credible intervals.
7. **Reporting**: Communicate via blog-style report (Medium/PDF) + dashboard.

## 3. Communication Channels
- Internal: GitHub (code + issues/projects for task tracking), Slack #all-week10.
- External/stakeholder: Blog-style Medium report, interactive web dashboard
  (Flask + React), and slide summary for policymakers/investors.

## 4. Time Series Properties (informing modeling choices)
- **Trend**: Raw Brent price is non-stationary — long multi-year upward/downward
  trends (e.g., 2003–2008 supercycle, 2014–2016 collapse). Confirmed via ADF test
  (fail to reject unit root on raw price).
- **Stationarity**: Log returns are approximately stationary (ADF rejects unit root),
  making them more appropriate for the Normal-likelihood change point model than
  raw prices, which violate the constant-variance assumption.
- **Volatility clustering**: Log return plots show periods of high volatility
  (2008 GFC, 2014–2016, 2020 COVID) clustered together — motivates considering
  a switch in variance (`sigma_1`, `sigma_2`) in addition to, or instead of, mean.

## 5. Change Point Models — Purpose & Expected Outputs
Change point models detect the point(s) in time where the statistical properties
of a series (mean, variance) shift abruptly, corresponding to structural breaks.
**Expected outputs**: posterior distribution over the switch date `tau`, posterior
distributions of before/after parameters (e.g., `mu_1`, `mu_2`), and derived
quantities like % change in mean price. **Limitations**: the model detects
*correlation in time*, not causation — a change point coinciding with an event
date is a hypothesis, not proof the event caused the shift; single change-point
models also can't detect multiple simultaneous breaks (needs multi-tau extensions).

## 6. Assumptions & Limitations
- We assume the compiled event list is reasonably complete for major shocks;
  smaller/regional events are not exhaustively captured.
- We assume a single dominant change point per model run for the core analysis;
  in reality prices have many overlapping structural breaks (extension: multiple
  change points).
- **Correlation vs. causation**: A detected change point occurring near an event
  date does not prove the event caused the shift. Oil prices are driven by many
  simultaneous factors (demand, currency, speculation, other concurrent events).
  We treat event association as a plausible hypothesis supported by timing,
  not a causal claim, and avoid language implying proven causality.
- Log-return based models assume approximately constant variance within each
  regime — an approximation, not literally true given volatility clustering.
- Data granularity is daily close price only; no volume, no macro covariates
  (GDP, inflation, FX) in the core model — flagged as future work.