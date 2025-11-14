"""Support for Casambi button events."""

from __future__ import annotations

from typing import Any, cast
import logging

from CasambiBt import Unit

from homeassistant.components.event import EventEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import CasambiApi, is_button_switch_device
from .const import DOMAIN
from .entities import CasambiUnitEntity, TypedEntityDescription

_LOGGER = logging.getLogger(__name__)

# Event types supported by casambi-bt-revamped
EVENT_TYPES = ["press", "release", "hold", "release_after_hold"]


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Casambi button event entities."""
    casa_api: CasambiApi = hass.data[DOMAIN][config_entry.entry_id]
    
    # Find button switch units (PWM/Elements, SIQITECH, etc.)
    button_units = [
        u for u in casa_api.casa.units
        if is_button_switch_device(u)
    ]
    
    _LOGGER.debug("Found %d button switch units", len(button_units))
    
    # Create event entities - detect button count from rawNetworkData
    entities = []
    for unit in button_units:
        button_count = get_button_count(unit, casa_api.casa.rawNetworkData)
        _LOGGER.debug(
            "Creating %d button entities for unit %s (%s)",
            button_count, unit.name, unit.unitType.model
        )
        for button_num in range(1, button_count + 1):
            entities.append(CasambiButtonEvent(casa_api, unit, button_num))
    
    async_add_entities(entities)


def get_button_count(unit: Unit, raw_data: dict | None) -> int:
    """Determine number of buttons from switchConfig or model defaults."""
    
    # First priority: Model-specific defaults (most reliable)
    model_upper = (unit.unitType.model or "").upper()
    _LOGGER.debug("Checking button count for model: %s", model_upper)
    
    if "SI-D1CB103" in model_upper or "SI-D1CB-103" in model_upper:
        _LOGGER.info("Detected SIQITECH 6-button switch (SI-D1CB103)")
        return 6
    if "SI-D1CB" in model_upper:
        _LOGGER.info("Detected SIQITECH 4-button switch")
        return 4
    
    # Second priority: switchConfig from raw network data
    if raw_data:
        try:
            units = raw_data.get("network", {}).get("units", [])
            unit_data = next((u for u in units if u.get("deviceID") == unit.deviceId), None)
            if unit_data and "switchConfig" in unit_data:
                switch_config = unit_data["switchConfig"]
                
                # Try to get button count from buttons array
                if "buttons" in switch_config:
                    buttons = switch_config["buttons"]
                    if buttons and isinstance(buttons, list):
                        # Count unique button indices
                        button_count = len(buttons)
                        _LOGGER.debug("Found %d buttons in switchConfig", button_count)
                        if button_count > 0:
                            return button_count
                
                # Try to get from numberOfButtons field
                if "numberOfButtons" in switch_config:
                    return switch_config["numberOfButtons"]
        except Exception as e:
            _LOGGER.warning("Error parsing switchConfig: %s", e)
    
    # Default fallback
    _LOGGER.info("Using default button count of 4 for model: %s", model_upper)
    return 4


class CasambiButtonEvent(EventEntity, CasambiUnitEntity):
    """Event entity for Casambi button switches.
    
    Compatible with Home Assistant 2025.11 EventEntity API.
    """
    
    # Define supported event types
    _attr_event_types = EVENT_TYPES
    
    def __init__(self, api: CasambiApi, unit: Unit, button: int):
        """Initialize button event entity."""
        desc = TypedEntityDescription(
            key=f"{unit.uuid}_button_{button}",
            name=f"Button {button}",
            entity_type="event"
        )
        super().__init__(api, desc, unit)
        self._button = button
        self._attr_has_entity_name = True
    
    async def async_added_to_hass(self) -> None:
        """Register for switch event updates when added to hass."""
        await super().async_added_to_hass()
        self._api.register_switch_event_updates(
            cast(Unit, self._obj).deviceId,
            self._handle_event
        )
    
    async def async_will_remove_from_hass(self) -> None:
        """Unregister when removed from hass."""
        self._api.unregister_switch_event_updates(
            cast(Unit, self._obj).deviceId,
            self._handle_event
        )
        await super().async_will_remove_from_hass()
    
    @callback
    def _handle_event(self, event_data: dict[str, Any]) -> None:
        """Handle switch event from casambi-bt-revamped."""
        # Filter events for this specific button
        if event_data.get("button") != self._button:
            return
        
        # Map casambi event names to HA event types
        event_type = event_data.get("event", "").replace("button_", "")
        
        if event_type not in self._attr_event_types:
            _LOGGER.warning(
                "Received unknown event type %s for button %d", 
                event_type, self._button
            )
            return
        
        # Trigger the event (HA 2025.11 EventEntity API)
        self._trigger_event(event_type, {
            "button": self._button,
            "unit_id": event_data.get("unit_id"),
            "message_type": event_data.get("message_type"),
        })
        
        # Update state in Home Assistant
        self.async_write_ha_state()

