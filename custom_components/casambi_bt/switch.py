"""Support for Casambi relay switches."""

from __future__ import annotations

from typing import Any, cast
import logging

from CasambiBt import Unit, UnitControlType

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import CasambiApi, is_button_switch_device
from .const import DOMAIN
from .entities import CasambiUnitEntity, TypedEntityDescription

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Casambi relay switch entities."""
    casa_api: CasambiApi = hass.data[DOMAIN][config_entry.entry_id]
    
    # Find relay units: ONOFF without DIMMER, exclude button switches
    relay_units = [
        u for u in casa_api.casa.units
        if u.unitType.get_control(UnitControlType.ONOFF) is not None
        and u.unitType.get_control(UnitControlType.DIMMER) is None
        and not is_button_switch_device(u)
    ]
    
    _LOGGER.debug("Found %d relay switch units", len(relay_units))
    
    entities = [CasambiSwitchUnit(casa_api, u) for u in relay_units]
    async_add_entities(entities)


class CasambiSwitchUnit(SwitchEntity, CasambiUnitEntity):
    """Representation of a Casambi relay switch."""
    
    def __init__(self, api: CasambiApi, unit: Unit):
        """Initialize a Casambi switch."""
        desc = TypedEntityDescription(
            key=unit.uuid,
            name=None,
            entity_type="switch"
        )
        super().__init__(api, desc, unit)
        self._attr_has_entity_name = True
    
    @property
    def is_on(self) -> bool:
        """Return True if the switch is on."""
        return cast(Unit, self._obj).is_on
    
    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        await self._api.casa.turnOn(cast(Unit, self._obj))
    
    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        await self._api.casa.setLevel(cast(Unit, self._obj), 0)

