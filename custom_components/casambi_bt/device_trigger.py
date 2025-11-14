"""Device triggers for Casambi button switches."""

from __future__ import annotations

from typing import Any
import logging

import voluptuous as vol

from homeassistant.components.device_automation import DEVICE_TRIGGER_BASE_SCHEMA
from homeassistant.components.homeassistant.triggers import event as event_trigger
from homeassistant.const import CONF_DEVICE_ID, CONF_DOMAIN, CONF_PLATFORM, CONF_TYPE
from homeassistant.core import CALLBACK_TYPE, HomeAssistant
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

# Trigger types for button events
TRIGGER_TYPES = ["button_press", "button_release", "button_hold", "button_release_after_hold"]

# Subtype represents which button (1-8)
CONF_SUBTYPE = "subtype"

TRIGGER_SCHEMA = DEVICE_TRIGGER_BASE_SCHEMA.extend(
    {
        vol.Required(CONF_TYPE): vol.In(TRIGGER_TYPES),
        vol.Required(CONF_SUBTYPE): cv.string,
    }
)


async def async_get_triggers(
    hass: HomeAssistant, device_id: str
) -> list[dict[str, Any]]:
    """List device triggers for Casambi button switches."""
    triggers = []
    
    # Support up to 8 buttons per device
    for button in range(1, 9):
        for trigger_type in TRIGGER_TYPES:
            triggers.append({
                CONF_PLATFORM: "device",
                CONF_DOMAIN: DOMAIN,
                CONF_DEVICE_ID: device_id,
                CONF_TYPE: trigger_type,
                CONF_SUBTYPE: f"button_{button}",
            })
    
    return triggers


async def async_attach_trigger(
    hass: HomeAssistant,
    config: ConfigType,
    action: Any,
    trigger_info: dict[str, Any],
) -> CALLBACK_TYPE:
    """Attach a trigger."""
    device_id = config[CONF_DEVICE_ID]
    trigger_type = config[CONF_TYPE]
    subtype = config[CONF_SUBTYPE]
    
    # Extract button number from subtype (e.g., "button_1" -> 1)
    button = int(subtype.split("_")[1])
    
    # Get unit_id from device registry
    device_registry = dr.async_get(hass)
    device = device_registry.async_get(device_id)
    
    if not device:
        _LOGGER.warning("Device %s not found", device_id)
        return lambda: None
    
    # Find the unit_id from device identifiers
    unit_id = None
    for identifier in device.identifiers:
        if identifier[0] == DOMAIN:
            # identifier is like (DOMAIN, unit_id)
            unit_id = identifier[1]
            break
    
    if unit_id is None:
        _LOGGER.warning("Unit ID not found for device %s", device_id)
        return lambda: None
    
    # Listen for the specific event
    event_config = event_trigger.TRIGGER_SCHEMA({
        event_trigger.CONF_PLATFORM: "event",
        event_trigger.CONF_EVENT_TYPE: f"{DOMAIN}_button_event",
        event_trigger.CONF_EVENT_DATA: {
            "unit_id": unit_id,
            "button": button,
            "event_type": trigger_type,
        },
    })
    
    return await event_trigger.async_attach_trigger(
        hass, event_config, action, trigger_info, platform_type="device"
    )


async def async_get_trigger_capabilities(
    hass: HomeAssistant, config: ConfigType
) -> dict[str, vol.Schema]:
    """List trigger capabilities."""
    return {}

