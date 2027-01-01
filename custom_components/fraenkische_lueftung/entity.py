"""Gemeinsame Basis aller Entitäten."""

from homeassistant.helpers.device_registry import (
    CONNECTION_NETWORK_MAC,
    DeviceInfo,
    format_mac,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import LueftungCoordinator


class LueftungEntity(CoordinatorEntity[LueftungCoordinator]):
    """Basis-Entität mit Gerätezuordnung."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: LueftungCoordinator, key: str) -> None:
        """Initialisiert die Entität."""
        super().__init__(coordinator)
        mac = format_mac(coordinator.data.mac)
        self._attr_unique_id = f"{mac}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, mac)},
            connections={(CONNECTION_NETWORK_MAC, mac)},
            name="Fränkische Lüftung",
            manufacturer="Fränkische Rohrwerke",
            configuration_url=f"http://{coordinator.api.host}",
        )
