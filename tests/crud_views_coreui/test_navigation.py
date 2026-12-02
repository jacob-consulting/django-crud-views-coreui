"""Experimental navigation (django-crud-views' crud_views_experimental app) under the CoreUI theme: class keys, the
tree CSS and the sidebar menu template."""

import re
from pathlib import Path

import lxml.html
import pytest
from crud_views.lib.button_classes import get_button_classes
from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode
from django.contrib.auth.models import AnonymousUser
from django.core.management import call_command
from django.test import RequestFactory

import crud_views_coreui
from crud_views_coreui.buttons import COREUI_BUTTON_CLASSES, theme_button_classes

PREFIX = "experimental-navigation-"
KEYS = [key for key in COREUI_BUTTON_CLASSES if key.startswith(PREFIX)]

TOP = {
    "experimental-navigation-top:wrapper": "cv-experimental-navigation-top",
    "experimental-navigation-top:list": "navbar-nav",
    "experimental-navigation-top:item": "nav-item dropdown",
    "experimental-navigation-top:link": "nav-link",
    "experimental-navigation-top:dropdown-link": "dropdown-item",
    "experimental-navigation-top:link-active": "active",
    "experimental-navigation-top:link-section": "active",
    "experimental-navigation-top:toggle": "nav-link dropdown-toggle",
    "experimental-navigation-top:group": "dropdown-header",
    "experimental-navigation-top:dropdown": "dropdown-menu",
}
TREE = {
    "experimental-navigation-tree:wrapper": "cv-experimental-navigation-tree cv-coreui-tree",
    "experimental-navigation-tree:list": "list-unstyled mb-0 cv-coreui-tree-list",
    "experimental-navigation-tree:item": "position-relative cv-coreui-tree-item",
    "experimental-navigation-tree:link": (
        "d-flex align-items-center gap-2 rounded px-2 py-1 text-decoration-none cv-coreui-tree-row"
    ),
    "experimental-navigation-tree:link-active": "bg-primary-subtle text-primary-emphasis fw-semibold",
    "experimental-navigation-tree:link-section": "fw-semibold",
    "experimental-navigation-tree:toggle": "btn btn-ghost-secondary btn-sm cv-coreui-tree-toggle",
    "experimental-navigation-tree:group": "text-uppercase text-body-secondary small fw-medium cv-coreui-tree-row",
}


def test_experimental_keys_only_with_the_app():
    # INSTALLED_APPS is fixed in-process, so the pure function is the check for a project without the app.
    without = theme_button_classes(lambda app: False)
    assert not [key for key in without if key.startswith(PREFIX)]
    assert not [key for key in without if key.startswith("workflow:")]
    only_workflow = theme_button_classes(lambda app: app == "crud_views_workflow")
    assert not [key for key in only_workflow if key.startswith(PREFIX)]
    assert [key for key in only_workflow if key.startswith("workflow:")]
    with_all = theme_button_classes(lambda app: True)
    assert len([key for key in with_all if key.startswith(PREFIX)]) == 18


@pytest.mark.django_db
def test_experimental_keys_are_registered():
    assert len(KEYS) == 18
    registered = get_button_classes()
    for key in KEYS:
        assert registered[key] == COREUI_BUTTON_CLASSES[key], key
    call_command("check", fail_level="WARNING")


def test_tree_keys_carry_theme_classes():
    assert {key: COREUI_BUTTON_CLASSES[key] for key in TREE} == TREE
    assert {key: COREUI_BUTTON_CLASSES[key] for key in TOP} == TOP


CSS = Path(crud_views_coreui.__file__).parent / "static" / "crud_views_coreui" / "crud_views_coreui.css"


def css_rule(css, selector):
    """The declarations of the rule whose selector is exactly ``selector``."""
    match = re.search(r"(?:^|\})\s*" + re.escape(selector) + r"\s*\{([^}]*)\}", css, re.M)
    assert match, selector
    return match.group(1)


def anonymous_request(path):
    request = RequestFactory().get(path)
    request.user = AnonymousUser()
    request.resolver_match = None
    return request


def test_tree_renders_with_coreui_classes():
    navigation = Navigation(
        template="crud_views_experimental/navigation/tree.html",
        items=[
            NavNode(id="here", label="Here", url="/here/"),
            NavNode(id="grp", label="Group", children=[NavNode(id="leaf", label="Leaf", url="/leaf/")]),
        ],
    )
    html = navigation.resolve(NavigationContext(request=anonymous_request("/here/"))).render()
    assert "data-bs-" not in html
    doc = lxml.html.fromstring(html)
    assert "cv-coreui-tree" in doc.get("class").split()
    link = doc.cssselect('a[href="/here/"]')[0]
    assert {"cv-coreui-tree-row", "bg-primary-subtle", "text-primary-emphasis"} <= set(link.get("class").split())
    assert link.get("aria-current") == "page"
    toggle = doc.cssselect("[data-cv-experimental-toggle]")[0]
    assert "cv-coreui-tree-toggle" in toggle.get("class").split()
    group = doc.cssselect("li > span.text-uppercase")[0]
    assert "cv-coreui-tree-row" in group.get("class").split()
    assert "text-decoration-underline" not in group.get("class").split()


def test_tree_css_does_not_repeat_upstream_dom_path():
    # Upstream #430 put the tree's visual defaults in :where(), so the theme's classes win without out-ranking
    # upstream's selectors.
    css = CSS.read_text()
    for path in ("[data-cv-experimental-navigation", "li > span", "nav .cv-"):
        assert path not in css, path


def test_tree_css_styles_theme_classes():
    css = CSS.read_text()
    assert "font-size: 0.875rem" in css_rule(css, ".cv-coreui-tree")
    assert "font-size: 0.875rem" in css_rule(css, ".cv-coreui-tree :is(small, .small)")
    # the nested indent stays upstream's: CoreUI's .list-unstyled does not touch margins (browser-checked 2026-12-02)
    assert ".cv-coreui-tree-list .cv-coreui-tree-list" not in css
    assert "grid-template-columns: 1.75rem minmax(0, 1fr)" in css_rule(css, ".cv-coreui-tree-item")
    assert "min-block-size: 2rem" in css_rule(css, ".cv-coreui-tree-row")
    toggle = css_rule(css, ".cv-coreui-tree .cv-coreui-tree-toggle")
    assert "min-inline-size: 1.75rem" in toggle and "padding: 0" in toggle


def test_tree_css_tells_the_current_item_by_aria_current():
    css = CSS.read_text()
    assert "var(--cui-body-color)" in css_rule(css, "a.cv-coreui-tree-row:not([aria-current])")
    css_rule(css, "a.cv-coreui-tree-row:not([aria-current]):hover")


class TestSidebarMenu:
    """crud_views_coreui/navigation/menu_sidebar.html: <li> items for the shell's ul.sidebar-nav."""

    def render(self, path="/b/", items=None):
        navigation = Navigation(
            items=items
            or [
                NavNode(id="home", label="Home", url="/", icon="coreui:cil-speedometer"),
                NavNode(
                    id="s",
                    label="Sales",
                    children=[
                        NavNode(id="a", label="A", url="/a/", icon="coreui:cil-people"),
                        NavNode(id="b", label="B", url="/b/", icon="coreui:cil-cart"),
                    ],
                ),
                NavNode(id="one", label="Dev", children=[NavNode(id="t", label="Theming", url="/t/")]),
            ],
        )
        result = navigation.resolve(NavigationContext(request=anonymous_request(path)))
        return result.render(template="crud_views_coreui/navigation/menu_sidebar.html")

    def test_top_level_link_is_a_nav_item(self):
        html = self.render()
        assert html.strip().startswith("<li")
        assert re.search(
            r'<li class="nav-item">\s*<a class="nav-link" href="/">\s*<svg [^>]*class="icon nav-icon"[^>]*>.*?</svg>'
            r"\s*Home\s*</a>",
            html,
            re.S,
        )

    def test_group_is_a_nav_title(self):
        html = self.render()
        assert re.search(
            r'<li class="nav-title">Sales[^<]*(?:<span[^>]*>[^<]*</span>)?</li>\s*<li class="nav-item">', html
        )
        # a group with one entry keeps its title
        assert '<li class="nav-title">Dev</li>' in html
        assert '<a class="nav-link" href="/t/">' in html

    def test_current_page_is_active_with_aria_current(self):
        html = self.render()
        assert '<a class="nav-link active" href="/b/" aria-current="page">' in html
        assert '<a class="nav-link" href="/a/">' in html

    def test_section_holding_the_current_page_says_so(self):
        html = self.render()
        hidden = get_button_classes()["context:hidden-label"]
        assert f'<li class="nav-title">Sales<span class="{hidden}"> Current section</span></li>' in html
        assert '<li class="nav-title">Dev</li>' in html

    def test_no_nav_or_ul_and_no_data_bs(self):
        html = self.render()
        for absent in ("<nav", "<ul", "data-bs-", "dropdown"):
            assert absent not in html, absent


def test_tree_badges_keep_one_line():
    # Upstream's navigation.css sets white-space: normal on tree badges with specificity (0,2,0) outside :where(), and
    # loads after the theme CSS, so a narrow tree card broke "89.38" over two lines (tracker N3). Three classes win.
    rule = css_rule(CSS.read_text(), ".cv-coreui-tree .cv-coreui-tree-row .badge")
    assert "white-space: nowrap" in rule and "flex-shrink: 0" in rule


def test_sidebar_drops_a_nested_group_instead_of_a_dead_link():
    # Only one level of children is rendered; a group inside a group has no URL and must not become href="None".
    html = TestSidebarMenu().render(
        items=[
            NavNode(
                id="g",
                label="Group",
                children=[
                    NavNode(id="a", label="A", url="/a/"),
                    NavNode(id="sub", label="Sub", children=[NavNode(id="deep", label="Deep", url="/deep/")]),
                ],
            )
        ]
    )
    assert 'href="None"' not in html
    assert ">Sub<" not in html and "Sub</a>" not in html
    assert '<a class="nav-link" href="/a/">' in html


def test_sidebar_link_of_the_current_section_tells_screen_readers():
    # As upstream's stock templates: an active entry that is not the page itself carries aria-current="true" and a
    # hidden "Current section" text.
    from types import SimpleNamespace

    from django.template.loader import render_to_string

    hidden = get_button_classes()["context:hidden-label"]
    node = SimpleNamespace(
        url="/customer/", label="Customers", icon="", current_page=False, active=False, active_ancestor=True
    )
    html = render_to_string("crud_views_coreui/navigation/_menu_link.html", {"node": node})
    assert '<a class="nav-link active" href="/customer/" aria-current="true">' in html
    assert f'<span class="{hidden}"> Current section</span>' in html
