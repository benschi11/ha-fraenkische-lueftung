"""Sensoren der Lüftungsanlage."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    REVOLUTIONS_PER_MINUTE,
    EntityCategory,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import LueftungData
from .const import STUFEN
from .coordinator import LueftungConfigEntry, LueftungCoordinator
from .entity import LueftungEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class LueftungSensorDescription(SensorEntityDescription):
    """Beschreibt einen Sensor und woher sein Wert kommt."""

    value_fn: Callable[[LueftungData], str | float | None]


def _temperatur(
    key: str, value_fn: Callable[[LueftungData], float | None]
) -> LueftungSensorDescription:
    return LueftungSensorDescription(
        key=key,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value_fn=value_fn,
    )


def _drehzahl(
    key: str, value_fn: Callable[[LueftungData], float | None]
) -> LueftungSensorDescription:
    return LueftungSensorDescription(
        key=key,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=REVOLUTIONS_PER_MINUTE,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=value_fn,
    )


# Die Keys der ersten fünf Sensoren ergeben die Entity-IDs aus Version 1.0.0
SENSORS = (
    LueftungSensorDescription(
        key="aktive_stufe",
        device_class=SensorDeviceClass.ENUM,
        options=STUFEN,
        value_fn=lambda data: data.aktive_stufe,
    ),
    _temperatur("abl0", lambda data: data.abluft),
    _temperatur("zul0", lambda data: data.zuluft),
    _temperatur("aul0", lambda data: data.aussenluft),
    _temperatur("fol0", lambda data: data.fortluft),
    _drehzahl("drehzahl_zuluft", lambda data: data.drehzahl_zuluft),
    _drehzahl("drehzahl_abluft", lambda data: data.drehzahl_abluft),
    LueftungSensorDescription(key="bypass", value_fn=lambda data: data.bypass),
    LueftungSensorDescription(key="steuerung", value_fn=lambda data: data.steuerung),
    LueftungSensorDescription(
        key="ereignisse",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.ereignisse,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LueftungConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Sensoren an."""
    async_add_entities(
        LueftungSensor(entry.runtime_data, description) for description in SENSORS
    )


class LueftungSensor(LueftungEntity, SensorEntity):
    """Ein Messwert der Lüftungsanlage."""

    entity_description: LueftungSensorDescription

    def __init__(
        self, coordinator: LueftungCoordinator, description: LueftungSensorDescription
    ) -> None:
        """Initialisiert den Sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description
        self.entity_id = f"sensor.frankische_luftung_{description.key}"

    @property
    def native_value(self) -> str | float | None:
        """Aktueller Wert."""
        return self.entity_description.value_fn(self.coordinator.data)
