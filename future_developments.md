# Future developments

## Packaging (root cause of "can only run from main.py")

No `pyproject.toml` exists — just a `.venv` + `requirements.txt`. `solutions/` and
`utils/` are only importable because the repo root happens to be on `sys.path`
when `main.py` is run from there (implicit cwd-on-sys.path behavior). Nothing is
resolvable independent of where the shell happens to be, and any cwd-relative
`Path(...)` in the code (e.g. `Path("inputs")` in `main.py`) breaks the moment
you run from elsewhere.

Compare to `approach-swarm`: `pyproject.toml` + `uv run` installs the project
itself (editable) into the venv, so `python -m package.module` resolves via
normal package resolution from any cwd, and in-package file paths are anchored
to `Path(__file__)`, not cwd.

Fix, in order:

1. **Add `pyproject.toml`**, drop `requirements.txt`/manual venv:
   ```toml
   [project]
   name = "advent-of-code"
   version = "0.1.0"
   requires-python = ">=3.13"
   dependencies = ["aocd", "beautifulsoup4"]

   [build-system]
   requires = ["hatchling"]
   build-backend = "hatchling.build"

   [tool.hatchling.build.targets.wheel]
   packages = ["solutions", "utils"]
   ```
   Then `uv sync`. Makes `solutions`/`utils` importable from any cwd.

2. **Anchor `main.py`'s paths to `Path(__file__)`, not cwd:**
   ```python
   ROOT = Path(__file__).resolve().parent
   INPUT_DIR = ROOT / "inputs"
   ```

3. **Optional: `src/`-layout** (`src/aoc/solutions/...`, `src/aoc/utils/...`) to
   match approach-swarm — lower priority for a flat single-project repo like
   this one; mainly guards against an installed package accidentally shadowing
   or being shadowed by an uninstalled sibling folder.

Once done, `uv run python -m solutions.year2025.day09` (or any nested helper)
runs standalone from anywhere, same as `uv run python -m
approach_swarm.analysis.scenarios` does in approach-swarm.
