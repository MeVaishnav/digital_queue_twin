# ml/train_baseline.py
"""
Train a LightGBM nowcast model from the TimescaleDB agg_bucket table.
Saves a sklearn-compatible estimator to the path specified by environment
variable MODEL_PATH (default: ml/nowcast_lgb.pkl).
"""

import os
import sys
import pickle
import logging
from datetime import datetime
import pandas as pd
import numpy as np

# lightgbm and sklearn
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error

# DB
import psycopg2
from psycopg2.extras import RealDictCursor

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("train_baseline")

MODEL_PATH = os.getenv("MODEL_PATH", "ml/nowcast_lgb.pkl")
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    logger.error("DATABASE_URL environment variable is not set. Aborting.")
    sys.exit(1)


def fetch_data(limit: int = 200_000):
    """Fetch bucket rows and the next-minute target using SQL window function."""
    q = f"""
    SELECT
      location_id,
      bucket_ts,
      unique_devices,
      mean_rssi,
      accel_var,
      sound_energy,
      door_counts,
      counters_open,
      lead(unique_devices) OVER (PARTITION BY location_id ORDER BY bucket_ts) AS next_unique_devices
    FROM agg_bucket
    ORDER BY bucket_ts DESC
    LIMIT {limit};
    """
    logger.info("Connecting to DB to fetch data...")
    with psycopg2.connect(DATABASE_URL) as conn:
        df = pd.read_sql(q, conn, params=None)
    logger.info(f"Fetched {len(df)} rows from DB.")
    return df


def create_features(df: pd.DataFrame):
    """Create same feature vector layout expected by backend.build_feature_vector()."""
    if df.empty:
        return pd.DataFrame(), pd.Series(dtype=int)

    # Drop rows without a next-minute target
    df = df.dropna(subset=["next_unique_devices"]).copy()

    # --- Ensure bucket_ts is a timezone-aware datetime, then convert to naive UTC ---
    # This makes downstream .dt.hour and .dt.weekday behave consistently.
    df["bucket_ts"] = pd.to_datetime(df["bucket_ts"], utc=True)
    # Convert to naive UTC timestamps (remove tzinfo) so numpy/pandas comparisons are stable
    df["bucket_ts"] = df["bucket_ts"].dt.tz_convert("UTC").dt.tz_localize(None)

    # Feature engineering: fill missing numeric features with sensible defaults
    df["mean_rssi"] = df["mean_rssi"].fillna(-60.0)
    df["accel_var"] = df["accel_var"].fillna(0.0)
    df["sound_energy"] = df["sound_energy"].fillna(0.0)
    df["door_counts"] = df["door_counts"].fillna(0)
    df["counters_open"] = df["counters_open"].apply(lambda x: int(x) if pd.notnull(x) and int(x) > 0 else 1)

    # Time features
    df["hour"] = df["bucket_ts"].dt.hour.astype(int)
    df["dow"] = df["bucket_ts"].dt.weekday.astype(int)

    feature_cols = [
        "unique_devices",
        "mean_rssi",
        "accel_var",
        "sound_energy",
        "door_counts",
        "counters_open",
        "hour",
        "dow",
    ]

    X = df[feature_cols].copy()
    y = df["next_unique_devices"].astype(int).copy()

    logger.info(f"Features shape: {X.shape}; target shape: {y.shape}")
    return X, y



def train_and_save(X, y, model_path=MODEL_PATH):
    if X.empty:
        logger.error("Empty training data. Nothing to train.")
        return None

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    params = {
        "objective": "regression_l1",
        "metric": "l1",
        "n_estimators": 300,
        "learning_rate": 0.05,
        "random_state": 42,
        "n_jobs": -1,
        "verbosity": -1,
    }

    logger.info("Training LightGBM model...")
    model = lgb.LGBMRegressor(**params)

    # Try early stopping if supported, otherwise fall back
    try:
        model.fit(
            X_train,
            y_train,
            eval_set=[(X_test, y_test)],
            early_stopping_rounds=30,
            verbose=False,
        )
    except TypeError:
        logger.warning("LightGBM fit() does not accept early_stopping_rounds on this build — falling back to simple fit().")
        model.fit(X_train, y_train)

    logger.info("Predicting on test set...")
    y_pred = model.predict(X_test)
    y_pred = np.clip(np.round(y_pred), a_min=0, a_max=None).astype(int)

    mae = mean_absolute_error(y_test, y_pred)
    # Compute RMSE compatibly (no 'squared' kwarg)
    from math import sqrt
    rmse = sqrt(mean_squared_error(y_test, y_pred))

    logger.info(f"Model MAE: {mae:.3f}, RMSE: {rmse:.3f}")

    # attach a simple version attribute
    try:
        model.version = f"lgb_{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}"
    except Exception:
        pass

    os.makedirs(os.path.dirname(model_path) or ".", exist_ok=True)
    with open(model_path, "wb") as f:
        pickle.dump(model, f)

    logger.info(f"Saved model to {model_path}")
    return model



def main():
    df = fetch_data(limit=200000)
    X, y = create_features(df)
    model = train_and_save(X, y)
    if model is None:
        logger.error("Model training failed or produced no model.")
        sys.exit(2)


if __name__ == "__main__":
    main()
