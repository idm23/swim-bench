# Swim bench

A DIY dryland swim trainer for the garage: a plate-loaded cable tower with a separate
line for each hand, a rocking prone bench with a face cradle, and three-point paddles
for practising the early forearm catch of freestyle. Built from hardware-store parts and
standard barbell plates.

**Site: https://idm23.github.io/swim-bench/** has the drawings, a 3D model of the tower,
the parts list with purchase links, the design notes, and the force calculations as
notebooks you can run.

## Layout

| Path | What |
|---|---|
| `docs/` | The site's pages (MkDocs Material); `docs/design/notes.md` is the running design log |
| `docs/build/tower.md` | Tower bill of materials and cut list |
| `docs/build/assembly.md` | Step-by-step assembly guide; its pictures come from the 3D model's `?step=N&still=1` view |
| `docs/model/tower3d.html` | Interactive three.js model of the tower |
| `docs/calculations/*.ipynb` | Tipping, sliding, landing-pad and strut-section notebooks, executed on every site build |
| `src/swim_bench/` | The calculation code the notebooks use (no runtime dependencies) |
| `tests/` | Hand-calculation and closed-form checks of that code |

## Working on it

```bash
uv sync --all-groups                 # .venv with the checks, the site and JupyterLab
uv run pytest -q
uv run ruff check . && uv run ruff format --check . && uv run pyright
uv run mkdocs serve                  # the site at http://127.0.0.1:8000, notebooks executed
uv run jupyter lab docs/calculations # run and change the calculations
```

Notebooks are committed without outputs. The site build runs them, and the build fails
if any cell raises. Pushing to `main` publishes the site.
