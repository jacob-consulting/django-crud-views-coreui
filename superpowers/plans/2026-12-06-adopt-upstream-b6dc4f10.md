# Adopt django-crud-views `b6dc4f10` Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Repair the Acme demo after upstream's ordered-view rename and move the theme and the demo onto the public APIs
upstream added for them.

**Architecture:** Three tasks on branch `chore/adopt-upstream-b6dc4f10`: the demo's imports (fix plus guard test), the
W001 check on the stable icon API (behaviour unchanged, guard test), then the notes and the full verification.

**Tech Stack:** Python 3.14, Django 6.1, django-crud-views `main` @ `b6dc4f10` (editable `../django-crud-views`),
pytest + pytest-django, ruff, mkdocs.

**Spec:** `superpowers/specs/2026-12-06-adopt-upstream-b6dc4f10-design.md`

## Global Constraints

- `unset VIRTUAL_ENV` before every `uv` command.
- `../django-crud-views` and `../django-crud-views-extensions` are read-only.
- Declared floor `django-crud-views (>=0.30)` and the nox `CRUD_VIEWS` spec stay unchanged.
- Demo tests keep `_REGISTRY` and `crud_views_settings`; the Tabler repo is not changed.
- `uv run ruff format . && uv run ruff check .` after touching Python.
- Commits end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. A `CRUD_VIEWS_ICONS` value that is a raw class (`"fa-solid fa-truck"`) must not trigger W001: Task 2 test
   `test_w001_ignores_raw_classes`.
2. A table value that names another semantic key (`"detail": "update"`, upstream W357) must not trigger W001, even
   when that key resolves to `coreui:`: Task 2 test `test_w001_ignores_semantic_aliases`.
3. An empty or `None` table value (icon switched off) must not trigger W001: Task 2 test `test_w001_ignores_switched_off`.
4. The W001 message still quotes the original table value (`'coreui:cil-nope'`), not a resolved tuple: covered by the
   existing `test_w001_flags_missing_svg`.
5. The demo's whole sweep (`CoreuiPagesTests`) renders the category "down" ordering view after the rename: covered by
   the existing `test_every_viewset_view_is_reached`.

---

### Task 1: Demo on upstream's public imports

**Files:**
- Modify: `example/catalog/views.py` (import list and `CategoryDownView` base, line 277)
- Modify: `example/sales/views/subscriptions.py`, `example/sales/views/order_actions.py`, `example/sales/views/orders.py`,
  `example/sales/views/customers.py`, `example/showcase/views.py`, `example/roastery/views.py`
- Test: `example/dashboard/tests.py`

**Interfaces:**
- Produces: nothing other tasks use.

- [ ] **Step 1: Confirm the red state**

Run: `cd example && uv run pytest -n auto -q 2>&1 | tail -3`
Expected: ImportError `cannot import name 'OrderedUpDownPermissionRequired'`, 244 failed, 8 errors.

- [ ] **Step 2: Write the guard test** in `example/dashboard/tests.py`, class `PublicImportTests(SimpleTestCase)`,
  method `test_demo_uses_package_level_imports`: walk every `*.py` under `example/` (skip `migrations/`), and assert
  that none contains any of these strings, reporting the file names:
  `"crud_views.lib.views.list import"`, `"crud_views.lib.views.form import"`,
  `"crud_views.lib.table.columns import"`, `"crud_views.lib.view.base import"`, `"OrderedUpDownPermissionRequired"`.
  Build the needles by concatenation (e.g. `"crud_views.lib.views." + "list import"`) so the test file does not match
  itself.

- [ ] **Step 3: Run it to see it fail**

Run: `cd example && uv run pytest -q dashboard/tests.py -k test_demo_uses_package_level_imports`
Expected: FAIL listing the seven files (it may error on collection because of the ImportError; fix Step 4's
`catalog/views.py` rename first if so, then rerun and see the FAIL).

- [ ] **Step 4: Change the imports**
  - `OrderedUpDownPermissionRequired` -> `OrderedDownViewPermissionRequired` (import and `CategoryDownView` base).
  - `ListViewFilterFormHelper`, `CustomFormViewPermissionRequired`, `CustomFormNoObjectViewPermissionRequired`
    from `crud_views.lib.views`; `NaturalTimeColumn` from `crud_views.lib.table`; `cv_is_modal_request` from
    `crud_views.lib.view`. Merge into an existing `from crud_views.lib.views import (...)` where the file has one.

- [ ] **Step 5: Run the demo suite**

Run: `cd example && uv run pytest -n auto -q 2>&1 | tail -3` and `uv run python manage.py check --fail-level WARNING`
Expected: all pass; check reports no issues (this also confirms upstream's W111 layout check accepts
`project/crud_views.html`).

- [ ] **Step 6: Ruff and commit**

```bash
uv run ruff format . && uv run ruff check .
git add example
git commit -m "fix(example): follow upstream's ordered-view rename and public import paths"
```

### Task 2: W001 on the stable icon API

**Files:**
- Modify: `src/crud_views_coreui/checks.py:1-31`
- Test: `tests/crud_views_coreui/test_registration.py` (class `IconCheckTests`)

**Interfaces:**
- Consumes: upstream `crud_views.lib.icons.get_icon_renderer(prefix: str) -> Callable | None`,
  `resolve_icon(value: str | None) -> tuple[str, str] | None` (`("", raw_class)` for a raw class).
- Produces: `check_coreui_icons(app_configs=None, **kwargs) -> list[CheckMessage]`, same id
  `crud_views_coreui.W001`, same message and hint text.

- [ ] **Step 1: Write the tests** in `IconCheckTests`:
  - `test_checks_use_public_icon_api`: read `checks.py` source (`Path(crud_views_coreui.checks.__file__)`), assert
    `"_get_renderers"` and `"_icon_str"` are not in it.
  - `test_w001_ignores_raw_classes`: `@override_settings(CRUD_VIEWS_ICONS={"detail": "fa-solid fa-truck"})`, no
    `crud_views_coreui.*` message.
  - `test_w001_ignores_semantic_aliases`: `@override_settings(CRUD_VIEWS_ICONS={"detail": "update", "update": "coreui:cil-nope"})`,
    exactly one W001 message, and it names `'update'`, not `'detail'`.
  - `test_w001_ignores_switched_off`: `@override_settings(CRUD_VIEWS_ICONS={"detail": None, "person": ""})`, no
    `crud_views_coreui.*` message.

- [ ] **Step 2: Run them**

Run: `uv run pytest -q tests/crud_views_coreui/test_registration.py -k IconCheckTests --ds tests.crud_views_coreui.settings`
Expected: `test_checks_use_public_icon_api` FAILS; the three behaviour tests pass already (they pin today's behaviour).

- [ ] **Step 3: Rewrite the check** with `get_icon_renderer("coreui") is not render` for the remap guard and
  `resolve_icon(key)` per table entry (skip `None` and any prefix other than `"coreui"`); keep `value` from
  `get_icons().items()` for the message. Import only `get_icon_renderer, get_icons, resolve_icon`.

- [ ] **Step 4: Run the theme suite**

Run: `uv run pytest -n auto -q tests/crud_views_coreui --ds tests.crud_views_coreui.settings`
Expected: all pass (163 + 4 new).

- [ ] **Step 5: Ruff and commit**

```bash
uv run ruff format . && uv run ruff check .
git add src/crud_views_coreui/checks.py tests/crud_views_coreui/test_registration.py
git commit -m "refactor(theme): W001 uses upstream's public get_icon_renderer and resolve_icon"
```

### Task 3: Notes and full verification

**Files:**
- Modify: `superpowers/notes/upstream-tracker.md` (new section after the `2026-12-02` one, line ~153)
- Modify: `dev/acme_example_drift.md` (section `## Different, and why`)
- Modify: `docs/theme_internals.md` only if it names `_get_renderers` (grep first)

- [ ] **Step 1: Tracker section** `## 2026-12-06: upstream \`b6dc4f10\`, rc1 hardening adopted`: previous sync
  `6a0fe2ab`; the rename (#457, no alias) broke the demo; the CoreUI canary (#454) runs only the `tests` nox session,
  so it missed that; W001 moved to `get_icon_renderer` + `resolve_icon` (#446); demo on package-level imports
  (#442/#438); no action for #465 (W352/W357), the removed `shared/config.html`, W111 (#458), the raised floors
  (#463), German catalogues (#455); suite counts after the change.

- [ ] **Step 2: Drift note** (subsection `### Upstream b6dc4f10 (2026-12-06)`): this repo's demo moved to
  `OrderedDownViewPermissionRequired` and package-level imports; Tabler's demo has the same broken import and needs
  the same change; until then this is drift, not a deliberate difference.

- [ ] **Step 3: Full verification**

Run: `task test` and `uvx nox -s docs`
Expected: every suite passes, the system check is clean, mkdocs strict builds.

- [ ] **Step 4: Commit**

```bash
git add superpowers/notes/upstream-tracker.md dev/acme_example_drift.md docs
git commit -m "docs: record the b6dc4f10 adoption and the Tabler demo drift"
```
