# Card action emphasis (upstream #466): design

Date: 2026-12-06 · Size: small change

## Intent

Upstream django-crud-views #466 (phase 07.3, branch `gsd/phase-07.3-…`, not yet on `main`) makes stock card actions
unfilled and documents the rule in `docs/reference/buttons.md#emphasis`: repeated list and card actions are unfilled,
the lead card action (Details) gets a primary *outline*, filled buttons belong to page-level regions (form submit,
context toolbar, bulk toolbar). The maintainer wants the CoreUI theme to follow the rule now, ahead of the merge.

## Current state

The theme registers its own card keys, so upstream's new defaults do not reach it. All card keys are already unfilled
(`btn-outline-secondary`, `btn-ghost-*`) except two: `card:primary` and `card:primary:icon` are filled `btn-primary`
(`src/crud_views_coreui/buttons.py`).

## Approaches

- **Change the two class keys** (chosen): `btn btn-sm btn-outline-primary` and
  `btn btn-sm btn-outline-primary cv-coreui-icon-btn`. Matches upstream's own value and the theme fix order (class keys
  first).
- Ghost primary (`btn-ghost-primary`, as `list:primary`): rejected; upstream asks for an outline so Details stays
  distinct from Edit, and ghost would make it look like the list row actions.
- CSS rule: rejected; a class key exists for exactly this.

## Goals / non-goals

- Goal: Details on cards renders as a primary outline, light and dark mode, with the Acme sienna primary.
- Non-goals: `context:*`, `list:*`, `bulk:*` keys (already conform); the Tabler theme (its own repo; note it in
  `dev/acme_example_drift.md` only if the demo diverges, which it does not: this is a theme value).
- Anti-goal: an outline that is unreadable in dark mode or with the Acme brand colour.

## Changes

1. `buttons.py`: the two keys above; comment points at upstream #466.
2. `tests/crud_views_coreui/test_theme.py::test_card_action_variants`: expect `btn btn-sm btn-outline-primary
   flex-grow-1`, and assert no filled `btn-primary` inside a card container.
3. `superpowers/notes/upstream-tracker.md`: a dated section "#466 adopted ahead of merge", stating the upstream branch,
   that nothing breaks if #466 changes before merge (the theme owns the value), and to re-check at the next sync.
4. Docs: check `docs/` for any description of card button colours and update it (none found in a first grep).
5. Visual check in the demo (customer cards, a lot card) in light and dark mode; the Acme override in
   `example/static/acme/acme.css` covers `.btn-primary`: check whether `.btn-outline-primary` needs the same sienna
   treatment. If it does, that rule goes in `acme.css` (demo branding, not an upstream gap).

## Left to the builder

The exact wording of the tracker entry; whether the Acme outline needs a CSS rule (decided by the visual check).
