"""What CrudViewsCoreuiConfig.ready() registers: button classes, icons, assets, the W001 check, adapters and CSS."""

import re
from pathlib import Path

import crud_views
from crud_views.lib.assets import get_registered
from crud_views.lib.button_classes import get_button_classes
from crud_views.lib.icons import DEFAULT_ICONS, get_icons
from crud_views.lib.icons import render_icon as cv_render_icon
from django.core.checks import run_checks
from django.test import SimpleTestCase, TestCase, override_settings

import crud_views_coreui
import crud_views_coreui.checks
from crud_views_coreui.buttons import COREUI_BUTTON_CLASSES
from crud_views_coreui.icons import COREUI_ICONS
from django_coreui.icons import ICONS, svg

STATIC = Path(crud_views_coreui.__file__).parent / "static" / "crud_views_coreui"
UPSTREAM_CSS = Path(crud_views.__file__).parent / "static" / "crud_views" / "css"

# Frozen copy of crud_views_tabler.buttons.TABLER_BUTTON_CLASSES' keys (tabler-test 7165eaf, plus the eight bulk
# variant keys of upstream #400, Tabler branch feature/bulk-variants, plus the 18 experimental navigation keys, Tabler
# branch feature/experimental-navigation 6eca0a9). The CoreUI theme covers
# exactly the keys the Tabler theme covers; when Tabler gains a key, add it here and in COREUI_BUTTON_CLASSES.
TABLER_BUTTON_KEYS = frozenset(
    {
        "experimental-navigation-top:wrapper",
        "experimental-navigation-top:list",
        "experimental-navigation-top:item",
        "experimental-navigation-top:link",
        "experimental-navigation-top:dropdown-link",
        "experimental-navigation-top:link-active",
        "experimental-navigation-top:link-section",
        "experimental-navigation-top:toggle",
        "experimental-navigation-top:group",
        "experimental-navigation-top:dropdown",
        "experimental-navigation-tree:wrapper",
        "experimental-navigation-tree:list",
        "experimental-navigation-tree:item",
        "experimental-navigation-tree:link",
        "experimental-navigation-tree:link-active",
        "experimental-navigation-tree:link-section",
        "experimental-navigation-tree:toggle",
        "experimental-navigation-tree:group",
        "alert:close",
        "alert:dismissible",
        "bulk:danger",
        "bulk:danger:icon",
        "bulk:primary",
        "bulk:primary:icon",
        "bulk:secondary",
        "bulk:secondary:icon",
        "bulk:tertiary",
        "bulk:tertiary:icon",
        "card-order:container",
        "card-order:toggle",
        "card:container",
        "card:danger",
        "card:danger:icon",
        "card:menu-toggle",
        "card:primary",
        "card:primary:icon",
        "card:root",
        "card:secondary",
        "card:secondary:icon",
        "card:tertiary",
        "card:tertiary:icon",
        "conditional:legend",
        "context:container",
        "context:danger",
        "context:danger:icon",
        "context:menu-toggle",
        "context:menu-wrapper",
        "context:primary",
        "context:primary:icon",
        "context:secondary",
        "context:secondary:icon",
        "context:tertiary",
        "context:tertiary:icon",
        "form:actions",
        "form:delete",
        "form:filter-actions",
        "formset:control",
        "formset:control-danger",
        "formset:legend",
        "list:container",
        "list:danger",
        "list:danger:icon",
        "list:menu-toggle",
        "list:menu-wrapper",
        "list:primary",
        "list:primary:icon",
        "list:secondary",
        "list:secondary:icon",
        "list:tertiary",
        "list:tertiary:icon",
        "manage:badge-group",
        "manage:badge-model",
        "manage:badge-objects",
        "manage:badge-permission",
        "manage:badge-policy-global",
        "manage:badge-policy-na",
        "manage:badge-policy-strict",
        "manage:badge-resource",
        "manage:help",
        "manage:trace-allowed",
        "manage:trace-denied",
        "manage:trace-error",
        "manage:trace-login-redirect",
        "manage:trace-no-such-route",
        "manage:trace-not-evaluated",
        "manage:trace-not-found",
        "manage:trace-not-reached",
        "manage:trace-passed",
        "manage:trace-skipped",
        "navbar:item",
        "navbar:link",
        "navbar:nav",
        "workflow:badge-danger",
        "workflow:badge-dark",
        "workflow:badge-info",
        "workflow:badge-light",
        "workflow:badge-primary",
        "workflow:badge-secondary",
        "workflow:badge-success",
        "workflow:badge-warning",
        "workflow:history-table",
        "workflow:transition-danger",
        "workflow:transition-dark",
        "workflow:transition-info",
        "workflow:transition-light",
        "workflow:transition-primary",
        "workflow:transition-secondary",
        "workflow:transition-success",
        "workflow:transition-warning",
    }
)

# Tabler-only classes that have no CoreUI counterpart and must not leak into the CoreUI table.
TABLER_ONLY = re.compile(
    r"(?<![\w-])(btn-icon|btn-list|nav-bordered|table-vcenter|badge-outline|bg-[a-z]+-lt)(?![\w-])"
)


class ButtonClassTests(SimpleTestCase):
    def test_button_keys_match_tabler(self):
        # plus breadcrumb:list, which CoreUI's header row needs (upstream #393, tracker U9) and Tabler does not set
        self.assertEqual(set(COREUI_BUTTON_CLASSES), TABLER_BUTTON_KEYS | {"breadcrumb:list"})

    def test_no_tabler_only_classes(self):
        leaks = {key: value for key, value in COREUI_BUTTON_CLASSES.items() if TABLER_ONLY.search(value)}
        self.assertEqual(leaks, {})

    def test_icon_keys_are_square(self):
        for key, value in COREUI_BUTTON_CLASSES.items():
            if key.endswith(":icon"):
                self.assertIn("cv-coreui-icon-btn", value.split(), key)

    def test_manage_badges_do_not_follow_the_brand_primary(self):
        # The manage page's legend names the colours ("Blue", "Magenta"); a project's primary may be any colour.
        primary = {k: v for k, v in COREUI_BUTTON_CLASSES.items() if k.startswith("manage:") and "primary" in v}
        self.assertEqual(primary, {})

    def test_legend_colours(self):
        self.assertIn("cv-coreui-badge-blue", COREUI_BUTTON_CLASSES["manage:badge-permission"].split())
        self.assertIn("cv-coreui-badge-pink", COREUI_BUTTON_CLASSES["manage:badge-group"].split())
        self.assertNotEqual(
            COREUI_BUTTON_CLASSES["manage:badge-resource"], COREUI_BUTTON_CLASSES["manage:badge-permission"]
        )

    def test_transparent_badges_use_a_text_colour_that_follows_dark_mode(self):
        # Browser pass: CoreUI's text-*-emphasis stays dark in dark mode (it is meant for the light bg-*-subtle chips),
        # so on a badge without a background it was dark on the dark card.
        for key, value in COREUI_BUTTON_CLASSES.items():
            classes = value.split()
            if "badge" in classes and not any(c.startswith("bg-") or c.startswith("cv-coreui-badge-") for c in classes):
                with self.subTest(key):
                    self.assertFalse([c for c in classes if c.startswith("text-") and c.endswith("-emphasis")], value)
        self.assertIn("text-body-secondary", COREUI_BUTTON_CLASSES["manage:badge-objects"].split())

    def test_theme_badge_classes_are_styled_from_coreui_palette(self):
        theme = (STATIC / "crud_views_coreui.css").read_text()
        for colour in ("blue", "pink"):
            self.assertRegex(
                theme, rf"\.cv-coreui-badge-{colour} \{{\s*--cv-coreui-badge-color: var\(--cui-{colour}\);"
            )
        # Browser pass: CoreUI 5.9.1 keeps bg-*-subtle light in dark mode, and these badges sit next to those on the
        # manage page ("view" next to "global fallback"), so they have no dark variant either.
        self.assertNotRegex(theme, r'\[data-coreui-theme="dark"\][^{]*\.cv-coreui-badge-')

    def test_classes_are_registered(self):
        # crud_views_workflow is installed in the test settings, so the workflow:* keys are registered too.
        classes = get_button_classes()
        for key, value in COREUI_BUTTON_CLASSES.items():
            self.assertEqual(classes[key], value, key)


class IconTests(SimpleTestCase):
    def test_icon_keys_cover_crud_views_defaults(self):
        self.assertEqual(set(DEFAULT_ICONS) - set(COREUI_ICONS), set())

    def test_every_coreui_icon_has_an_svg(self):
        for key, value in COREUI_ICONS.items():
            prefix, name = value.split(":", 1)
            self.assertEqual(prefix, "coreui", key)
            self.assertIn(name, ICONS, key)

    def test_icons_are_registered(self):
        icons = get_icons()
        for key, value in COREUI_ICONS.items():
            self.assertEqual(icons[key], value, key)

    def test_renderer_is_django_coreui_svg(self):
        self.assertEqual(cv_render_icon("update"), svg("cil-pencil"))
        self.assertEqual(cv_render_icon("coreui:cil-people", css="me-2"), svg("cil-people", "me-2"))

    @override_settings(COREUI_ICON_ALIASES={"cil-pencil": "cil-trash"})
    def test_renderer_ignores_shell_aliases(self):
        # crud_views has its own semantic table (CRUD_VIEWS_ICONS); the shell's aliases are for {% icon %} only.
        self.assertEqual(cv_render_icon("update"), svg("cil-pencil"))


class IconCheckTests(TestCase):
    @override_settings(CRUD_VIEWS_ICONS={"detail": "coreui:cil-nope"})
    def test_w001_flags_missing_svg(self):
        messages = [m for m in run_checks() if m.id == "crud_views_coreui.W001"]
        self.assertEqual(len(messages), 1)
        self.assertIn("'detail'", messages[0].msg)
        self.assertIn("'coreui:cil-nope'", messages[0].msg)
        self.assertIn("ICONS", messages[0].hint)
        self.assertNotIn("vendor_icons.py", messages[0].hint)

    def test_w001_silent_by_default(self):
        self.assertEqual([m.id for m in run_checks() if m.id.startswith("crud_views_coreui.")], [])

    @override_settings(CRUD_VIEWS_ICONS={"detail": "far:eye", "person": "coreui:cil-user"})
    def test_w001_ignores_other_libraries(self):
        self.assertEqual([m.id for m in run_checks() if m.id.startswith("crud_views_coreui.")], [])

    @override_settings(
        CRUD_VIEWS_ICONS={"detail": "coreui:cil-nope"},
        CRUD_VIEWS_ICON_LIBRARIES={"coreui": {"renderer": "font", "class": "icon {name}"}},
    )
    def test_w001_silent_when_prefix_remapped(self):
        self.assertEqual([m.id for m in run_checks() if m.id.startswith("crud_views_coreui.")], [])

    def test_checks_use_public_icon_api(self):
        # upstream #446: get_icon_renderer() + resolve_icon() are the stable route for theme checks
        source = Path(crud_views_coreui.checks.__file__).read_text()
        self.assertNotIn("_get_renderers", source)
        self.assertNotIn("_icon_str", source)

    @override_settings(CRUD_VIEWS_ICONS={"detail": "fa-solid fa-truck"})
    def test_w001_ignores_raw_classes(self):
        self.assertEqual([m.id for m in run_checks() if m.id.startswith("crud_views_coreui.")], [])

    @override_settings(CRUD_VIEWS_ICONS={"detail": "update", "update": "coreui:cil-nope"})
    def test_w001_ignores_semantic_aliases(self):
        # one lookup step only (upstream W357): "detail" -> "update" is a raw class, not the coreui value behind it
        messages = [m for m in run_checks() if m.id == "crud_views_coreui.W001"]
        self.assertEqual(len(messages), 1)
        self.assertIn("'update'", messages[0].msg)
        self.assertNotIn("'detail'", messages[0].msg)

    @override_settings(CRUD_VIEWS_ICONS={"detail": None, "person": ""})
    def test_w001_ignores_switched_off(self):
        self.assertEqual([m.id for m in run_checks() if m.id.startswith("crud_views_coreui.")], [])


class AssetTests(SimpleTestCase):
    def test_assets_registered(self):
        bundles = {bundle.key: bundle for bundle in get_registered()}
        bundle = bundles["crud_views_coreui"]
        self.assertEqual([a.path for a in bundle.js], [])  # no theme script: upstream #398, tracker U4
        self.assertEqual([a.path for a in bundle.css], ["crud_views_coreui/crud_views_coreui.css"])
        self.assertTrue(bundle.emit)
        for asset in (*bundle.js, *bundle.css):
            self.assertTrue((STATIC.parent / asset.path).is_file(), asset.path)

    def test_theme_ships_no_script(self):
        self.assertEqual(sorted(path.name for path in STATIC.iterdir()), ["crud_views_coreui.css"])

    def test_data_prefix_is_coreui(self):
        # upstream's templates and tabs.js write data-coreui-* (#391, tracker U1/U2)
        from crud_views.lib.data_prefix import get_data_prefix

        self.assertEqual(get_data_prefix(), "coreui")

    def test_js_namespace_is_coreui(self):
        # upstream's stock adapters resolve window.coreui instead of window.bootstrap (#398, tracker U4)
        from crud_views.lib.js_config import get_js_namespace

        self.assertEqual(get_js_namespace(), "coreui")

    def test_toolbar_tooltips_open_below(self):
        # so they do not cover the page header; every other location keeps CoreUI's default (#398, tracker U4)
        from crud_views.lib.js_config import get_tooltip_placements

        self.assertEqual(get_tooltip_placements(), {"context": "bottom"})

    # The CoreUI source of each --cv-* token where it is not --cui-<same name>: CoreUI's --cui-secondary-text-emphasis
    # stays dark (#212233) in dark mode, unlike Bootstrap's (browser pass: dark-on-dark manage headers, help buttons).
    TOKEN_SOURCES = {"--cv-secondary-text-emphasis": "--cui-body-color"}

    def assert_sets_tokens(self, upstream, block, minimum):
        names = set(re.findall(r"var\((--cv-[a-z-]+)", upstream))
        self.assertGreaterEqual(len(names), minimum)
        for name in sorted(names):
            source = self.TOKEN_SOURCES.get(name, f"--cui-{name[5:]}")
            self.assertRegex(block, rf"{name}:\s*var\({source}\);", name)

    def test_css_sets_every_cv_token_upstream_reads(self):
        # Tracker U5: crud_views reads --cv-* tokens with Bootstrap fallbacks (#394); the theme sets them from --cui-*.
        upstream = "\n".join((UPSTREAM_CSS / name).read_text() for name in ("manage.css", "formset.css"))
        theme = (STATIC / "crud_views_coreui.css").read_text()
        block = re.search(r"\[data-cv-manage\],[^{]*\{(.*?)\}", theme, re.S).group(1)
        self.assert_sets_tokens(upstream, block, 6)

    def test_css_sets_every_cv_token_the_typeahead_reads(self):
        # Tracker U12: django-crud-views-extensions' typeahead skins read --cv-* tokens too (extensions #6, 0.4.0). The
        # extensions are optional (the examples extra), so the test needs them installed.
        try:
            import crud_views_widget_typeahead
        except ImportError:
            self.skipTest("django-crud-views-extensions is not installed")
        static = Path(crud_views_widget_typeahead.__file__).parent / "static" / "crud_views_widget_typeahead"
        upstream = "\n".join(path.read_text() for path in sorted(static.glob("*.css")))
        theme = (STATIC / "crud_views_coreui.css").read_text()
        block = re.search(r"\.cv-typeahead,\s*\.cv-typeahead-select \{(.*?)\}", theme, re.S).group(1)
        self.assert_sets_tokens(upstream, block, 5)

    def test_css_re_maps_no_bs_variable(self):
        theme = (STATIC / "crud_views_coreui.css").read_text()
        self.assertNotRegex(theme, r"--bs-[a-z-]+\s*:")
        # the one --bs-* read: upstream's manage help button sets Bootstrap's --bs-btn-color, CoreUI's .btn reads
        # --cui-btn-color, so the theme hands the value on
        self.assertEqual(re.findall(r"[a-z-]+:\s*var\(--bs-[a-z-]+\)", theme), ["--cui-btn-color: var(--bs-btn-color)"])
        self.assertIn("--bs-btn-color:", (UPSTREAM_CSS / "manage.css").read_text())

    def test_cv_tokens_are_element_scoped(self):
        # On :root a token would resolve --cui-* once, at the root, and ignore [data-coreui-theme] subtrees.
        theme = re.sub(r"/\*.*?\*/", "", (STATIC / "crud_views_coreui.css").read_text(), flags=re.S)
        for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", theme):
            if re.search(r"--cv-(?!coreui-)[a-z-]+\s*:", body):
                self.assertNotRegex(selector, r"(:root|\bhtml\b)", selector.strip())


def _app_order_messages(*names):
    """The E002 check's messages with these app names as the installed apps, in this order."""
    from types import SimpleNamespace
    from unittest import mock

    from crud_views_coreui.checks import check_app_order

    configs = [SimpleNamespace(name=name) for name in names]
    with mock.patch("crud_views_coreui.checks.apps.get_app_configs", return_value=configs):
        return [m for m in check_app_order() if m.id == "crud_views_coreui.E002"]


class AppOrderCheckTests(TestCase):
    """E002: the theme's overrides of crud_views templates only win when it comes before crud_views.

    It overrides no crud_views_object_detail template since upstream #391 (the data prefix): that app may come anywhere.
    """

    def test_theme_first_passes(self):
        self.assertEqual(
            _app_order_messages("django_coreui", "crud_views_coreui", "crud_views", "crud_views_object_detail"), []
        )

    def test_theme_after_crud_views_is_an_error(self):
        messages = _app_order_messages("crud_views", "crud_views_coreui", "crud_views_object_detail")
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0].level, 40)  # Error
        self.assertIn("'crud_views'", messages[0].msg)
        self.assertIn("before crud_views in INSTALLED_APPS", messages[0].hint)

    def test_theme_after_object_detail_passes(self):
        self.assertEqual(_app_order_messages("crud_views_object_detail", "crud_views_coreui", "crud_views"), [])

    def test_theme_after_both_names_crud_views(self):
        messages = _app_order_messages("crud_views", "crud_views_object_detail", "crud_views_coreui")
        self.assertEqual(len(messages), 1)
        self.assertIn("'crud_views'", messages[0].msg)
        self.assertNotIn("crud_views_object_detail", messages[0].msg)

    def test_object_detail_not_installed_passes(self):
        self.assertEqual(_app_order_messages("crud_views_coreui", "crud_views"), [])

    def test_the_check_is_registered_and_the_test_settings_pass(self):
        from django.core.checks import registry

        from crud_views_coreui.checks import check_app_order

        self.assertIn(check_app_order, registry.registry.get_checks())
        self.assertEqual([m for m in run_checks() if m.id == "crud_views_coreui.E002"], [])
