"""Model card du modèle retenu : format Hugging Face complet, liens valides, chiffres cohérents (sans réseau)."""

import re

import pytest
from huggingface_hub import ModelCard

from indusense import config

CARD = config.ROOT / "docs" / "model_cards" / "xgboost_24h.md"
SECTIONS = ["## Model Details", "## Uses", "### Direct Use", "### Downstream Use", "### Out-of-Scope Use",
            "## Bias, Risks, and Limitations", "### Recommendations", "## How to Get Started with the Model",
            "## Training Details", "### Training Data", "### Training Procedure", "## Evaluation", "### Results",
            "## Environmental Impact", "## Model Card Authors", "## Model Card Contact"]


@pytest.fixture(scope="module")
def card() -> ModelCard:
    return ModelCard.load(CARD)


def test_metadata(card):
    assert card.data.library_name == "xgboost"
    assert card.data.pipeline_tag == "tabular-classification"
    assert card.data.datasets == ["dacodemaniak/indusense"]
    assert card.data.license == "other" and card.data.license_name


def test_required_sections_are_present_in_order_and_filled(card):
    lines = card.text.splitlines()
    positions = [lines.index(section) for section in SECTIONS]
    assert positions == sorted(positions)
    for section, position in zip(SECTIONS, positions, strict=True):
        following = next(line for line in lines[position + 1:] if line.strip())
        # une section vide serait suivie d'un titre de même niveau ou supérieur
        level = len(following) - len(following.lstrip("#"))
        assert level == 0 or level > section.count("#"), section


def test_no_template_leftover(card):
    for leftover in ("{{", "}}", "More Information Needed", "More information needed", "<!--", "[optional]"):
        assert leftover not in card.content


def test_header_metrics_match_the_text(card):
    results = {r.metric_type: r.metric_value for r in card.data.eval_results}
    text = card.text.replace("*", "")
    evaluation = text[text.index("### Results"):]

    def test_column(label: str) -> float:
        """Colonne « Test » (2e valeur) de la première ligne de tableau qui commence par `label`."""
        cell = re.search(rf"^\| {re.escape(label)}[^|]*\|[^|]*\| ([\d,]+)( %)?", evaluation, re.MULTILINE)
        return float(cell[1].replace(",", ".")) / (100 if cell[2] else 1)

    for metric, label in [("average_precision", "PR-AUC"), ("roc_auc", "ROC-AUC"), ("precision", "Precision"),
                          ("recall", "Recall"), ("recall_per_failure", "Pannes anticipées")]:
        assert results[metric] == pytest.approx(test_column(label), abs=1e-3), metric


def test_local_links_exist(card):
    targets = re.findall(r"\]\((?!https?://)([^)]+)\)", card.text)
    assert targets
    anchors = {re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
               for title in re.findall(r"^#+ (.+)$", card.text, re.MULTILINE)}
    for target in targets:
        path, _, anchor = target.partition("#")
        assert (CARD.parent / path).exists() if path else anchor in anchors, target
