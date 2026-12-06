# Public demo on Render Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deploy the Acme Roasters demo to Render's free plan exactly as `../django-crud-views-tabler` does, with
deploys started by hand until the first release.

**Architecture:** Port Tabler's demo files (`render.yaml`, `requirements/demo.txt`, `example/config/{settings_demo,
urls_demo,boot,ratelimit}.py` + tests, `project/429.html`, `.github/workflows/demo.yml`) into this repo. Only
the 429 page markup, names/URLs and the workflow trigger differ. Tabler's file is the reference for everything not
spelled out here: `cp` it, then apply the listed differences.

**Tech Stack:** Django, whitenoise, django-ratelimit, gunicorn, Render Blueprint + Render REST API, GitHub Actions.

**Spec:** `superpowers/specs/2026-12-06-render-demo-design.md`

## Global Constraints

- Render service name `django-crud-views-coreui-demo`; demo URL `https://django-crud-views-coreui-demo.onrender.com`.
- `demo.yml` deploys on `workflow_dispatch` only; `push: tags: ["v*"]` stays in the file, commented out, with a note to
  enable it at the first release. Nightly reset `cron: "0 3 * * *"` stays active.
- Free plan, `autoDeploy: false`, `PYTHON_VERSION` `"3.14"`, write rates `("30/m", "300/d")`.
- `unset VIRTUAL_ENV` before every `uv`/`uvx` command. Run suites with `-n auto`.
- After touching Python: `uv run ruff format . && uv run ruff check .`.
- App code never imports `django_coreui` / `crud_views_coreui`.
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Work on branch
  `feat/render-demo`, not `main`.

## Review Focus

1. **Manifest static storage with `DEBUG=False`:** a CoreUI static path that is missing from the manifest (the theme's
   CSS, `layout-switch.js`, `acme.css`) must not raise at render time. Covered by `DemoManifestStaticTest` (Task 1),
   which also renders a crud_views list page.
2. **Start command on a database that already has the data:** `seed_demo --reset` run twice must leave one `sam`.
   Covered by `DemoStartTest` (Task 1).
3. **Rate-limited visitor can still sign out:** a POST to `logout` after the limit returns 302. Covered by
   `test_logout_is_never_limited` (Task 1).
4. **429 page renders without a layout context:** it extends `django_coreui/base.html` without the app layout, and
   must render for an anonymous visitor. Covered by `test_31st_write_in_a_minute_is_429`, which posts anonymously to
   the login page (Task 1).
5. **Demo requirements resolve with the package:** nox `examples` installs `requirements/demo.txt` with
   `--no-sources` (Task 2, verified by `uvx nox -s examples` on one Python/Django pair).

---

### Task 1: Demo settings, middlewares, URLconf, 429 page, with tests

**Files:**
- Create: `example/config/settings_demo.py`, `example/config/urls_demo.py`, `example/config/boot.py`,
  `example/config/ratelimit.py`, `example/templates/project/429.html`
- Test: `example/config/test_demo.py`, `example/config/test_boot.py`, `example/config/test_ratelimit.py`
- Modify: `pyproject.toml` (the `examples` extra), `uv.lock`

**Interfaces:**
- Produces: `config.settings_demo` (`DJANGO_SETTINGS_MODULE` for Render; needs env `SECRET_KEY`, reads
  `RENDER_EXTERNAL_HOSTNAME`), `config.urls_demo.urlpatterns`, `config.boot.BootIdMiddleware` (header
  `X-Demo-Boot`, 32 hex chars), `config.ratelimit.WriteRateLimitMiddleware`, `config.ratelimit.client_ip(request) -> str`.

- [ ] **Step 1: Copy Tabler's three test files**

`cp ../django-crud-views-tabler/example/config/test_{demo,boot,ratelimit}.py example/config/`. Change in
`test_demo.py`: delete `test_local_tunnel_host_is_not_allowed` (this repo's settings have no tunnel host). Everything
else stays: the URL names `login`, `logout`, `dashboard:index`, `customer-list` exist here.

- [ ] **Step 2: Run them, confirm they fail**

Run: `cd example && uv run pytest -n auto config/test_demo.py config/test_boot.py config/test_ratelimit.py`
Expected: collection errors / `ModuleNotFoundError: No module named 'config.ratelimit'` (and `django_ratelimit`).

- [ ] **Step 3: Add the dependencies**

In `pyproject.toml` `examples`, after `"pygments",` add, with Tabler's comment:
`"whitenoise (>=6.9)"`, `"django-ratelimit (>=4.1)"`. Then `uv sync --extra examples --extra test --extra dev`.

- [ ] **Step 4: Copy Tabler's four modules unchanged**

`cp ../django-crud-views-tabler/example/config/{settings_demo,urls_demo,boot,ratelimit}.py example/config/`. Change
only the `settings_demo.py` comment "the local settings' Cloudflare tunnel host does not apply here" to "Only the
Render host." (this repo has no tunnel host). Keep the `STATIC_ROOT` line even though the base settings set the
same value (it matches Tabler's file).

- [ ] **Step 5: Write `example/templates/project/429.html` in CoreUI markup**

Extends `django_coreui/base.html`, `{% block title %}Too many changes{% endblock %}`. The body uses the sign-in page's
centring (`bg-body-tertiary min-vh-100 d-flex flex-row align-items-center` > `container coreui-login-container`) and
an `alert alert-warning` with `role="alert"`, a heading `<h4 class="alert-heading">Too many changes</h4>` and exactly
this text: "This public demo limits how often one visitor can save. Please try again in a minute." Keep Tabler's comment
line naming `config.ratelimit.WriteRateLimitMiddleware`.

- [ ] **Step 6: Run the tests, confirm they pass**

Run: `cd example && uv run pytest -n auto config/` then the whole example suite `cd example && uv run pytest -n auto`.
Expected: all pass.

- [ ] **Step 7: Lint, system check, commit**

`uv run ruff format . && uv run ruff check .`; `uv run python example/manage.py check --fail-level WARNING`.

```bash
git add pyproject.toml uv.lock example/config example/templates/project/429.html
git commit -m "feat(example): demo settings, boot id, write rate limit and 429 page for Render"
```

### Task 2: Render Blueprint, demo requirements, nox, workflow

**Files:**
- Create: `render.yaml`, `requirements/demo.txt`, `.github/workflows/demo.yml`
- Modify: `noxfile.py` (`examples` session)

**Interfaces:**
- Consumes: `config.settings_demo`, `X-Demo-Boot` header, `/admin/` returning 404 on the demo (Task 1).

- [ ] **Step 1: Copy and adapt `render.yaml`**

`cp ../django-crud-views-tabler/render.yaml .`; change `name:` to `django-crud-views-coreui-demo`. The header comment
says deploys come from `.github/workflows/demo.yml` (manual for now).

- [ ] **Step 2: Copy `requirements/demo.txt` unchanged**

`mkdir requirements && cp ../django-crud-views-tabler/requirements/demo.txt requirements/`. Its git URL must equal
`CRUD_VIEWS`'s default in `noxfile.py`. Check that with `grep -n "CRUD_VIEWS" noxfile.py`, and if they differ use
the noxfile's value.

- [ ] **Step 3: nox `examples` installs it**

In `noxfile.py` `examples`, add `"-r", "requirements/demo.txt",` after `".[examples,test]",` and Tabler's comment line
`# requirements/demo.txt too: proves the Render build's requirements resolve together with the package.` above
`skip_unsupported`.

- [ ] **Step 4: Copy and adapt `.github/workflows/demo.yml`**

`cp ../django-crud-views-tabler/.github/workflows/demo.yml .github/workflows/`. Changes:
- header comment: "Deploys the commit it runs on when started by hand; wipes the demo data daily. Enable the tag
  trigger at the first release."
- comment out the `push:` / `tags: ["v*"]` lines, with a line above them: `# enable at the first release (Tabler deploys on release tags)`.
- `deploy.if`: `github.event_name == 'workflow_dispatch' && !inputs.reset_only` followed by
  `# add: github.event_name == 'push' ||` when the tag trigger is enabled.
Everything else (reset, smoke, API calls) unchanged.

- [ ] **Step 5: Verify**

- `uvx --from pyyaml python -c "import yaml,sys; [yaml.safe_load(open(f)) for f in sys.argv[1:]]" render.yaml .github/workflows/demo.yml` succeeds.
- `uvx nox -s "examples-3.14(django='6.1')"` passes. Check the session name first with `uvx nox -l`.
- Build-command smoke test, locally in a throwaway venv: `cd example && DJANGO_SETTINGS_MODULE=config.settings_demo SECRET_KEY=x uv run python manage.py collectstatic --noinput -v0 && DJANGO_SETTINGS_MODULE=config.settings_demo SECRET_KEY=x RENDER_EXTERNAL_HOSTNAME=localhost uv run python manage.py check --deploy`.
  Expected: collectstatic succeeds. Afterwards, `example/staticfiles/` is ignored by git (`.gitignore` already lists `staticfiles/`).
  `check --deploy` may print the HSTS/SSL-redirect warnings that Tabler's demo also has. Report anything else.

- [ ] **Step 6: Commit**

```bash
git add render.yaml requirements/demo.txt noxfile.py .github/workflows/demo.yml
git commit -m "feat(demo): Render Blueprint and deploy/reset workflow (manual deploys until the first release)"
```

### Task 3: Docs

**Files:**
- Modify: `README.md`, `docs/demo.md`, `docs/index.md`, `CLAUDE.md`, `dev/acme_example_drift.md`

- [ ] **Step 1: README**

- Badge after the Docs badge: `[![Demo](https://github.com/jacob-consulting/django-crud-views-coreui/actions/workflows/demo.yml/badge.svg)](https://django-crud-views-coreui-demo.onrender.com)`.
- Line 20: "Work in progress: not released yet, and there is no public demo yet." becomes "Work in progress: not
  released yet." After the `- Documentation:` line (24) add
  `- Live demo: https://django-crud-views-coreui-demo.onrender.com (sign in as `alex`, `sam` or `kim`, password `demo`)`.
- Demo section: Tabler's paragraph "Try it online at ... reset every night." with the CoreUI URL.

- [ ] **Step 2: docs/demo.md and docs/index.md**

- `docs/demo.md:13`: replace "There is no public demo yet: run it locally." with the same "Try it online" paragraph.
- `docs/index.md:30`: append the "Live at [django-crud-views-coreui-demo.onrender.com](...)" phrasing Tabler uses.

- [ ] **Step 3: CLAUDE.md**

Add a sentence to the `example/` bullet or Commands: "The Render demo is `render.yaml` + `requirements/demo.txt` +
`example/config/settings_demo.py` (whitenoise, `boot.py`, `ratelimit.py`, `urls_demo.py` without the admin);
`.github/workflows/demo.yml` deploys by hand and resets nightly." Update the nox sentence: nox and the Render demo install
django-crud-views from GitHub `main` (`requirements/demo.txt`).

- [ ] **Step 4: dev/acme_example_drift.md**

- Delete row 78 ("Tabler only: config/boot.py ..."). Those files now exist in both repos.
- Add a deploy row: `.github/workflows/demo.yml` and `render.yaml`, both **deploy**: service name and URL, and deploys
  are manual here (no release tags yet) where Tabler deploys on `v*` tags.
- `429.html` row: **markup**, CoreUI alert on the sign-in page layout.
- Line 53's deploy note stays. `ALLOWED_HOSTS` and `CSRF` still differ in `settings.py`, and the demo settings set them.

- [ ] **Step 5: Verify and commit**

`uvx nox -s docs` (strict) passes.

```bash
git add README.md docs/demo.md docs/index.md CLAUDE.md dev/acme_example_drift.md
git commit -m "docs: public demo on Render"
```

### Task 4: Full verification

- [ ] `task test` passes (all suites + system check).
- [ ] `uv run ruff format --check . && uv run ruff check .` clean.
- [ ] `git diff main --stat` shows only the files named in Tasks 1-3, plus `uv.lock`.

Hand-off to the maintainer (not part of this plan): create the Render service from the Blueprint, add the secrets
`RENDER_API_KEY` and `RENDER_SERVICE_ID` and the variable `DEMO_URL`, then run the `demo` workflow.
