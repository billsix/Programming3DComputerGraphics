# A comment above every regular expression

**Completed:** 2026-12-22, on branch `regex-comments-2026-12-22` (William Emerison Six
<billsix@gmail.com>, 2026-12-22: approved the fan-out,
`tasks/archive/2026/12/22/comment-above-every-regex-fan-out.md` in
github.com/billsix/runClaudeInContainer).

## What was done

Every regular expression in this repository's own code got a plain-words comment above
it, per "A regular expression gets a comment above it" in
github.com/billsix/runClaudeInContainer `tasks/reference/code-style-conventions.md`.
`tasks/adhoc/comment-above-every-regex/discover.sh` (the fan-out's discovery script,
plus `--extended-regexp` and the C, JavaScript and Emacs Lisp idioms) listed 9 sites in
`data/regex-sites.txt`; 7 comments were added. The script and its list were removed when
this task was archived; they are in the work commit.

- `Makefile`: the `help` target's `grep --extended-regexp` (which lists each target with
  a `## description` comment) got its comment above `.PHONY: help`, outside the recipe.
- `book/docs/_ext/inlinetex.py` (whitespace collapse), `tools/check_doc_regions.py`
  (`_START_AFTER`, `_END_BEFORE`, `_END_MARKER`), `tools/spellcheck.sh` (the markup
  filter) and `tools/verify_dockerfile_permutations.sh` (the package-name match) got
  comments.
- Already commented: `_LITERALINCLUDE` and `_BEGIN_MARKER` in `check_doc_regions.py`.
- `tools/ci_local.py` was not commented in place: it was re-copied byte-identical from
  the canonical in github.com/billsix/runClaudeInContainer `tasks/reference/ci_local.py`
  (the copy matched the canonical's previous version, so it had no local changes).
- Nothing else was excluded beyond the fan-out's standing exclusions.

## Verification

`make help` still prints the target list. `python3 -m py_compile` passes on the three
changed Python files. `ruff format --check` (line length 80) reports `inlinetex.py` and
`tools/ci_local.py` unformatted, as on `master` (neither difference is on a changed
line; the shared `ci_local.py` is formatted at the canonical's 88 columns). `bash -n`
passes on both changed shell scripts, and shellcheck reports the same findings as on
`master`.
