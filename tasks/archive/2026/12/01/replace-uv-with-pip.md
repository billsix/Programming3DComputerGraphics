# Install the image's Python packages with pip, not uv

**Archived:** 2026-12-01

**Part of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/01/replace-uv-with-pip-in-python-image-advice.md` (the decision
and the new rule)

The image no longer uses uv (rule: runClaudeInContainer
`tasks/reference/python-coding-standard.md`, "Pin direct dependencies"):

- **The venv layer** (`Dockerfile`) installs setuptools/wheel and then
  `requirements.txt` minus wxpython with
  `pip install --force-reinstall -c /constraints.txt`. The flag gives `/venv` its own
  copy and console script for every package even where a distro `python3-*` copy is
  visible, and uninstalls an older venv copy first. pip cannot read `-r -`, so the
  filtered list goes through a temporary file. The cache mount is `/root/.cache/pip`,
  and the image sets `PIP_DISABLE_PIP_VERSION_CHECK=1`, since the shell entries run
  offline.
- **Editable installs** (the baked one, `entrypoint/entrypoint.sh`,
  `entrypoint/loadpackages.sh`, and the ePiX front-end in
  `entrypoint/epix/install-epix.sh`) use plain pip with the venv active. nanobind for
  ePiX takes `--force-reinstall` under the constraints.
- **`make update-pins`** installs the unpinned requirements into a clean venv in the
  image and writes its `pip freeze --all` (minus pip) as `constraints.txt`.
- `uv` left `entrypoint/01-install-base.sh`; `CLAUDE.md`,
  `tasks/reference/book-and-docs-pipeline.md` and
  `tasks/reference/container-source-and-mounts.md` describe pip. `constraints.txt` is
  unchanged.

**Checked 2026-12-01 (nested):**

- The full `make image` (ePiX, docs, Jupyter) built, and `make format` was clean.
- `make ci-local` passed both CI jobs: `checks.yml:format` (10.7 min) and
  `checks.yml:type` (13.2 min). `release.yml` was not run (it uses secrets).
- Through `make shell-exec`, the project and `epix` import, `/venv/bin` has all six gate
  scripts (pytest, sphinx-build, jupyter, jupytext, ruff, ty), and there is one
  setuptools `dist-info`.
- `make update-pins` produced the same 164 package names as the committed file, about 40
  of them at newer versions. The committed `constraints.txt` was restored, so no version
  moved in this change.
