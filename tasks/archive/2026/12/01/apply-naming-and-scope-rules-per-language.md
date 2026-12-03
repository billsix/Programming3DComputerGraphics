# Apply the naming and scope rules, per language (bash)

**Status:** done 2026-12-01 — no changes needed (overnight batch, branch
`overnight-2026-12-01`)

**Created:** 2026-11-25 (William Emerison Six <billsix@gmail.com>)

## What was done

The five naming and scope rules (github.com/billsix/runClaudeInContainer
`tasks/reference/shell-and-gate-scripts.md`, "Names and scope in bash") were to be
applied to the maintainer's code here. The only language in scope is bash: 17 scripts,
of which the 14 under `entrypoint/` were done in the fleet-wide pass of 2026-11-26
(runClaudeInContainer
`tasks/archive/2026/11/26/survey-entrypoint-template-scripts-naming-and-scope.md`),
leaving the three under `tools/`.

`python3 ~/.claude/reference/survey_names_and_scope.py --language bash --exclude 'elpa/'`
(2026-12-01) gave ten leads, and each is a case the rule keeps:

- `tools/spellcheck.sh`'s `strip_markup` has one caller, but bash has no nested helpers
  (rule 4 does not apply).
- `tools/verify_render.sh`: `SCRIPT` and `FRAMES` name the positional arguments behind
  their usage guard and defaults; `IMAGE` and `DISPLAY_NUM` are defaults the environment
  overrides; `REPO` and `HERE` are command substitutions whose failure must stop the
  `set -euo pipefail` script, so each stays a statement of its own.
- `tools/verify_dockerfile_permutations.sh`: `IMG_PREFIX` is a constant at the top and
  `PERMS` and `vals` are tables (`vals` is indexed in a loop).

No file changed, so no gate was needed.
