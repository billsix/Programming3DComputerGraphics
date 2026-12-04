# Python: wrapped calls stack one argument per line (trailing commas)

**Status:** in progress (overnight batch, 2026-12-04)

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

The shared Python coding standard now says a wrapped call, signature or display stacks
its items one per line, by a trailing comma after the last item
(github.com/billsix/runClaudeInContainer `tasks/reference/python-coding-standard.md`, "A
wrapped call stacks its arguments one per line"). Add those commas here with the shared
tool `add_trailing_commas.py` (same repository, `tasks/reference/`), then `ruff format`.
Done means a second run of the tool adds nothing and the gates pass.

## Scope

Every tracked `.py` file of this repository's own: `assignments/`, `book/docs/`,
`book/figures/`, `setup.py`, `src/`, `tasks/adhoc/`, `tests/` and `tools/`. Left out:
`entrypoint/dotfiles/` (the vendored Emacs tree) and `tools/check_local_annotations.py`
and `tools/ci_local.py` (shared tools kept byte-identical to their canonical copies in
runClaudeInContainer, which get the commas there).

## Progress

- [x] `ruff format` (the image's pinned 0.17.4) on the five files `format.sh` does not
  reach: `book/docs/conf.py`, `book/docs/_ext/inlinetex.py`,
  `tools/check_doc_regions.py`, `tools/render_epix_figures.py`, the `tasks/adhoc/`
  script (commit `d7fd180`).
- [x] The tool added 298 commas in 59 files (this commit).
- [ ] `ruff format`, then the gates.
