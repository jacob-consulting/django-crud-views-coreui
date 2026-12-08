# Changelog

## 0.1.0 (2026-12-08)

- `django_coreui`: the page footer is an overridable include, `django_coreui/includes/footer.html`. The demo's footer
  links to the django-crud-views docs and GitHub.
- CI: `publish.yml` publishes to PyPI on a `v*` tag, after the release floor check, tests, docs and lint.
- Repository scaffold for the `django-crud-views-coreui` distribution (`django_coreui`, `crud_views_coreui`).
  Supports Python 3.12–3.15 and Django 4.2, 5.2 and 6.1; requires django-crud-views 1.0.0rc1 or later.
- `django_coreui`: CoreUI 5.9.1 (free) admin layout, sign-in page, `{% icon %}` tag with CoreUI Icons Free 3.1.0 and
  `COREUI_ICON_ALIASES`, colour-mode and sidebar switch, the `crispy_coreui` template pack, and the
  `COREUI = {"edition": "free"}` setting (check `django_coreui.E001`).
- `crud_views_coreui`: the django-crud-views theme (button classes, icons, the JavaScript namespace and tooltip placements, CSS tokens, the `data-bs` ->
  `data-coreui` overrides, `aria-sort` table header, object-detail tabs script) and the system checks
  `crud_views_coreui.W001` and `E002`.
- `example/`: the Acme Roasters demo on CoreUI.
- Documentation: user guide in `docs/`, README, CLAUDE.md.
