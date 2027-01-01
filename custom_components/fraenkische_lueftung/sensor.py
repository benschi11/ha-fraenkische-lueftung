import aiohttp
import xml.etree.ElementTree as ET
from homeassistant.helpers.entity import Entity
from .const import DOMAIN

class FrankeLueftungAPI:
    def __init__(self, host):
        self.host = host
        self.session = aiohttp.ClientSession()

    async def async_get_data(self):
        try:
            async with self.session.get(f"http://{self.host}/status.xml") as response:
                xml_data = await response.text()
                return self.parse_xml(xml_data)

        except Exception as e:
            self.logger.error("Fehler beim Abrufen der Daten: %s", e)
            return None

    def parse_xml(self, xml_data):
        root = ET.fromstring(xml_data)
        stufen = {
            "stufe1": root.find("stufe1").text,
            "stufe2": root.find("stufe2").text,
            "stufe3": root.find("stufe3").text,
            "stufe4": root.find("stufe4").text,
        }
        aktive_stufe = next((key for key, value in stufen.items() if value == "1"), "stufe1")

        # Zusätzliche Werte extrahieren
        abl0 = root.find("abl0").text.strip()
        zul0 = root.find("zul0").text.strip()
        aul0 = root.find("aul0").text.strip()
        fol0 = root.find("fol0").text.strip()

        return {
            "aktive_stufe": aktive_stufe,
            "stufen": stufen,
            "abl0": float(abl0),
            "zul0": float(zul0),
            "aul0": float(aul0),
            "fol0": float(fol0),
        }

    async def set_stufe(self, stufe):
        async with self.session.get(f"http://{self.host}/stufe.cgi?stufe={stufe}") as response:
            return await response.text()

class FrankeLueftungSensor(Entity):
    def __init__(self, coordinator, sensor_type):
        self.coordinator = coordinator
        self.sensor_type = sensor_type

    @property
    def name(self):
        return f"Fränkische Lüftung {self.sensor_type.upper()}"

    @property
    def state(self):
        return self.coordinator.data.get(self.sensor_type)

    @property
    def unit_of_measurement(self):
        # Nur für Temperatursensoren die Einheit °C anzeigen
        if self.sensor_type in ["abl0", "zul0", "aul0", "fol0"]:
            return "°C"
        return None  # Keine Einheit für die Lüfterstufe

    async def async_update(self):
        await self.coordinator.async_request_refresh()

    async def async_set_stufe(self, stufe):
        await self.coordinator.api.set_stufe(stufe)

async def async_setup_entry(hass, entry, async_add_entities):
    """Set up the Fränkische Lüftung sensors from a config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]

    # Sensoren erstellen
    sensors = [
        FrankeLueftungSensor(coordinator, "aktive_stufe"),
        FrankeLueftungSensor(coordinator, "abl0"),
        FrankeLueftungSensor(coordinator, "zul0"),
        FrankeLueftungSensor(coordinator, "aul0"),
        FrankeLueftungSensor(coordinator, "fol0"),
    ]

    async_add_entities(sensors)

    # Service registrieren
    async def handle_set_stufe(call):
        stufe = call.data.get("stufe")
        await coordinator.api.set_stufe(stufe)

    hass.services.async_register(DOMAIN, "set_stufe", handle_set_stufe)
