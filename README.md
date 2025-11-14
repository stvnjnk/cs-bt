# Home Assistant integration for Casambi using Bluetooth

[![Discord](https://img.shields.io/discord/1186445089317326888)](https://discord.gg/jgZVugfx)

This is a Home Assistant integration for Casambi networks using Bluetooth. Since this is an unofficial implementation of the rather complex undocumented protocol used by the Casambi app there may be issues in networks configured differently to the one used to test this integration.
Please see the information below on how to report such issues.

A more mature HA integration for Casambi networks can be found under [https://github.com/hellqvio86/home_assistant_casambi](https://github.com/hellqvio86/home_assistant_casambi). This integration requires a network gateway to always connect the network to the Casambi cloud.

## Network configuration

See [https://github.com/lkempf/casambi-bt#casambi-network-setup](https://github.com/lkempf/casambi-bt#casambi-network-setup) for the proper network configuration. If you get "Unexcpected error" or "Failed to connect" different network configurations are the most common cause. Due to the high complexity of the protocol I won't be able to support all configurations allthough I might try if the suggested config doesn't work and the fix isn't to complex.

## Installation

### Manual

Place the `casambi_bt` folder in the `custom_components` folder.

### HACS

Add this repository as custom repository in the HACS store (HACS -> integrations -> custom repositories):

1. Setup HACS https://hacs.xyz/
2. Select HACS from the left sidebar
3. Search for `Casambi **Bluetooth**` in the searchbar at the top and select it. If you can't find it you might have to add this repository as a custom repository.
4. Click the Download button at the bottom right
5. Restart Home Assistant

## Features

### ⚡ Version 0.3.0 - Enhanced Functionality

This version includes major upgrades powered by `casambi-bt-revamped`:

#### Platforms & Entities
- **Lights** - Full dimming, RGB, RGBW (fixed detection), color temperature, and XY color support
- **Light Groups** - Control multiple lights as one entity
- **Scenes** - Activate Casambi scenes
- **Switches** - Dedicated on/off relay devices (non-dimmable)
- **Events** - Button press/release/hold events for switch devices
- **Binary Sensors** - Connection status
- **Numbers** - Adjust scene/fixture parameters

#### Button Switch Support
Button switches (like SIQITECH SI-D1CB103 6-button switches) are now properly detected and exposed as **Event entities** rather than lights:
- Each button creates its own event entity
- Events: `press`, `release`, `hold`, `release_after_hold`
- Visible in the UI and usable in automations
- Device triggers available in automation editor

#### RGBW Fixture Detection
PWM controllers with RGBW capabilities are now correctly identified:
- Checks fixture mode/profile for "RGB/White" patterns
- Detects known RGBW models (e.g., CBU-PWM4)
- No more RGB-only misidentification

### Supported Control Types
- Dimmer
- White
- RGB
- RGBW *(enhanced detection)*
- OnOff
- Temperature (only for units)
- Vertical
- ColorSource
- XY

### Not Supported Yet
- Sensors
- Networks with classic firmware

### Migration from 0.2.x

**Automatic Migration**: If you're upgrading from version 0.2.x:
1. Button switches previously shown as lights will now appear as event entities
2. RGBW fixtures will show correct color mode (may require reconfiguration in automations)
3. On/off relay devices will become switch entities instead of lights
4. Existing light, scene, and group entities will continue to work normally

**What to Check After Upgrade**:
- Review automations using button switches (now event entities)
- Check RGBW light controls show the white channel
- Verify relay switches appear in the switch domain

## Usage Examples

### Button Switch Events in Automations

#### Using Device Triggers (Recommended)
The easiest way to use button switches in automations is through device triggers:

```yaml
automation:
  - alias: "Kitchen Switch Button 1 Press"
    trigger:
      - platform: device
        domain: casambi_bt
        device_id: YOUR_DEVICE_ID
        type: button_press
        subtype: button_1
    action:
      - service: light.toggle
        target:
          entity_id: light.kitchen_ceiling
```

#### Using Event Entities
You can also use the event entities directly:

```yaml
automation:
  - alias: "Kitchen Switch Button 2 Hold"
    trigger:
      - platform: state
        entity_id: event.kitchen_switch_button_2
        to: hold
    action:
      - service: light.turn_on
        target:
          entity_id: light.kitchen_ceiling
        data:
          brightness: 255
```

#### Using HA Events
For advanced use cases, listen to raw Home Assistant events:

```yaml
automation:
  - alias: "Any Button Press"
    trigger:
      - platform: event
        event_type: casambi_bt_button_event
    condition:
      - condition: template
        value_template: "{{ trigger.event.data.event_type == 'button_press' }}"
    action:
      - service: notify.mobile_app
        data:
          message: "Button {{ trigger.event.data.button }} pressed on unit {{ trigger.event.data.unit_id }}"
```

### Relay Switch Control

Relay switches appear as standard Home Assistant switch entities:

```yaml
automation:
  - alias: "Turn on relay at sunrise"
    trigger:
      - platform: sun
        event: sunrise
    action:
      - service: switch.turn_on
        target:
          entity_id: switch.outdoor_relay
```

## Reporting issues

Before reporting issues make sure that you have the debug log enabled for all relevant components. This can be done by placing the following in `configuration.yaml` of your HA installation:

```yaml
logger:
  default: info
  logs:
    CasambiBt: debug
    custom_components.casambi_bt: debug
```

The log might contain sensitive information about the network (including your network password and the email address used for the network) so sanitize it first or mail it to the address on my github profile referencing your issue.

## Development

When developing you might also want to change [https://github.com/lkempf/casambi-bt](casambi-bt). To make this more convenient run
```
pip install -e PATH_TO_CASAMBI_BT_REPO
```
in the homeassistant venv and then start HA with
```
hass -c config --skip-pip-packages casambi-bt
```

If you are unsure what these terms mean you might want to have a look at [https://developers.home-assistant.io/docs/development_environment](https://developers.home-assistant.io/docs/development_environment) first.
