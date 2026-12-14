"""Les trois modèles comparés dans les notebooks, construits avec leurs réglages de départ.

Reprend `make_model` et `fit` de `tuning-optuna.ipynb` (section 2) : les réglages passés en paramètre remplacent
ceux de `DEFAULTS`, fixés à la main dans `machine-learning.ipynb`.
"""

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

LABELS = {"logreg": "régression logistique", "random_forest": "Random Forest", "xgboost": "XGBoost"}
DEFAULTS = {
    "logreg": {"C": 1.0, "l1_ratio": 0},
    "random_forest": {"min_samples_leaf": 20, "max_features": "sqrt", "max_depth": None},
    "xgboost": {"learning_rate": 0.03, "max_depth": 6, "min_child_weight": 100,
                "subsample": 0.8, "colsample_bytree": 0.8},
}


def make_model(kind: str, seed: int = 42, scale_pos_weight: float = 1.0, **params):
    """Modèle non entraîné : réglages de départ de `kind`, remplacés par `params`."""
    if kind not in DEFAULTS:
        raise ValueError(f"Modèle inconnu {kind!r} : choisir parmi {', '.join(DEFAULTS)}")
    params = DEFAULTS[kind] | params
    if kind == "logreg":
        return Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(class_weight="balanced", solver="liblinear", max_iter=3000, **params)),
        ])
    if kind == "random_forest":
        return RandomForestClassifier(n_estimators=300, class_weight="balanced_subsample",
                                      random_state=seed, n_jobs=-1, **params)
    # 2 000 arbres au plus : l'arrêt précoce sur la validation choisit le nombre utile
    return XGBClassifier(n_estimators=2000, scale_pos_weight=scale_pos_weight, eval_metric="aucpr",
                         early_stopping_rounds=100, random_state=seed, n_jobs=-1, **params)


def fit(kind: str, X_train: pd.DataFrame, y_train: pd.Series, X_valid: pd.DataFrame | None = None,
        y_valid: pd.Series | None = None, seed: int = 42, **params):
    """Entraîne `kind` sur le train. XGBoost compense le déséquilibre par `scale_pos_weight` (calculé sur le train)
    et s'arrête quand la PR-AUC ne progresse plus sur (`X_valid`, `y_valid`), obligatoires pour lui."""
    if kind != "xgboost":
        return make_model(kind, seed, **params).fit(X_train, y_train)
    if X_valid is None or y_valid is None:
        raise ValueError("XGBoost a besoin d'une validation pour l'arrêt précoce")
    scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
    model = make_model(kind, seed, scale_pos_weight=scale_pos_weight, **params)
    return model.fit(X_train, y_train, eval_set=[(X_valid, y_valid)], verbose=False)
