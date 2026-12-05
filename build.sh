#!/usr/bin/env bash
# Builds the CV from the single YAML source into the folder given as $1:
#   index.html                  web version (scripts/build_web.py)
#   Timothee-Pestel-CV-EN.pdf   PDF version (RenderCV)
# Usage: bash build.sh <output-dir> [--index]   (pages are noindex unless --index)
set -euo pipefail

OUT="$(mkdir -p "${1:?usage: build.sh <output-dir> [--index]}" && cd "$1" && pwd)"
NOINDEX="--noindex"
[[ "${2:-}" == "--index" ]] && NOINDEX=""
PDF_NAME="Timothee-Pestel-CV-EN.pdf"
WORK="$(mktemp -d)"

pip install --quiet -r requirements.txt

# PDF (RenderCV validates the YAML before rendering)
rendercv render cv/cv.en.yaml --output-folder "$WORK" \
  --dont-generate-markdown --dont-generate-html --dont-generate-png
cp "$WORK"/*.pdf "$OUT/$PDF_NAME"

# Page count check: target is 2 pages (warning only)
PAGES="$(python -c "import sys; from pypdf import PdfReader; print(len(PdfReader(sys.argv[1]).pages))" "$OUT/$PDF_NAME")"
echo "PDF pages: $PAGES"
if (( PAGES > 2 )); then
  echo "::warning::The PDF has $PAGES pages (target: 2)"
fi

# Web page
python scripts/build_web.py cv/cv.en.yaml web/index.html.j2 "$OUT/index.html" --pdf "$PDF_NAME" $NOINDEX

echo "Built: $(ls "$OUT")"
