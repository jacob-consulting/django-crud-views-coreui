# Experimental navigation in the CoreUI theme and the Acme demo: design

Date: 2026-12-02. Upstream: django-crud-views `main` at `6a0fe2ab` (#431 closes #430; #429 closes #428). Tabler
sibling: `../django-crud-views-tabler` branch `feature/experimental-navigation` at `6eca0a9` (PR #10, about to become
its `main`; treated as merged). Last CoreUI adoption: #400, #401, #405 (2026-11-22, upstream `5f5918ad`).

## Intent

Two things moved since this repo's last sync:

1. **django-crud-views** gained, after `5f5918ad`:
   - the link-access rework (#407–#422: `check_link_access`, access-checked breadcrumb links) and bulk-toolbar access
     (#404). Stock templates changed only in `bulk_toolbar.html`, `view_card.content.html`,
     `view_list_table.content.html`, none of which the theme overrides. All CoreUI suites pass against the checkout
     unchanged (theme 148, example 265, `check --fail-level WARNING` clean, 2026-12-02); the #404 example test
     (`test_roasters_are_not_offered_cancel`) is already here. **Tracker entry only, no code.**
   - **experimental navigation** (#423, moved into the optional app `crud_views_experimental` by #425; #428 docs;
     #430 visual defaults in `:where()`): named menus and owner-rooted entity trees, 18
     `experimental-navigation-{top,tree}:*` class keys, templates `navbar.html`, `tree.html`, `children.html`,
     `node_content.html`, `navigation.css`, `tree.js`. The CoreUI theme does not support it yet.
2. **The Tabler demo** adopted that feature as a showcase (its spec
   `superpowers/specs/2026-12-01-experimental-navigation-design.md` and `2026-12-02-upstream-430-428-adoption-design.md`
   in the Tabler repo): main menu on the API, lot NavBar, roast batches nested under their lot, a lot tree.
   Upstream's Acme drift tool (`../django-crud-views/superpowers/prompts/acme-example-sync/drift.py report`) lists 16
   paths under `example/`, all from that branch, all missing here.

Why: the theme repos exist to find where django-crud-views is hard to theme before 1.0, and the Acme demo is kept the
same in every theme repo so that differences show the theme, not the app. The maintainer wants the example's Django
code to **drift as little as possible** from Tabler's; every drift that must stay is documented, in this repo.

## Goals

- **Theme support.** A CoreUI project that installs `crud_views_experimental` gets a tree that looks native in CoreUI
  and a sidebar menu template, with no copied upstream template.
- **Demo parity with Tabler.** All 16 paths ported: same Python (models untouched, views, forms, URLs, navigation
  declarations, settings lines, Show code), same tests of behaviour, templates re-written in CoreUI markup.
- **Drift documented** here: every example path that still differs from Tabler after the port, with the reason.
- Tracker, theme guide, demo page and `CLAUDE.md` updated.

## Non-goals

- AdminLTE (`../adminlte/django-crud-views-adminlte`): not touched.
- Upstream's sync `LOG.md` / `baseline.json` and `drift.py accept`: not written; that happens in a normal sync run
  after Tabler's PR merges (maintainer decision, 2026-12-02).
- No change to `../django-crud-views`, `../django-crud-views-extensions` or `../django-crud-views-tabler` (read-only).
- No top-bar (`experimental-navigation-top`) menu template: CoreUI's shell has only the sidebar. The `top:*` keys are
  still registered for projects that use upstream's stock `navbar.html`.
- No collapsible CoreUI `nav-group`s in the sidebar: the menu keeps today's look (see Design §2).
- No reusable split-layout block in the theme; the lot page layout stays demo code, as in Tabler.

## Anti-goals

- Copies of upstream's `crud_views_experimental/navigation/*.html` (they drift silently on an experimental surface).
- A menu conversion that changes who sees which entry beyond the changes Tabler accepted (§2).
- Python in `example/` that differs from Tabler's for no theme reason (drift that is just "written differently").
- Class keys registered without the app installed (upstream raises `crud_views.W362` for unknown keys).
- Any `data-bs-*` in a page (the theme's existing guard tests must keep passing).

## Constraints

- CLAUDE.md fix order: upstream hook (class keys, settings, blocks) → CSS in `crud_views_coreui.css` → a new template
  last. Upstream tracker rule: each theme CSS rule, template or demo workaround caused by an upstream gap gets an entry
  in `superpowers/notes/upstream-tracker.md` in the same commit.
- `django_coreui` must not import crud_views (a test greps it): everything experimental lives in `crud_views_coreui`
  or `example/`. App code under `example/` never imports `django_coreui` or `crud_views_coreui`.
- CoreUI: JS namespace `window.coreui`, data API reads only `data-coreui-*`, CSS variables `--cui-*`. Upstream's
  `tree.js` reads the namespace from `#cv-config` and uses the stock collapse adapter, so it works with the registered
  `coreui` namespace; the demo's own collapse toggle must use `data-coreui-toggle` / `data-coreui-target`.
- nox/CI install django-crud-views from GitHub `main`, which contains `crud_views_experimental` and #431. The local
  `../django-crud-views` checkout is currently on a later branch (`gsd/phase-06.59-…`); `main` @ `6a0fe2ab` is the
  reference, the checkout must also pass.
- The example suites run with `-n auto`.

## Approaches considered

1. **Theme supports the feature, demo uses it (picked, maintainer's go on the recommendation, 2026-12-02).** Theme
   registers CoreUI values for the 18 keys when the app is installed, a few tree CSS rules on theme-owned classes
   (upstream #430's recipe), one sidebar menu template. Demo ports Tabler's changes. Same shape as Tabler, so the
   example's settings and Python stay identical; any CoreUI project benefits.
2. **Demo only** (keys in the example's `CRUD_VIEWS_BUTTON_CLASSES`, template and CSS under `example/`). Cheaper, but
   the theme gains nothing and the example's settings and templates drift further from Tabler's, against the main
   goal.
3. **Override upstream's navigation templates.** Full markup control, but exactly the copies that drift; last resort
   by CLAUDE.md.

## Design

### 1. Theme (`src/crud_views_coreui/`)

**Class keys.** `buttons.COREUI_BUTTON_CLASSES` gains the 18 keys. `apps.py` registers through a
`theme_button_classes(is_installed)` helper in `buttons.py` that drops `workflow:*` without `crud_views_workflow` and
`experimental-navigation-*` without `crud_views_experimental` (Tabler's helper, same name and signature, so the two
`apps.py` stay alike).

- `top:*`: CoreUI/Bootstrap navbar values as Tabler's (`navbar-nav`, `nav-item dropdown`, `nav-link`,
  `dropdown-item`, `active`, `nav-link dropdown-toggle`, `dropdown-header`, `dropdown-menu`).
- `tree:*`: aimed at the look Tabler reached, in CoreUI's vocabulary:
  - `wrapper`: `cv-experimental-navigation-tree cv-coreui-tree` (keep upstream's marker class);
  - `list`: `list-unstyled mb-0 cv-coreui-tree-list`; `item`: `position-relative cv-coreui-tree-item`;
  - `link`: `d-flex align-items-center gap-2 rounded px-2 py-1 text-decoration-none cv-coreui-tree-row`;
  - `link-active`: light primary background, emphasis text, semibold (`bg-primary-subtle text-primary-emphasis
    fw-semibold`), checked for contrast light and dark against the sienna primary;
  - `link-section`: `fw-semibold`; `group`: small uppercase secondary heading, no underline, `+ cv-coreui-tree-row`;
  - `toggle`: a small ghost icon button `+ cv-coreui-tree-toggle`.

**CSS** (`crud_views_coreui.css`), only on the `cv-coreui-tree*` classes (no upstream DOM path, no `nav` prefix):
`.875rem` text; restore small-text size and nested indent that `.small`/`.list-unstyled` would otherwise beat
(Tabler finding 50 has the same cause); item grid gutter and gap; row minimum height and padding; toggle target size;
link colour from `--cui-body-color`, hover tint from CoreUI's nav hover variable (built: `--cui-tertiary-bg`, the list-group action hover, because the
sidebar's nav hover variables are for its dark background and the tree sits in a content card), current item colour readable in
dark mode. Numbers start from Tabler's and are adjusted for CoreUI. Each rule gets a tracker entry.

**Sidebar menu template** (new, not an override): `crud_views_coreui/navigation/menu_sidebar.html`, items only (the
shell owns `ul.sidebar-nav`; upstream's `navbar.html` brings its own `<nav><ul>`, Tabler finding 44, deferred
upstream). Rendering, reproducing today's `example/templates/django_coreui/includes/nav_menu.html`:

- top-level link node → `<li class="nav-item"><a class="nav-link[ active]">{icon nav-icon} label</a></li>`;
- group node → `<li class="nav-title">label</li>` followed by its children as `nav-item`s;
- `active` / `active_ancestor` / `current_page` → `active` on the `nav-link` (CoreUI marks the link, not the item);
  `current_page` → `aria-current="page"`; upstream's hidden "Current section" text pattern for a group that holds the
  current page where it fits a heading;
- the icon rendered with CoreUI's `nav-icon` class (via `{% cv_icon %}` or the shell's `{% icon %}`, builder's call).
  Same documented limits as Tabler's: a group's own URL is not rendered; one level of children.

No theme script: `tree.js` and the collapse adapter work through the registered namespace and prefix.

**Theme tests** (`tests/crud_views_coreui/`): test settings add `crud_views_experimental`; keys registered with the app
and absent without it (helper tested with a fake `is_installed`, no W362); a resolved tree renders with the theme
classes and no `data-bs-`; the sidebar template renders links, group titles, `active` and `aria-current`; the tree CSS
names no upstream DOM path.

### 2. Demo main menu (port of Tabler `9c056b6`)

- `settings.py`: `crud_views_experimental` after `crud_views` in `INSTALLED_APPS`; `CRUD_VIEWS_NAVS = {"main":
  "config.navigation.main"}`; `acme_nav` leaves `TEMPLATES['OPTIONS']['libraries']`. Same lines and comments as
  Tabler's.
- `config/navigation.py`: Tabler's file, with only the library-qualified icon values in CoreUI's words
  (`tabler:dashboard` → `coreui:cil-speedometer`, `tabler:code` → `coreui:cil-code`, `tabler:layout-grid` →
  `coreui:cil-grid`, `tabler:palette` → `coreui:cil-brush`, `tabler:users` → `coreui:cil-people`, the icons today's
  menu uses) and the docstring's rendering sentence. Semantic names stay as they are.
- `example/templates/django_coreui/includes/nav_menu.html`: resolves `main` and renders it with the theme's sidebar
  template. `config/templatetags/acme_nav.py` is deleted.
- Accepted behaviour changes, as in Tabler: on nested order/subscription pages **Customers** is active; on the users
  "new" page Users is not; nested lot pages mark **Green lots**, flat batch pages **Roast batches**; and (Tabler
  finding 45) **Sales/Customers shows for every signed-in user**, because the Guardian customer list passes
  `check_link_access` and scopes its rows.
- Sidebar look: unchanged (flat `nav-title` headings, my call: no visible change and the same structure as Tabler's
  vertical menu).

### 3. Roast batches under their lot, lot NavBar, lot tree (Tabler `5b8a9d4`, `c578ae0`, `9ba5409`, `880147e`, `e029966`, `6928dd5`)

Python ported unchanged: `roastery/forms.py` (`LotBatchForm`, the `"lot" in self.fields` guard),
`roastery/urls.py`, `roastery/views.py` (`cv_lot_batch` named `lotbatch`, `lot_navbar`/`LotNavbarMixin`,
`LotTreeMixin`, `FlatLotTreeMixin`, the lot-batch views, the "Sessions" context button removed),
`roastery/navigation.py` (`lot_tree`, provider choosing the flat or nested side), `config/showcode.py`
(`navigation.py` in `APP_FILES`). Read Tabler's files for the details; their design §3–§5 explains them.

Templates and static, re-written in CoreUI markup:

- `roastery/templates/roastery/lot_page.html`: extends `project/crud_views.html`; `navigation.css` in `extra_head`,
  `tree.js` (defer) in `extra_js`; a `row g-3` with a `col-lg-3` card headed "This lot" holding
  `{% render_navigation lot_tree %}` and a `col-lg-9` with `block.super`. Below lg the card collapses behind a toggle
  in its header (`d-lg-none`, `data-coreui-toggle="collapse"`, `data-coreui-target="#lot-tree"`), icon from CoreUI
  Icons (e.g. `cil-chevron-double-down`; a new semantic name only if needed, with an `ACME_ICONS` entry).
- `static/acme/lot-tree.js`: Tabler's script with the selector `[data-coreui-target="#lot-tree"]`.
- `roastery/templates/roastery/lot_tree_node.html`: same structure; badges in CoreUI vocabulary (lot average
  `bg-secondary-subtle text-secondary-emphasis`, session averages `bg-success-subtle text-success-emphasis`, counts
  `text-body-secondary`).
- `static/acme/acme.css`: the `.acme-tree-stack` rule.
- `roastery/templates/roastery/session_detail.html`: Tabler's rearrangement (the page sits in the tree's col-lg-9, so
  the side card would be too narrow): the "Session" facts card first, full width, then the scores card full width.
  CoreUI's existing `dl` markup stays, laid out as one row instead of a column.

### 4. Tests (Tabler `dashboard/tests.py`, `roastery/tests.py`)

Port all of Tabler's new and changed tests: the 249 added roastery lines (nested batches, NavBar, tree on and off
the right pages, flat/nested links, modals without tree, tree assets only on tree pages), the dashboard menu tests
(entries per demo user, nested order marks Customers, users-create does not mark Users, Sales for every user, Show
code lists `navigation.py`), and the icon-vocabulary changes (walk `main.items`; `config/navigation.py` allowed to
name a library). Behaviour assertions stay; markup assertions use CoreUI's markup (active on `nav-link`, sidebar
located the way this repo's tests already locate it): Tabler's regexes `<a class="nav-link" href=` and
`<li class="nav-item active">` are rewritten for that.

This repo's page sweeps (`test_every_page_renders`, `test_every_viewset_view_is_reached` in `dashboard/tests.py`,
which Tabler lacks) must reach the new `lotbatch` views; extend their URL list (builder's call how). This is existing
CoreUI-only test drift, not new.

### 5. Drift documentation

New `dev/acme_example_drift.md` (maintainer notes, not published): baseline = Tabler commit and upstream commit
compared; then a table of every `example/` path that differs from Tabler after the port, with the kind of
difference and the reason. Expected: theme-owned paths (templates, `acme.css`, `icons.py` values,
`templates/django_coreui/`), `config/navigation.py` (icon values only), test markup assertions, plus the old
accepted drift from upstream's sync `PROMPT.md` "Known state" (listed once by name, not re-litigated). The builder
produces the table from a real diff after the port; any Python difference that is not a theme reason is fixed, not
documented. `docs/development.md` or `dev/README.md` links it.

### 6. Docs and tracker

- `superpowers/notes/upstream-tracker.md`: a dated section for upstream `6a0fe2ab` (link access and #404: nothing to
  change; experimental navigation adopted) and new entries for each theme CSS rule and the sidebar template, citing
  the Tabler finding numbers where the cause is the same (44, 45, 47/48, 50).
- `docs/theme_internals.md`: the experimental keys and their conditional registration, the sidebar template, the
  tree CSS; a short "Using experimental navigation with CoreUI" (install the app, render `main` with the sidebar
  template, include `navigation.css`/`tree.js` on tree pages).
- `docs/demo.md`: the lot NavBar, nested batches and tree.
- `CLAUDE.md`: `acme_nav` gone; `crud_views_experimental`, `config/navigation.py`, `roastery/navigation.py`, the lot
  tree and NavBar mentioned; the drift file named.

### 7. Verification

All four suites with `-n auto`, `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run`, ruff,
`uvx nox -s docs`; `drift.py report` re-run and every remaining path covered by the drift file. Browser pass
(headless Chromium): menu, lot detail, session detail, nested and flat batch detail, as alex and kim, light and dark,
1280 and 375 px, no sideways scroll, tree and "This lot" toggles work; recorded in the tracker. The shell's
`ul.sidebar-nav` carries `data-coreui="navigation"`, so CoreUI's own script also marks the link that matches the URL
`active`: confirm it adds nothing beyond the server-side marking (e.g. on nested order pages only Customers is
active).

## Left to the builder

Exact CoreUI classes and CSS numbers; whether the sidebar template uses `{% cv_icon %}` or `{% icon %}`; the toggle
icon; tracker entry numbering; test file layout; commit split; branch name (`feature/experimental-navigation`
suggested).
