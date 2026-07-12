"""Bayesian change point model construction, sampling, and interpretation."""
import numpy as np
import pandas as pd
import pymc as pm
import arviz as az
print(pm.__version__)

def build_change_point_model(y: np.ndarray) -> pm.Model:
    """Build a single-change-point model with a discrete uniform prior on tau.

    Raises:
        ValueError: if y is empty.
    """
    if len(y) == 0:
        raise ValueError("Input series 'y' is empty; cannot build model.")

    n = len(y)
    with pm.Model() as model:
        tau = pm.DiscreteUniform("tau", lower=0, upper=n - 1)
        mu_1 = pm.Normal("mu_1", mu=0, sigma=0.05)
        mu_2 = pm.Normal("mu_2", mu=0, sigma=0.05)
        sigma = pm.HalfNormal("sigma", sigma=0.05)

        idx = np.arange(n)
        mu = pm.math.switch(tau >= idx, mu_1, mu_2)
        pm.Normal("obs", mu=mu, sigma=sigma, observed=y)

    return model


def sample_model(model: pm.Model, draws: int = 2000, tune: int = 1500,
                  chains: int = 4, cores: int = 1, target_accept: float = 0.9,
                  seed: int = 42):
    """Run MCMC sampling with sane Windows-safe defaults.

    Raises:
        RuntimeError: if sampling fails, wrapping the original exception with context.
    """
    try:
        with model:
            trace = pm.sample(
                draws, tune=tune, chains=chains, cores=cores,
                target_accept=target_accept, random_seed=seed,
                return_inferencedata=True,
            )
        return trace
    except Exception as e:
        raise RuntimeError(f"MCMC sampling failed: {e}") from e


def summarize_trace(trace, var_names=("tau", "mu_1", "mu_2", "sigma")) -> pd.DataFrame:
    """Return convergence summary (r_hat, ess, etc.) for the given variables."""
    return az.summary(trace, var_names=list(var_names))


def get_change_point_date(trace, dates: pd.Series):
    """Extract the posterior median tau index and corresponding date.

    Raises:
        IndexError: if the resolved index falls outside the dates range.
    """
    tau_samples = trace.posterior["tau"].values.flatten()
    tau_mode = int(np.round(np.median(tau_samples)))

    if tau_mode < 0 or tau_mode >= len(dates):
        raise IndexError(f"Resolved tau index {tau_mode} is out of range for dates of length {len(dates)}.")

    return tau_mode, dates.iloc[tau_mode]


def match_nearest_events(events: pd.DataFrame, change_date, top_n: int = 3) -> pd.DataFrame:
    """Rank events by absolute day distance from a detected change point date."""
    events = events.copy()
    change_date_ts = pd.Timestamp(change_date)
    events["days_from_changepoint"] = (events["date"] - change_date_ts).dt.days
    return events.reindex(
        events["days_from_changepoint"].abs().sort_values().index
    ).head(top_n)