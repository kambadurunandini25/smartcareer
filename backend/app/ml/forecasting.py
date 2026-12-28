"""
Demand forecasting with REAL model selection and back-testing.

For every series (a job role's or a skill's monthly demand) we:
  1. train 3 candidate models: Linear trend, Ridge + yearly seasonality, Damped Holt smoothing
  2. back-test them with a rolling origin (train on the past, predict the next 6 months, 3 times)
  3. pick the model with the lowest RMSE and refit it on all data
  4. forecast 36 months ahead with an approximate 80% interval and a soft saturation cap (demand cannot grow forever)

Metrics: MAE, RMSE and MAPE (%). Data is simulated, so these show the METHOD works, not real-world accuracy.
FUTURE: add ARIMA / Prophet / LSTM as extra candidates in CANDIDATES - the selection code stays the same.
"""
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge

TEST_WINDOW = 6
MIN_MONTHS = 12          # below this there is not enough history to back-test a forecast


def _month_of_year(labels):
    return np.array([int(l.split("-")[1]) for l in labels])


def _next_labels(last_label: str, n: int):
    y, m = map(int, last_label.split("-"))
    out = []
    for _ in range(n):
        m += 1
        if m == 13:
            y, m = y + 1, 1
        out.append(f"{y}-{m:02d}")
    return out


# ---------- candidate models: fn(train_y, train_labels, future_labels) -> predictions ----------
def linear_trend(y, labels, future):
    X = np.arange(len(y)).reshape(-1, 1)
    model = LinearRegression().fit(X, y)
    return model.predict(np.arange(len(y), len(y) + len(future)).reshape(-1, 1))


def _season_features(start_idx, labels):
    t = np.arange(start_idx, start_idx + len(labels)).reshape(-1, 1) / 36.0
    moy = _month_of_year(labels)
    dummies = np.stack([(moy == m).astype(float) for m in range(1, 12)], axis=1)
    return np.hstack([t, dummies])


def ridge_seasonal(y, labels, future):
    model = Ridge(alpha=0.3).fit(_season_features(0, labels), y)
    return model.predict(_season_features(len(y), future))


def holt_damped(y, labels, future):
    best = None
    for alpha in (0.2, 0.4, 0.6, 0.8):
        for beta in (0.05, 0.1, 0.2):
            for phi in (0.9, 0.98):
                level, trend, sse = y[0], y[1] - y[0], 0.0
                for v in y[1:]:
                    pred = level + phi * trend
                    sse += (v - pred) ** 2
                    new_level = alpha * v + (1 - alpha) * pred
                    trend = beta * (new_level - level) + (1 - beta) * phi * trend
                    level = new_level
                if best is None or sse < best[0]:
                    best = (sse, level, trend, phi)
    _, level, trend, phi = best
    h = np.arange(1, len(future) + 1)
    damp = np.cumsum(phi ** h)
    return level + damp * trend


CANDIDATES = {
    "Linear trend": linear_trend,
    "Ridge + seasonality": ridge_seasonal,
    "Damped Holt smoothing": holt_damped,
}


def saturate(v):
    """Soft market-saturation cap: demand above 85 grows more and more slowly and never exceeds 100."""
    v = np.clip(np.asarray(v, dtype=float), 0, None)
    return np.where(v <= 85, v, 85 + 15 * np.tanh((v - 85) / 15))


def _metrics(actual, pred):
    err = pred - actual
    return dict(mae=float(np.mean(np.abs(err))), rmse=float(np.sqrt(np.mean(err ** 2))),
                mape=float(np.mean(np.abs(err) / np.maximum(actual, 1)) * 100))


def forecast_series(name: str, months: list[str], values: list[float], horizon: int = 36, cap: bool = True) -> dict:
    """cap=True: values are a 0-100 demand index (soft saturation).  cap=False: values are raw counts (only >= 0)."""
    fix = saturate if cap else (lambda v: np.maximum(np.asarray(v, dtype=float), 0))
    y = np.array(values, dtype=float)
    n = len(y)
    if n < MIN_MONTHS:
        raise ValueError(f"Need at least {MIN_MONTHS} months of history (found {n}).")
    # long histories: 3 back-test folds x 6 months; shorter histories: fewer / smaller folds
    window = TEST_WINDOW if n >= 24 else 3
    n_folds = 3 if n >= 30 else 2 if n >= 24 else 1
    origins = [n - (n_folds - i) * window for i in range(n_folds)]

    scores, last_fold = {}, {}
    for model_name, fn in CANDIDATES.items():
        folds = []
        for o in origins:
            pred = fix(fn(y[:o], months[:o], months[o:o + window]))
            folds.append(_metrics(y[o:o + window], pred))
            last_pred = pred
        scores[model_name] = {k: round(float(np.mean([f[k] for f in folds])), 3) for k in ("mae", "rmse", "mape")}
        last_fold[model_name] = last_pred

    best = min(scores, key=lambda m: scores[m]["rmse"])
    future_labels = _next_labels(months[-1], horizon)
    pred = fix(CANDIDATES[best](y, months, future_labels))
    sigma = scores[best]["rmse"] * np.sqrt(1 + np.arange(1, horizon + 1) / 6)
    forecast = [dict(month=future_labels[i], value=round(float(pred[i]), 1),
                     lo=round(float(max(0, pred[i] - 1.28 * sigma[i])), 1),
                     hi=round(float(min(100, pred[i] + 1.28 * sigma[i]) if cap else pred[i] + 1.28 * sigma[i]), 1)) for i in range(horizon)]

    current = float(y[-12:].mean())
    yearly = [dict(year=2027 + i, demand=round(float(pred[i * 12:(i + 1) * 12].mean()), 1)) for i in range(max(1, horizon // 12))]
    split = origins[-1]
    return dict(
        name=name, best_model=best, candidates=[dict(model=m, **s) for m, s in scores.items()],
        backtest=dict(months=months[split:], actual=[round(float(v), 1) for v in y[split:]],
                      predicted=[round(float(v), 1) for v in last_fold[best]]),
        history=dict(months=months, demand=[round(float(v), 1) for v in y]),
        forecast=forecast, current=round(current, 1), yearly=yearly,
        change_pct=round((yearly[-1]["demand"] - current) / current * 100, 1),
        next_12m_change_pct=round((yearly[0]["demand"] - current) / current * 100, 1),
    )
