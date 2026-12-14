#!/bin/sh
# Build the landscape page (site/) from data.yml and guide.yml.
# Needs only Python 3 and Ruby (both ship with macOS); no npm.
# Sources: scripts/make_atlas.py (the page), web/ (styles, script, mark).
set -eu
cd "$(dirname "$0")"
python3 -I scripts/make_atlas.py "$@"
echo "Preview: python3 -m http.server -d site 8000"
