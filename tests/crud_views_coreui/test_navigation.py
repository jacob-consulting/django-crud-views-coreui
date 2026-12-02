"""Experimental navigation (django-crud-views' crud_views_experimental app) under the CoreUI theme: class keys, the
tree CSS and the sidebar menu template."""

import pytest
from crud_views.lib.button_classes import get_button_classes
from django.core.management import call_command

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
