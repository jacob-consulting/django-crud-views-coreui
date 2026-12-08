# django-crud-views 1.0.0rc1 from PyPI: design

Short design (small change). Approved 2026-12-08. Mirrors django-crud-views-tabler (PRs #16, #17).

## Intent

django-crud-views 1.0.0rc1 (tag `v1.0.0rc1` = upstream `main` 125c9207) and django-crud-views-extensions 0.4.0 are on
PyPI. Every build installs them from PyPI, local development included, so the release gate
(`scripts/check_release_floor.py`) passes and a fresh clone without `../django-crud-views` can `task setup` and
`task test`. Then 0.1.0 is released, as a separate step the maintainer starts ("merge", "tag").

## Goals / non-goals / anti-goals

- Goal: local dev, nox, CI, publish and the Render demo resolve `django-crud-views>=1.0.0rc1` from PyPI.
- Goal: developing against unreleased upstream stays one uncommented block away.
- Non-goal: tagging or publishing in the PR itself.
- Anti-goal: an `==` pin that blocks rc2 / 1.0.0 for users.

## Approaches

- **Chosen:** mirror Tabler's final state: `[tool.uv.sources]` commented out, floor `>=1.0.0rc1`, PyPI in nox and demo.
- `==1.0.0rc1` pin: rejected, blocks later releases.
- Keep sibling checkouts for local dev: rejected, the maintainer reversed that on the Tabler side (fresh clones break).

## Changes (maintainer's decisions)

1. `pyproject.toml`: `[tool.uv.sources]` kept as a comment with a note (uncomment and `uv sync` for unreleased
   upstream; never commit it or the `uv.lock` it changes; nox ignores it via `--no-sources`).
2. Floor `django-crud-views (>=1.0.0rc1)` in `dependencies` and on the `examples` extra's `django-crud-views[...]`.
3. `noxfile.py`: `CRUD_VIEWS` default `django-crud-views[workflow,polymorphic,guardian,ordered]>=1.0.0rc1`; keep
   `CRUD_VIEWS_SPEC` and `--no-sources`.
4. `requirements/demo.txt`: git line and its comment removed.
5. `tests/django_coreui/test_release_floor.py`: `test_repository_is_not_releasable_yet` becomes
   `test_repository_is_releasable`. `check_release_floor.py` stays as a guard; its docstring and the `publish.yml`
   comment in present tense.
6. `uv.lock` re-locked from the registry. The committed lock is already `revision = 3`; keep it; `uv lock --check`.
7. Wording: README, CLAUDE.md, `docs/` (index, development, demo, installation, theme internals), Taskfile, noxfile,
   CHANGELOG, plus the comment at `tests/crud_views_coreui/test_theme.py` (my call: found in recon). Release checklist
   loses the "once rc1 is on PyPI" step; new section "Developing against an unreleased django-crud-views";
   `docs/installation.md` states the 1.0.0rc1 requirement. Historical notes stay.

## Verification

Release floor script ok; fresh clone without siblings runs `task setup` + `task test` with `crud_views` from
`.venv/site-packages`; nox `tests-3.14(django='6.1')`, `examples-3.14(django='6.1')`, `package`, `docs`; clean-venv
`pip install --dry-run ".[examples]" -r requirements/demo.txt` resolves 1.0.0rc1 without `--pre`; sources toggle
round-trip; fresh-context review; CI green.
