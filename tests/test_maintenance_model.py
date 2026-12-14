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
