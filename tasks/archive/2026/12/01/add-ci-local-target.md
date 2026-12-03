# Add a local-only `make ci-local` target that runs every CI job

**Archived:** 2026-12-01

**Part of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/01/run-ci-jobs-locally-before-merge.md` (the rule and the tool)

`make ci-local` runs every `make` line in `.github/workflows/` the way CI runs it, with
each image built without the layer cache (`BUILDAH_LAYERS=false`; `CACHED=1` reuses the
cache), and prints a PASS/FAIL line per job. No workflow calls it. `tools/ci_local.py`
is vendored byte-identical from github.com/billsix/runClaudeInContainer
`tasks/reference/ci_local.py`; it reads the workflow files each run, so a new CI job
needs no change to the target. `CLAUDE.md`'s CI paragraph names it.

`checks.yml` has two jobs (`format`, `type`). `release.yml` logs in with
`secrets.GITHUB_TOKEN`, so the tool leaves it out by itself and the summary says so.

## First full run (2026-12-01, nested in the sandbox, no layer cache)

| job | command | time | result |
| -- | -- | -- | -- |
| `checks.yml:format` | `make check-format BUILD_DOCS=0 USE_EMACS=0 USE_JUPYTER=0 USE_X_WINDOWS=0` | 6.3 min | PASS |
| `checks.yml:type` | `make type-check BUILD_DOCS=0 USE_EMACS=0 USE_JUPYTER=0 USE_X_WINDOWS=0` | 5.0 min | PASS |
| `release.yml:release` | (uses secrets) |  | NOT RUN |

Exit 0. The work commit was made before the format gate ran; the `format` job above is
that gate on the committed tree, and it passed.
