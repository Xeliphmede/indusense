"""Factory des modèles : XGBoost et les deux baselines (régression logistique, Random Forest), avec leurs
réglages de départ.

Reprend `make_model` de `tuning-optuna.ipynb` (section 2) : les réglages passés en paramètre remplacent ceux de
`DEFAULTS`, fixés à la main dans `machine-learning.ipynb`.
"""

from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

LABELS = {"logreg": "régression logistique", "random_forest": "Random Forest", "xgboost": "XGBoost"}
INTERPRETABILITY = {"logreg": "coefficients signés, SHAP linéaire exact",
                    "random_forest": "SHAP arbres (TreeExplainer), importance de Gini",
                    "xgboost": "SHAP arbres (TreeExplainer), exact"}
DEFAULTS = {
    "logreg": {"C": 1.0, "l1_ratio": 0},
    "random_forest": {"min_samples_leaf": 20, "max_features": "sqrt", "max_depth": None},
    "xgboost": {"learning_rate": 0.03, "max_depth": 6, "min_child_weight": 100,
                "subsample": 0.8, "colsample_bytree": 0.8},
}
MAX_ROUNDS = 2000  # arbres XGBoost au plus : l'arrêt précoce sur la validation choisit le nombre utile
EARLY_STOPPING_ROUNDS = 100


def scale_pos_weight(y) -> float:
    """Poids de la classe panne pour XGBoost : négatifs / positifs du train."""
    return float((y == 0).sum() / (y == 1).sum())


def make_model(kind: str, seed: int = 42, callbacks: list | None = None, **params):
    """Modèle non entraîné : réglages de départ de `kind`, remplacés par `params`. `callbacks` (XGBoost seulement)
    est appelé à chaque itération, par exemple pour élaguer un essai Optuna. Les réglages fixes (solveur et nombre
    d'itérations de la régression logistique…) se remplacent de la même façon."""
    if kind not in DEFAULTS:
        raise ValueError(f"Modèle inconnu {kind!r} : choisir parmi {', '.join(DEFAULTS)}")
    params = DEFAULTS[kind] | params
    if kind == "logreg":
        return Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(**{"class_weight": "balanced", "solver": "liblinear", "max_iter": 3000}
                                         | params)),
        ])
    if kind == "random_forest":
        return RandomForestClassifier(**{"n_estimators": 300, "class_weight": "balanced_subsample",
                                         "random_state": seed, "n_jobs": -1} | params)
    settings = {"n_estimators": MAX_ROUNDS, "eval_metric": "aucpr", "early_stopping_rounds": EARLY_STOPPING_ROUNDS,
                "random_state": seed, "n_jobs": -1} | params
    return XGBClassifier(callbacks=callbacks, **settings)
