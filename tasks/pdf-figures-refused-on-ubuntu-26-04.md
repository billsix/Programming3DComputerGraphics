# The book's PDF figures were silently missing when it was built on Ubuntu 26.04

**Status:** done, 2026-12-24

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

On an Ubuntu 26.04 host, which GitHub's `ubuntu-latest` now is, Ghostscript may write
only under `/home`, `/mnt`, `/media` and `/tmp`, in a container too. `elaps` had it
write each figure's PDF straight into `book/docs/_static/epix/`. All 35 were refused,
`elaps` exited with 0, and Sphinx put the PNG pictures in the PDF book: found by
building the book in a virtual machine with Ubuntu 26.04.1, where the kernel's log had
an AppArmor denial for each figure.

`tools/render_epix_figures.py` now has `elaps` write into the temporary directory it
runs in, moves the PDF to its place, and reports the figure as `FAILED` when there is
none.

**Tested** with a `gs` in front of the real one that refuses to write outside those
directories, as the rule does: the old script gave 0 PDF figures of 35 and exit status
0, the new one 35 and 0. With a `gs` that refuses every PDF the new script exits with 1.
It was not run again on Ubuntu itself; the next release does that.

github.com/billsix/geometricalgebra had the same fault in its copy of the script, and
got the same change: 0 PDF figures of 50 before, 50 after. Its workflows do not build
the book, so it was only a risk for a person on Ubuntu 26.04.

The rule is in `tasks/reference/book-figures-and-images.md`. Whether a release was
already published with PNG figures was not checked.
