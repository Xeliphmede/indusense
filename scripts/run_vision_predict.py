"""Contrôle des photos de pièces avec le détecteur sauvegardé : alertes en CSV et heatmap de chaque alerte.

    uv run python scripts/run_vision_predict.py photo.png dossier/     # une ou plusieurs photos, ou des dossiers
    uv run python scripts/run_vision_predict.py                        # les images de test de metal_nut
    uv run python scripts/run_vision_predict.py dossier/ --model-uri models:/indusense-defauts-visuels/latest

Les photos doivent ressembler à celles de l'entraînement (même pièce, même cadrage, même éclairage) : sinon tout paraît
anormal. Une alerte demande une vérification humaine. Code de sortie 1 si une photo est illisible.
"""

import argparse
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

from indusense import config

EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}
BATCH = 32  # photos en mémoire à la fois


def find_images(paths: list[Path]) -> list[Path]:
    """Photos désignées une à une, et celles des dossiers (sous-dossiers compris), sans doublon."""
    found = []
    for path in paths:
        if path.is_dir():
            found += sorted(p for p in path.rglob("*") if p.suffix.lower() in EXTENSIONS)
        else:
            found.append(path)
    return list(dict.fromkeys(found))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cherche des défauts sur des photos de pièces.")
    parser.add_argument("images", nargs="*", type=Path, help="photos ou dossiers (défaut : test de metal_nut)")
    parser.add_argument("--model", choices=["patchcore", "autoencoder"], default="patchcore",
                        help="modèle local de models/ (défaut : %(default)s)")
    parser.add_argument("--model-uri", help="modèle du registre MLflow, au lieu du modèle local")
    parser.add_argument("--output", type=Path,
                        help="dossier écrit (défaut : reports/predictions/vision_<horodatage>)")
    parser.add_argument("--no-heatmaps", action="store_true", help="n'écrire que le CSV")
    parser.add_argument("--tracking-uri", default=config.MLFLOW_TRACKING_URI, help="MLflow (défaut : %(default)s)")
    args = parser.parse_args(argv)

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    from PIL import Image

    from indusense.vision import anomaly, dataset, detector as det, train

    paths = find_images(args.images or [dataset.category_dir() / "test"])
    if not paths:
        parser.error("aucune photo trouvée")
    if args.model_uri:
        logging.getLogger("mlflow").setLevel(logging.ERROR)
        detector = det.load_registered(args.model_uri, args.tracking_uri)
    else:
        detector = det.load(train.model_path(kind=args.model))
    output = args.output or config.REPORTS_DIR / "predictions" / f"vision_{datetime.now():%Y%m%d-%H%M%S}"
    output.mkdir(parents=True, exist_ok=True)

    rows = []
    for start in range(0, len(paths), BATCH):
        images, sizes = {}, {}
        for path in paths[start:start + BATCH]:
            try:
                images[path] = dataset.load_image(path, detector.size)
                with Image.open(path) as image:
                    sizes[path] = image.size
            except OSError as error:  # absente, tronquée ou pas une image : signalée, les autres sont traitées
                rows.append({"photo": str(path), "statut": "illisible"})
                print(f"Photo illisible : {path} ({error})", file=sys.stderr)
        if not images:
            continue
        scores, maps = detector.predict(np.stack(list(images.values())))
        for (path, image), score, error_map in zip(images.items(), scores, maps, strict=True):
            alert = bool(score > detector.threshold)
            y, x = np.unravel_index(error_map.argmax(), error_map.shape)  # zone la plus suspecte
            width, height = sizes[path]
            heatmap = ""
            if alert and not args.no_heatmaps:
                heatmap = f"heatmaps/{len(rows):04d}_{path.parent.name}_{path.stem}.png"
                (output / "heatmaps").mkdir(exist_ok=True)
                fig = anomaly.alert_figure(image, error_map, score, detector.threshold)
                fig.savefig(output / heatmap, dpi=90, bbox_inches="tight")
                plt.close(fig)
            rows.append({"photo": str(path), "statut": "alerte" if alert else "conforme", "score": round(float(score), 4),
                         "seuil": round(detector.threshold, 4), "zone_x": round((x + 0.5) * width / detector.size),
                         "zone_y": round((y + 0.5) * height / detector.size), "heatmap": heatmap})
    table = pd.DataFrame(rows, columns=["photo", "statut", "score", "seuil", "zone_x", "zone_y", "heatmap"])
    table.to_csv(output / "alertes.csv", index=False)
    counts = table["statut"].value_counts()
    print(f"{len(table)} photo(s) : {counts.get('alerte', 0)} alerte(s), {counts.get('conforme', 0)} conforme(s), "
          f"{counts.get('illisible', 0)} illisible(s) ; {det.LABELS[detector.kind]}, seuil {detector.threshold:.4g}")
    print(f"Résultats : {output / 'alertes.csv'}")
    return int(counts.get("illisible", 0) > 0)


if __name__ == "__main__":
    sys.exit(main())
