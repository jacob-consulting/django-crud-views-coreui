# Public demo on Render (short design)

Approved 2026-12-06.

## Intent

A live Acme Roasters demo of the CoreUI theme, deployed the same way as the Tabler theme's
(`django-crud-views-tabler-demo.onrender.com`), so both sister themes are shown and maintained alike.

## Approaches

- **Port Tabler's setup file by file (picked).** Same Blueprint, settings, middlewares, workflow and tests; the two
  demos stay in step.
- Another host or a Docker deploy: rejected, it splits the demo from Tabler's for no gain.

Deploy trigger (decided): **manual `workflow_dispatch` only** until the first release. Tabler deploys on `v*` tags, but
this repo has no tags yet; the tag trigger stays in `demo.yml`, commented out, to be enabled with the first release.
Deploy on every push to `main` was rejected (it would show unreleased work).

## Design

Ported nearly verbatim from `../django-crud-views-tabler`:

- `render.yaml`: free web service `django-crud-views-coreui-demo`, `autoDeploy: false`; start runs migrate,
  `cv_manage_group`, `seed_demo --reset`, the showcase seed only on an empty table, gunicorn.
- `requirements/demo.txt`: gunicorn plus django-crud-views from GitHub `main` (as `CRUD_VIEWS` in `noxfile.py`).
- `example/config/settings_demo.py`, `urls_demo.py` (no `/admin/`), `boot.py` (`X-Demo-Boot`), `ratelimit.py`
  (per-IP write limit), with `test_demo.py`, `test_boot.py`, `test_ratelimit.py`.
- `whitenoise` and `django-ratelimit` in the `examples` extra; nox `examples` installs `requirements/demo.txt`.

Adapted:

- `example/templates/project/429.html` in CoreUI markup on `django_coreui/base.html`.
- `.github/workflows/demo.yml`: deploy (manual), nightly reset at 03:00 UTC, smoke test (login 200, `/admin/` 404);
  `push: tags: ["v*"]` commented out with a note.
- Docs: README demo link, free-plan note and badge; `docs/index.md`, `docs/demo.md`; `CLAUDE.md`; trigger difference in
  `dev/acme_example_drift.md`.

## Left to the maintainer

Create the Render service from the Blueprint, add secrets `RENDER_API_KEY`, `RENDER_SERVICE_ID` and variable
`DEMO_URL`, run the workflow once.

## Builder's calls

- Demo URL assumed `https://django-crud-views-coreui-demo.onrender.com` (Render derives it from the service name);
  adjust the links if Render assigns another.
