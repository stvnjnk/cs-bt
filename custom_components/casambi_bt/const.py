"""Constants for the Casambi Bluetooth integration."""

from typing import Final

from homeassistant.const import Platform

DOMAIN: Final = "casambi_bt"

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.LIGHT,
    Platform.SCENE,
    Platform.NUMBER,
    Platform.EVENT,
    Platform.SWITCH,
]

CONF_IMPORT_GROUPS: Final = "import_groups"

# Event types for button switches
EVENT_BUTTON_PRESS: Final = "button_press"
EVENT_BUTTON_RELEASE: Final = "button_release"
EVENT_BUTTON_HOLD: Final = "button_hold"
EVENT_BUTTON_RELEASE_AFTER_HOLD: Final = "button_release_after_hold"
