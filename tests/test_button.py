from unittest.mock import AsyncMock, MagicMock

from homeassistant.const import EntityCategory
from pyatrea import AtreaStatus, CommandBuilder

from custom_components.atrea.button import AtreaFilterChangeConfirm
from custom_components.atrea.models import AtreaData


def coord(regs):
    c = MagicMock()
    c.data = AtreaData(status=AtreaStatus(registers=regs), supported_modes={}, ids_to_modes={},
                       modes_to_ids={}, forced_modes={}, user_labels={},
                       translations={"params": {}, "words": {}}, model=None, version=None,
                       latest_version="0.0", unit_id=None)
    c.client.command_builder.return_value = CommandBuilder()
    c.client.commit = AsyncMock()
    c.async_request_refresh = AsyncMock()
    c.last_update_success = True
    return c


async def test_press_writes_filter_confirm_coil():
    co = coord({})
    e = AtreaFilterChangeConfirm(co, "e", "A", "1.2.3.4")
    await e.async_press()
    # Captured from the unit's web UI: config/xml.cgi?...&C1000700001
    assert co.client.command_builder.return_value.commands == {"C10007": "00001"}
    co.client.commit.assert_awaited_once()
    co.async_request_refresh.assert_awaited_once()


def test_button_identity():
    e = AtreaFilterChangeConfirm(coord({}), "e", "A", "1.2.3.4")
    assert e.unique_id.endswith("_filter_change_confirm")
    assert e.translation_key == "filter_change_confirm"
    assert e.entity_category == EntityCategory.CONFIG


async def test_alert_reset_writes_global_reset_coil():
    from custom_components.atrea.button import AtreaAlertReset

    co = coord({"D11100": "1"})
    e = AtreaAlertReset(co, "e", "A", "1.2.3.4")
    assert e.available is True
    await e.async_press()
    assert co.client.command_builder.return_value.commands == {"C10005": "00001"}
    co.client.commit.assert_awaited_once()


def test_alert_reset_unavailable_without_alerts():
    from custom_components.atrea.button import AtreaAlertReset

    assert AtreaAlertReset(coord({"D11100": "0"}), "e", "A", "1.2.3.4").available is False
