"""Téléchargement des données externes.

    uv run python scripts/download_data.py --mvtec          # MVTec AD, catégorie metal_nut (~165 Mo)
    uv run python scripts/download_data.py --mvtec --force  # retélécharge même si elle est déjà là
"""

import argparse

from indusense.vision import dataset


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mvtec", action="store_true", help="MVTec AD, catégorie metal_nut, dans datas/mvtec/")
    parser.add_argument("--force", action="store_true", help="retélécharger même si les images sont déjà là")
    args = parser.parse_args(argv)
    if not args.mvtec:
        parser.error("préciser un jeu de données : --mvtec")
    root = dataset.download(force=args.force)
    counts = {f"{split}/{kind.name}": len(list(kind.glob("*.png"))) for split in ("train", "test")
              for kind in sorted((root / split).iterdir()) if kind.is_dir()}
    print(f"{root} : {len(list(root.rglob('*.png')))} images ({', '.join(f'{k} {v}' for k, v in counts.items())})")


if __name__ == "__main__":
    main()
