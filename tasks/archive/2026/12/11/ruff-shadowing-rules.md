# Turn on ruff's shadowing rules

**Created and completed:** 2026-12-11 (William Emerison Six <billsix@gmail.com> decided
the rule; the agent applied it in the overnight batch on branch `ruff-shadowing-rules`).
**Source:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/11/python-error-on-shadowed-names.md` (the rule, "Shadowing a
builtin is an error" in its `tasks/reference/python-coding-standard.md`, and the sweep
of every Python project of the maintainer's).

## What was done

`pyproject.toml`'s `select` gained the six rules. The one finding was `copyright` in
`book/docs/conf.py`, a name Sphinx reads, kept with
`# noqa: A001 (Sphinx reads this name)`. A whole-tree `ruff check .` also reports
findings in the vendored Emacs tree (`entrypoint/dotfiles/.emacs.d/elpa/`) and in
`tools/`, all predating this change; the format gate checks only `assignments/`, `src/`
and `tests/`, so they were left alone.

## Verification

`entrypoint/format.sh` passed in the project image (`make shell-exec`).
