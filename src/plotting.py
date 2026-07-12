"""Reusable plotting functions for price, returns, and model diagnostics."""
import matplotlib.pyplot as plt
import arviz as az


def plot_price_series(df, date_col="Date", price_col="price", title="Brent Crude Oil Price"):
    if date_col not in df.columns or price_col not in df.columns:
        raise ValueError(f"Expected columns '{date_col}' and '{price_col}' not found.")

    fig, ax = plt.subplots(figsize=(14, 5))
    ax.plot(df[date_col], df[price_col], color="steelblue", linewidth=0.8)
    ax.set_title(title)
    ax.set_xlabel("Date")
    ax.set_ylabel("USD per barrel")
    return fig


def plot_log_returns(df, date_col="Date", return_col="log_return", title="Log Returns — Volatility Clustering"):
    if date_col not in df.columns or return_col not in df.columns:
        raise ValueError(f"Expected columns '{date_col}' and '{return_col}' not found.")

    fig, ax = plt.subplots(figsize=(14, 4))
    ax.plot(df[date_col], df[return_col], color="darkorange", linewidth=0.6)
    ax.set_title(title)
    ax.set_xlabel("Date")
    ax.set_ylabel("Log return")
    return fig


def plot_tau_posterior(trace, title="Posterior distribution of tau"):
    tau_samples = trace.posterior["tau"].values.flatten()
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.hist(tau_samples, bins=50, color="teal")
    ax.set_title(title)
    return fig


def plot_convergence_trace(trace, var_names=("tau", "mu_1", "mu_2", "sigma")):
    return az.plot_trace(trace, var_names=list(var_names))