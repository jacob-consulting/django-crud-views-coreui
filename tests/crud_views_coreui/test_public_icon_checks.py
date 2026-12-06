"""Theme diagnostics follow core's public icon parsing and renderer lookup."""

import pytest
from django.test import override_settings

from crud_views_coreui.checks import check_coreui_icons


@pytest.mark.parametrize(
    ("value", "warns"),
    [
        (None, False),
        ("", False),
        ("   ", False),
        (5, False),
        ("raw-icon-class", False),
        ("far:eye", False),
        ("unknown:missing", False),
        ("coreui:cil-user", False),
        (" coreui:cil-user ", False),
        ("coreui:cil-does-not-exist", True),
        (" coreui:cil-does-not-exist ", True),
        ("coreui:", True),
        ("coreui:missing:part", True),
    ],
)
def test_icon_value_diagnostics(value, warns):
    with override_settings(CRUD_VIEWS_ICONS={"probe": value}):
        messages = check_coreui_icons()
    assert len(messages) == int(warns)
    if warns:
        assert messages[0].id == "crud_views_coreui.W001"
        assert f"Icon 'probe' = {value!r}:" in messages[0].msg


def test_semantic_alias_warns_only_where_it_renders():
    # resolve_icon() does one lookup step, as {% cv_icon %} does: "probe" renders the raw class "target", not the
    # CoreUI icon, so only "target" warns. Upstream's W357 reports the alias chain itself.
    with override_settings(CRUD_VIEWS_ICONS={"probe": "target", "target": "coreui:cil-does-not-exist"}):
        messages = check_coreui_icons()
    assert len(messages) == 1
    assert "Icon 'target' = 'coreui:cil-does-not-exist':" in messages[0].msg
