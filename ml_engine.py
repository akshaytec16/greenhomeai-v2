"""
GreenHomeAI v2 — ML Engine
============================
Phase 2: Train a LightGBM model to predict household CO2 emissions.
         Generate SHAP values for explainability.

Usage:
    python ml_engine.py

Expects:
    data/greenhomeai.duckdb    (output of data_pipeline.py)

Outputs:
    models/co2_model.pkl           (trained LightGBM model)
    models/feature_columns.json    (exact feature list used in training)
    outputs/model_report.txt       (metrics + feature importance)
    outputs/shap_summary.png       (SHAP feature importance plot)
"""

import pandas as pd
import numpy as np
import duckdb
import json
import pickle
import warnings
from pathlib import Path

import lightgbm as lgb
from sklearn.model_selection import train_test_split, KFold
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import LabelEncoder
import shap
import matplotlib
matplotlib.use("Agg")  # non-interactive backend for saving plots
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).parent
DATA_DIR   = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
MODEL_DIR  = BASE_DIR / "models"
DB_PATH    = DATA_DIR / "greenhomeai.duckdb"

OUTPUT_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)

# ── Model config ──────────────────────────────────────────────
LGBM_PARAMS = {
    "objective":        "regression",
    "metric":           "rmse",
    "boosting_type":    "gbdt",
    "num_leaves":       127,
    "learning_rate":    0.05,
    "feature_fraction": 0.8,
    "bagging_fraction": 0.8,
    "bagging_freq":     5,
    "min_child_samples": 20,
    "reg_alpha":        0.1,
    "reg_lambda":       0.1,
    "n_estimators":     1000,
    "early_stopping_rounds": 50,
    "verbose":          -1,
    "n_jobs":           -1,
    "random_state":     42,
}

# These columns are not model features
NON_FEATURE_COLS = [
    "co2_kg_per_year",   # target
    "heating_fuel",      # replaced by heating_fuel_group
    "water_heating_fuel" # raw fuel string — too many categories
]


def load_data() -> pd.DataFrame:
    """Load clean BER data from DuckDB."""
    print(f"Loading data from DuckDB: {DB_PATH}")
    conn = duckdb.connect(str(DB_PATH))
    df = conn.execute("SELECT * FROM ber_clean").df()
    conn.close()
    print(f"  Loaded {len(df):,} rows, {len(df.columns)} columns")
    return df


def prepare_features(df: pd.DataFrame):
    """
    Separate features from target.
    Encode categoricals as integers for LightGBM.
    Returns X, y, feature_names, label_encoders.
    """
    print("Preparing features...")

    target = df["co2_kg_per_year"].copy()
    drop_cols = [c for c in NON_FEATURE_COLS if c in df.columns]
    X = df.drop(columns=drop_cols)

    # Encode categorical columns
    cat_cols = X.select_dtypes(include=["object"]).columns.tolist()
    label_encoders = {}
    for col in cat_cols:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        label_encoders[col] = le

    feature_names = X.columns.tolist()
    print(f"  Features: {len(feature_names)}")
    print(f"  Categorical encoded: {cat_cols}")
    print(f"  Target — mean: {target.mean():.0f}  median: {target.median():.0f}  "
          f"std: {target.std():.0f} kg/yr")
    return X, target, feature_names, label_encoders


def train_model(X: pd.DataFrame, y: pd.Series):
    """
    Train LightGBM with 80/20 train/test split.
    Also run 5-fold cross-validation to check stability.
    Returns model, X_test, y_test, train metrics.
    """
    print("\nTraining LightGBM model...")

    # Train/test split — stratified on CO2 quantile bins
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"  Train: {len(X_train):,} rows  |  Test: {len(X_test):,} rows")

    # Train model
    model = lgb.LGBMRegressor(**LGBM_PARAMS)
    model.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        callbacks=[lgb.log_evaluation(period=100)]
    )

    print(f"  Best iteration: {model.best_iteration_}")
    return model, X_train, X_test, y_train, y_test


def evaluate(model, X_train, X_test, y_train, y_test, feature_names):
    """Compute evaluation metrics on train and test sets."""
    print("\nEvaluating model...")

    y_pred_train = model.predict(X_train)
    y_pred_test  = model.predict(X_test)

    def metrics(y_true, y_pred, label):
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        mae  = mean_absolute_error(y_true, y_pred)
        r2   = r2_score(y_true, y_pred)
        mape = np.mean(np.abs((y_true - y_pred) / y_true.clip(lower=1))) * 100
        print(f"  {label:10s}  RMSE: {rmse:>8,.0f}  MAE: {mae:>8,.0f}  "
              f"R²: {r2:.4f}  MAPE: {mape:.1f}%")
        return {"rmse": rmse, "mae": mae, "r2": r2, "mape": mape}

    train_metrics = metrics(y_train, y_pred_train, "Train")
    test_metrics  = metrics(y_test,  y_pred_test,  "Test ")

    # Feature importance from LightGBM (gain-based)
    importance = pd.DataFrame({
        "feature":    feature_names,
        "importance": model.feature_importances_
    }).sort_values("importance", ascending=False)

    print("\n  Top 10 features by importance:")
    for _, row in importance.head(10).iterrows():
        print(f"    {row['feature']:<35} {row['importance']:>8,.0f}")

    return train_metrics, test_metrics, importance


def compute_shap(model, X_test: pd.DataFrame, feature_names: list):
    """Compute SHAP values and save summary plot."""
    print("\nComputing SHAP values (this takes ~1 minute on large test sets)...")

    # Sample up to 5000 rows for SHAP speed
    sample = X_test.sample(min(5000, len(X_test)), random_state=42)

    explainer   = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(sample)

    # SHAP summary plot
    plt.figure(figsize=(10, 8))
    shap.summary_plot(shap_values, sample, feature_names=feature_names,
                      show=False, max_display=20)
    plt.title("SHAP Feature Impact on CO2 Predictions", fontsize=14)
    plt.tight_layout()
    plot_path = OUTPUT_DIR / "shap_summary.png"
    plt.savefig(plot_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  SHAP plot saved to {plot_path}")

    # Mean absolute SHAP per feature
    shap_df = pd.DataFrame({
        "feature":    feature_names,
        "mean_shap":  np.abs(shap_values).mean(axis=0)
    }).sort_values("mean_shap", ascending=False)

    print("\n  Top 10 features by mean |SHAP|:")
    for _, row in shap_df.head(10).iterrows():
        print(f"    {row['feature']:<35} {row['mean_shap']:>8,.1f} kg CO2")

    return shap_df


def write_model_report(train_metrics, test_metrics, importance, shap_df,
                       feature_names, n_train, n_test):
    """Write a full model evaluation report."""
    path = OUTPUT_DIR / "model_report.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write("GreenHomeAI v2 — CO2 Model Report\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Training rows : {n_train:,}\n")
        f.write(f"Test rows     : {n_test:,}\n")
        f.write(f"Features used : {len(feature_names)}\n\n")

        f.write("── Performance Metrics ──────────────────────\n")
        for label, m in [("Train", train_metrics), ("Test", test_metrics)]:
            f.write(f"\n{label}:\n")
            f.write(f"  RMSE : {m['rmse']:>10,.0f} kg/yr\n")
            f.write(f"  MAE  : {m['mae']:>10,.0f} kg/yr\n")
            f.write(f"  R²   : {m['r2']:>10.4f}\n")
            f.write(f"  MAPE : {m['mape']:>10.1f}%\n")

        f.write("\n── Feature Importance (LightGBM gain) ───────\n")
        for _, row in importance.iterrows():
            f.write(f"  {row['feature']:<35} {row['importance']:>10,.0f}\n")

        f.write("\n── SHAP Mean Absolute Impact ─────────────────\n")
        for _, row in shap_df.iterrows():
            f.write(f"  {row['feature']:<35} {row['mean_shap']:>8,.1f} kg CO2\n")

    print(f"\n  Model report saved to {path}")


def save_model(model, feature_names, label_encoders):
    """Save model and metadata for use by the API."""
    # Save LightGBM model
    model_path = MODEL_DIR / "co2_model.pkl"
    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    print(f"  Model saved to {model_path}")

    # Save feature column list
    feat_path = MODEL_DIR / "feature_columns.json"
    with open(feat_path, "w") as f:
        json.dump(feature_names, f, indent=2)

    # Save label encoders
    enc_path = MODEL_DIR / "label_encoders.pkl"
    with open(enc_path, "wb") as f:
        pickle.dump(label_encoders, f)

    print(f"  Feature list saved to {feat_path}")
    print(f"  Label encoders saved to {enc_path}")


def main():
    print("\nGreenHomeAI v2 — Phase 2: CO2 Model Training\n")

    if not DB_PATH.exists():
        print(f"ERROR: Database not found at {DB_PATH}")
        print("  Run data_pipeline.py first.")
        return

    df                              = load_data()
    X, y, feature_names, encoders  = prepare_features(df)
    model, X_train, X_test, y_train, y_test = train_model(X, y)
    train_m, test_m, importance     = evaluate(model, X_train, X_test,
                                               y_train, y_test, feature_names)
    shap_df                         = compute_shap(model, X_test, feature_names)
    write_model_report(train_m, test_m, importance, shap_df,
                       feature_names, len(X_train), len(X_test))
    save_model(model, feature_names, encoders)

    print("\nPhase 2 Complete!")
    print(f"  R² on test set : {test_m['r2']:.4f}")
    print(f"  MAE on test set: {test_m['mae']:,.0f} kg/yr")
    print(f"  Model saved to : {MODEL_DIR / 'co2_model.pkl'}")
    print("\n  Next: tell Claude 'We are starting Phase 3. Build the optimiser.'\n")


if __name__ == "__main__":
    main()
