# Plasma — reusable Blood libraries

Plasma is a set of reusable [Blood](https://blood-lang.dev) libraries: pure
math and astronomy, imaging, terrain, water, flora, facade, hero landmarks
(`plasma-landmark`), traffic, weather, UI and Metal GPU libraries, plus adapter
layers over `std.sys` and `pkg/ui`.

This repository is the workspace root: `workspace.blood` (member list),
`package.lock` (dependency lock), `CATALOG.md` (library index with versions,
layers, deps and one-line contracts) and `.gitignore`.

Each library is its own repository, published under
`https://github.com/adelvillar1/plasma-<name>` (for example
`plasma-geom`, `plasma-gpu3d`, `plasma-terrain`, `plasma-flora`).
To work on the workspace, clone the libraries as sibling directories named
after the package (e.g. `plasma/geom`, `plasma/gpu3d`) next to this repo's
`workspace.blood`; the workspace consumes them with `.Path` deps.

Test fixtures (captures, reference images, generated reports) are not
published — each repo ships code and test sources; fixtures are regenerated
locally by the library's tests/probes.
