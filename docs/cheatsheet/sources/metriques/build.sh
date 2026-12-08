#!/usr/bin/env bash
# Régénère docs/cheatsheet/metriques.pdf depuis cheatsheet.html.
# Optionnel : régénérer les SVG (équations, badges, notations) avant, avec
#   uv run --no-project --with matplotlib python make_eq.py   (idem make_badges.py, make_nota.py)
set -euo pipefail
cd "$(dirname "$0")"
uv run --no-project --with weasyprint python -c "import weasyprint; weasyprint.HTML('cheatsheet.html').write_pdf('/tmp/cheatsheet_raw.pdf')"
# liens internes au format /Dests (compatibles avec toutes les visionneuses)
uv run --no-project --with pypdf python fix_links.py /tmp/cheatsheet_raw.pdf ../../metriques.pdf
