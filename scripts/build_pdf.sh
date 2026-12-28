#!/usr/bin/env bash
# Build a manuscript PDF in the journal's style. Used by @nagjbot build, accept
# and publish (.github/workflows/nagjbot.yml).
#
#   scripts/build_pdf.sh REPO_URL SHA [pandoc args...]
#
# SHA may be empty (build the default branch). Extra arguments go to pandoc,
# e.g. -M volume=15 -M issue=1 -M firstpage=1 for the published version.
# Leaves manuscript/ (checkout), manuscript/paper.pdf and manuscript/paper.log.
# Run from the editorial repo root; needs docker.
set -euo pipefail

url=$1; sha=${2:-}; shift 2

rm -rf manuscript
git init -q manuscript
git -C manuscript remote add origin "$url"
git -C manuscript fetch -q --depth 1 origin "${sha:-HEAD}"
git -C manuscript checkout -q FETCH_HEAD
git -C manuscript rev-parse HEAD > manuscript.sha

# Stage 1: pandoc converts (working dir = manuscript, so figure paths resolve).
docker run --rm -v "$PWD:/data" -w /data/manuscript pandoc/latex:3.5-ubuntu \
  paper.md \
  --template=/data/templates/nagj.latex \
  --lua-filter=/data/filters/lists-to-outline.lua \
  --resource-path=".:figures" \
  --citeproc --csl=/data/templates/nagj.csl \
  --syntax-definition=/data/templates/ggbscript.xml \
  --metadata=issn:2162-3856 \
  "$@" \
  -t latex -s -o paper.tex

# Stage 2: full TeX Live compiles (twice, for references).
docker run --rm -v "$PWD:/data" -w /data/manuscript texlive/texlive:latest sh -c '
  xelatex -interaction=nonstopmode paper.tex >/dev/null 2>&1 || true
  xelatex -interaction=nonstopmode -halt-on-error paper.tex
'
test -f manuscript/paper.pdf
