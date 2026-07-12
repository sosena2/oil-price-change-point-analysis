# Brent Oil Price Change Point Analysis — Birhan Energies

## 1. Business Objective
Identify structural breaks in Brent crude oil prices (1987–2022) and associate them
with major geopolitical/economic events (OPEC decisions, conflicts, sanctions) to
support investment, policy, and operational decisions.

## 2. Analysis Workflow
1. **Data ingestion**: Load `BrentOilPrices.csv`, parse `Date` (mixed formats present
   in the raw file — parsed with `format="mixed"`), sort chronologically, set as index.
2. **Exploratory Data Analysis**:
   - Plot raw price series to spot visible regime shifts and volatility clusters.
   - Test stationarity (ADF test) on raw price vs. log returns.
   - Compute log returns: `log(P_t) - log(P_{t-1})`.
   - Plot log returns to check volatility clustering (ARCH effects).
3. **Event research**: Compile major events (OPEC decisions, wars, sanctions,
   financial shocks) into `key_events.csv` with approximate dates (see schema below).
4. **Bayesian Change Point Modeling (PyMC)**:
   - Discrete uniform prior on switch point `tau` over the time index.
   - Two regime means (`mu_1`, `mu_2`) with shared or regime-specific `sigma`.
   - `pm.math.switch` selects the active mean based on `tau`.
   - Likelihood: `pm.Normal` on log returns (or price) observed data.
   - Sample via MCMC (`pm.sample`).
5. **Diagnostics**: `az.summary` (r_hat ≈ 1.0), trace plots, posterior of `tau`.
6. **Interpretation**: Match posterior `tau` date(s) to `key_events.csv`; quantify
   mean shift (before → after, % change) with credible intervals.
7. **Reporting**: Communicate via blog-style report (Medium/PDF) + dashboard.

## 3. Event Dataset

A structured dataset of 16 major events affecting the oil market between 2008 and 2022
was compiled, spanning OPEC policy decisions, geopolitical conflicts, sanctions regimes,
and financial-market shocks. It is stored at `data/processed/key_events.csv` and is
consumed directly by the change point interpretation step (matching detected `tau`
dates against researched events) and by the Task 3 dashboard's `/api/events` endpoint.

### Schema

| Column       | Type   | Description                                                                                                    | Constraints |
|--------------|--------|------------------------------------------------------------------------------------------------------------------|-------------|
| `event_id`   | int    | Unique sequential identifier for the event                                                                       | Required, unique, > 0 |
| `date`       | date   | Approximate start date of the event, ISO format (`YYYY-MM-DD`)                                                   | Required, must parse as a valid date |
| `event_name` | string | Short human-readable name of the event                                                                           | Required, non-empty |
| `category`   | string | One of: `OPEC Policy`, `Geopolitical Conflict`, `Sanctions`, `Economic Shock`, `Market Extreme`, `Market Shift`   | Required, must be one of the defined categories |
| `description`| string | 1–2 sentence summary of the event and its market impact                                                          | Required, non-empty; commas inside text must be quoted per CSV convention |

**Row count:** 16 events (exceeds the 10–15 minimum specified in the brief).
**Date coverage:** 2008-07-11 to 2022-03-08.
**Category coverage:** OPEC Policy, Geopolitical Conflict, Sanctions, Economic Shock,
Market Extreme, and Market Shift — all four categories called out in the brief
(political decisions, conflicts, sanctions, OPEC policy) are represented.
**Known limitation:** dates are approximate "start" dates for multi-day/week events
(e.g., a war, a sanctions rollout, a gradual price collapse); actual market impact can
lag or lead the nominal event date by days to weeks. This is accounted for in Section 7
(Assumptions & Limitations) and in the interpretation step, which reports the nearest
events by day-distance rather than assuming an exact date match.

## 4. Communication Channels
- Internal: GitHub (code + issues/projects for task tracking), Slack #all-week10.
- External/stakeholder: Blog-style Medium report, interactive web dashboard
  (Flask + React), and slide summary for policymakers/investors.

## 5. Time Series Properties (informing modeling choices)
- **Trend**: Raw Brent price is non-stationary — long multi-year upward/downward
  trends (e.g., 2003–2008 supercycle, 2014–2016 collapse). Confirmed via ADF test
  (fail to reject unit root on raw price; observed statistic -1.99, p = 0.289).
- **Stationarity**: Log returns are approximately stationary (ADF rejects unit root;
  observed statistic -16.43, p ≈ 0.000), making them more appropriate for the
  Normal-likelihood change point model than raw prices, which violate the
  constant-variance assumption.
- **Volatility clustering**: Log return plots show periods of high volatility
  (2008 GFC, 2014–2016, 2020 COVID) clustered together — motivates considering
  a switch in variance (`sigma_1`, `sigma_2`) in addition to, or instead of, mean.

## 6. Change Point Models — Purpose & Expected Outputs
Change point models detect the point(s) in time where the statistical properties
of a series (mean, variance) shift abruptly, corresponding to structural breaks.
**Expected outputs**: posterior distribution over the switch date `tau`, posterior
distributions of before/after parameters (e.g., `mu_1`, `mu_2`), and derived
quantities like % change in mean price. **Limitations**: the model detects
*correlation in time*, not causation — a change point coinciding with an event
date is a hypothesis, not proof the event caused the shift; single change-point
models also can't detect multiple simultaneous breaks (needs multi-tau extensions).
Early runs on this dataset show a single-tau model struggling to converge cleanly
(spread posterior over `tau` rather than one sharp peak) — consistent with 35 years
of data containing multiple overlapping structural breaks rather than one.

## 7. Assumptions & Limitations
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
- Event dates in `key_events.csv` are approximate start dates and may not align
  exactly with the date a price shift becomes statistically detectable.

## 8. Codebase Structure
Core logic is factored into reusable modules under `src/` rather than kept inline
in the notebook, so the same functions can be imported by both the analysis
notebook and the Task 3 Flask backend:
- `src/data_loader.py` — loading and validating `BrentOilPrices.csv` and `key_events.csv`
  (file existence, required columns, date parsing, minimum row counts).
- `src/preprocessing.py` — log-return computation and ADF stationarity testing.
- `src/model.py` — PyMC model construction, MCMC sampling, convergence summary,
  change point extraction, and event matching.
- `src/plotting.py` — reusable price, log-return, and diagnostic plotting functions.

All loader and preprocessing functions raise explicit `FileNotFoundError`/`ValueError`
on missing files, missing columns, unparseable dates, or invalid inputs (e.g.,
non-positive prices), rather than failing with unhandled pandas/PyMC tracebacks.