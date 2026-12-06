# Card action emphasis (upstream #466) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Card lead actions (Details/"Open") render as a primary outline instead of a filled primary button.

**Architecture:** Two class-key values in `COREUI_BUTTON_CLASSES`; a theme test pins them; the upstream tracker records
the early adoption; the demo is checked visually, Acme branding adjusted only if dark-mode contrast fails.

**Tech Stack:** Django, django-crud-views button class registry, CoreUI 5 CSS, pytest.

**Spec:** `superpowers/specs/2026-12-06-card-action-emphasis-design.md`

## Global Constraints

- `card:primary` = `btn btn-sm btn-outline-primary`; `card:primary:icon` = `btn btn-sm btn-outline-primary cv-coreui-icon-btn`.
- No other key changes (`context:*`, `list:*`, `bulk:*`, other `card:*` stay as they are).
- Upstream tracker rule (CLAUDE.md): the tracker entry lands in the same commit as the change.
- `unset VIRTUAL_ENV` before uv commands; suites run with `-n auto`; `uv run ruff format . && uv run ruff check .`.

## Review Focus

1. Dark mode with the Acme brand: `acme.css` sets `.btn-outline-primary` text to `#a0522d` in dark mode too, and its own
   comment says sienna on the dark body is 2.7:1. An outline Details button may be unreadable there. Checked in Task 2.
2. Hover/active state of the outline Details button in both modes (fill turns sienna, text white): checked in Task 2.
3. A card with no primary action (only tertiary/danger) must still render: already covered by the stock grid test,
   unchanged.
4. Icon-only Details (label mode "icon") must stay square: `card:primary:icon` keeps `cv-coreui-icon-btn`; Task 1 test.

---

### Task 1: Outline card primary, test, tracker

**Files:**
- Modify: `src/crud_views_coreui/buttons.py:55` and `:68`
- Test: `tests/crud_views_coreui/test_theme.py` (`test_card_action_variants`, ~line 751)
- Modify: `superpowers/notes/upstream-tracker.md` (new section after "2026-12-06: upstream `b6dc4f10`, rc1 hardening adopted")

**Interfaces:** Produces the two key values from Global Constraints.

- [ ] **Step 1: Update the test**

In `test_card_action_variants`, replace the `btn btn-sm btn-primary flex-grow-1` assertion with:

```python
self.assertIn('class="btn btn-sm btn-outline-primary flex-grow-1"', html)  # lead action: primary outline (#466)
self.assertNotRegex(html, r'class="btn btn-sm btn-primary[ "]')  # no filled button on a card
```

and add a class-level test:

```python
def test_card_primary_is_an_outline(self):
    # upstream #466: card actions are unfilled; the lead action keeps a primary outline.
    self.assertEqual(COREUI_BUTTON_CLASSES["card:primary"], "btn btn-sm btn-outline-primary")
    self.assertEqual(COREUI_BUTTON_CLASSES["card:primary:icon"], "btn btn-sm btn-outline-primary cv-coreui-icon-btn")
```

- [ ] **Step 2: Run, expect FAIL**

`uv run pytest tests/crud_views_coreui --ds tests.crud_views_coreui.settings -k "card_action_variants or card_primary_is_an_outline"` → 2 failures.

- [ ] **Step 3: Change the two keys** to the Global Constraints values; one comment line above `card:primary`
  citing upstream #466 (card actions unfilled, lead action a primary outline).

- [ ] **Step 4: Run, expect PASS**; then the full theme suite
  `uv run pytest -n auto tests/crud_views_coreui --ds tests.crud_views_coreui.settings` → all pass (167 + 1).

- [ ] **Step 5: Tracker entry** — section `## 2026-12-06: #466 card action emphasis adopted ahead of merge`: upstream
  branch `gsd/phase-07.3-render-stock-card-actions-without-filled-buttons-and-documen` @ `e9a120d1`, not on `main`
  (`b6dc4f10`); what changed here (two keys); the theme owns the values, so nothing breaks if #466 changes before
  merge; re-check at the next sync and compare with `docs/reference/buttons.md#emphasis`. Tabler still has a filled
  `card:primary` (its repo, not ours).

- [ ] **Step 6: Lint and commit**

```bash
uv run ruff format . && uv run ruff check .
git add src/crud_views_coreui/buttons.py tests/crud_views_coreui/test_theme.py superpowers/notes/upstream-tracker.md \
  superpowers/specs/2026-12-06-card-action-emphasis-design.md superpowers/plans/2026-12-06-card-action-emphasis.md
git commit -m "feat(theme): card lead action is a primary outline (upstream #466)"
```

### Task 2: Demo visual check and full verification

**Files:** possibly `example/static/acme/acme.css` and `example/dashboard/tests.py` (`BrandTests`), only if step 2 fails.

- [ ] **Step 1: Render** the customer card list and a lot card (roastery) in the running demo (`task up`, login
  `alex`/`demo`), light and dark mode, normal and hovered Details button; take screenshots.

- [ ] **Step 2: Judge contrast** of the Details label against the card background in dark mode (WCAG AA, 4.5:1 for
  small text). If it fails: in `acme.css`, give `[data-coreui-theme="dark"] .btn-outline-primary` (and ghost, which
  shares the rule) `--cui-btn-color: #c69781` (the dark-mode tint already used for links, 5.9:1), keeping the
  sienna hover fill; split the shared selector accordingly. Add the dark selector to `BrandTests`'
  checked tuple. If it passes: no change.

- [ ] **Step 3: Full verification** — `task test` (all suites + system check). Expected: all green.

- [ ] **Step 4: Commit** (only if acme.css changed): `fix(example): readable outline primary in dark mode`.
