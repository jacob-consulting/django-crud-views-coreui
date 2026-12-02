# Experimental navigation (theme + Acme port) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** CoreUI support for django-crud-views' `crud_views_experimental` navigation, and the Acme demo brought level
with Tabler's `feature/experimental-navigation` (main menu on the API, nested roast batches, lot NavBar, lot tree),
with every remaining example drift documented.

**Architecture:** The theme registers CoreUI values for the 18 `experimental-navigation-*` class keys (only when the
app is installed), styles theme-owned `cv-coreui-tree*` classes in `crud_views_coreui.css`, and ships one items-only
sidebar menu template. The demo ports Tabler's example Python unchanged and re-writes its templates in CoreUI markup.

**Tech Stack:** Django 6.1 / Python 3.14 locally, django-crud-views (`../django-crud-views`, reference `main` @
`6a0fe2ab`), CoreUI 5.9.1 free, pytest + pytest-django, ruff, mkdocs.

**Spec:** `superpowers/specs/2026-12-02-experimental-navigation-design.md` (read it first; its §-numbers are cited
below).

**Tabler source:** `T=../django-crud-views-tabler`, branch `feature/experimental-navigation` @ `6eca0a9`. Tabler's
example commits: `9c056b6` (menu), `5b8a9d4` (nested batches), `c578ae0` (lot NavBar), `9ba5409` (tree), `880147e`
(browser-pass fixes, Show code), `e029966` (review fixes), `6928dd5` (docstring). Show a commit's example part with
`git -C $T show <sha> -- example/`.

## Global Constraints

- `unset VIRTUAL_ENV` before every `uv` command. Suites always with `-n auto` (single-core only for one test / `-k`).
- `../django-crud-views`, `../django-crud-views-extensions`, `../django-crud-views-tabler`, AdminLTE: read-only.
- `django_coreui` never imports crud_views; `example/` app code never imports `django_coreui` or `crud_views_coreui`.
- No `data-bs-*` anywhere in a rendered page; templates use `data-coreui-*`; CSS uses `--cui-*`.
- No copy of any `crud_views_experimental/navigation/*.html` template.
- Example Python is ported **unchanged** from Tabler except for a theme reason (icon library names, markup strings in
  tests); each such difference ends up in `dev/acme_example_drift.md` (Task 8).
- Tracker rule: each theme CSS rule / template / demo workaround from an upstream gap gets an entry in
  `superpowers/notes/upstream-tracker.md` in the same commit.
- Run `uv run ruff format . && uv run ruff check .` before every commit that touches Python.
- No push, no PR without the maintainer's go. Commit messages end with
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

- A project **without** `crud_views_experimental` installed: the theme must register no `experimental-navigation-*`
  key and raise no `crud_views.W362` → Task 1 test `test_experimental_keys_only_with_the_app`.
- **Current tree item in dark mode**: `bg-primary-subtle text-primary-emphasis` on sienna must stay readable → Task 2
  pins the CSS rule; Task 8 browser pass checks contrast light/dark.
- **CoreUI's sidebar script** (`ul.sidebar-nav[data-coreui="navigation"]`) adding its own `active` to the link
  matching the URL: on a nested order page only Customers may be active → Task 4 server-side test; Task 8 browser
  check of the live DOM.
- **375 px**: "This lot" card starts collapsed, toggle opens it, no sideways scroll → Task 6 test that the toggle uses
  `data-coreui-target="#lot-tree"` and `lot-tree.js` selects that attribute; Task 8 browser check.
- **Sam** (Guardian grants only) and **kim** on lot pages: tree links only to what they may open, no 500 → ported
  `test_tree_without_lot_permission` (Task 6) and the dashboard sweep (Task 8).

---

### Task 0: Branch and spec

- [ ] **Step 1:** `git switch -c feature/experimental-navigation` (from `main` @ `11a8a5f`, clean tree).
- [ ] **Step 2:** Commit the spec and this plan:

```bash
git add superpowers/specs/2026-12-02-experimental-navigation-design.md superpowers/plans/2026-12-02-experimental-navigation.md
git commit -m "docs: design and plan for experimental navigation (upstream #423, #425, #428, #430)"
```

### Task 1: Theme class keys, registered only with the app

**Files:**
- Modify: `src/crud_views_coreui/buttons.py`, `src/crud_views_coreui/apps.py`
- Modify: `tests/crud_views_coreui/settings.py` (add `"crud_views_experimental"` after `crud_views`, as Tabler's)
- Modify: `tests/crud_views_coreui/test_theme.py` (any test that pins the whole `COREUI_BUTTON_CLASSES` dict filters
  out `experimental-navigation-*` keys, as Tabler's `test_theme.py` diff does)
- Create: `tests/crud_views_coreui/test_navigation.py` (pytest style, like `$T/tests/crud_views_tabler/test_navigation.py`)

**Interfaces:**
- Produces: `crud_views_coreui.buttons.theme_button_classes(is_installed: Callable[[str], bool]) -> dict[str, str | None]`
  (same name/signature/docstring as Tabler's); 18 keys in `COREUI_BUTTON_CLASSES`; class names `cv-coreui-tree`,
  `cv-coreui-tree-list`, `cv-coreui-tree-item`, `cv-coreui-tree-row`, `cv-coreui-tree-toggle` (used by Task 2).

- [ ] **Step 1: Write failing tests** in `test_navigation.py`:
  - `test_experimental_keys_only_with_the_app`: `theme_button_classes(lambda app: app != "crud_views_experimental")`
    has no key starting `experimental-navigation-`; with `lambda app: True` it has all 18.
  - `test_experimental_keys_are_registered`: with the test settings, `cv_button_class("experimental-navigation-tree",
    "wrapper")` (or the registry lookup the existing `ButtonClassTests` use) contains `cv-coreui-tree`, and
    `call_command("check", fail_level="WARNING")` passes.
  - `test_tree_keys_carry_theme_classes`: exact values:

```python
TREE = {
    "experimental-navigation-tree:wrapper": "cv-experimental-navigation-tree cv-coreui-tree",
    "experimental-navigation-tree:list": "list-unstyled mb-0 cv-coreui-tree-list",
    "experimental-navigation-tree:item": "position-relative cv-coreui-tree-item",
    "experimental-navigation-tree:link": "d-flex align-items-center gap-2 rounded px-2 py-1 text-decoration-none cv-coreui-tree-row",
    "experimental-navigation-tree:link-active": "bg-primary-subtle text-primary-emphasis fw-semibold",
    "experimental-navigation-tree:link-section": "fw-semibold",
    "experimental-navigation-tree:toggle": "btn btn-ghost-secondary btn-sm cv-coreui-tree-toggle",
    "experimental-navigation-tree:group": "text-uppercase text-body-secondary small fw-medium cv-coreui-tree-row",
}
```
  The 10 `top:*` values are Tabler's verbatim (`$T/src/crud_views_tabler/buttons.py`), wrapper
  `cv-experimental-navigation-top`. Values may be tuned during the Task 8 browser pass; keep this test in step.
- [ ] **Step 2:** `uv run pytest tests/crud_views_coreui/test_navigation.py --ds tests.crud_views_coreui.settings` →
  FAIL (import error / missing keys).
- [ ] **Step 3:** Add the keys (comment above them: experimental, registered only with the app, theme classes styled
  in `crud_views_coreui.css` since upstream #430) and `theme_button_classes`; `apps.py` calls
  `register_button_classes(theme_button_classes(self.apps.is_installed))`.
- [ ] **Step 4:** Theme suite passes: `uv run pytest -n auto tests/crud_views_coreui --ds tests.crud_views_coreui.settings`.
  `ButtonClassTests.test_every_theme_key_is_an_upstream_key` must pass with the app installed.
- [ ] **Step 5:** Commit `feat(theme): CoreUI class keys for experimental navigation, only with the app installed`.

### Task 2: Tree CSS on theme classes

**Files:**
- Modify: `src/crud_views_coreui/static/crud_views_coreui/crud_views_coreui.css` (append a block)
- Modify: `superpowers/notes/upstream-tracker.md` (one entry per rule group, cause = upstream #430 `:where()` defaults;
  cite Tabler findings 42 and 50)
- Test: `tests/crud_views_coreui/test_navigation.py`

**Interfaces:** Consumes Task 1's class names.

- [ ] **Step 1: Write failing tests:**
  - `test_tree_renders_with_coreui_classes`: resolve and render a tree over the test app (as Tabler's
    `test_tree_renders_with_tabler_classes`, a `Navigation(template="crud_views_experimental/navigation/tree.html",
    items=[...])` with a group and a link to a test-app ViewSet); output contains `cv-coreui-tree`,
    `cv-coreui-tree-row`, `cv-coreui-tree-toggle`, and no `data-bs-`.
  - `test_tree_css_does_not_repeat_upstream_dom_path`: the CSS file contains no `[data-cv-experimental-navigation`,
    no `nav ` prefix on tree selectors, no `li > span`.
  - `test_tree_css_styles_theme_classes`: the CSS has rules for `.cv-coreui-tree`, `.cv-coreui-tree-item`,
    `.cv-coreui-tree-row`, `.cv-coreui-tree-toggle`, `.cv-coreui-tree-list .cv-coreui-tree-list` (nested indent) and
    `.cv-coreui-tree :is(small, .small)`.
  - `test_tree_css_tells_the_current_item_by_aria_current`: a rule on `a.cv-coreui-tree-row[aria-current]` and the
    non-current link colour rule on `a.cv-coreui-tree-row:not([aria-current])` using `var(--cui-body-color)`.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Write the block, modelled on Tabler's (`git -C $T show 6eca0a9:src/crud_views_tabler/static/crud_views_tabler/crud_views_tabler.css`,
  last block): `.875rem` text, small text `.875rem`, nested list `margin-inline-start: 1rem`, item grid
  `1.75rem minmax(0, 1fr)` / gap `.25rem` / centred, row `min-block-size: 2rem; padding: .25rem .5rem`, toggle
  `1.75rem` square, no padding; link colour `--cui-body-color`, hover background `--cui-tertiary-bg` (or CoreUI's
  sidebar/nav hover variable if it reads better, builder's call); current-item colour only if `text-primary-emphasis`
  proves unreadable in dark mode (decide in Task 8, keep the test in step). Comment each rule with its reason.
- [ ] **Step 4:** Run → PASS; whole theme suite passes.
- [ ] **Step 5:** Commit `feat(theme): tree CSS on cv-coreui-tree classes (upstream #430)` with the tracker entries.

### Task 3: Sidebar menu template

**Files:**
- Create: `src/crud_views_coreui/templates/crud_views_coreui/navigation/menu_sidebar.html` (and `_menu_link.html` if
  the link markup is shared, like Tabler)
- Modify: `superpowers/notes/upstream-tracker.md` (entry: why a new template — stock `navbar.html` brings its own
  `<nav><ul>`, Tabler finding 44, deferred upstream)
- Test: `tests/crud_views_coreui/test_navigation.py`

**Interfaces:**
- Produces: template name `crud_views_coreui/navigation/menu_sidebar.html`, rendered with
  `{% render_navigation <nav> template="crud_views_coreui/navigation/menu_sidebar.html" %}`; output is `<li>` items
  only, for `ul.sidebar-nav`.

- [ ] **Step 1: Write failing tests** (`class TestSidebarMenu`, a `Navigation` with a top-level link, a group with two
  children, a group with one child; render with the request of a page whose URL is one child's):
  - `test_top_level_link_is_a_nav_item`: `<li class="nav-item">` + `<a class="nav-link" href=...>` + an
    `<svg ... class="icon nav-icon"` before the label.
  - `test_group_is_a_nav_title`: `<li class="nav-title">Group</li>` followed by its children's `nav-item`s; a group
    with one child keeps its title (today's behaviour, `test_a_section_with_one_entry_keeps_its_title`).
  - `test_current_page_is_active_with_aria_current`: `<a class="nav-link active" href="..." aria-current="page">`.
  - `test_section_page_is_active_without_aria_current`: a node with `active_ancestor` (a nested page) → `nav-link
    active`, no `aria-current`.
  - `test_no_nav_or_ul_and_no_data_bs`: output has no `<nav`, no `<ul`, no `data-bs-`, no `dropdown`.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Write the template (items only; comment naming the limits: a group's own URL is not rendered, one
  level of children). Icon via `{% cv_icon node.icon "nav-icon" %}` if `cv_icon` takes a class, otherwise
  `{% load coreui %}{% icon node.icon "nav-icon" %}` — `crud_views_coreui` may load `coreui` tags.
- [ ] **Step 4:** Run → PASS; theme suite passes.
- [ ] **Step 5:** Commit `feat(theme): sidebar menu template for experimental navigation`.

### Task 4: Demo main menu on the navigation API (Tabler `9c056b6`, `e029966` dashboard part)

**Files:**
- Modify: `example/config/settings.py` — apply Tabler's three hunks (`crud_views_experimental` after
  `crud_views.apps.CrudViewsConfig`; libraries comment + `{"showcode": ...}` only; `CRUD_VIEWS_NAVS` with its comment
  "The main menu (sidebar and top bar)…" → write "(sidebar)").
- Create: `example/config/navigation.py` — Tabler's file (`git -C $T show 6eca0a9:example/config/navigation.py`) with
  only: docstring rendering sentence for CoreUI's sidebar (section titles), and icon values
  `tabler:dashboard→coreui:cil-speedometer`, `tabler:code→coreui:cil-code`,
  `tabler:layout-grid→coreui:cil-grid`, `tabler:palette→coreui:cil-brush`, `tabler:users→coreui:cil-people`.
- Modify: `example/templates/django_coreui/includes/nav_menu.html` — `{% load crud_views_experimental_navigation %}
  {% resolve_navigation "main" as main %}{% render_navigation main template="crud_views_coreui/navigation/menu_sidebar.html" %}`
  with a one-line comment.
- Delete: `example/config/templatetags/acme_nav.py`
- Modify: `example/dashboard/tests.py` (`NavigationTests`, `IconVocabularyTests`)

**Interfaces:** Consumes Task 3's template name. Produces `config.navigation.main` (node ids as Tabler's).

- [ ] **Step 1: Port / adapt tests first.** In `NavigationTests` (CoreUI's own, keep its `sidebar()` helper):
  - port `test_menu_entries_per_demo_user`, `test_nested_order_page_marks_customers`,
    `test_users_create_page_does_not_mark_users` from `git -C $T show 9c056b6 -- example/dashboard/tests.py`, with
    CoreUI regexes: hrefs `r'<a class="nav-link(?: active)?" href="([^"]+)"'`; active
    `r'<a class="nav-link active" href="([^"]+)"'` (must equal `[reverse("customer-list")]` on the nested order page).
  - `test_sections_follow_the_permissions`: Sales now shows for every signed-in user with Customers only (Tabler's
    finding-45 assertions); keep Catalog/Roastery/Users hidden; delete
    `test_customers_open_for_account_managers_without_a_global_view`.
  - `test_an_entry_is_active_on_its_child_pages`: nested order list now marks **Customers** (`/customer/`), not
    Orders; rename to `test_nested_pages_mark_their_owner_entry`.
  - keep `test_sections_are_nav_titles_with_their_links`, `test_every_link_has_an_icon`, `test_active_entry_is_marked`,
    `test_a_section_with_one_entry_keeps_its_title` (their markup is what Task 3 renders).
  - `IconVocabularyTests`: port Tabler's changes (allow `config/navigation.py` to name a library; walk `main.items`
    instead of `DASHBOARD, MENU`).
- [ ] **Step 2:** `cd example && uv run pytest dashboard/tests.py -k "Navigation or IconVocabulary"` → FAIL.
- [ ] **Step 3:** Make the file changes listed above.
- [ ] **Step 4:** `cd example && uv run pytest -n auto` → PASS; `uv run python example/manage.py check --fail-level
  WARNING` clean (W001 catches an icon without SVG).
- [ ] **Step 5:** Commit `example: port main menu on experimental navigation from django-crud-views-tabler@9c056b6`.

### Task 5: Roast batches under their lot and the lot NavBar (Tabler `5b8a9d4`, `c578ae0`)

**Files:** `example/roastery/forms.py`, `example/roastery/urls.py`, `example/roastery/views.py`,
`example/roastery/tests.py`

**Interfaces:** Produces ViewSet `cv_lot_batch` (name `lotbatch`, parent `lot`), `lot_navbar`, `LotNavbarMixin`,
`LotBatchForm` — exactly as Tabler's.

- [ ] **Step 1:** Port the two commits' tests (`git -C $T show 5b8a9d4 -- example/roastery/tests.py`, same for
  `c578ae0`) into `example/roastery/tests.py`; it is identical to Tabler's `main` today, so the hunks apply as they
  are. Replace any Tabler markup string (classes, `data-bs-`) with CoreUI's, if one appears.
- [ ] **Step 2:** Run `cd example && uv run pytest roastery/tests.py` → the new tests FAIL.
- [ ] **Step 3:** Apply the two commits' `forms.py`, `urls.py`, `views.py` hunks
  (`git -C $T show <sha> -- example/roastery/ | patch -p1 --dry-run`, then for real; `views.py` differs here only in
  score-badge colours, so hunks should apply with fuzz at most). Resolve any reject by hand, keeping CoreUI's badge
  colours.
- [ ] **Step 4:** `cd example && uv run pytest -n auto` → PASS, including `test_every_page_renders` and
  `test_every_viewset_view_is_reached`. If the sweep misses a `lotbatch` view, add a lot-batch URL to the sweep's
  start list (`START` or the computed URLs in `setUpClass`) — a CoreUI-only test, note it for Task 8.
- [ ] **Step 5:** `uv run python example/manage.py makemigrations --check --dry-run` → no changes. Commit
  `example: port nested roast batches and the lot NavBar from django-crud-views-tabler@5b8a9d4, c578ae0`.

### Task 6: Lot tree (Tabler `9ba5409`, `880147e`, `e029966` navigation part, `6928dd5`)

**Files:**
- Create: `example/roastery/navigation.py` (Tabler's file at `6eca0a9`, unchanged)
- Modify: `example/roastery/views.py` (tree mixins and their use, Tabler's hunks; `FlatLotTreeMixin` docstring from
  `6928dd5`)
- Create: `example/roastery/templates/roastery/lot_page.html`, `example/roastery/templates/roastery/lot_tree_node.html`
- Create: `example/static/acme/lot-tree.js`
- Modify: `example/static/acme/acme.css` (`.acme-tree-stack` rule, Tabler's text)
- Modify: `example/roastery/templates/roastery/session_detail.html`
- Modify: `example/config/showcode.py` (`APP_FILES` gains `"navigation.py"` before `"views.py"`)
- Test: `example/roastery/tests.py`, `example/dashboard/tests.py`

**Interfaces:** Consumes Task 5's `cv_lot_batch` and Task 2's tree classes. Context variable `lot_tree` (resolved
navigation) is what `lot_page.html` renders.

- [ ] **Step 1: Tests.** Port `9ba5409`'s roastery tests and `880147e`'s dashboard test
  `test_code_panel_shows_the_lot_tree_declaration`, re-writing markup assertions for CoreUI. Add:
  - `test_lot_tree_toggle_is_coreui`: lot detail page has `data-coreui-toggle="collapse"` and
    `data-coreui-target="#lot-tree"`, and `example/static/acme/lot-tree.js` contains
    `[data-coreui-target="#lot-tree"]`.
  - `test_session_detail_puts_the_facts_first`: on session detail, the "Session" card comes before the "Scores" card
    and neither sits in a `col-lg-3`.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Python: create `navigation.py`, apply the views/showcode hunks. Templates (spec §3):
  - `lot_page.html`: structure of `$T/example/roastery/templates/roastery/lot_page.html` at `6eca0a9`, CoreUI markup:
    card header `card-header py-2 d-flex align-items-center`, title `h6 mb-0 small text-body-secondary
    text-uppercase`, toggle `btn btn-ghost-secondary btn-sm ms-auto d-lg-none` with `data-coreui-toggle="collapse"
    data-coreui-target="#lot-tree" aria-controls="lot-tree" aria-expanded="true"`, icon `{% icon "cil-chevron-double-down" %}`
    (`{% load coreui %}`), body `card-body p-2`; `navigation.css` in `extra_head`, `tree.js` (defer) in `extra_js`.
  - `lot_tree_node.html`: Tabler's markup with badges `bg-secondary-subtle text-secondary-emphasis` (depth 0) /
    `bg-success-subtle text-success-emphasis`, count `text-body-secondary`, caption `text-body-secondary`.
  - `lot-tree.js`: Tabler's script, selector `[data-coreui-target="#lot-tree"]`, comment says CoreUI.
  - `session_detail.html`: Session card first (`col-12`, its `dl` laid out as one row: `col-sm-4` items), Scores card
    second (`col-12`); update the template comment as Tabler's.
- [ ] **Step 4:** `cd example && uv run pytest -n auto` → PASS (incl. `test_every_page_uses_coreui_classes_only` and
  `test_every_page_has_no_data_bs`, which now crawl tree pages). `check --fail-level WARNING` clean.
- [ ] **Step 5:** Commit `example: port the green-lot tree from django-crud-views-tabler@9ba5409, 880147e, e029966, 6928dd5`.

### Task 7: Docs, tracker section, CLAUDE.md

**Files:** `docs/theme_internals.md`, `docs/demo.md`, `superpowers/notes/upstream-tracker.md`, `CLAUDE.md`

- [ ] **Step 1:** Tracker: dated section `## 2026-12-02: upstream 6a0fe2ab — link access, experimental navigation`
  (link access #407–#422 and #404: no change needed, suites green; experimental navigation adopted; the entries
  Tasks 2–3 added; Tabler findings 45, 47/48 behaviour noted for the demo).
- [ ] **Step 2:** `docs/theme_internals.md`: experimental keys and conditional registration, `menu_sidebar.html`,
  tree CSS classes, "Using experimental navigation with CoreUI" (install app, `CRUD_VIEWS_NAVS`, render with the
  sidebar template from `nav_menu.html`, include `navigation.css`/`tree.js` on tree pages). `docs/demo.md`: lot
  NavBar, nested batches, tree, menu behaviour changes.
- [ ] **Step 3:** `CLAUDE.md`: drop `acme_nav` (and its `libraries` mention); name `crud_views_experimental`,
  `config/navigation.py`, `roastery/navigation.py`, the lot tree/NavBar, the new keys in the theme bullet list, and
  `dev/acme_example_drift.md`.
- [ ] **Step 4:** `uvx nox -s docs` → strict build passes.
- [ ] **Step 5:** Commit `docs: experimental navigation in the theme guide, demo page, tracker and CLAUDE.md`.

### Task 8: Drift record and full verification

**Files:** Create `dev/acme_example_drift.md`; modify `dev/README.md` (link it); tracker (browser pass).

- [ ] **Step 1:** Run `python3 ../django-crud-views/superpowers/prompts/acme-example-sync/drift.py report --adminlte
  ../adminlte/django-crud-views-adminlte` (needs this branch committed) and
  `diff -rq $T/example example -x __pycache__ -x db.sqlite3 -x media -x .pytest_cache`. For every path still
  different from Tabler, `diff` it: a Python difference without a theme reason is fixed (back to the owning task's
  files, own commit), not documented.
- [ ] **Step 2:** Write `dev/acme_example_drift.md`: header (compared Tabler `6eca0a9`, upstream `6a0fe2ab`, this
  branch's commit, date; how to regenerate with the two commands above); table `path | kind (theme markup / theme
  wiring / icon library names / test markup asserts / CoreUI-only tests / old accepted drift) | reason`. Old drift
  from upstream's sync `PROMPT.md` "Known state" listed once by name. Link it from `dev/README.md`.
- [ ] **Step 3:** Full verification, all must pass:

```bash
unset VIRTUAL_ENV
uv run ruff format . && uv run ruff check .
uv run pytest -n auto tests/crispy_coreui
uv run pytest -n auto tests/crud_views_coreui --ds tests.crud_views_coreui.settings
uv run pytest -n auto tests/django_coreui --ds tests.django_coreui.settings
(cd example && uv run pytest -n auto)
uv run python example/manage.py check --fail-level WARNING
uv run python example/manage.py makemigrations --check --dry-run
uvx nox -s docs
```
- [ ] **Step 4: Browser pass** (headless Chromium via Playwright, `task up` server, seeded demo): menu on dashboard and
  a nested order page; lot detail, session detail, nested and flat batch detail; as alex and kim; light and dark;
  1280 and 375 px. Check: `document.documentElement.scrollWidth === clientWidth`; tree toggles open/close by click
  and Enter; 375 px "This lot" card starts collapsed and opens; only the expected sidebar link has `active` in the
  live DOM after CoreUI's script ran; current tree item readable in dark mode (adjust Task 1/2 values + tests if
  not). Record results as a table in the tracker section of Task 7.
- [ ] **Step 5:** Commit `docs: Acme example drift against Tabler, browser pass` (plus any fix commits from Steps 1/4).
