"""Support for getting the Balaton water level and temperature."""
from __future__ import annotations

import logging
import re
from datetime import timedelta
from typing import Final

import aiohttp
import voluptuous as vol

import homeassistant.helpers.config_validation as cv
from homeassistant.components.sensor import (
    PLATFORM_SCHEMA as BASE_PLATFORM_SCHEMA,
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import CONF_NAME, UnitOfTemperature, UnitOfLength
from homeassistant.util import Throttle

_LOGGER = logging.getLogger(__name__)

DOMAIN = "balaton_water"

URL_VIZUGY = "https://www.vizugy.hu/?mapModule=OpGrafikon&AllomasVOA=164961D7-97AB-11D4-BB62-00508BA24287&mapData=Idosor"
URL_IDOKEP = "https://www.idokep.hu/terkep/hu/vizho.js"
REFERER_IDOKEP = "https://www.idokep.hu/hoterkep/balaton"

DEFAULT_NAME = "Balaton"

PLATFORM_SCHEMA: Final = BASE_PLATFORM_SCHEMA.extend(
    {
        vol.Optional(CONF_NAME, default=DEFAULT_NAME): cv.string,
    }
)

async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    """Set up the sensor platform."""
    name = config[CONF_NAME]
    async_add_entities([
        BalatonWaterLevelSensor(name),
        BalatonWaterTemperatureSensor(name)
    ], True)


class BalatonWaterLevelSensor(SensorEntity):
    """Representation of the Balaton water level sensor."""

    def __init__(self, name) -> None:
        """Initialize."""
        self._name = name
        self._attr_native_value = None

    @property
    def unique_id(self) -> str:
        return f"{self._name.lower().replace(' ', '_')}_water_level"

    @property
    def name(self) -> str:
        return f"{self._name} Water Level"

    @property
    def device_class(self) -> SensorDeviceClass | None:
        return SensorDeviceClass.DISTANCE

    @property
    def native_unit_of_measurement(self) -> str | None:
        return UnitOfLength.CENTIMETERS

    @property
    def state_class(self) -> SensorStateClass | str | None:
        return SensorStateClass.MEASUREMENT

    @property
    def icon(self):
        """Return the icon."""
        return "mdi:waves"

    @property
    def extra_state_attributes(self):
        """Return entity specific state attributes."""
        return {
            "attribution": "Data provided by vizugy.hu"
        }

    @Throttle(timedelta(minutes=30))
    async def async_update(self):
        """Fetch new state data for the sensor."""
        headers = {"User-Agent": "Mozilla/5.0"}
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(URL_VIZUGY, headers=headers) as response:
                    if not response.ok:
                        _LOGGER.error("Failed to fetch vizugy data: %s", response.status)
                        return
                    html = await response.text()
                    
                    pattern = r'<td[^>]*>\s*<strong>(\d{4}\.\d{2}\.\d{2}\.\s+\d{2}:\d{2})</strong>\s*</td>\s*<td[^>]*>\s*<strong>(-?\d+)</strong>\s*</td>'
                    matches = re.findall(pattern, html)
                    if matches:
                        # matches[0] is the most recent (date, level) tuple
                        self._attr_native_value = int(matches[0][1])
                        _LOGGER.debug("Balaton water level updated: %s cm", self._attr_native_value)
                    else:
                        _LOGGER.warning("Could not parse vizugy data.")
        except Exception as err:
            _LOGGER.error("Error updating water level: %s", err)


class BalatonWaterTemperatureSensor(SensorEntity):
    """Representation of the Balaton water temperature sensor."""

    def __init__(self, name) -> None:
        """Initialize."""
        self._name = name
        self._attr_native_value = None

    @property
    def unique_id(self) -> str:
        return f"{self._name.lower().replace(' ', '_')}_water_temperature"

    @property
    def name(self) -> str:
        return f"{self._name} Water Temperature"

    @property
    def device_class(self) -> SensorDeviceClass | None:
        return SensorDeviceClass.TEMPERATURE

    @property
    def native_unit_of_measurement(self) -> str | None:
        return UnitOfTemperature.CELSIUS

    @property
    def state_class(self) -> SensorStateClass | str | None:
        return SensorStateClass.MEASUREMENT

    @property
    def icon(self):
        """Return the icon."""
        return "mdi:thermometer-water"

    @property
    def extra_state_attributes(self):
        """Return entity specific state attributes."""
        return {
            "attribution": "Data provided by idokep.hu"
        }

    @Throttle(timedelta(minutes=30))
    async def async_update(self):
        """Fetch new state data for the sensor."""
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Referer": REFERER_IDOKEP
        }
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(URL_IDOKEP, headers=headers) as response:
                    if not response.ok:
                        _LOGGER.error("Failed to fetch idokep data: %s", response.status)
                        return
                    js_data = await response.text()
                    
                    # Idokep array format inside the JS file
                    p = re.compile(r"\[([^\[\]]+)\]")
                    content_list = p.findall(js_data)
                    
                    temps = []
                    for content in content_list:
                        if 'Balaton' in content or 'balaton' in content.lower():
                            parts = content.split(',')
                            if len(parts) >= 3:
                                try:
                                    temp = float(parts[2])
                                    temps.append(temp)
                                except ValueError:
                                    pass
                    
                    if temps:
                        # Átlaghőmérséklet a Balaton mérőállomásairól
                        avg_temp = sum(temps) / len(temps)
                        self._attr_native_value = round(avg_temp, 1)
                        _LOGGER.debug("Balaton water temperature updated: %s °C", self._attr_native_value)
                    else:
                        _LOGGER.warning("Could not parse idokep data.")
        except Exception as err:
            _LOGGER.error("Error updating water temperature: %s", err)
