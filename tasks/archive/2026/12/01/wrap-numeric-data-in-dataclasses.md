# Wrap long numeric-data lists in dataclasses for readability

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Started:** 2026-11-03 (William Emerison Six <billsix@gmail.com>)

## What was done

The goal was readability only: wrap a blob of bare numbers in a dataclass where that
makes it clearer, and leave it where it does not. Discovery (a one-shot `discover.sh`,
lines with three or more numbers in a row, counted per file under `src/`; its snapshot
and the codemod below are in git history under `tasks/adhoc/wrap-numeric-data/`) and a
search for `list[tuple[Any, ...]]` tables found the candidates.

**Converted** (each a frozen dataclass in its own file, read by attribute, by
`tuples_to_dataclass.py`, one-shot): the tables typed `list[tuple[Any, ...]]` whose
meaning lived only in a comment.

| File | Table | Became |
| -- | -- | -- |
| `demos/demo19d.py` | `PLANETS`, "(color, orbit_radius, orbit_speed, planet_radius, moons)" | `Planet`, `Moon` |
| `demos/demo22/demo22.py`, `demos/demo22b/export_scene.py` | the cube's `faces`, "4 corner positions, then a single outward normal, then the corresponding 4 uv coords" | `CubeFace(corners, normal, uvs)` |
| `demos/demo22a/demo22a.py` | the pyramid's `triangles`, `(a, b, c, normal, uvs)` | `TexturedTriangle` |
| `demos/demo23/demo23.py` | `_JET_TRIS`, "(a, b, c, normal_or_None)" | `JetTriangle` |

The `(texture, first vertex)` pairs `faces_to_draw` in `demo22.py` and `demo22b.py` read
clearly as pairs with their comment, so they stayed pairs and were typed
`tuple[int, int]` instead of `Any`. Each class is single-use, in the file that uses it
(Decisions, item 2): `demo22.py` and `export_scene.py` each keep their own `CubeFace`,
because `export_scene.py`'s header says its builders are a copy of demo22's on purpose,
kept identical, not shared.

**Left as they are, and why:**

- **Arguments to GL calls** (`glClearColor`, `glUniform3f`, `glTranslatef`,
  `glVertex3f`, `gluPerspective`, …): the call names what each number is.
- **Matrices written as rows** (the shadow bias matrix in `demo22.py` and its siblings):
  a matrix reads best as its rows.
- **Colour tuples** (`LIGHT_MARKER_*_COLOR`, the graphers' `Color`, `flat_color=(…)`):
  Decisions, item 3.
- **Flat vertex buffers** handed to `glBufferData`: they must stay flat (the task's
  caveat); the authoring side is what was wrapped, above.
- **Points and directions** that are math: they are, or would become, gacalc `Vector`s,
  not a new dataclass.
- The rest of the discovery's hits are single literals (an origin, an up vector) with
  nothing to name.

**Check:** `make format` clean (line length 80), `make type-check` clean, `make test` 55
passed (including the glTF round-trip test that covers `export_scene.py`), and
`demo19d`, `demo22`, `demo22a` and `demo23` rendered with `tools/verify_render.sh`
before and after: pixel-identical. `demo22b` itself cannot run under the probe (it
imports `export_scene` by plain name), so its only change, the `tuple[int, int]` type,
was checked by the type checker.

## Decisions

1. **Scope: `src/` and the demos** (William Emerison Six <billsix@gmail.com>,
   2026-11-24): the ports moved to other repositories.
2. **A shared value object only at the two-or-three-real-consumer bar**, single-use
   dataclasses otherwise (William Emerison Six <billsix@gmail.com>, 2026-12-01: "yes").
3. **Colour stays a tuple alias** unless a site reads unclearly (William Emerison Six
   <billsix@gmail.com>, 2026-12-01: "what you recommend").
