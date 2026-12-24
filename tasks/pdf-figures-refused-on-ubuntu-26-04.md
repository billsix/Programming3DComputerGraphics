# The book's PDF figures are silently missing when it is built on Ubuntu 26.04

**Status:** proposed — needs go-ahead

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

GitHub's `ubuntu-latest` runner is now Ubuntu 26.04, where Ghostscript may not write
under `/programming3dcomputergraphics`, even in the container. All 35 ePiX figures then
have no PDF, the build says nothing and exits as a success, and the released PDF book
gets the pictures (PNG, 200 dpi) in place of the line drawings. Done means the figures
are written on such a machine too, and a figure that is not written fails the build.

## Context (read first)

- **Tested 2026-12-24** in a virtual machine with Ubuntu 26.04.1, rootless podman and
  this project's image: the default docs run gave 0 PDF and 35 PNG figures, where the
  same run on Fedora gives 35 and 35. Sphinx reported "build succeeded" and the PDF,
  EPUB and HTML were written. The kernel's log has one line per figure:
  `apparmor="DENIED" operation="mknod" profile="gs" name="/programming3dcomputergraphics/book/docs/_static/epix/disproportionate1.pdf"`.
- **Why a container does not prevent it:** the host's kernel applies the host's AppArmor
  rules. Ubuntu's rule for a program at `/usr/bin/gs` allows files under `/home`,
  `/mnt`, `/media` and `/tmp` only, and the container's Ghostscript has that path.
- **Where:** `eepic_to_pdf` in `tools/render_epix_figures.py` runs
  `elaps --pdf -o <path in the repository>`, and `elaps` has `epstopdf`, which is
  Ghostscript, write that path. The PNG figures go through temporary directories, so
  they are not affected.
- **Why nothing fails:** `elaps` ends with `exit 0` whatever happened, so `check=True`
  sees a success. Sphinx takes `<name>.png` for LaTeX when there is no `<name>.pdf`.
- The release workflow, `.github/workflows/release.yml`, builds the book on
  `ubuntu-latest`. Whether an earlier release was made on the new runner was not
  checked.
- The same fault, with the same fix, was in github.com/billsix/impo:
  `tasks/archive/impo/2026/12/24/`, and its commit `2fccfe5c`.

## Plan

1. In `eepic_to_pdf`, let `elaps` write into the temporary directory it already runs in,
   and move the PDF to its place afterwards.
2. Raise an error when that file does not exist, with the end of `elaps`'s output, so
   the figure is reported as `FAILED` and the script exits with a failure.
3. Prove it without a virtual machine first: put a `gs` in front of the real one that
   refuses to write outside `/tmp`. The old code has to give 35 figures without a PDF
   and the new one 35 with. Then run the docs once on Ubuntu 26.04: a release, or a
   virtual machine again.
4. Say in `tasks/reference/book-figures-and-images.md` that Ghostscript's files stay
   under `/tmp`, and why.
5. github.com/billsix/geometricalgebra has a copy of the script with the same two
   faults. Its workflows do not build the book, so it fails only for a person on Ubuntu
   26.04. Make the same change there.
