#!/bin/bash
# Rebuilds the site and pushes it to GitHub Pages (https://maplesyxy.github.io/meddispense/).
set -e
cd "$(dirname "$0")"
(cd site && ~/opt/anaconda3/bin/python -I make_site.py index.html)
cp site/index.html deploy/ && cp site/assets/*.{jpg,png} deploy/assets/
cd deploy && git add -A && git commit -qm "${1:-Update site}" && git push -q && echo "pushed; live in ~1 min"
