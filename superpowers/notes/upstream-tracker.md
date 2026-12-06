# Upstream tracker: what a non-Bootstrap-JS theme needs from django-crud-views

Living list of upstream changes that would make theming django-crud-views cheaper, collected while building the
CoreUI theme (`crud_views_coreui`, `django_coreui`). Its sister file in the Tabler project is
`../tabler-test/dev/crud_views_upstream_findings_roastery.md`; entries already filed there are not repeated, only
referenced.

CoreUI 5 is a Bootstrap 5 fork with the same class names, but its JavaScript namespace is `coreui` (not
`bootstrap`), it only reacts to `data-coreui-*` attributes (never `data-bs-*`) and its CSS custom properties are
`--cui-*` (not `--bs-*`). Any theme built on a Bootstrap fork that renamed those (CoreUI today; others later) hits the
same spots. That is what this file is about.

Rule: every theme template override, theme CSS rule or demo workaround that exists because of an upstream gap gets an
entry here in the same change that adds it.

References are against the sibling checkouts: `../django-crud-views` `main` @ `fa2f0a7b` (2026-11-19, includes
ViewSet Navigation #383 and its navbar class keys #386; re-checked, U1-U6 unchanged from `8cc4c05a`). Paths without a
repo prefix are in django-crud-views. Since 2026-11-21 the theme builds on `49d5173a` (#391, #393, #394 adopted) and
django-crud-views-extensions `fd06c91` (0.4.0); the line references in the entries below are historical.

Status: **anticipated** (found by reading the code, not yet hit while building), **confirmed** (the theme needed a
workaround), **filed** (issue number), **fixed** (merged upstream, PR number; the theme workaround is still in place),
**done** (fixed upstream and adopted here).

Severity: **blocker**, **annoyance**, **cosmetic** (same meaning as in the Tabler findings file).

## Close-out (2026-11-20, after the browser pass)

Every entry was re-checked against `../django-crud-views` @ `fa2f0a7b` and `../django-crud-views-extensions` @
`667f27a9` and in the browser (alex, sam, kim; light, dark and auto; 375px). Nothing is filed or done upstream yet.

2026-11-21: U1 and U2 filed together as django-crud-views #391 (theme-registered data-attribute prefix,
`register_data_prefix()` / `{% cv_data_prefix %}`, prefix read by `tabs.js` from `#cv-config`). U8 was considered for
that issue and deliberately left out; revisit when a third theme exists or a registration bug appears.
2026-11-21: U9 and U10 filed together as django-crud-views #393 (keys `breadcrumb:list` / `:item` / `:item-active`;
`aria-sort` and the sort icon from `column.is_ordered`, which also fixes the icon on prefixed tables).
2026-11-21: U5 filed as django-crud-views #394 (six `--cv-*` tokens read as `var(--cv-x, var(--bs-x, fallback))`, never
declared upstream; gutter via `gx-3`; help-button rule stays). U12 follows with the same token names.
2026-11-21: U12 filed as django-crud-views-extensions #6 (same chains, plus `--cv-border-color-translucent` and
`--cv-highlight-bg`; hard fallbacks everywhere); #394 got a comment asking its docs to state the naming rule.

2026-11-21, later the same day: all four issues fixed and closed upstream.

| Issue | Entries | Fixed by | Merge commit | What landed |
|---|---|---|---|---|
| django-crud-views #391 | U1, U2 | PR #395 | `95d40ddf` | `register_data_prefix()`, `{% cv_data_prefix %}`; prefix on actions-menu toggle, language selector, vertical tabs, accordion group; `data-data-prefix` in both config tags, read by `tabs.js` on every init/dispose scan. Default output byte-identical apart from `data-data-prefix="bs"`. |
| django-crud-views #393 | U9, U10 (and C8) | PR #396 | `4ec93cb9` | keys `breadcrumb:list`, `breadcrumb:item`, `breadcrumb:item-active`; header `aria-sort` and sort icon from the bound column's ordering, so default-ordered and prefixed tables show their real sort state. |
| django-crud-views #394 | U5 | PR #397 | `49d5173a` | six `--cv-*` tokens read with Bootstrap and literal fallbacks (twelve uses); compact formset rows use `gx-3`; the help-button `--bs-btn-color` bridge stays. |
| extensions #6 | U12 | PR #7 | `c23739cb` | both typeahead skins read five `--cv-*` tokens as `var(--cv-x, var(--bs-x, <hard>))`; released in 0.4.0 (`fd06c91`). |

Adopted (2026-11-21, PR #3, merged to `main` as `c895d3f`; design
`superpowers/specs/2026-11-21-adopt-upstream-fixes-design.md`): `../django-crud-views` pulled to `49d5173a`.

- U1, U2: `register_data_prefix("coreui")` in `CrudViewsCoreuiConfig.ready()`; the four `data-coreui-` template copies
  and `coreui-tabs.js` are deleted. Guards: every test app page (full and modal partial) renders without `data-bs-`,
  `#cv-config` carries `data-data-prefix="coreui"`, and a scan of upstream's templates and scripts finds no hard-coded
  `data-bs-`.
- U11: E002 checks only `crud_views` (the form frame and table overrides remain); `crud_views_object_detail` may come
  anywhere.
- U9: `breadcrumb:list` = `breadcrumb my-0`; the CSS rule is gone.
- U10, C8: the theme's `table.thead` copy is gone; upstream's header sets `aria-sort` and the icon from the table's
  ordering, prefixed tables included (`test_bulk_prefixed_sort_shows_the_icon` is an ordinary test now).
- U5, U12: the theme sets the `--cv-*` tokens from `--cui-*` (element-scoped); the `--bs-*` re-mapping and the gutter
  rule are gone (upstream uses `gx-3`); the help-button `--cui-btn-color: var(--bs-btn-color)` bridge stays. The
  example requires django-crud-views-extensions >= 0.4.0.
- U3: the overrides it relied on are gone; dropdowns now work through the prefix and CoreUI's data API. Still deferred.
- U4: unchanged; upstream's `adapters.js` did not change, `coreui-adapters.js` stays. Its tooltip placement wrapper could
  derive `data-coreui-placement` from the prefix now in `#cv-config`; worth filing together with a namespace value.

Browser pass after adoption (Acme Roasters, alex, Chrome via Claude in Chrome, 1548px window, 2026-11-21):

| Check | Page | Mode | Result |
| --- | --- | --- | --- |
| `#cv-config` prefix `coreui`, no `data-bs-` in the page; second pill switches tab and pane | `/product/<id>/detail/` (tabs-vertical) | light | pass |
| accordion: second group opens, first closes; no `data-bs-` | `/lot/<id>/detail/` (accordion) | light | pass |
| `⋯` actions menu opens (`aria-expanded="true"`, `.show`) | `/lot/<id>/detail/` | light | pass |
| header breadcrumb `breadcrumb my-0`, computed bottom margin 0 | `/lot/<id>/detail/` | light | pass |
| sorted column: `aria-sort="ascending"` + icon; unsorted columns `none` | `/orders/?sort=number` | light | pass |
| tokens resolve to CoreUI dark values; table headers and `?` buttons `rgba(255,255,255,.87)` | `/orders/manage/` | dark | pass (see note) |
| same, light values (`rgba(37,43,54,.95)`, `--cv-body-bg` `#fff`) | `/orders/manage/` | light | pass |
| typeahead select popup opaque, options readable | `/orders/create/` | dark | pass |
| compact formset: `row gx-3` headings and fields, gutter 1rem, columns aligned to 1px, row card dark | `/customer/<id>/order/create/` | dark | pass |

Note: the first manage-page check showed `#495057` headers on the dark page, because the browser still had the
pre-pull `manage.css` (reading `--bs-*`) cached next to the new theme CSS (setting only `--cv-*`). After a cache reload
it passed. The theme's and upstream's stylesheets must be upgraded together; hashed static file names
(`ManifestStaticFilesStorage`) do that in production. Not checked in the browser: tabs inside a modal (no demo view
opens an object detail in a modal; covered by `test_cv_config_publishes_the_coreui_prefix`), the language selector (the
demo has no i18n; covered by `test_no_data_bs_on_any_testapp_page`), the prefixed bulk list (covered by
`test_bulk_prefixed_sort_*`), 375px.

| Entry | Final status | Handled by (theme side) |
|---|---|---|
| U1 | done (#391, PR #395; adopted 2026-11-21) | `register_data_prefix("coreui")` in `ready()`; no template copies |
| U2 | done (#391, PR #395; adopted 2026-11-21) | nothing; upstream's `tabs.js` reads the prefix (`coreui-tabs.js` deleted) |
| U3 | deferred (superseded by #391, adopted) | nothing; upstream's dropdown templates write `data-coreui-*` through the prefix and CoreUI's data API opens them (row menus keep the fixed popper strategy) |
| U4 | done (#398, PR #401 @ `ee82aea1`; adopted 2026-11-22) | `register_js_namespace("coreui")` and `register_tooltip_placements({"context": "bottom"})` in `ready()`; `coreui-adapters.js` deleted |
| U5 | done (#394, PR #397; adopted 2026-11-21) | `src/crud_views_coreui/static/crud_views_coreui/crud_views_coreui.css`, `--cv-*` block (`--cv-secondary-text-emphasis` from `--cui-body-color`) |
| U6 | confirmed | `scripts/vendor_templates.py` / `django_coreui.crispy.vendored.rewrite` (`data-bs-` -> `data-coreui-` in the crispy pack) |
| U7 | confirmed (demo) | semantic icon names: `example/config/icons.py` `ACME_ICONS` -> `CRUD_VIEWS_ICONS` and `COREUI_ICON_ALIASES` (`django_coreui/icons.py`) |
| U8 | anticipated, not hit | nothing to work around; `src/crud_views_coreui/apps.py` is the duplicated `ready()` |
| U9 | done (#393, PR #396; adopted 2026-11-21) | class key `breadcrumb:list` = `breadcrumb my-0` |
| U10 | done (#393, PR #396; adopted 2026-11-21) | nothing; upstream's header |
| U11 | reduced (2026-11-21) | system check `crud_views_coreui.E002`, now `crud_views` only (two layout overrides remain) |
| U12 | done (extensions #6, PR #7, 0.4.0; adopted 2026-11-21) | `crud_views_coreui.css`, `--cv-*` tokens on `.cv-typeahead, .cv-typeahead-select` |
| U13 | done (#403, PR #405 @ `5f5918ad`; browser check passed 2026-11-22, #403 closed) | nothing; the fix reads the prefix the theme already registers (`register_data_prefix("coreui")`) |
| C10 | done (#399, PR #404 @ `822f737c`; checked 2026-11-23) | nothing; the stock table and card templates follow `view.cv_bulk_buttons`. `test_roasters_are_not_offered_cancel` pins it in the demo |
| C11 | done (#400, PR #402 @ `71f59256`; adopted 2026-11-23) | `bulk:primary` … `bulk:danger` and their `:icon` keys in `COREUI_BUTTON_CLASSES`, the `context:*` values; the demo's "Cancel orders" sets `cv_action_variant = "danger"` |

U8 verdict: not worth an issue of its own. Two themes repeat a dozen lines of registration and the duplication hides no
bug. #391 shipped `register_data_prefix()` without a `register_theme()` helper, so the theme's `ready()` now makes six
registrations; revisit when a third theme exists or a registration bug appears.

## 2026-11-23: bulk variants adopted, CI and Read the Docs

- PR #5 (`b1a8fbd`): C11 adopted (`bulk:*` variant keys = `context:*` values, demo "Cancel orders" is `danger`), C10
  recorded as done; browser check passed (headless Chromium, see C11 under "Still open").
- PR #6 (`439d799`): GitHub workflows Tests (Python 3.12-3.15 x Django 4.2/5.2/6.1 against django-crud-views `main`,
  coverage to Codecov), Lint (ruff, `nox -s package`) and Docs (`mkdocs build --strict`), as in the Tabler theme;
  `CODECOV_TOKEN` secret set. Design and plan: `superpowers/specs|plans/2026-11-23-ci-pr-checks*`.
- PR #7 (`5607a3b`): `.readthedocs.yaml`; the docs are live at https://django-crud-views-coreui.readthedocs.io/ (Read the
  Docs project connected through the Read the Docs Community GitHub App; every PR gets a preview build and check).
  Design and plan: `superpowers/specs|plans/2026-11-23-readthedocs*`.
- Upstream, no theme change: django-crud-views PR #406 corrects the theme guide's "Authorized data in overridden
  templates", which still said the bulk toolbar renders destinations without access checks (stale after #399).

## 2026-12-02: upstream `6a0fe2ab`, experimental navigation adopted

Design and plan: `superpowers/specs|plans/2026-12-02-experimental-navigation*`. Tabler did the same on its branch
`feature/experimental-navigation` (`6eca0a9`); the demo ports its example changes.

- Link access (#407–#422, `check_link_access`, access-checked breadcrumb links) and bulk-toolbar access (#404): no
  theme change. No overridden template changed upstream; all suites passed against the checkout before this work
  (theme 148, example 265).
- Experimental navigation (#423, #425, #428, #430): adopted. Theme: the 18 class keys (only with the app installed),
  the tree CSS (N2, N3), the sidebar menu template (N1). Demo: main menu on `config/navigation.py` (`acme_nav.py` gone),
  roast batches nested under their lot (`lotbatch`), the lot NavBar, the lot tree. Behaviour changes, as in Tabler:
  nested order/subscription pages mark Customers; the users "new" page marks nothing; Sales/Customers shows for every
  signed-in user (the Guardian list passes `check_link_access`, Tabler finding 45, upstream: expected).
- Example drift against Tabler after the port: `dev/acme_example_drift.md`.
- Browser pass (2026-12-02, headless Chromium 149 via Playwright 1.61; alex and kim, light and dark, 1280 and 375 px;
  dashboard, nested order detail, lot detail, cupping session detail, nested and flat batch detail; 48 loads):

  | Check | Result |
  | --- | --- |
  | every page 200, no sideways scroll (`scrollWidth === clientWidth`) | pass |
  | sidebar: exactly one `a.nav-link.active` in the live DOM after CoreUI's navigation script (`/` on the dashboard, `/customer/` on the nested order, `/lot/` on lot, session and nested batch pages, `/batch/` on the flat batch page) | pass |
  | tree on the four lot pages, current item = the page (flat batch page: flat batch link) | pass |
  | current tree item contrast (`text-primary-emphasis` on `bg-primary-subtle`, sienna): light 10.9:1, dark 7.2:1 | pass |
  | tree toggle: click closes, Enter reopens (`aria-expanded` true -> false -> true) | pass |
  | 375 px: "This lot" card starts collapsed, the header toggle opens it | pass |
  | score badges on one line in the col-lg-3 card | failed first (N3), pass after the N3 rule |

## 2026-12-06: upstream `b6dc4f10`, rc1 hardening adopted

Design and plan: `superpowers/specs|plans/2026-12-06-adopt-upstream-b6dc4f10*`. Previous sync: `6a0fe2ab`.

- #457 renamed `OrderedUpDownPermissionRequired` to `OrderedDownViewPermissionRequired` with no alias, which broke the
  demo (`catalog/views.py` failed to import: 244 example tests and `manage.py check`). Upstream's CoreUI canary (#454)
  runs only our `tests` nox session, not `examples`, so it stayed green. Fixed in the demo.
- #446: W001 now uses the stable `get_icon_renderer("coreui")` and `resolve_icon()` instead of the private
  `_get_renderers` / `_icon_str`; behaviour unchanged.
- #442, #438: the demo imports `ListViewFilterFormHelper`, `CustomForm*PermissionRequired`, `NaturalTimeColumn` and
  `cv_is_modal_request` from the package level (`PublicImportTests` guards it). Demo tests keep `_REGISTRY` and
  `crud_views_settings`, which upstream now classifies as internal (test-only use here).
- No action: the W352/W357 split (#465), the removed `crud_views/shared/config.html` (never overridden here), the W111
  layout check (#458; the theme and the demo pass), the raised floors (#463: Django 4.2.8, Guardian 3.3.1, polymorphic
  4.6.0; our own `django (>=4.2)` stays, django-crud-views enforces 4.2.8), German catalogues (#455).
- Tabler's demo needs the same import changes: `dev/acme_example_drift.md`.
- Suites after the change: crispy 37, theme 167, shell 88, example 290; system check clean.

## 2026-12-06: #466 card action emphasis adopted ahead of merge

Design and plan: `superpowers/specs|plans/2026-12-06-card-action-emphasis*`. Upstream source: branch
`gsd/phase-07.3-render-stock-card-actions-without-filled-buttons-and-documen` @ `e9a120d1`, not yet on `main`
(`b6dc4f10`).

- #466 makes stock card actions unfilled and documents the rule (`docs/reference/buttons.md#emphasis`): repeated list
  and card actions are unfilled, the lead card action keeps a primary outline, filled buttons are for page-level
  regions (form submit, context toolbar, bulk toolbar). The theme's other card keys already conformed; `card:primary`
  and `card:primary:icon` change from `btn-primary` to `btn-outline-primary`.
- The theme owns these values, so nothing breaks if #466 changes before it merges. Re-check at the next sync against
  the merged `buttons.md#emphasis`.
- Tabler still has a filled `card:primary` (its repo).

## Still open (2026-11-21, after PR #3)

#398 (U4) is fixed upstream and adopted here (2026-11-22). Left, none of them blocking:

- **U4**: done. The theme calls `register_js_namespace("coreui")` and
  `register_tooltip_placements({"context": "bottom"})`; `coreui-adapters.js` and its asset-bundle entry are gone.
  The browser check after the adoption passed (2026-11-22): see the U4 entry.
- **U3**: deferred until a theme exists whose library is neither Bootstrap nor a data-API fork.
- **U8**: see the verdict above.
- **U11**: E002 stays for the two layout overrides (`snippets/form_frame.html`, `table/bootstrap5.html`); they are
  theme layout, not upstream gaps.
- **C10** (bulk toolbar shows every action to every viewer): done. Fixed by django-crud-views #399 (PR #404 @
  `822f737c`): the toolbar offers an action only when its destination passes `cv_has_access` and `cv_action_enabled`
  for the viewer, and a source with no action left renders no toolbar and no checkboxes. The theme uses the stock
  table and card templates, so nothing changed here; Kim sees only "Mark roasted" (`test_roasters_are_not_offered_cancel`,
  2026-11-23).
- **C11** (no danger variant for bulk buttons): done. Fixed by django-crud-views #400 (PR #402 @ `71f59256`): a
  dedicated bulk leaf with four class keys `bulk:primary` to `bulk:danger`, selected by the destination's
  `cv_action_variant` (an unset variant renders `secondary`; every stock value is `btn btn-primary`). Adopted
  2026-11-23: `COREUI_BUTTON_CLASSES` sets the four keys and their `:icon` keys to the `context:*` values (the bulk
  toolbar is a page-level button row like the context toolbar), and the demo's "Cancel orders" sets
  `cv_action_variant = "danger"` (`btn btn-outline-danger`; `test_toolbar_buttons_follow_the_destination_variant`).
  Browser check 2026-11-23 (headless Chromium 159): `/orders/` and `/orders/card/`, alex and kim, light and dark, 1280
  and 375px: red-outline "Cancel orders", grey-outline "Mark roasted", Kim only "Mark roasted", no sideways scroll. In
  dark mode the grey outline is dim, as on the context toolbar (CoreUI's own `btn-outline-secondary`).
- **U13** (stock modal adapter waits for `*.bs.modal` events CoreUI never dispatches): fixed by django-crud-views
  PR #405 @ `5f5918ad`; the browser check passed and #403 is closed (2026-11-22). Nothing open in the theme. Local
  development runs the fix once `../django-crud-views` is pulled to `5f5918ad` or later.
- Theme-side follow-ups from the PR #3 review (not upstream): the token tests check token names but not that the
  selector list still covers the three formset classes; a `[data-coreui-theme]` element nested inside the manage page
  or a formset card keeps the outer token values; no test pins the icon on a default-ordered list without `?sort=`.

## U1. Hard-coded `data-bs-*` attributes in templates

- Status: fixed (#391 filed and fixed 2026-11-21 by PR #395 @ `95d40ddf`, together with U2; adopted 2026-11-21, overrides deleted) · Severity: annoyance
- Where:
  - `crud_views/templates/crud_views/tags/actions_menu_toggle.html:4-5`: `data-bs-toggle="dropdown"`,
    `data-bs-popper-config` (the `⋯` menu on every list row and toolbar)
  - `crud_views/templates/crud_views/snippets/language_selector.html:6`: `data-bs-toggle="dropdown"`
  - `crud_views_object_detail/templates/crud_views_object_detail/layouts/tabs-vertical/object_detail.html:11-12`:
    `data-bs-toggle="pill"`, `data-bs-target`
  - `crud_views_object_detail/templates/crud_views_object_detail/layouts/accordion/group.html:7,18`:
    `data-bs-toggle="collapse"`, `data-bs-target`, `data-bs-parent`
- Effect under CoreUI: dropdowns, pills and accordion groups do nothing; the theme has to override each template
  just to rename attributes, and the copies drift from upstream.
- Possible fix: one setting or template variable for the data-attribute prefix (e.g. `CRUD_VIEWS_DATA_PREFIX`,
  default `bs`, exposed to templates as `cv_data_prefix`), so the templates write `data-{{ cv_data_prefix }}-toggle`.
  Alternative: let these components initialise through `cv.adapters` (see U3) and drop the data API dependency.
- Theme workaround (2026-11-20): four overrides under `src/crud_views_coreui/templates/`, each the upstream file at
  `fa2f0a7b` with only `data-bs-` replaced by `data-coreui-` and a first-line comment naming the upstream path and
  commit: `crud_views/tags/actions_menu_toggle.html`, `crud_views/snippets/language_selector.html`,
  `crud_views_object_detail/layouts/tabs-vertical/object_detail.html`,
  `crud_views_object_detail/layouts/accordion/group.html`. The drift guard is
  `tests/crud_views_coreui/test_theme.py::DataCoreuiTests::test_data_bs_overrides_track_upstream`: each override must
  equal header + the installed upstream file with the rename, so any upstream edit (or upstream dropping
  `data-bs-`) fails the suite. `test_no_data_bs_on_any_testapp_page` renders every test app URL (both object-detail
  packs included), full page and modal partial, and finds no `data-bs-`.

## U2. Hard-coded `data-bs-toggle` selector in JavaScript

- Status: fixed (#391 filed and fixed 2026-11-21 by PR #395 @ `95d40ddf`, together with U1; adopted 2026-11-21, `coreui-tabs.js` deleted) · Severity: annoyance
- Where: `crud_views_object_detail/static/crud_views_object_detail/js/tabs.js:12`:
  `'[data-bs-toggle="tab"], [data-bs-toggle="pill"], [data-bs-toggle="list"]'`
- Effect: if the theme renames the attributes (U1), tabs.js no longer finds the triggers; if it keeps them, CoreUI's
  data API ignores them. Either way the theme must replace the script or add its own init.
- Possible fix: read the prefix from `cv_config` (the same value as U1), or mark triggers with a crud_views-owned
  attribute (`data-cv-tab`) the way tooltips use `data-cv-tooltip`.
- Theme workaround (2026-11-20): `src/crud_views_coreui/static/crud_views_coreui/coreui-tabs.js`, registered in
  `CrudViewsCoreuiConfig.ready()` after `coreui-adapters.js`, is upstream's init with the selector
  `[data-coreui-toggle="tab"|"pill"|"list"]`: owned tablists (`data-cv-od-tabs`) only, `cv.adapters.tab.init` on load
  and on `cv:modal:loaded`, `dispose` on `cv:modal:unload`. Upstream's `tabs.js` stays loaded and finds nothing.
  `test_upstream_tabs_script_still_selects_data_bs` fails once upstream's selector changes, the signal to drop the
  theme script.
- Public initializer: upstream documents `cv.initObjectDetailTabs(root)` (`docs/reference/javascript.md`,
  "Object-detail tabs"; `docs/reference/assets.md`) as the call for content inserted outside the modal flow and for
  a UI library that loads late. Upstream's function selects `data-bs-toggle`, so under the theme it alone would find
  nothing. `tabs.js` loads after `coreui-tabs.js` (asset order follows `INSTALLED_APPS`: the theme comes before
  crud_views and the object-detail app) and assigns the global unconditionally. So until then `coreui-tabs.js`
  makes `cv.initObjectDetailTabs` a one-shot accessor: `tabs.js`'s assignment is kept as the upstream part, and the
  global becomes a plain writable property holding the theme's wrapper (upstream part, then the `data-coreui` init).
  If `tabs.js` ran first, the plain property is defined directly. From then on it behaves like any global, so a
  project can wrap it the usual way (`const prev = cv.initObjectDetailTabs; cv.initObjectDetailTabs = r => {...}`)
  without recursion. Without `crud_views_object_detail`'s script the wrapper runs the CoreUI part alone. The theme
  keeps upstream's adapter contract (a missing `cv.adapters.tab` is a no-op; an entry without callable
  `init`/`dispose` throws `TypeError`). Pinned by
  `test_coreui_tabs_script_wraps_the_public_initializer` and `test_coreui_tabs_script_keeps_the_adapter_contract`
  (source-level; behaviour is for the browser pass, the project has no JS test suite). Same possible fix: with a
  prefix in `cv_config` or a `data-cv-tab` marker, upstream's initializer would cover the theme and the wrapper goes.

## U3. No `dropdown` adapter

- Status: deferred (confirmed; superseded in practice by #391, adopted 2026-11-21) · Severity: annoyance
- Where: `crud_views/static/crud_views/js/adapters.js:67-127`: `cv.bootstrapAdapters(ns)` builds `modal`,
  `tooltip`, `tab`, `collapse`, `alert`, but no `dropdown`; dropdowns rely on Bootstrap's data API alone.
- Effect: a theme whose library is not `window.bootstrap` cannot initialise crud_views' dropdowns through the adapter
  layer, which otherwise works well for CoreUI (`cv.bootstrapAdapters(() => window.coreui)`).
- Possible fix: add `dropdown.init(el)` and initialise `actions_menu_toggle` triggers through it, like
  `data-cv-tooltip`.
- Theme workaround (2026-11-20): none in JavaScript; the two dropdown templates (`tags/actions_menu_toggle.html`,
  incl. its `data-bs-popper-config`, and `snippets/language_selector.html`) are among the U1 overrides, so CoreUI's
  data API picks them up. With a dropdown adapter and a crud_views-owned trigger attribute both overrides could go.
- Dependency (2026-11-21): superseded in practice by django-crud-views #391 (U1 + U2). With the prefix registered,
  the dropdown templates write `data-coreui-toggle` and CoreUI's own data API opens them, so the U1 overrides that
  served as this workaround go. A dropdown adapter would then only help a library that is neither Bootstrap nor a
  data-API fork; no such theme exists. Deferred until one does.
- Adopted (2026-11-21, PR #3): the U1 overrides are deleted; the `⋯` menu opens through CoreUI's data API (browser
  pass), the language selector is covered by the no-`data-bs-` page test.

## U4. Default adapter namespace is fixed to `globalThis.bootstrap`

- Status: done (#398 filed 2026-11-21, fixed 2026-11-22 by PR #401 @ `ee82aea1`; adopted 2026-11-22, the theme
  script is deleted) · Severity: cosmetic
- Where: `crud_views/static/crud_views/js/adapters.js:129`
- Effect: works (a theme script runs `cv.adapters = cv.bootstrapAdapters(() => window.coreui)`), but every
  Bootstrap-fork theme writes the same few lines and has to load after `adapters.js` and before first use.
- Theme workaround: `src/crud_views_coreui/static/crud_views_coreui/coreui-adapters.js` (registered as a
  `crud_views_coreui` asset bundle in `CrudViewsCoreuiConfig.ready()`) runs
  `Object.assign(cv.adapters, cv.bootstrapAdapters(() => globalThis.coreui))`, the same line as
  `tabler-adapters.js` with another namespace. Its tooltip placement wrapper also has to name the library's data
  attribute (`data-coreui-placement` here, `data-bs-placement` in Tabler), so a `cv_config` namespace alone would not
  remove the theme script; a placement option on `tooltip.init` would.
- Possible fix: a `cv_config` value (`js_namespace: "coreui"`) that `adapters.js` reads before falling back to
  `bootstrap`.
- Dependency (2026-11-21): builds on django-crud-views #391 (U1 + U2), which puts the data-attribute prefix into
  `#cv-config`. With it, `adapters.js` could derive the tooltip placement attribute from the prefix, and a namespace
  value next to it would remove `coreui-adapters.js` entirely. The namespace stays a second value: prefix and
  namespace differ for Bootstrap (`bs` / `bootstrap`) and only coincide for CoreUI. Decide after #391 lands, by how
  much of the theme script is left. Deferred.
- After adoption (2026-11-21, PR #3): `adapters.js` is unchanged at `49d5173a`; all of `coreui-adapters.js` is left
  (the namespace line and the tooltip placement wrapper). Filing would need both values, the namespace and the
  placement attribute from the prefix; not filed yet (see "Still open").
- Filed (2026-11-21): django-crud-views #398, design approved by the maintainer. Two theme registrations carried in
  `#cv-config` and read by `adapters.js` at call time: `register_js_namespace(name)` (default `bootstrap`) and
  `register_tooltip_placements({location: placement})` (default `{}`, so stock Bootstrap is unchanged; an explicit
  `data-{prefix}-placement` on the trigger wins). Chosen over a global "context → bottom" default (would move stock
  tooltips) and namespace-only (the script would stay). Once released the theme calls
  `register_js_namespace("coreui")` and `register_tooltip_placements({"context": "bottom"})` and deletes
  `coreui-adapters.js` with its asset bundle.
- Fixed upstream (2026-11-22): PR #401, merged as `ee82aea1`, #398 closed. Both functions are exported from
  `crud_views.lib`; `#cv-config` carries `data-js-namespace` and `data-tooltip-placements`; the stock adapters
  resolve the namespace on every call and `tooltip.init` passes the registered placement unless the trigger has
  `data-{prefix}-placement`. Its follow-up #403 (U13) makes the stock modal adapter follow the data prefix.
- Adopted (2026-11-22, branch `feature/adopt-js-namespace`): `CrudViewsCoreuiConfig.ready()` calls
  `register_js_namespace("coreui")` and `register_tooltip_placements({"context": "bottom"})`; the asset bundle is
  CSS only and `coreui-adapters.js` is deleted, so the theme ships no JavaScript. Guards: the registration tests
  (`test_js_namespace_is_coreui`, `test_toolbar_tooltips_open_below`, `test_theme_ships_no_script`), the rendered
  `#cv-config` (`data-js-namespace="coreui"`, the placements JSON) and a scan of upstream's `adapters.js` for the
  hooks the theme now relies on, the U13 event names included. `scripts/check_dist.py` no longer requires the script
  in the wheel. Needs `../django-crud-views` at `5f5918ad` or later (U13).
- Browser check after the adoption (`/showcase/` as alex, CoreUI 5.9.1, django-crud-views @ `5f5918ad`, 2026-11-22):

  | Check | Result |
  | --- | --- |
  | toolbar tooltips (List, Filter, Create, Manage) open below the buttons | pass |
  | row tooltips (update, delete) keep CoreUI's default, above the icon | pass |
  | delete modal opens from a keyboard-focused trigger; Escape closes it and focus returns to the trigger | pass |
  | the Filter button opens and closes the filter panel (collapse adapter) | pass |

## U5. Upstream CSS reads `--bs-*` custom properties

- Status: fixed (#394 filed and fixed 2026-11-21 by PR #397 @ `49d5173a`; adopted 2026-11-21, theme sets `--cv-*`) · Severity: cosmetic
- Where: `crud_views/static/crud_views/css/manage.css`, `crud_views/static/crud_views/css/formset.css`
  (13 `--bs-` references in total: 6 properties read with `var()`, `--bs-secondary-color`,
  `--bs-secondary-text-emphasis`, `--bs-body-bg`, `--bs-border-color`, `--bs-border-radius`, `--bs-tertiary-bg`; and
  2 Bootstrap component variables upstream *sets*, `--bs-btn-color` on the manage help button and `--bs-gutter-x` on
  the compact formset rows, which CoreUI's `.btn`/`.row` never read because they read `--cui-btn-color` and
  `--cui-gutter-x`)
- Effect: under CoreUI the variables are undefined (CoreUI defines `--cui-*`), so the manage page and formsets fall
  back to hard defaults and do not follow dark mode. The Tabler theme already re-maps two of them from `--tblr-*`
  (see the Tabler findings, manage page section); a CoreUI theme re-maps them from `--cui-*`.
- Theme workaround: `src/crud_views_coreui/static/crud_views_coreui/crud_views_coreui.css`: one block on
  `[data-cv-manage]` and the formset row/child elements defines the six read properties from `--cui-*`
  (element-scoped, so a `[data-coreui-theme]` subtree is followed), plus two rules handing the set values on
  (`--cui-btn-color: var(--bs-btn-color)` on the help button, `--cui-gutter-x: var(--bs-gutter-x)` on the compact
  rows). `tests/crud_views_coreui/test_registration.py::test_css_maps_every_bs_variable_upstream_reads` parses the
  upstream files, so a new `--bs-*` reference fails the suite.
- 2026-11-20, browser pass: `--bs-secondary-text-emphasis` is now fed from `--cui-body-color`, not from
  `--cui-secondary-text-emphasis`: CoreUI 5.9.1 keeps that token dark (`#212233`) in dark mode, where Bootstrap's
  turns light, so the manage page's table headers and `?` help buttons were dark on dark. The same browser pass found
  the same gap in django-crud-views-extensions (U12).
- Possible fix: crud_views defines its own tokens (`--cv-secondary-color: var(--bs-secondary-color, #6c757d)`) in
  one place and uses only those; a theme sets the `--cv-*` tokens once. The component variables it sets
  (`--bs-btn-color`, `--bs-gutter-x`) would better be a class key or a `--cv-*` token the theme maps.

## U6. Third party: crispy-bootstrap5 hard-codes `data-bs-*`

- Status: confirmed (2026-11-20: the pack's accordion, tab, modal and alert templates carry the rewritten attributes) ·
  Severity: annoyance · Upstream: crispy-bootstrap5, not django-crud-views
- Where: crispy-bootstrap5 templates for accordion, tabs and collapse (`accordion-group.html`, `layout/tab-link.html`, …)
- Effect: the CoreUI crispy pack vendors crispy-bootstrap5 (as the Tabler pack does) and rewrites `data-bs-` to
  `data-coreui-` in the vendoring script. Nothing to file for django-crud-views; noted so the rewrite rule has a
  reason on record.

## U7. App code names icons by library (`tabler:<name>`)

- Status: confirmed (demo; 2026-11-20: semantic names throughout, see the last bullet) · Severity: annoyance · Partly a
  demo issue, not only upstream
- Where: the Acme Roasters example (47 `tabler:` strings in `example/**/*.py` in the Tabler project)
- Effect: moving the same app to another theme means editing every icon string. The app is meant to be
  theme-agnostic ("the app code never imports the theme"), but its icon names are not.
- Checked 2026-11-20: upstream already supports it. `crud_views/lib/icons.py:138-147` merges `DEFAULT_ICONS`,
  theme `register_icons()` and `CRUD_VIEWS_ICONS` with any key, so an app can use semantic names (`"customer"`) and
  the project maps them to `library:name`. Nothing to file for crud_views; the demo should use semantic names.
- Remaining gap (theme-side, not upstream): template-level icons rendered by the shell tag (`{% icon "…" %}` from
  `django_tabler` / `django_coreui`) cannot use that registry, because the shell package must not depend on
  crud_views. Either the shell tag gets its own alias map, or app templates keep library-native names.
- Resolved here (2026-11-20): the shell tag got its own alias map, `settings.COREUI_ICON_ALIASES`
  (`django_coreui/icons.py`); the demo sets both it and `CRUD_VIEWS_ICONS` from one dict, `ACME_ICONS`
  (`example/config/icons.py`), so app code and templates use semantic names only.

## U8. Theme registration boilerplate

- Status: anticipated, not hit (final verdict 2026-11-20, see below) · Severity: cosmetic
- Where: `../tabler-test/src/crud_views_tabler/apps.py` (`ready()` registers button classes, label-mode defaults,
  icon library, icons, assets)
- Effect: a second theme repeats the same `ready()` shape. To confirm once `crud_views_coreui/apps.py` exists: if
  the two are near-identical, a small upstream "theme" helper (one call taking classes, icons, assets) would make the
  pattern explicit.
- 2026-11-20: `src/crud_views_coreui/apps.py` exists and its `ready()` is the Tabler one with names replaced (icon
  library, icons, label-mode defaults, button classes filtered on `crud_views_workflow`, one asset bundle); `checks.py`
  (W001) is likewise a rename of `check_tabler_icons`. Status left anticipated: it is boilerplate, not a workaround.
- 2026-11-20, after Task 7: compared again with `../tabler-test/src/crud_views_tabler/apps.py` (names normalised):
  the only differences are docstring wording, import order, comments and one more JS file in the asset bundle
  (`coreui-tabs.js`, U2). Two themes, the same five registrations and the same workflow filter. Verdict: the
  duplication is real but costs a dozen lines per theme and hides nothing; status stays **anticipated**, cosmetic.
  Worth filing only together with a theme-facing change (e.g. U1's prefix setting), as a `register_theme()` helper
  that takes classes, icons, label-mode defaults and assets and does the `crud_views_workflow` filtering itself.
- Final verdict (close-out, 2026-11-20): anticipated, not hit. The browser pass found no defect that a registration
  helper would have prevented; every registration took effect (button classes, icons, assets in order, label modes).
  Do not file alone; bundle with U1.
- 2026-11-21: #391 shipped without a registration helper; the theme adds one more registration
  (`register_data_prefix`). Verdict unchanged.

## U9. The breadcrumb has no class key

- Status: fixed (#393 filed and fixed 2026-11-21 by PR #396 @ `4ec93cb9`, together with U10; adopted 2026-11-21, `breadcrumb:list` key) · Severity: cosmetic
- Where: `crud_views/templates/crud_views/tags/breadcrumb.html`: `<ol class="breadcrumb">` is fixed; there is no
  `breadcrumb:*` key in `crud_views/lib/button_classes.py`.
- Effect under CoreUI: the theme puts the breadcrumb where CoreUI's layout has it, the header's second row
  (`django_coreui/layouts/app.html`, block `breadcrumb`; on bar pages too, see `crud_views_coreui/page.html`). There
  the free admin template writes `ol.breadcrumb.my-0`; `.breadcrumb` otherwise keeps a 1rem bottom margin, which
  pushes the row's content up. A `breadcrumb:list` key would let the theme set `breadcrumb my-0` instead.
- Theme workaround: `crud_views_coreui.css`, `.header-breadcrumb .breadcrumb { --cui-breadcrumb-margin-bottom: 0; }`
  (CoreUI's own variable, scoped to the header row). Pinned by
  `test_theme.py::ThemeRenderingTests::test_header_breadcrumb_has_no_bottom_margin`.
- Possible fix: `breadcrumb:nav`, `breadcrumb:list`, `breadcrumb:item` keys (defaults `""`, `breadcrumb`,
  `breadcrumb-item`), as the navbar got with #384.

## U10. The stock table header has no `aria-sort`

- Status: fixed (#393 filed and fixed 2026-11-21 by PR #396 @ `4ec93cb9`, together with U9; adopted 2026-11-21, `table.thead` copy deleted) · Severity: annoyance (accessibility)
- Where: `crud_views/templates/crud_views/table/bootstrap5.html`, block `table.thead`: an orderable `<th>` shows the
  `table-sort-asc`/`-desc` icon (from `request.GET.sort`), but carries no `aria-sort`, so assistive technology does not
  learn which column is sorted or in which direction. The Tabler theme's table override sets it.
- Theme workaround: the theme's `crud_views/table/bootstrap5.html` (which extends upstream's) overrides
  `{% block table.thead %}` with upstream's block at `fa2f0a7b` plus one attribute on the `<th>`:
  `aria-sort="ascending|descending|none"` from `column.is_ordered` / `column.order_by_alias.is_descending`, on
  orderable columns only. A block cannot add an attribute to upstream's `<th>`, so the block is a copy;
  `test_theme.py::ThemeRenderingTests::test_table_head_is_upstream_plus_aria_sort` requires it to equal the installed
  upstream block with only that attribute added (and upstream to have no `aria-sort`), so an upstream change to the
  header fails the suite. `test_sorted_column_is_marked`, `test_every_orderable_header_has_aria_sort` check the output.
- Possible fix: add `aria-sort` to the stock header (and take the sort state from `column.is_ordered` instead of
  `request.GET.sort`, which ignores a table `prefix`); then the theme's `table.thead` block goes.

## U11. Template overrides make the theme's place in `INSTALLED_APPS` load-bearing

- Status: reduced (2026-11-21: with #391 adopted the theme overrides no `crud_views_object_detail` template; E002 checks
  `crud_views` only, for the two layout overrides) · Severity: annoyance
- Where: consequence of U1/U2. The `data-bs` renames are template overrides of `crud_views` and
  `crud_views_object_detail` templates, and Django's app-directories loader takes the first app that has a template.
- Effect: a project that lists `crud_views_object_detail` (or `crud_views`) before `crud_views_coreui` silently gets
  upstream's templates: `data-bs-toggle="pill"` tabs and `data-bs-toggle="collapse"` accordions that CoreUI ignores.
  Nothing fails, the tabs just do not switch. The example had exactly this order (copied from the Tabler demo, whose
  theme did not override object-detail templates); the Task 9 page sweep found it.
- Theme workaround (2026-11-20): system check `crud_views_coreui.E002` (`crud_views_coreui/checks.py`,
  `check_app_order`): an Error when `crud_views_coreui` comes after `crud_views` or after `crud_views_object_detail`
  (when installed), with a hint naming the order. Tests:
  `tests/crud_views_coreui/test_registration.py::AppOrderCheckTests`.
- 2026-11-21 (PR #3): with the prefix adopted the object-detail overrides are gone; E002 checks only `crud_views`, for
  the two layout overrides, and its hint says "before crud_views". The possible fix below happened for the data-bs
  half; the layout half is theme design, so E002 stays.
- Possible fix: with U1's data-attribute prefix (or adapter-driven init), the theme would not need the overrides, and
  the order would stop mattering for them.

## U12. django-crud-views-extensions' typeahead skins read `--bs-*` custom properties

- Status: fixed (django-crud-views-extensions #6 filed and fixed 2026-11-21 by PR #7 @ `c23739cb`, released in 0.4.0; adopted 2026-11-21, theme sets `--cv-*`) · Severity: annoyance · Upstream: django-crud-views-extensions, not django-crud-views
- Where (`../django-crud-views-extensions` @ `667f27a9`):
  `src/crud_views_widget_typeahead/static/crud_views_widget_typeahead/typeahead-select.css` (`--bs-body-bg`,
  `--bs-border-color-translucent`, `--bs-border-radius` on the select popup, `--bs-secondary-color`,
  `--bs-highlight-bg`) and `typeahead.css` (`--bs-highlight-bg`, `--bs-secondary-color`).
- Effect under CoreUI (found in the browser pass, 2026-11-20): the variables are undefined, so the select popup had no
  background and the options lay transparent over the form below it (both colour modes); in dark mode the match
  highlight kept its light `#fff3cd` fallback under light text.
- Theme workaround: `crud_views_coreui.css`, one block on `.cv-typeahead, .cv-typeahead-select` defining the five
  properties from `--cui-*` (as U5 does for crud_views). Pinned by
  `tests/crud_views_coreui/test_registration.py::AssetTests::test_css_maps_every_bs_variable_the_typeahead_reads`,
  which parses the installed skins (skipped without the extensions).
- Possible fix: the same as U5, own `--cv-*` tokens with Bootstrap fallbacks, set once by a theme.

## U13. Stock modal adapter listens to fixed `*.bs.modal` events

- Status: done (django-crud-views #403 filed 2026-11-22, fixed the same day by PR #405 @ `5f5918ad`; browser check
  passed and #403 closed 2026-11-22; no theme change) · Severity: annoyance
- Found by reading the code in a review of upstream phase 06.45 (#398), not in the browser passes above. The defect
  itself was never reproduced in a browser: only the fixed code was checked.
- Where (`../django-crud-views` @ `ee82aea1`): `crud_views/static/crud_views/js/adapters.js:41,53`. `modalLifecycle()`
  registers `hide.bs.modal` and `hidden.bs.modal` on the modal shell, whatever namespace
  `cv.bootstrapAdapters(ns)` was given.
- Effect under CoreUI, expected from the code: CoreUI 5.9.1 (`django_coreui/assets.py`) dispatches
  `hide.coreui.modal` / `hidden.coreui.modal` (`DATA_KEY = 'coreui.modal'` in its bundle), so the adapter never sees
  a modal close. `cv.adapters.modal.onHidden` callbacks do not run: `modal.js` neither releases its modal session nor
  returns focus to the opener, and a replacement opened while the old modal is still fading out is not queued behind
  the hide. Opening and showing work, which is why the browser passes did not notice. The example has seven
  `cv_modal = True` views. Tabler keeps `*.bs.modal` and is not affected.
- Theme workaround: none. `coreui-adapters.js` repoints the namespace and wraps `tooltip.init`; it never assigned
  `cv.adapters.modal`.
- Upstream fix (#403, D-01 to D-06): the stock modal adapter listens to `hide.{prefix}.modal` /
  `hidden.{prefix}.modal`, with the prefix from `data-data-prefix` on `#cv-config` (#391; `bs` when absent), read
  once per modal element at its first `onHidden` or `show`. It applies to adapters built by
  `cv.bootstrapAdapters(...)` too, so the theme's current `Object.assign(cv.adapters, cv.bootstrapAdapters(...))`
  wiring is covered. A theme that copies `crud_views/tags/cv_config.html` must keep `data-data-prefix`; this theme
  does not copy it. The same PR makes the missing-component error library-neutral ("UI library JavaScript not
  loaded").
- To adopt: pull `../django-crud-views` to `5f5918ad` or later (`uv run` then picks it up through
  `[tool.uv.sources]`). Nothing to add or remove in the theme.
- Browser check (upstream #403 D-06; `/showcase/` as alex, CoreUI 5.9.1, 2026-11-22), with django-crud-views served
  from the PR branch head `e3faebb7`, merged as `5f5918ad`, and no theme change:

  | Check | Result |
  | --- | --- |
  | delete modal opened from a keyboard-focused trigger, closed with Escape: focus returns to the trigger | pass |
  | replacement opened while the first modal is fading out (`cv.adapters.modal.hide(...)`, then a second trigger's click): the second modal is shown | pass |

  Not run: the same checks on the unfixed code, and the repeat on upstream's stock Bootstrap example. Recorded on
  #403.

## Bulk selection (2026-11-21, upstream 75a42851)

Bulk selection (django-crud-views #392) needed no new CoreUI entry, no `bulk:*` key and no CSS: the theme uses
upstream's seven defaults (`form-check-input`, `d-flex ... gap-*`, ...), which are CoreUI classes too. Checked by
`tests/crud_views_coreui/test_bulk.py` (toolbar, row and card checkboxes bound to the toolbar form, the select column
inside `.card.cv-coreui-table > .table-container > .table-responsive`, the review page, messages, empty list).
The gaps found in the AdminLTE tracker apply here as they are:

- **C9** (the bare `div.table-container`, no `.table-responsive`): already solved by the theme's table override, which
  puts `.table-responsive` around the table inside the card (`{% block table %}`), so a wide list with the select column
  scrolls inside the card. No CSS rule; `test_bulk_table_inside_coreui_card` pins the structure.
- **C10** (the toolbar shows every action to every viewer) and **C11** (no danger variant for bulk buttons): upstream
  gaps, not worked around; no CoreUI-specific effect. Both fixed upstream and adopted 2026-11-23 (see "Still open");
  since C11 the theme sets the four `bulk:*` variant keys and their `:icon` keys.
- **C8** (a sorted column of a prefixed table, e.g. `?c-sort=name` on the bulk list, has no `aria-sort` and no sort icon):
  the `aria-sort` half is U10 here (the table.thead copy reads the ordering from the table, so the prefix works;
  `test_bulk_prefixed_sort_sets_aria_sort`). The icon half is not solved: the copy still tests `request.GET.sort`,
  which a prefixed table never sets, so the prefixed header shows no sort icon until upstream #393 lands
  (`test_bulk_prefixed_sort_shows_the_icon`, a strict xfail). Done 2026-11-21: #393 (PR #396) adopted, the copy is
  gone and the test passes without the xfail.
- **Demo test deviation:** `example/sales/tests/test_bulk.py` is AdminLTE's file with one change, the message selector
  `.adminlte-messages .alert` is `.alert`, since this shell has no host message wrapper.
- Demo and browser pass (Acme Roasters, `/orders/` and `/orders/card/`, Chromium via chrome-devtools, 2026-11-21).
  Indeterminate select-all already takes the brand colour (CoreUI's `.form-check-input:indeterminate` reads
  `--cui-primary`), so no `acme.css` rule, unlike the AdminLTE demo. Results (pass unless noted; "clientWidth" because
  the classic 15px scrollbar makes `scrollWidth` equal `clientWidth`, 360 at a 375px viewport, and no sideways scroll):

  | Check | View | User | Width | Result |
  | --- | --- | --- | --- | --- |
  | checkboxes + select-all visible; none white/grey, some indeterminate sienna `rgb(160, 82, 45)`, all sienna | table 20 rows | alex | 1280 | pass |
  | same, card checkboxes (12) in each card's top-left corner, not over the title, all `form=` the toolbar | cards | alex | 1280 | pass |
  | same states, select column 16px; table scrolls inside `.table-responsive` (505 in 311) | table | alex, kim | 375 | pass |
  | same states | cards | alex, kim | 375 | pass |
  | page scroll: `scrollWidth` 360 = `clientWidth` 360 (innerWidth 375) | table, cards | alex, kim | 375 | pass |
  | page scroll: 1265 = 1265 | table, cards | alex, kim | 1280 | pass |
  | "Mark roasted" on 2 confirmed orders: straight through, "2 orders marked roasted.", both Roasted | table | alex | 1280 | pass |
  | "Cancel orders": review with reason textarea, confirm, "1 order cancelled.", order Cancelled | table | alex | 1280 | pass |
  | "Cancel orders" POST and GET | `/orders/bulk-cancel/` | kim | 1280 | 403 (C10: the button is still shown) |
  | "Mark roasted" review | `/orders/bulk-roast/` | kim | 375 | 200 |

  The card's total sits in `card_actions`, which the stock card wraps in a shaded block inside the body (the
  product card's `card-footer` looked the same), so the order card keeps AdminLTE's rule-and-bold-total markup.
  Card-view submits ("Mark roasted", "Cancel orders" from `/orders/card/`) were not run in the browser pass; the
  checkbox-to-form binding there is covered by `test_bulk_checkboxes_point_at_the_toolbar_form`.

## Experimental navigation (2026-12-02, upstream `6a0fe2ab`)

django-crud-views' optional app `crud_views_experimental` (#423, #425; tree defaults in `:where()` since #430). The
theme registers CoreUI values for its 18 class keys only when the app is installed
(`crud_views_coreui.buttons.theme_button_classes`). Its sister findings are in the Tabler repo's
`dev/crud_views_upstream_findings_roastery.md` (42-50) and are referenced, not repeated.

## N1. Stock `navbar.html` brings its own `<nav><ul>`

- Status: anticipated upstream as Tabler finding 44 (deferred by upstream, 2026-12-02); theme template · Severity:
  annoyance · Tabler finding 44
- Where: `crud_views_experimental/templates/crud_views_experimental/navigation/navbar.html` renders a complete
  `<nav><ul class="{top:list}">`. CoreUI's shell already owns the list (`ul.sidebar-nav` in
  `django_coreui/includes/sidebar.html`, filled by `includes/nav_menu.html`), so the stock template would nest a
  second list, and it renders groups as dropdowns, which the sidebar does not use.
- Theme: a new (not overriding) template `crud_views_coreui/navigation/menu_sidebar.html` (+ `_menu_link.html`)
  renders a resolved navigation's `nodes` as `<li>` items: a top-level link is a `nav-item`, a group a `nav-title`
  followed by its children; `active` on the `nav-link` for `active`, `active_ancestor` or `current_page`;
  `aria-current="page"` for the current page, `aria-current="true"` plus upstream's hidden "Current item" / "Current
  section" text for an active entry that is not the page; the hidden "Current section" text on the group title too. A
  node without a URL below the first level (a nested group) renders nothing, never a dead link. Projects
  select it with `{% render_navigation main template="crud_views_coreui/navigation/menu_sidebar.html" %}`. Limits:
  a group's own URL is not rendered; one level of children.

## N2. Tree visual defaults are sized for a full-width Bootstrap page

- Status: fixed upstream as far as a theme needs (#430, `6a0fe2ab`: visual defaults in `:where()`, group underline
  moved into the `tree:group` key); the theme sizes the tree with its own classes · Severity: cosmetic · Tabler
  findings 42, 50
- Where: `crud_views_experimental/static/crud_views_experimental/navigation/navigation.css` (2.5rem disclosure column
  and rows, `.5rem 1rem` link padding, 1rem text).
- Theme: the `tree:*` keys add `cv-coreui-tree`, `cv-coreui-tree-list`, `cv-coreui-tree-item`, `cv-coreui-tree-row`
  and `cv-coreui-tree-toggle`; `crud_views_coreui.css` styles only those (no upstream DOM path): `.875rem` text, rows
  of at least 2rem, a 1.75rem toggle column, body-colour links with a `--cui-tertiary-bg` hover tint (CoreUI's
  list-group action hover; the sidebar's hover variables are for its dark background). Upstream's small-text size is
  a `:where()` default as well, so CoreUI's `.small` (`.875em`, 12.25px inside the tree) beats it; one rule restores
  `.875rem` (Tabler finding 50, same cause). The nested indent needs no rule here, unlike Tabler: CoreUI's
  `.list-unstyled` resets only padding, so upstream's `margin-inline-start` survives (browser-checked 2026-12-02: 16px
  with and without a theme rule).

## N3. Tree badges wrap: `white-space: normal` outside `:where()`

- Status: confirmed (browser pass 2026-12-02), not filed · Severity: cosmetic
- Where: `crud_views_experimental/static/crud_views_experimental/navigation/navigation.css:20-21`,
  `[data-cv-experimental-navigation="tree"] :is(a, button, .dropdown-header, .badge) { white-space: normal; }`. #430
  moved the visual defaults into `:where()`, but not this rule, so it outranks a theme's one-class `.badge`
  (`white-space: nowrap` in CoreUI) and loads after the theme CSS. In the demo's `col-lg-3` lot card a session score
  broke as "89.3 / 8".
- Theme: `.cv-coreui-tree .cv-coreui-tree-row .badge { white-space: nowrap; flex-shrink: 0; }` (three classes).
- Upstream ask: put the rule in `:where()` as well, or drop `.badge` from it (wrapping long link text is the point;
  badges are short by design). Worth checking in the Tabler theme too.

## Theme layout overrides (not upstream gaps)

For the record, so they are not mistaken for missing hooks. Started from the Tabler theme's seven layout overrides;
kept only where stock Bootstrap 5 markup is wrong under CoreUI's layout, which sets the page on `--cui-tertiary-bg`
and its content on cards:

- `crud_views/snippets/form_frame.html`: the form in a card outside a modal. Extends upstream's frame of the same name.
- `crud_views/table/bootstrap5.html`: the table on a card, in `.table-responsive`, pagination in the card footer.
  Extends upstream's table of the same name and overrides three blocks with `{{ block.super }}`, so rows, sorting and
  pagination stay upstream's; two CSS rules drop the inner bottom margins. (Until 2026-11-21 a fourth block,
  `table.thead`, copied upstream's header to add `aria-sort`: U10, now upstream.)
- Dropped (stock is correct CoreUI markup): `modal/shell.html`, `tags/alert.html`, `tags/card.html`,
  `tags/list_filter.html`, `tags/list_filter.inner.html`, `view_card.content.html`. `card:root` is `card mb-4`
  (upstream's spacing), since the stock card grid has no vertical gutter.
