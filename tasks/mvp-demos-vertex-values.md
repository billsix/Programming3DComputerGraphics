# Show each vertex's value in several spaces, in discrete steps

**Status:** proposed

**Priority:** 4

**Difficulty:** 6

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/mvp-demos-discrete-steps.md`

## BLUF

When a demo runs in discrete steps, put next to each vertex its coordinates in the
spaces it has been taken to, typeset with texExpToPng. Done = the maintainer has looked
at it in each demo and says it reads well.

## Context

- **The request** (2026-12-24, verbatim): *"add in a task to put next to each vertex
  it's value using texExpToPng, only for discrete stepping, of the values of each vertex
  in multiple spaces. I expect it to be an iterative process between you doing it, and
  me telling you if it looks good to me"*.
- **The earlier work the request recalls** is the cross product demo of
  github.com/billsix/multivariate-math (`src/crossproduct/_labels.py`). That code is now
  `gacalc.gl.labels.LabelRenderer`, which the graphing calculators here use. Its
  pitfalls are in `tasks/reference/gl-and-imgui-gotchas.md`, section 9.
