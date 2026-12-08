# django-crud-views 1.0.0rc1 from PyPI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every build (local dev, nox, CI, publish, Render) installs django-crud-views `>=1.0.0rc1` and
django-crud-views-extensions from PyPI, so the release gate passes and a fresh clone builds without sibling checkouts.

**Architecture:** Requirement, lock and wording changes only. `[tool.uv.sources]` stays as a comment (the toggle for
unreleased upstream work); `scripts/check_release_floor.py` stays as a regression guard.

**Tech Stack:** uv 0.12.19, nox, pip, pytest-xdist, GitHub Actions, Render.

**Spec:** `superpowers/specs/2026-12-08-crud-views-rc1-from-pypi-design.md`

## Global Constraints

- Floor: `django-crud-views (>=1.0.0rc1)` in `dependencies` and on the `examples` extra's `django-crud-views[...]`; never `==`.
- nox default: `django-crud-views[workflow,polymorphic,guardian,ordered]>=1.0.0rc1`; `CRUD_VIEWS_SPEC` and `--no-sources` kept.
- `[tool.uv.sources]` commented out, never committed uncommented, nor the `uv.lock` it produces.
- `uv.lock` line 2 stays `revision = 3` (as committed); `uv lock --check` exit 0.
- No tag, no tag push, no PyPI publish in this plan.

## Review Focus

- pip on Render (`pip install ".[examples]" -r requirements/demo.txt`) picks 1.0.0rc1 without `--pre`: Task 1 Step 6.
- uv in nox picks 1.0.0rc1 without a prerelease flag: Task 1 Step 7.
- A clone with no `../django-crud-views` runs `task setup` / `task test`, `crud_views` from `.venv`: Task 3 Step 1.
- Uncommenting sources + `uv sync` loads `../django-crud-views/src`, reverting returns to PyPI: Task 3 Step 2.
- No leftover "until rc1" / "GitHub main" / "sibling checkout needed" wording: Task 2 Step 2.

---

### Task 1: Install from PyPI

**Files:**
- Modify: `tests/django_coreui/test_release_floor.py:44-46`
- Modify: `pyproject.toml` (floor + its comment, `examples` extra, `[tool.uv.sources]` commented with a note)
- Modify: `noxfile.py` (`CRUD_VIEWS` default + comment ~l.27-35, comment ~l.64, docstring l.4)
- Modify: `requirements/demo.txt` (drop comment + git line)
- Modify: `uv.lock`

- [ ] **Step 1: Flip the test.** `test_repository_is_not_releasable_yet` → `test_repository_is_releasable`;
  `result = run(ROOT / "pyproject.toml")`; `assert result.returncode == 0, result.stdout`.
- [ ] **Step 2: Expect FAIL.** `uv run pytest tests/django_coreui/test_release_floor.py --ds tests.django_coreui.settings -k releasable`.
- [ ] **Step 3: Make the changes** under Files. Sources note: "Uncomment and `uv sync` to work against unreleased
  upstream code in the sibling checkouts; never commit it or the uv.lock it changes. nox ignores it (--no-sources)."
- [ ] **Step 4: Expect PASS**; `uv run python scripts/check_release_floor.py` → ok.
- [ ] **Step 5: Lock.** `uv lock`; ensure `revision = 3`; `uv lock --check` → 0; `uv sync --extra examples --extra test --extra dev`;
  `uv run python -c "import crud_views; print(crud_views.__file__)"` → under `.venv`.
- [ ] **Step 6: pip resolves rc1.** Clean scratchpad venv: `pip install --dry-run --report - ".[examples]" -r requirements/demo.txt` → django-crud-views 1.0.0rc1.
- [ ] **Step 7: nox.** `uvx nox -s "tests-3.14(django='6.1')" "examples-3.14(django='6.1')" package` → pass, rc1 from PyPI.
- [ ] **Step 8: `task test`** → all pass.
- [ ] **Step 9: Commit** `chore: install django-crud-views 1.0.0rc1 from PyPI`.

### Task 2: Wording

**Files:** `Taskfile.yaml` (l.31, l.87 descs), `.github/workflows/publish.yml:9-10`, `scripts/check_release_floor.py`
docstring, `CLAUDE.md` (l.31-35 paragraph, l.52), `README.md:127`, `docs/index.md:24`, `docs/demo.md:26`,
`docs/development.md` (local setup, nox paragraph, Releasing step 1 dropped, new section "Developing against an
unreleased django-crud-views"), `docs/installation.md` (requires 1.0.0rc1 or later; an older pin in a
lock/constraints file fails to resolve), `docs/theme_internals.md` (any "main" reference), `CHANGELOG.md`,
`tests/crud_views_coreui/test_theme.py:1166` comment.

- [ ] **Step 1: Edit**, using Tabler's `4477eda`/`f23851b` text where it fits.
- [ ] **Step 2: No stale wording.** `grep -rn "GitHub main\|GitHub \`main\`\|1.0.0rc1 is on PyPI\|sibling checkout\|>=0.30" --exclude-dir={superpowers,dev,.venv,.nox} --exclude=uv.lock --exclude=session.md .` → only intentional hits (sources toggle text, test parametrize cases).
- [ ] **Step 3:** `uvx nox -s docs` → pass; `uv run ruff format --check . && uv run ruff check .` → clean.
- [ ] **Step 4: Commit** `docs: django-crud-views 1.0.0rc1 comes from PyPI`.

### Task 3: Isolation checks, review, PR

- [ ] **Step 1: Fresh clone** of the branch in a scratchpad dir with no siblings: `task setup` and `task test` pass;
  `crud_views.__file__` under its `.venv/.../site-packages`.
- [ ] **Step 2: Sources toggle** in the main checkout: uncomment, `uv sync` → `crud_views` from `../django-crud-views/src`;
  `git checkout pyproject.toml uv.lock && uv sync` → back to `.venv`.
- [ ] **Step 3: Fresh-context reviewer** on `main..HEAD`; fix real findings.
- [ ] **Step 4: Push, open the PR**, CI green.
