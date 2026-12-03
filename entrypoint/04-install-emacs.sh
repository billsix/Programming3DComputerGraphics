#!/usr/bin/env bash
#
# 04-install-emacs.sh -- Emacs + the basedpyright language server that
# lsp-pyright drives. Corresponds to the Dockerfile's USE_EMACS flag; run only
# when USE_EMACS=1. No options -- see 01-install-base.sh for the design.
#
# basedpyright is the EDITOR's server only; the format/type-check gates run ty.
# install-basedpyright.sh (mounted beside this script) pip-installs it into its
# own venv with the Node.js it runs on, so there is no npm and it works offline,
# and links basedpyright-langserver into /usr/local/bin for lsp-pyright.
#
# Two commands, so accumulate their exit statuses.
set -uo pipefail
status=0

dnf install -y \
    emacs \
    emacs-gtk+x11 \
    emacs-pgtk || status=1
"$(dirname "$0")/install-basedpyright.sh" || status=1

exit $status
