"""Sphinx extension: show each image's dark-mode twin when furo is in dark mode.

The book's generated images each have a dark-mode twin at the same path under
``_static/dark/`` (``_static/epix/plot1.*`` -> ``_static/dark/epix/plot1.*``),
built by ``tools/render_epix_figures.py --theme dark``, ``_static/Makefile``'s
``darkImages`` target and the ``inlinetex`` extension. For every image whose twin
exists, this extension adds the twin right after it, classes the original
``only-light`` and the twin ``only-dark``, and furo shows the one matching its
theme. It runs on ``doctree-read`` ahead of Sphinx's image collector, so the twin
is copied into the build like any image.

Only furo's HTML builds keep both: for every other builder (LaTeX, EPUB) the twin is
dropped on ``doctree-resolved``. An image with no twin (a photo, a screenshot) gets
the ``dark-matte`` class instead, which ``_static/custom.css`` frames in dark mode.
"""

import os

from docutils import nodes
from sphinx.application import Sphinx

STATIC_PREFIX = "_static/"
DARK_PREFIX = "_static/dark/"
# the builders whose theme (furo) switches between only-light and only-dark
THEMED_BUILDERS = ("html", "dirhtml", "singlehtml")
# the extensions a wildcard image (``name.*``) may have a twin in
TWIN_EXTENSIONS = (".png", ".svg")


def _twin_uri(uri: str, document_dir: str, srcdir: str) -> str | None:
    """The uri of ``uri``'s dark twin, or ``None`` when it has none.

    ``uri`` is as written in the source: relative to the document's directory,
    or to the source root when it starts with ``/``."""
    rooted: bool = uri.startswith("/")
    base: str = srcdir if rooted else document_dir
    path: str = os.path.relpath(os.path.join(base, uri.lstrip("/")), srcdir)
    path = path.replace(os.sep, "/")
    if not path.startswith(STATIC_PREFIX) or path.startswith(DARK_PREFIX):
        return None
    twin: str = DARK_PREFIX + path[len(STATIC_PREFIX) :]
    candidates: list[str] = (
        [twin[:-2] + extension for extension in TWIN_EXTENSIONS]
        if twin.endswith(".*")
        else [twin]
    )
    if not any(os.path.exists(os.path.join(srcdir, c)) for c in candidates):
        return None
    return "/" + twin


def add_dark_twins(app: Sphinx, doctree: nodes.document) -> None:
    """Pair every image that has a dark twin with it (``doctree-read``)."""
    srcdir: str = str(app.srcdir)
    document_dir: str = os.path.dirname(str(app.env.doc2path(app.env.docname)))
    image: nodes.image
    for image in list(doctree.findall(nodes.image)):
        twin_uri: str | None = _twin_uri(image["uri"], document_dir, srcdir)
        if twin_uri is None:
            image["classes"].append("dark-matte")
            continue
        twin: nodes.image = image.deepcopy()
        twin["uri"] = twin_uri
        twin.attributes.pop("candidates", None)
        twin["classes"] = [*image["classes"], "only-dark"]
        image["classes"].append("only-light")
        image.parent.insert(image.parent.index(image) + 1, twin)


def drop_dark_twins(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    """Keep only the light image outside furo's HTML (``doctree-resolved``)."""
    if app.builder.name in THEMED_BUILDERS:
        return
    image: nodes.image
    for image in list(doctree.findall(nodes.image)):
        if "only-dark" in image["classes"]:
            image.parent.remove(image)
        elif "only-light" in image["classes"]:
            image["classes"].remove("only-light")


def setup(app: Sphinx) -> dict[str, object]:
    # ahead of the image collector (priority 500), so the twins are collected
    app.connect("doctree-read", add_dark_twins, priority=400)
    app.connect("doctree-resolved", drop_dark_twins)
    return {
        "version": "0.1",
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
