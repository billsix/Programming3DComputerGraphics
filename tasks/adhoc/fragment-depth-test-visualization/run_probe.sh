#!/usr/bin/env bash
# Run probe_raster.py in the project's image against an Xvfb display.  The
# Wayland socket is not mounted, so no window opens on a real desktop.
# Usage: run_probe.sh OUTPUT_DIRECTORY   (needs: Xvfb :99 -screen 0 1600x1000x24)
set -euo pipefail
repo="$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
out="$(cd "${1:?usage: run_probe.sh OUTPUT_DIRECTORY}" && pwd)"
podman run --rm --cgroups=disabled \
    -e DISPLAY=:99 -v /tmp/.X11-unix:/tmp/.X11-unix \
    -v "${repo}":/programming3dcomputergraphics:Z -v "${out}":/out:Z \
    --entrypoint /bin/bash localhost/programming3dcomputergraphics -c \
    'source /venv/bin/activate && cd /programming3dcomputergraphics &&
     PYTHONPATH=src python tasks/adhoc/fragment-depth-test-visualization/probe_raster.py /out'
