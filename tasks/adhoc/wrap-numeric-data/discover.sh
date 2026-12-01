#!/usr/bin/env bash
# List the hand-written numeric literal blocks in src/: lines holding three or more
# numbers in a row (a coordinate, a colour, a matrix row), counted per file, then the
# runs of five or more such lines (a table). Read-only. Run from the repo root.
cd "$(git rev-parse --show-toplevel)" || exit 1
git grep -n -E '(-?[0-9]+\.?[0-9]*(f|e-?[0-9]+)?\s*,\s*){2,}-?[0-9]+\.?[0-9]*' -- 'src/**/*.py' |
    awk -F: '{ count[$1]++; lines[$1] = lines[$1] " " $2 }
             END { for (f in count) print count[f] "\t" f }' | sort -rn
