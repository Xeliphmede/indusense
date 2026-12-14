"""Construction des modèles de `indusense.maintenance.model`."""

import pandas as pd
import pytest

from indusense.maintenance.model import DEFAULTS, make_model
from indusense.maintenance.train import fit


def test_params_override_defaults_and_keep_the_others():
    model = make_model("xgboost", max_depth=3)
    assert model.max_depth == 3
    assert model.learning_rate == DEFAULTS["xgboost"]["learning_rate"]
    assert make_model("logreg", C=0.01)["model"].C == 0.01


def test_unknown_model_is_an_error():
    with pytest.raises(ValueError, match="svm"):
        make_model("svm")


def test_xgboost_needs_a_validation_for_early_stopping():
    X, y = pd.DataFrame({"temp_mean_1h": [0.0, 1.0]}), pd.Series([0, 1])
    with pytest.raises(ValueError, match="validation"):
        fit("xgboost", X, y)


def test_xgboost_weights_failures_by_train_ratio_unless_given():
    X = pd.DataFrame({"temp_mean_1h": [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]})
    y = pd.Series([0, 0, 0, 1, 0, 0, 0, 1])
    assert fit("xgboost", X, y, X, y).scale_pos_weight == pytest.approx(3.0)
    assert fit("xgboost", X, y, X, y, scale_pos_weight=1.5).scale_pos_weight == 1.5


def test_fixed_settings_can_be_replaced():
    model = make_model("logreg", solver="lbfgs", max_iter=50)["model"]
    assert (model.solver, model.max_iter, model.class_weight) == ("lbfgs", 50, "balanced")
    assert make_model("random_forest", n_estimators=10).n_estimators == 10
