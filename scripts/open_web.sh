#!/bin/sh
set -e

PORT="${1:-8000}"
echo "Serving index.html at http://localhost:${PORT}/index.html"
python3 -m http.server "$PORT"
