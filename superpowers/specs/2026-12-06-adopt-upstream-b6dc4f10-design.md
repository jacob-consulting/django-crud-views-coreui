# Adopt django-crud-views `main` @ `b6dc4f10`

Date: 2026-12-06. Previous sync: `6a0fe2ab` (2026-12-02, experimental navigation). Approved in conversation.

## Intent

Keep the theme and the Acme demo in step with upstream's rc1 hardening (13 PRs, #431..#465), so the demo runs again and
the theme stops leaning on names upstream now declares internal.

## Findings

- Demo broken: #457 renamed `OrderedUpDownPermissionRequired` to `OrderedDownViewPermissionRequired` without an alias;
  `example/catalog/views.py` fails to import (244 example tests, `manage.py check`). Package suites pass. Upstream's
  CoreUI canary (#454) runs only our `tests` nox session, so it stayed green.
- `crud_views_coreui/checks.py` imports private `_get_renderers` and `_icon_str`. #446 added stable
  `get_icon_renderer(prefix)`, documented to pair with `resolve_icon(value)` in theme checks.
- #442/#438 made package-level imports public: `ListViewFilterFormHelper` (`crud_views.lib.views`),
  `NaturalTimeColumn` (`crud_views.lib.table`), `CustomFormViewPermissionRequired` /
  `CustomFormNoObjectViewPermissionRequired` (`crud_views.lib.views`), `cv_is_modal_request` (`crud_views.lib.view`,
  provisional).
- No action: W352/W357 split (#465), removed `crud_views/shared/config.html`, W111 layout check (#458, theme passes),
  raised floors (#463), German catalogues, canaries.

## Goals

1. Fix the rename in the demo.
2. W001 uses `get_icon_renderer("coreui")` and `resolve_icon()`; behaviour unchanged (same messages, same skip when
   the prefix is remapped).
3. Demo imports from the public package-level paths.
4. Tracker: dated section for `b6dc4f10`; drift note in `dev/acme_example_drift.md` that Tabler needs the same demo
   changes (Tabler itself is not changed in this round).
5. `task test` green, ruff clean, docs build strict.

## Non-goals

- Demo test code keeps `_REGISTRY` and `crud_views_settings` (internal upstream, test-only use).
- No change to the declared `django-crud-views (>=0.30)` floor or nox install spec.
- No Tabler repo change.

## Approaches

Only one sensible way: adopt the public APIs upstream added for exactly these uses. Alternatives considered: fixing only
the rename (leaves private imports that may break silently at any release), or adding a compatibility shim in the demo
(pointless; upstream deliberately has no alias).

## Left to the builder

`resolve_icon(key)` resolves the table value itself; W001 must keep reporting the original table value in its message
and must still skip non-`coreui` prefixes and raw classes.
