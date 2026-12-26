# Connect to the faceplate
<!-- agent-hint
covers: how the commands of the library reach the Mark 1, and what each path needs
source: ovos_mark1/__init__.py, ovos_mark1/faceplate/__init__.py, ovos_mark1/eyes/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: faceplate.md, sysfs-backend.md
-->

This page tells you how a command gets from your script to the face. Read it before your first run on a device.

## The messagebus path

`Eyes`, the grids, the icons and the animations take a `bus` argument. The library sends a message on that bus. A service that listens drives the hardware. On a Mark 1 that service is [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1).

```mermaid
flowchart LR
    S[Your script] --> B[OVOS messagebus] --> P[ovos-PHAL-plugin-mk1] --> F[Faceplate]
```

When you pass no bus, the class calls `get_mycroft_bus()` from `ovos-bus-client`. That function reads the `websocket` section of `mycroft.conf`. The default port is 8181 and the default route is `/core`. To reach the bus of another machine, pass its address: `get_mycroft_bus("192.168.1.10")`.

## What the plugin must support

| You use | What you need |
| :--- | :--- |
| Any command, with `ovos-utils` 0.8.5 or later | Plugin 0.1.6a1 or later. These versions are prereleases. The stable release 0.1.3 does not load, because it imports a module that these versions of `ovos-utils` do not have. |
| `Eyes`, or `get_eyes_color()` | Plugin 0.1.7a1 or later. These versions are prereleases. |
| `display()` of a grid or an icon | Pass `clear="True"` ([plugin issue 70](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1/issues/70)). |
| A full-width image on the serial port | The command can overflow the serial buffer ([plugin issue 47](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1/issues/47)). |
| `mouth_display_png()` | The plugin draws nothing ([plugin issue 71](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1/issues/71)). |
| `weather_display()` on the serial port | The weather icon does not show ([plugin issue 55](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1/issues/55)). |
| The [kernel driver](https://github.com/OpenVoiceOS/mycroft-mark1-dkms) on the device | Plugin 0.3.0a1 or later. These versions are prereleases. |

`Eyes` reads the colours from the enclosure when you create it. Without an answer it raises `TimeoutError`. Install a prerelease of the plugin, because the stable release 0.1.3 does not load with `ovos-utils` 0.8.5 or later. It also does not answer the colour request:

```bash
uv pip install --prerelease=allow ovos-PHAL-plugin-mk1
```

The plugin also writes to the face, for example when it listens or when OpenVoiceOS speaks. A later command replaces what your script shows.

## The enclosure API

`Mark1EnclosureAPI` is a subclass of `EnclosureAPI` from `ovos-bus-client`. It adds no method. Use it for the commands of the Arduino firmware: scrolled text, mouth animations and eye commands. The list of methods is in [`ovos_bus_client/apis/enclosure.py`](https://github.com/OpenVoiceOS/ovos-bus-client/blob/dev/ovos_bus_client/apis/enclosure.py).

The prereleases of `ovos-bus-client` mark `EnclosureAPI` as deprecated. They log a deprecation warning when you create a `Mark1EnclosureAPI`. The grid and eye classes create one, so they log the warning too.

```python
from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1 import Mark1EnclosureAPI

enclosure = Mark1EnclosureAPI(get_mycroft_bus())
enclosure.mouth_text("hello")
enclosure.eyes_color(255, 0, 0)
```

## Without a Mark 1

Pass `FakeBus()` from `ovos_utils.fakebus` to draw and print grids with no messagebus server. `display()` then sends to nothing. `Eyes` does not work on a `FakeBus`, because nothing answers the colour request.

## Without a messagebus

`Mark1SysfsAPI` writes to the kernel driver directly. It is in the source of the `dev` branch only. See [Kernel driver backend](sysfs-backend.md).

---
[← Prev](index.md) · [Home](index.md) · [Next →](faceplate.md)
