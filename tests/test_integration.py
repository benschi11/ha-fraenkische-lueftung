from pathlib import Path

import pytest
import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.fraenkische_lueftung.const import DOMAIN

XML = (Path(__file__).parent / "fixtures/status.xml").read_text()
MAC = "aa:bb:cc:dd:ee:ff"
URL = "http://192.0.2.10"


def state_xml(stufe):
    xml = XML
    for i in range(1, 5):
        for old in "01":
            xml = xml.replace(
                f"<stufe{i}>{old}</stufe{i}>", f"<stufe{i}>{int(i == stufe)}</stufe{i}>"
            )
    return xml


async def setup(hass, aioclient_mock, stufe=2):
    """Eintrag wie aus Version 1.0.0, also ohne unique_id."""
    aioclient_mock.get(f"{URL}/status.xml", text=state_xml(stufe))
    entry = MockConfigEntry(domain=DOMAIN, data={"host": "192.0.2.10"})
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_setup_unload(hass, aioclient_mock, caplog):
    entry = await setup(hass, aioclient_mock)
    assert entry.state is ConfigEntryState.LOADED
    assert entry.unique_id == MAC
    p = "sensor.frankische_luftung_"
    assert hass.states.get(p + "aktive_stufe").state == "stufe2"
    for key in ("abl0", "zul0", "aul0", "fol0"):
        state = hass.states.get(p + key)
        assert -40 < float(state.state) < 60
        assert state.attributes["unit_of_measurement"] == "°C"
    assert float(hass.states.get(p + "drehzahl_zuluft").state) > 0
    assert hass.states.get("select.frankische_luftung_stufe").state == "stufe2"
    assert len(hass.states.async_all()) == 11
    assert "ERROR" not in caplog.text
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_switch(hass, aioclient_mock):
    await setup(hass, aioclient_mock)
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{URL}/stufe.cgi?stufe=3", text="")
    aioclient_mock.get(f"{URL}/status.xml", text=state_xml(3))
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": "select.frankische_luftung_stufe", "option": "stufe3"},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert hass.states.get("sensor.frankische_luftung_aktive_stufe").state == "stufe3"
    await hass.services.async_call(DOMAIN, "set_stufe", {"stufe": 3}, blocking=True)
    assert sum("stufe.cgi" in str(c[1]) for c in aioclient_mock.mock_calls) == 2
    with pytest.raises(vol.Invalid):
        await hass.services.async_call(DOMAIN, "set_stufe", {"stufe": 5}, blocking=True)
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{URL}/stufe.cgi?stufe=3", exc=TimeoutError)
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "set_stufe", {"stufe": 3}, blocking=True)


async def test_offline(hass, aioclient_mock):
    entry = await setup(hass, aioclient_mock)
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{URL}/status.xml", exc=TimeoutError)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get("sensor.frankische_luftung_abl0").state == "unavailable"


async def test_config_flow(hass, aioclient_mock):
    async def start():
        return await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "user"}
        )

    async def submit(flow, host):
        return await hass.config_entries.flow.async_configure(
            flow["flow_id"], {"host": host}
        )

    aioclient_mock.get("http://192.0.2.1/status.xml", exc=TimeoutError)
    aioclient_mock.get("http://192.0.2.2/status.xml", text="<html></html>")
    aioclient_mock.get(f"{URL}/status.xml", text=XML)
    flow = await start()
    assert (await submit(flow, "192.0.2.1"))["errors"] == {"base": "cannot_connect"}
    assert (await submit(flow, "192.0.2.2"))["errors"] == {"base": "invalid_response"}
    result = await submit(flow, "192.0.2.10")
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    assert (await submit(await start(), "192.0.2.10"))["reason"] == "already_configured"


async def test_reconfigure(hass, aioclient_mock):
    entry = await setup(hass, aioclient_mock)
    aioclient_mock.get("http://192.0.2.20/status.xml", text=XML)
    flow = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"host": "192.0.2.20"}
    )
    await hass.async_block_till_done()
    assert result["reason"] == "reconfigure_successful"
    assert entry.data["host"] == "192.0.2.20"
    assert entry.state is ConfigEntryState.LOADED
