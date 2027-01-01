"""HTTP-Zugriff auf die Lüftungssteuerung."""

from __future__ import annotations

from dataclasses import dataclass
import xml.etree.ElementTree as ET

import aiohttp

from .const import STUFEN

TIMEOUT = aiohttp.ClientTimeout(total=10)


class LueftungError(Exception):
    """Basisfehler der API."""


class LueftungConnectionError(LueftungError):
    """Das Gerät ist nicht erreichbar."""


class LueftungResponseError(LueftungError):
    """Die Antwort stammt nicht von einer passenden Lüftungssteuerung."""


@dataclass(frozen=True, kw_only=True)
class LueftungData:
    """Ausgewerteter Inhalt der status.xml."""

    mac: str
    aktive_stufe: str | None
    abluft: float | None
    zuluft: float | None
    aussenluft: float | None
    fortluft: float | None
    drehzahl_zuluft: float | None
    drehzahl_abluft: float | None
    bypass: str | None
    steuerung: str | None
    ereignisse: str | None


def parse_status(xml_data: str) -> LueftungData:
    """Wertet die status.xml aus."""
    try:
        root = ET.fromstring(xml_data)
    except ET.ParseError as err:
        raise LueftungResponseError(f"Ungültiges XML: {err}") from err

    def text(tag: str) -> str | None:
        return (root.findtext(tag) or "").strip() or None

    def number(tag: str) -> float | None:
        try:
            return float(text(tag) or "")
        except ValueError:
            return None

    mac = text("config_mac")
    if mac is None or root.find("stufe1") is None:
        raise LueftungResponseError("Keine Fränkische Lüftungssteuerung")

    return LueftungData(
        mac=mac,
        aktive_stufe=next((s for s in STUFEN if text(s) == "1"), None),
        abluft=number("abl0"),
        zuluft=number("zul0"),
        aussenluft=number("aul0"),
        fortluft=number("fol0"),
        drehzahl_zuluft=number("MoStZlUm"),
        drehzahl_abluft=number("MoStAlUm"),
        bypass=text("bypass"),
        steuerung=text("control0"),
        ereignisse=text("events"),
    )


class LueftungApi:
    """Client für die Lüftungssteuerung."""

    def __init__(self, session: aiohttp.ClientSession, host: str) -> None:
        """Initialisiert den Client."""
        self.host = host
        self._session = session

    async def _get(self, path: str, params: dict[str, str] | None = None) -> str:
        try:
            async with self._session.get(
                f"http://{self.host}/{path}", params=params, timeout=TIMEOUT
            ) as response:
                response.raise_for_status()
                return (await response.read()).decode("utf-8", errors="replace")
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise LueftungConnectionError(
                f"{self.host} nicht erreichbar: {err or type(err).__name__}"
            ) from err

    async def async_get_data(self) -> LueftungData:
        """Liest den aktuellen Status."""
        return parse_status(await self._get("status.xml"))

    async def async_set_stufe(self, stufe: int) -> None:
        """Schaltet die Lüftungsstufe (1 bis 4)."""
        if not 1 <= stufe <= len(STUFEN):
            raise ValueError(f"Ungültige Stufe: {stufe}")
        await self._get("stufe.cgi", {"stufe": str(stufe)})
