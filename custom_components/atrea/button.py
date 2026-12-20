"""Button platform for Atrea HRU units (filter change confirm, alert reset)."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.const import CONF_IP_ADDRESS, CONF_NAME, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from pyatrea.registers import by_role

from . import AtreaConfigEntry
from .coordinator import AtreaDataUpdateCoordinator
from .entity import AtreaEntity

PARALLEL_UPDATES = 1

# Coil the unit's web UI writes when the user confirms a filter change
# (captured 2026-12-20: config/xml.cgi?...&C1000700001). It resets the unit's
# filter interval counter and clears the "filter replace interval" warning.
FILTER_CONFIRM_COIL = "C10007"
# Global alarm reset the web UI sends for active alerts (ported from upstream
# JurajNyiri/HomeAssistant-Atrea, which uses the same native command).
ALERT_RESET_COIL = "C10005"
_ALERT_IDS = by_role("alert")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AtreaConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the Atrea button platform from a config entry."""
    coordinator: AtreaDataUpdateCoordinator = entry.runtime_data.coordinator

    opts = {**entry.data, **entry.options}
    name = opts.get(CONF_NAME) or "atrea"
    ip = str(opts[CONF_IP_ADDRESS])

    async_add_entities(
        [
            AtreaFilterChangeConfirm(coordinator, entry.entry_id, name, ip),
            AtreaAlertReset(coordinator, entry.entry_id, name, ip),
        ]
    )


class AtreaFilterChangeConfirm(AtreaEntity, ButtonEntity):
    """Confirm a filter change, as the unit's web UI does."""

    _attr_translation_key = "filter_change_confirm"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        coordinator: AtreaDataUpdateCoordinator,
        entry_id: str,
        name: str,
        ip: str,
    ) -> None:
        super().__init__(coordinator, entry_id, name, ip)
        self._attr_unique_id = f"{self._device_slug}_filter_change_confirm"

    async def async_press(self) -> None:
        b = self._builder()
        b.commands[FILTER_CONFIRM_COIL] = f"{1:05}"
        await self._commit(b)


class AtreaAlertReset(AtreaEntity, ButtonEntity):
    """Reset all active alerts, as the unit's web UI does.

    Only available while at least one alert flag is active.
    """

    _attr_translation_key = "alert_reset"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        coordinator: AtreaDataUpdateCoordinator,
        entry_id: str,
        name: str,
        ip: str,
    ) -> None:
        super().__init__(coordinator, entry_id, name, ip)
        self._attr_unique_id = f"{self._device_slug}_alert_reset"

    @property
    def available(self) -> bool:
        data = self.coordinator.data
        if not super().available or data is None or data.status is None:
            return False
        return any(data.status.registers.get(r) == "1" for r in _ALERT_IDS)

    async def async_press(self) -> None:
        b = self._builder()
        b.commands[ALERT_RESET_COIL] = f"{1:05}"
        await self._commit(b)
