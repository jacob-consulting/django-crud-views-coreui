# Acme example: what differs from the Tabler theme's copy, and why

The Acme Roasters demo (`example/`) is kept the same in every theme repo, so that a difference between two demos shows
the theme, not the app. This file lists every path under `example/` that still differs from
django-crud-views-tabler's copy, with the reason. A Python difference without a theme reason is a bug to fix, not a
line to add here.

Compared on 2026-12-02: Tabler `feature/experimental-navigation` @ `6eca0a9` (its PR #10, about to become its `main`)
against this repo's `feature/experimental-navigation` after the experimental navigation port (spec
`superpowers/specs/2026-12-02-experimental-navigation-design.md`), with django-crud-views `main` @ `6a0fe2ab`.
Upstream's sync record (`../django-crud-views/superpowers/prompts/acme-example-sync/LOG.md`, `baseline.json`) is not
updated by this work; the next regular sync run does that once Tabler's PR is merged.

To regenerate:

```shell
diff -rq ../django-crud-views-tabler/example example -x __pycache__ -x db.sqlite3 -x media -x .pytest_cache
python3 ../django-crud-views/superpowers/prompts/acme-example-sync/drift.py report   # all three theme repos
```

## Identical to Tabler

Every other file under `example/`. From the experimental navigation port in particular: `roastery/forms.py`,
`roastery/urls.py`, `roastery/navigation.py`, `roastery/tests.py`, `config/templatetags/` (`acme_nav.py` deleted in
both).

## Different, and why

Kinds: **markup** (the theme's own classes, components and data attributes), **vocabulary** (the same meaning in the
theme's colour and icon names; Tabler's palette `green`/`azure`/`orange`/... is CoreUI's theme colours
`success`/`info`/`warning`/...), **wiring** (theme package names, paths, URLs), **deploy** (Tabler's public demo on
Render), **tests** (assertions about the theme's markup, CoreUI-only guards).

### Upstream `b6dc4f10` (2026-12-06): not yet in Tabler

Drift to close, not a deliberate difference. This repo's demo follows django-crud-views #457
(`OrderedUpDownPermissionRequired` renamed to `OrderedDownViewPermissionRequired`, no alias) and takes
`ListViewFilterFormHelper`, `CustomFormViewPermissionRequired`, `CustomFormNoObjectViewPermissionRequired`,
`NaturalTimeColumn` and `cv_is_modal_request` from their package-level paths (#438, #442). Tabler's demo still has the
old import and fails to import `catalog/views.py` against upstream `main`; it needs the same change, after which these
rows go away.

| Path | Kind | What differs |
|---|---|---|
| `catalog/views.py`, `roastery/views.py`, `showcase/views.py`, `sales/views/{customers,order_actions,orders,subscriptions}.py` | pending | the import changes above |
| `dashboard/tests.py` | pending | `PublicImportTests` guards those imports; port it with them |

### Experimental navigation port (2026-12-02)

| Path | Kind | What differs |
|---|---|---|
| `config/navigation.py` | vocabulary | the five library-qualified icons: `coreui:cil-speedometer`, `cil-code`, `cil-grid`, `cil-brush`, `cil-people` for `tabler:dashboard`, `code`, `layout-grid`, `palette`, `users`; the docstring describes CoreUI's sidebar (no top bar) |
| `config/settings.py` | wiring | the same three changes as Tabler (`crud_views_experimental`, `CRUD_VIEWS_NAVS`, `acme_nav` gone); the comment says "(sidebar)", Tabler's "(sidebar and top bar)". Older: the theme apps and their comment, the crispy pack, `COREUI = {"edition": "free"}`, `CRUD_VIEWS_ICONS` / `COREUI_ICON_ALIASES` (Tabler: `TABLER_ICON_ALIASES`); deploy: Tabler's `ALLOWED_HOSTS` default adds its demo host and it sets `CSRF_TRUSTED_ORIGINS`; `crud_views_object_detail` sits after `crud_views` here and before the theme in Tabler, a leftover of the time this theme overrode object-detail templates (tracker U11); the order no longer matters |
| `config/showcode.py` | wiring | the same `APP_FILES` change; older: theme package paths and `data-coreui-theme` |
| `templates/django_coreui/includes/nav_menu.html` (Tabler: `templates/django_tabler/includes/nav_menu.html`) | markup | the shell's own override path; CoreUI renders `main` once with `crud_views_coreui/navigation/menu_sidebar.html`, Tabler twice (sidebar, top bar) |
| `roastery/views.py` | vocabulary | older only: `score_badge` colours (`success`/`info`/`warning`, subtle badge); every navigation change is byte-identical |
| `roastery/templates/roastery/lot_page.html` | markup | same structure; CoreUI card header and ghost button, `data-coreui-toggle`/`data-coreui-target`, `{% icon "cil-chevron-double-down" %}` |
| `roastery/templates/roastery/lot_tree_node.html` | markup | same structure; subtle badges, `text-body-secondary` |
| `roastery/templates/roastery/session_detail.html` | markup | the same rearrangement (session facts first, both cards full width); CoreUI keeps its `dl` (three `col-sm-4` items) where Tabler has a datagrid |
| `static/acme/lot-tree.js` | markup | selector `[data-coreui-target="#lot-tree"]`, comments name CoreUI |
| `static/acme/acme.css` | markup | the `.acme-tree-stack` rule is identical; the rest of the file is each theme's brand |
| `dashboard/tests.py` | tests | Tabler's menu tests ported with CoreUI's sidebar markup (`active` sits on the `nav-link`; one sidebar, no header menu); CoreUI-only: `LotPageMarkupTests` (toggle attributes, session card order), the page sweep (`test_every_page_renders` and friends); the finding-45 comment does not name Tabler (`OriginTests.test_no_tabler_left`) |

### Older drift (accepted at the first sync baseline, 2026-11-23; unchanged here)

| Path | Kind | What differs |
|---|---|---|
| `catalog/models.py`, `catalog/seed.py` | vocabulary | flavour-note colour help text and seed colours; `catalog/migrations/0003_flavornote_color_help_text.py` (CoreUI only) records the help text |
| `sales/models.py` | vocabulary | `AVATAR_COLORS`; `Order.steps` has a `done` key here (upstream sync "Known state" 1) |
| `sales/views/addresses.py`, `sales/views/customers.py`, `sales/views/subscriptions.py`, `shipping/views.py` | vocabulary | badges and avatars built in Python, in CoreUI's subtle classes |
| `config/icons.py` | vocabulary | `ACME_ICONS` values (`cil-*`); same semantic names |
| `config/views.py` | wiring | `THEME_PACKAGES`, `THEME_DOC_URL`, theming-page texts |
| `showcase/models.py`, `showcase/views.py`, `showcase/management/commands/seed_demo_showcase.py` | wiring | the crispy pack's layout objects (`django_coreui.crispy.layout`) and doc names |
| `catalog/templates/…`, `dashboard/templates/…`, `sales/templates/…`, `shipping/templates/…`, `showcase/templates/…`, `templates/project/…`, `templates/registration/login.html`, `dashboard/static/dashboard/revenue-chart.js`, `static/acme/code-panel.js` | markup | each theme's markup; `dashboard/index.html` renders `order.state_badge` here, Tabler hard-codes it (upstream sync "Known state" 2) |
| `templates/django_coreui/` / `templates/django_tabler/` | markup | each shell's branding overrides |
| Tabler only: `dashboard/static/dashboard/app.css` | markup | ApexCharts cannot apply opacity to Tabler's `oklch()` colours; CoreUI's colours need no fix |
| `sales/tests/test_bulk.py`, `test_customers.py`, `test_navbar.py`, `test_orders.py`, `shipping/tests.py`, `showcase/tests.py` | tests | assertions about each theme's markup; test order |
| `config/settings_demo.py`, `config/test_demo.py` | deploy | the settings comment names only the Render host (this repo has no local tunnel host); `test_local_tunnel_host_is_not_allowed` is Tabler only |
| repo root: `render.yaml`, `.github/workflows/demo.yml` | deploy | service `django-crud-views-coreui-demo`; deploys only when the workflow is started by hand (no release tags yet), Tabler also deploys on `v*` tags |
