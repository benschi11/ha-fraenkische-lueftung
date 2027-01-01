"""Auswahl der Lüftungsstufe."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import STUFEN
from .coordinator import LueftungConfigEntry, LueftungCoordinator
from .entity import LueftungEntity

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LueftungConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Stufenauswahl an."""
    async_add_entities([LueftungStufeSelect(entry.runtime_data)])


class LueftungStufeSelect(LueftungEntity, SelectEntity):
    """Schaltet die Lüftungsstufe."""

    _attr_options = STUFEN

    def __init__(self, coordinator: LueftungCoordinator) -> None:
        """Initialisiert die Auswahl."""
        super().__init__(coordinator, "stufe")
        self.entity_id = "select.frankische_luftung_stufe"

    @property
    def current_option(self) -> str | None:
        """Aktive Stufe."""
        return self.coordinator.data.aktive_stufe

    async def async_select_option(self, option: str) -> None:
        """Schaltet auf die gewählte Stufe."""
        await self.coordinator.async_set_stufe(STUFEN.index(option) + 1)
